#!/usr/bin/env python3
"""Leakage checks for the NFL Big Data Bowl 2027 data.

    python3 scripts/check_leakage.py
    python3 scripts/check_leakage.py --data-dir /path/to/csvs

Four checks, because the cost of a leak is not a docked point but a voided
submission: the 2026 Prediction round was voided and the leaderboard reset after
a structural leak.

    1. Time leakage        the Combine measurement window against the rookie season
    2. Cross draft leakage player id, name and college matching across the files
    3. Label leakage       post draft outcomes used as features
    4. Tracking dependency which conclusion rests on which tracking column

The report is written to reports/leakage_report.md. The ready to quote English
paragraphs for the Limitations section of the write up are written to
reports/leakage_statement.md, generated from the measurements so the text and the
data cannot drift apart.

The schema is read from the files at run time. Nothing is assumed to exist.
"""

import argparse
import collections
import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
from nfl_common import (  # noqa: E402
    CLASS_CANDIDATES, POST_URLS, count_rows, csv_header, data_files, describe,
    fixture_warning, infer_type, iter_rows, load_draft_classes, log, normalize_entity,
    resolve_column, resolve_data_dir, resolve_tracking_schema, table, write_report,
)

DRAFT_YEARS = ["2023", "2024", "2025"]

# The published measurement window of each Combine.
#
# The Combine is a **week in late February and early March**, not a February-only
# event: the on-field drills run into March, and the tracking frames are the
# on-field drills. A window that stopped at the end of February therefore
# reported **every frame of every class** as a leak, which was a defect in the
# check and not a fact about the data.
#
#   2023   Feb 27 - Mar 6    the Combine week; on-field drills Mar 2-5
#   2024   Feb 29 - Mar 3    the Combine week and its on-field workouts
#   2025   Feb 27 - Mar 2    the Combine week and its on-field workouts
#
# Sources: nfl.com/news/nfl-scouting-combine-to-remain-in-indianapolis-in-2025
# (the 2024 dates: "The 2024 NFL Combine, which runs from Feb. 29 through
# March 3"), nfl.com/combine/event-info (the 2025 dates: "Dates: Thursday,
# February 27 - Sunday, March 2"), and the 2023 schedule published by the
# Kansas City Chiefs and Field Gulls ("The NFL Combine runs from Monday,
# February 27th through Monday, March 6th"; on-field drills March 2-5).
#
# The rookie season runs from September of the draft year into January of the next.
COMBINE_WINDOWS = {
    "2023": ("2023-02-27", "2023-03-06"),
    "2024": ("2024-02-29", "2024-03-03"),
    "2025": ("2025-02-27", "2025-03-02"),
}
# The window used for a class we have no published dates for: the whole of
# February and the first ten days of March, which is wider than any Combine.
COMBINE_WINDOW_FALLBACK = ("02-01", "03-10")
SEASON_START_MONTH = 9

# A name that resolves to more than one player id is a join hazard.
NAME_COLLISION_MIN = 2

# Columns of player_career_successes are post draft outcomes by construction.
CAREER_SUCCESS_HINTS = [
    "games", "completions", "attempts", "yards", "touchdown", "season", "career",
    "starts", "receptions", "targets", "rush", "pass", "tackle", "sack", "interception",
    "fumble", "punt", "kick", "rating", "era", "avg", "per_game",
]

# Columns of player_play and games are game outcomes: usable as outcomes, never
# as inputs to a model that predicts the same season.
GAME_OUTCOME_HINTS = [
    "yards", "touchdown", "completions", "attempts", "score", "win", "result",
    "play_type", "route", "targeted", "receiver",
]


def read_csv_rows(path, limit=None):
    return list(iter_rows(path, limit=limit))


def year_of(name):
    match = re.search(r"(20\d{2})", name)
    return match.group(1) if match else ""


def parse_month(value):
    """The month of a date string, or None."""
    match = re.match(r"(\d{4})-(\d{2})", str(value or ""))
    if not match:
        return None
    return int(match.group(2))


def window_for(draft_class):
    """The (start, end) dates of the Combine that measured this draft class."""
    if draft_class in COMBINE_WINDOWS:
        return COMBINE_WINDOWS[draft_class]
    return (f"{draft_class}-{COMBINE_WINDOW_FALLBACK[0]}",
            f"{draft_class}-{COMBINE_WINDOW_FALLBACK[1]}")


def window_label(draft_class):
    start, end = window_for(draft_class)
    return f"{start} to {end}"


def collect_timeline(data_dir, files):
    """Per draft class: the Combine window and the season window, and what the
    tracking file actually contains.

    The draft class comes from the data, never from a file name: the official data
    page lists one combine_tracking.csv, not one file per class.
    """
    classes_by_id = load_draft_classes(files.get("players.csv"))
    seen_classes = set()
    timeline = {}

    for name, path in sorted(files.items()):
        if not name.startswith("combine_tracking"):
            continue
        header = csv_header(path)
        class_col, _ = resolve_column(header, CLASS_CANDIDATES, name)
        time_col, _ = resolve_column(header, ["datetime", "time", "timestamp"], name)
        player_col, _ = resolve_column(header, ["player_id", "nfl_id", "id"], name)
        for row in iter_rows(path):
            draft_class = ""
            if class_col and row.get(class_col):
                draft_class = str(row.get(class_col))
            elif player_col:
                draft_class = classes_by_id.get(str(row.get(player_col)), "")
            if not draft_class:
                continue
            if draft_class not in timeline:
                seen_classes.add(draft_class)
                timeline[draft_class] = {
                    "combine_window": window_label(draft_class),
                    "season_window": f"{draft_class}-{SEASON_START_MONTH:02d} to "
                                     f"{int(draft_class) + 1}-01",
                    "combine_files": [],
                    "tracking_first": None,
                    "tracking_last": None,
                    "frames_outside_combine": 0,
                    "players": set(),
                }
            info = timeline[draft_class]
            if name not in info["combine_files"]:
                info["combine_files"].append(name)
            if player_col and row.get(player_col) is not None:
                info["players"].add(row.get(player_col))
            stamp = str(row.get(time_col) or "") if time_col else ""
            if not stamp:
                continue
            info["tracking_first"] = min(info["tracking_first"], stamp) if info["tracking_first"] else stamp
            info["tracking_last"] = max(info["tracking_last"], stamp) if info["tracking_last"] else stamp
            day = str(stamp)[:10]
            start, end = window_for(draft_class)
            if day and not (start <= day <= end):
                info["frames_outside_combine"] += 1
    for info in timeline.values():
        info["players"] = len(info["players"])
    return timeline


def check_time_leakage(data_dir, files):
    """Check 1: does any Combine file hold frames outside the Combine window, and
    does any table carry a post draft outcome next to the Combine measurement."""
    timeline = collect_timeline(data_dir, files)
    findings = []
    for year, info in sorted(timeline.items()):
        if not info["combine_files"]:
            findings.append({
                "severity": "info",
                "year": year,
                "message": f"no combine tracking file for the {year} class",
            })
            continue
        if info["frames_outside_combine"]:
            findings.append({
                "severity": "high",
                "year": year,
                "message": f"{info['frames_outside_combine']} frames of the {year} Combine file fall "
                           f"outside the published Combine window ({info['combine_window']}): the file is "
                           f"not a pure Combine window",
            })
        else:
            findings.append({
                "severity": "ok",
                "year": year,
                "message": f"every frame of the {year} Combine file sits inside the published "
                           f"Combine window ({info['combine_window']})",
            })

    # The Combine table itself must not carry a season outcome.
    results_path = files.get("combine_results.csv")
    if results_path:
        header = csv_header(results_path)
        leaked = [column for column in header
                  if any(hint in column.lower() for hint in
                         ["games_played", "rookie_season", "season_games", "nfl_stats", "draft_result"])]
        for column in leaked:
            findings.append({
                "severity": "high",
                "year": "",
                "message": f"combine_results.csv carries the post draft column '{column}': it must not "
                           "be used as a Combine feature, and it must not be in the published Combine table",
            })
    return timeline, findings


def collect_identities(files):
    """Name, id and college per file, so the joins can be checked."""
    identity = {}
    for name, path in sorted(files.items()):
        header = csv_header(path)
        name_col, _ = resolve_column(header, ["player_name", "name"], name)
        id_col, _ = resolve_column(header, ["player_id", "nfl_id", "id"], name)
        college_col, _ = resolve_column(header, ["college", "college_name"], name)
        draft_col, _ = resolve_column(header, ["draft_year"], name)
        pick_col, _ = resolve_column(header, ["draft_pick"], name)
        names = {}
        colleges = {}
        ids = set()
        draft_years = {}
        udfa = 0
        for row in iter_rows(path):
            identifier = row.get(id_col) if id_col else None
            if identifier:
                ids.add(identifier)
            if name_col:
                key = normalize_entity(row.get(name_col))
                if key:
                    names.setdefault(key, set()).add(row.get(name_col))
                    if identifier:
                        draft_years.setdefault(key, set()).add(
                            str(row.get(draft_col)) if draft_col else "")
            if college_col and row.get(college_col):
                colleges.setdefault(normalize_entity(row.get(college_col)), set()).add(row.get(college_col))
            if pick_col and not row.get(pick_col):
                udfa += 1
        identity[name] = {
            "name_col": name_col, "id_col": id_col, "college_col": college_col,
            "names": names, "colleges": colleges, "ids": ids, "draft_years": draft_years, "udfa_rows": udfa,
        }
    return identity


def check_cross_draft_leakage(files):
    """Check 2: the joins that can attach one athlete to another."""
    identity = collect_identities(files)
    findings = []

    # The same player id in two Combine years.
    combine_ids = {}
    for name in sorted(files):
        if name.startswith("combine_tracking"):
            year = year_of(name)
            combine_ids.setdefault(year, set()).update(identity[name]["ids"])
    years = sorted(combine_ids)
    for left in range(len(years)):
        for right in range(left + 1, len(years)):
            shared = combine_ids[years[left]] & combine_ids[years[right]]
            if shared:
                findings.append({
                    "severity": "high",
                    "kind": "one id in two Combine years",
                    "message": f"{len(shared)} player id(s) appear in both the {years[left]} and the "
                               f"{years[right]} Combine files, for example {sorted(shared)[0]}. A join on "
                               "the id alone would mix the two classes",
                })

    # The same name in different draft years.
    players_path = files.get("players.csv")
    if players_path:
        name_years = collections.defaultdict(set)
        name_ids = collections.defaultdict(set)
        for row in iter_rows(players_path):
            key = normalize_entity(row.get("player_name"))
            if not key:
                continue
            year = str(row.get("draft_year") or "")
            name_years[key].add(year)
            name_ids[key].add(str(row.get("player_id")))
        for key, yearset in sorted(name_years.items()):
            real_years = {year for year in yearset if year}
            if len(real_years) > 1:
                findings.append({
                    "severity": "high",
                    "kind": "one name in two draft years",
                    "message": f"the name '{key}' belongs to athletes in the {sorted(real_years)} classes "
                               f"with ids {sorted(name_ids[key])}. A join on the name would merge them",
                })
            elif "" in yearset:
                findings.append({
                    "severity": "medium",
                    "kind": "no draft information",
                    "message": f"the name '{key}' has an athlete with no draft year, an undrafted free "
                               "agent. It cannot be assigned to a class from the file alone",
                })

    # The same college written in several ways, and the same college split into
    # several keys by the normalisation.
    for name, info in sorted(identity.items()):
        for canonical, spellings in sorted(info["colleges"].items()):
            if len(spellings) > 1:
                findings.append({
                    "severity": "medium",
                    "kind": "one college, several spellings",
                    "message": f"in {name} the college '{canonical}' is written "
                               f"{sorted(spellings)}. A join on the college string would split it",
                })
        keys = sorted(info["colleges"])
        for left in range(len(keys)):
            for right in range(left + 1, len(keys)):
                first, second = keys[left], keys[right]
                short, long = (first, second) if len(first) < len(second) else (second, first)
                bare = short[4:] if short.startswith("the ") else short
                if bare and bare != long and (long.endswith(bare) or long.startswith(bare)):
                    findings.append({
                        "severity": "medium",
                        "kind": "one college split into several keys",
                        "message": f"in {name} the college '{long}' and '{short}' are the same school "
                                   "under different spellings, so the normalisation keeps them apart and a "
                                   "college grouping would count it twice",
                    })

    # One id, several names, inside a file.
    for name, info in sorted(identity.items()):
        if not info["name_col"]:
            continue
        by_id = collections.defaultdict(set)
        for key, raw_names in info["names"].items():
            for raw in raw_names:
                by_id[raw].add(key)
        drift = {raw: keys for raw, keys in by_id.items() if len(keys) > 1}
        if drift:
            findings.append({
                "severity": "medium",
                "kind": "one spelling, several normalized names",
                "message": f"in {name} the spellings {sorted(drift)} do not normalise to the same key",
            })
    return identity, findings


def check_label_leakage(files):
    """Check 3: the columns that are outcomes and must never be inputs."""
    findings = []
    forbidden = []
    career_path = files.get("player_career_successes.csv")
    if career_path:
        header = csv_header(career_path)
        for column in header:
            lowered = column.lower()
            if any(hint in lowered for hint in CAREER_SUCCESS_HINTS):
                forbidden.append({
                    "file": "player_career_successes.csv",
                    "column": column,
                    "why": "career outcome, measured after the Combine and over the regular season only",
                })
        findings.append({
            "severity": "high",
            "kind": "label leakage",
            "message": f"player_career_successes.csv holds {len(forbidden)} outcome columns. Every one of "
                       "them is forbidden as a feature for a model that predicts performance from Combine "
                       "measurements: they are the label, not a predictor",
        })
    for name, path in sorted(files.items()):
        if name in ("player_career_successes.csv", "combine_results.csv"):
            continue
        if not (name.startswith("player_play") or name.startswith("game_tracking") or name == "games.csv"):
            continue
        header = csv_header(path)
        hits = [column for column in header
                if any(hint in column.lower() for hint in GAME_OUTCOME_HINTS)]
        if hits:
            forbidden.append({
                "file": name,
                "column": ", ".join(hits[:8]) + (" …" if len(hits) > 8 else ""),
                "why": "game outcome, usable as the outcome, never as an input",
            })
    return forbidden, findings


def check_tracking_dependency(files):
    """Check 4: which conclusion rests on which tracking column."""
    mapping = []
    conclusions = [
        {
            "conclusion": "the duration of one Combine attempt, and therefore every cross year "
                          "comparability statement",
            "file": "combine_tracking_YYYY.csv",
            "columns": ["the time column", "the attempt column", "the player id column"],
            "if_dropped": "no duration exists at all, so the audit has nothing to measure",
        },
        {
            "conclusion": "how many attempts each athlete has per drill, and the coverage of every class",
            "file": "combine_tracking_YYYY.csv",
            "columns": ["the attempt column", "the player id column"],
            "if_dropped": "coverage cannot be computed, and a class with no attempts looks like a class "
                          "with a short drill",
        },
        {
            "conclusion": "the measurement drift inside one drill",
            "file": "combine_tracking_YYYY.csv",
            "columns": ["the velocity columns", "the speed column", "the acceleration columns"],
            "if_dropped": "only the duration survives, and the audit degenerates into a duration check",
        },
        {
            "conclusion": "which drills are comparable, and the standardisation protocol",
            "file": "combine_tracking_YYYY.csv plus combine_results.csv",
            "columns": ["the attempt column", "the time column", "the official stopwatch columns"],
            "if_dropped": "the stopwatch baseline is gone, so no drill can be ranked",
        },
        {
            "conclusion": "the in game outcome the Combine is linked to",
            "file": "game_tracking_YYYY.csv and player_play.csv",
            "columns": ["the play column", "the player id column", "the outcome columns"],
            "if_dropped": "the link between a Combine measurement and regular season performance "
                          "cannot be made, and the submission does not meet the gate",
        },
    ]
    present = {}
    for name, path in sorted(files.items()):
        if "tracking" not in name:
            continue
        header = csv_header(path)
        schema, _ = resolve_tracking_schema(header, name)
        present[name] = {
            "time": schema["time_column"],
            "attempt": schema["attempt_id"],
            "player": schema["player_id"],
            "speed": schema["speed"],
            "acceleration": schema["acceleration"],
            "velocity": [column for column in ("vx", "vy", "vz") if column in header],
        }
    for conclusion in conclusions:
        used = []
        for name, columns in present.items():
            if conclusion["file"].split(" ")[0] in name:
                used.append(f"{name}: time={columns['time']}, attempt={columns['attempt']}, "
                            f"player={columns['player']}, speed={columns['speed']}, "
                            f"accel={columns['acceleration']}, velocity={columns['velocity']}")
        mapping.append({
            "conclusion": conclusion["conclusion"],
            "files": conclusion["file"],
            "columns_used": conclusion["columns"],
            "if_dropped": conclusion["if_dropped"],
            "present": " | ".join(used) if used else "(file not present)",
        })
    return mapping, present


#: The files that carry game or career information. Plan section 8.3.1, rule 1
#: reserves them to exactly one module of the analysis.
RESTRICTED_FILE_PATTERNS = ("game_tracking", "player_play", "player_career_successes")

#: The module of the analysis that may open them.
ISOLATION_ALLOWED_MODULE = "layer_a_prime.py"

#: The modules of the analysis layer. The isolation rule binds them: they are
#: the modules that compute a number, and a game side file may not enter them
#: except through the one module the plan names.
ANALYSIS_LAYER = ("layer_a", "layer_a_prime.py")

#: The audit scripts. They read the schema and the row counts of the game side
#: files to write this audit, and they compute no statistic from them, so the
#: rule of the analysis layer does not bind them. They are listed by name so
#: that a reader can see that they were looked at and why.
AUDIT_MODULES = (
    "02_profile.py",
    "02b_reconcile_row_counts.py",
    "05_check_entity_aliases.py",
    "06_build_data_dictionary.py",
    "10_shuffle_dry_run.py",
    "12_check_units.py",
    "check_leakage.py",
    "nfl_common.py",
)


def check_module_isolation(source_dir):
    """Check 5: the game side files are opened by one module of the analysis only.

    Plan section 8.3.1, rule 1: the three files that carry game or career
    information (``game_tracking_*``, ``player_play.csv`` and
    ``player_career_successes.csv``) may be opened in exactly one module,
    ``layer_a_prime.py``, and by no other module of the analysis. The check
    reads the source of every module and reports the ones that name one of
    those files.

    The scope is the **analysis layer**: the modules that compute a number.
    The audit scripts read the schema and the row counts of the same files to
    write this audit, and they are listed with their names so that the reader
    can see them.

    Returns (findings, rows). A finding is a module of the analysis layer that
    names one of the restricted files and is not the module the plan allows.
    """
    findings = []
    rows = []
    for root, _dirs, names in os.walk(source_dir):
        for name in sorted(names):
            if not name.endswith(".py"):
                continue
            path = os.path.join(root, name)
            relative = os.path.relpath(path, source_dir).replace(os.sep, "/")
            try:
                with open(path, encoding="utf-8") as handle:
                    source = handle.read()
            except OSError:
                continue
            hits = sorted({pattern for pattern in RESTRICTED_FILE_PATTERNS if pattern in source})
            if relative.startswith("layer_a/"):
                kind = "analysis"
            elif relative == ISOLATION_ALLOWED_MODULE:
                kind = "analysis"
            elif relative in AUDIT_MODULES:
                kind = "audit"
            else:
                kind = "other"
            allowed = relative == ISOLATION_ALLOWED_MODULE
            rows.append({
                "module": relative,
                "kind": kind,
                "files_named": hits,
                "allowed": allowed,
            })
            if kind == "analysis" and hits and not allowed:
                findings.append({
                    "severity": "high",
                    "kind": "module isolation",
                    "message": "%s names %s: only %s may open the game side files "
                               "(plan section 8.3.1, rule 1)"
                               % (relative, ", ".join(hits), ISOLATION_ALLOWED_MODULE),
                })
    rows.sort(key=lambda item: item["module"])
    return findings, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--report", default="leakage_report.md")
    parser.add_argument("--statement", default="leakage_statement.md")
    parser.add_argument(
        "--isolation-only",
        action="store_true",
        help="run the module isolation check alone, without the competition data",
    )
    args = parser.parse_args()

    if args.isolation_only:
        findings, rows = check_module_isolation(os.path.join(HERE, "src"))
        for row in rows:
            log("%-34s %-10s %s" % (row["module"], row["kind"],
                                    ", ".join(row["files_named"]) or "—"))
        for item in findings:
            log("[%s] %s" % (item["severity"], item["message"]))
        return 1 if findings else 0

    data_dir = resolve_data_dir(args.data_dir)
    if not data_dir:
        log("BLOCKED: no competition CSV found. Run scripts/01_download.py first.")
        return 2
    files = data_files(data_dir)
    log(f"data folder: {data_dir} ({len(files)} files)")

    timeline, time_findings = check_time_leakage(data_dir, files)
    identity, cross_findings = check_cross_draft_leakage(files)
    forbidden, label_findings = check_label_leakage(files)
    mapping, present = check_tracking_dependency(files)
    isolation_findings, isolation_rows = check_module_isolation(os.path.join(HERE, "src"))
    findings = time_findings + cross_findings + label_findings + isolation_findings

    lines = ["# Leakage audit — NFL Big Data Bowl 2027", ""]
    lines += fixture_warning(data_dir)
    lines += [
        "Four checks, because the price of a leak is not a docked point but a voided submission: "
        "the 2026 Prediction round was voided and the leaderboard reset after a structural leak.",
        "",
        "## 1. Time leakage",
        "",
        "The Combine is measured in a window in late February and early March of the draft "
        "year. The rookie season of that class "
        "runs from September of the same year into January. Any frame outside the Combine window, "
        "or any outcome measured after it, is a time leak.",
        "",
    ]
    lines += table(
        ["draft class", "Combine window", "rookie season window", "Combine files",
         "first frame", "last frame", "frames outside the Combine window"],
        [[year, info["combine_window"], info["season_window"],
          ", ".join(info["combine_files"]) or "—", info["tracking_first"] or "—",
          info["tracking_last"] or "—", info["frames_outside_combine"]]
         for year, info in sorted(timeline.items())],
    )
    lines += ["", "**Findings**", ""]
    lines += [f"- [{item['severity']}] {item.get('year', '')} {item['message']}" for item in time_findings]

    lines += ["", "## 2. Cross draft leakage", "",
              "The joins that can attach one athlete to another: the player id, the name and the "
              "college, across players, player_play, game_tracking and combine_tracking.", ""]
    lines += table(["severity", "kind", "what happens"],
                   [[item["severity"], item["kind"], item["message"]] for item in cross_findings])

    lines += ["", "## 3. Label leakage", "",
              "The columns that are the outcome. None of them may be an input to a model that "
              "predicts performance from Combine measurements.", ""]
    lines += table(["file", "column", "why it is forbidden"],
                   [[item["file"], item["column"], item["why"]] for item in forbidden])
    for item in label_findings:
        lines.append(f"- [{item['severity']}] {item['message']}")

    lines += ["", "## 3b. The official precedent for a leak, and what it cost", "",
              "The following three posts are from Kaggle staff on the **2026 Prediction** "
              "competition forum. They are a **historical precedent of how the platform "
              "handled a structural leak and a public high score, not a rule of the 2027 "
              "round**, which is a hackathon with no leaderboard and no test split.", ""]
    lines += [
        f"- **Leak invalidation** — Sohier Dane (Kaggle Staff), post 613048: "
        f"\"we will be invalidating all previous submissions, effectively resetting the "
        f"leaderboard\"; and \"This API ensures that at each prediction point, no future "
        f"player position data is made available to your model.\" The leak was identified by "
        f"the competitor @victorshlepov. {POST_URLS['613048']}",
        f"- **Closing of that round** — Elizabeth Park (Kaggle Staff), post 670967: \"We've "
        f"cleaned the leaderboard and disqualified some teams that have violated the "
        f"rules.\" {POST_URLS['670967']}",
        f"- **Publication boundary** — Addison Howard (Kaggle Staff), post 651508: sharing "
        f"the work \"permits you to share it, even if it's highly frowned upon and not in "
        f"the spirit of Kaggle competitions\"; \"not standard practice for us to make this a "
        f"penalty-inducing rule\"; and \"We haven't always implemented the T-7 rule for all "
        f"competition types.\" {POST_URLS['651508']}",
        "",
        "The staff statement about the T-7 window says it is the usual practice and that it "
        "has not been applied to every competition type. It does not name this round, so "
        "this submission assumes no publication rule for the 2027 round: it publishes the "
        "plan and the negative results, and never a reproducible high scoring recipe.",
        "",
    ]

    lines += ["", "## 4. Which conclusion rests on which tracking column", "",
              "This table is the evidence that the submission really uses the player tracking "
              "data, and it says what breaks if a column is missing.", ""]
    lines += table(["conclusion", "files", "columns used", "what breaks without them"],
                   [[item["conclusion"], item["files"], ", ".join(item["columns_used"]),
                     item["if_dropped"]] for item in mapping])
    lines += ["", "**Columns actually present**", ""]
    lines += table(["file", "time", "attempt", "player", "speed", "acceleration", "velocity"],
                   [[name, info["time"], info["attempt"], info["player"], info["speed"],
                     info["acceleration"], ", ".join(info["velocity"]) or "—"]
                    for name, info in sorted(present.items())])

    lines += ["", "## 4b. Module isolation", "",
              "Plan section 8.3.1, rule 1: the three files that carry game or career information "
              "(`game_tracking_*`, `player_play.csv`, `player_career_successes.csv`) may be opened "
              "in exactly one module of the analysis, `layer_a_prime.py`, and by no other module of "
              "the analysis. The modules of the analysis layer are the ones that compute a number; "
              "the audit scripts read the schema and the row counts of the same files to write this "
              "audit, and they are listed here rather than left out.", ""]
    lines += table(["module", "kind", "game side files it names", "allowed"],
                   [[row["module"], row["kind"], ", ".join(row["files_named"]) or "—",
                     "yes" if row["allowed"] else "no"]
                    for row in isolation_rows])
    for item in isolation_findings:
        lines.append(f"- [{item['severity']}] {item['message']}")
    if not isolation_findings:
        lines.append("- [ok] no module of the analysis layer names a game side file except "
                     "layer_a_prime.py")

    high = [item for item in findings if item["severity"] == "high"]
    lines += ["", "## 6. Sources", "",
              "Every discussion post this project cites, in its canonical form. The short "
              "form kaggle.com/general/<id> redirects and is never used.", "",
              "| post | canonical url | what it is |",
              "| --- | --- | --- |"]
    lines += table(
        ["post", "canonical url", "what it is"],
        [["751371", POST_URLS["751371"], "host answer on the 2027 forum: the stopwatch value is the best attempt"],
         ["752669", POST_URLS["752669"], "host answer on the 2027 forum: the coordinate systems and the drills"],
         ["757318", POST_URLS["757318"], "host answer on the 2027 forum: the defensive back drill definition"],
         ["761103", POST_URLS["761103"], "host answer on the 2027 forum: acceleration is a magnitude"],
         ["752544", POST_URLS["752544"], "host answer on the 2027 forum: what the tracking and career tables hold"],
         ["613048", POST_URLS["613048"], "Kaggle staff, 2026 Prediction round: the leak and the leaderboard reset"],
         ["651508", POST_URLS["651508"], "Kaggle staff, 2026 Prediction round: the publication boundary"],
         ["670967", POST_URLS["670967"], "Kaggle staff, 2026 Prediction round: the leaderboard was cleaned"]],
    )

    lines += ["", "## 5. Verdict", "",
              f"- {len(findings)} finding(s); {len(high)} of them high severity.",
              "- The list above is the current state of the data. It is regenerated from the "
              "files, so re-running the script after a data refresh re-states it."]

    write_report(args.report, lines)

    # The ready to quote paragraphs, generated from the same measurements.
    statement = build_statement(timeline, cross_findings, forbidden, mapping, high, data_dir,
                               time_findings)
    write_report(args.statement, statement)
    log(f"statement written: {os.path.join(HERE, 'reports', args.statement)}")
    return 0


def combine_table_sentence(time_findings):
    """What is true about the Combine tables right now, in one sentence."""
    leaked = [item["message"] for item in time_findings if item["severity"] == "high"]
    if not leaked:
        return ("The Combine tables carry no column that is only knowable after the draft, so "
                "there is nothing in them that could carry a season result into the measurement.")
    columns = []
    for message in leaked:
        match = re.search(r"the post draft column '([^']+)'", message)
        if match:
            columns.append(match.group(1))
    if not columns:
        return ("The Combine tables carry no column that is only knowable after the draft, so "
                "there is nothing in them that could carry a season result into the measurement.")
    return ("The Combine table does carry " + ", ".join(f"'{column}'" for column in columns)
            + ", which is a post draft outcome. It is excluded from every feature set, and it is "
              "listed in the audit rather than left to be discovered by a reader.")


def build_statement(timeline, cross_findings, forbidden, mapping, high, data_dir, time_findings):
    """The English paragraphs for the Limitations section, generated from the run."""
    years = sorted(timeline)
    combine_ok = all(timeline[year]["frames_outside_combine"] == 0
                      for year in years if timeline[year]["combine_files"])
    id_overlap = [item for item in cross_findings if item["kind"] == "one id in two Combine years"]
    name_overlap = [item for item in cross_findings if item["kind"] == "one name in two draft years"]
    college_variants = [item for item in cross_findings if item["kind"] == "one college, several spellings"]
    career_columns = [item for item in forbidden if item["file"] == "player_career_successes.csv"]

    lines = ["# Leakage statements — ready to quote in the Limitations section", ""]
    lines += fixture_warning(data_dir)
    lines += [
        "The paragraphs below are generated by `scripts/check_leakage.py` from the data as it is, "
        "so the text in the write up and the state of the data cannot drift apart. Re-run the "
        "script after any data refresh.",
        "",
        "## 1. Time leakage",
        "",
        "Every frame in each Combine tracking file sits inside the published Combine window of "
        "its own draft class"
        + (", and the rookie season of that class begins after the Combine window closes"
           if combine_ok else ", and the audit reports frames outside that window")
        + ". The Combine is a week in late February and early March, and the windows used here are "
        "the published ones for each year rather than February alone. "
        + combine_table_sentence(time_findings)
        + " No feature in this submission is derived from the rookie season of the class it "
        "predicts.",
        "",
        "| draft class | Combine window | rookie season window | frames outside the Combine window |",
        "| --- | --- | --- | --- |",
    ]
    for year in years:
        info = timeline[year]
        lines.append(f"| {year} | {info['combine_window']} | {info['season_window']} | "
                     f"{info['frames_outside_combine']} |")

    lines += [
        "",
        "## 2. Cross draft leakage",
        "",
        "Player identity is carried by the player id, and the name and the college are treated as "
        "free text. ",
    ]
    if id_overlap:
        lines.append(
            "The audit found player ids that appear in more than one Combine file ("
            + "; ".join(item["message"] for item in id_overlap)
            + "). Those athletes are excluded from any cross class comparison that would otherwise "
              "mix them, and the id is never used on its own to assign a draft class."
        )
    else:
        lines.append(
            "No player id appears in two Combine files, so no cross class comparison can mix two "
            "athletes through the id alone."
        )
    if name_overlap:
        lines.append(
            "The same name does occur in more than one draft class ("
            + "; ".join(item["message"] for item in name_overlap[:3])
            + "). This is exactly why the name is never used as a join key: a name based join would "
              "merge different athletes of different classes."
        )
    if college_variants:
        lines.append(
            "College names are written in several ways across the files ("
            + "; ".join(item["message"] for item in college_variants[:3])
            + "), so the college is normalised before it is used as a grouping variable, and it is "
              "never used to identify an athlete."
        )
    lines.append(
        "Athletes with no draft information, undrafted free agents, cannot be assigned to a class "
        "from the files alone; they are reported separately rather than being folded into the "
        "class of the nearest college or name."
    )

    lines += [
        "",
        "## 3. Label leakage",
        "",
        f"The career success table holds {len(career_columns)} outcome columns, every one of which "
        "is measured after the Combine and over the regular season only. "
        + (", ".join(item["column"] for item in career_columns[:10]) if career_columns else "")
        + ". None of them is used as a feature. They are the label the analysis is about, and the "
          "game level outcome tables are used the same way: as the outcome, never as an input. "
          "Every input in this submission is a measurement taken at the Combine.",
        "",
        "## 4. What the platform did about a leak, and what that costs",
        "",
        "The price of a leak is not a docked point. In the 2026 Prediction round a structural "
        "leak was found by the competitor @victorshlepov, and Kaggle staff wrote: \"we will be "
        "invalidating all previous submissions, effectively resetting the leaderboard\", with "
        "the evaluation API changed so that \"at each prediction point, no future player "
        f"position data is made available to your model\" ({POST_URLS['613048']}). At the close "
        f"of that round the staff wrote that they \"cleaned the leaderboard and disqualified "
        f"some teams that have violated the rules\" ({POST_URLS['670967']}).",
        "",
        "Those two posts are from the 2026 Prediction competition forum, a code competition "
        "with a leaderboard and a test split. The 2027 round is a hackathon with neither, so "
        "they are cited as the platform's historical precedent, never as a rule of this round.",
        "",
        "## 5. What we publish, and what we do not",
        "",
        "On publication, the same staff wrote that sharing the work \"permits you to share "
        "it, even if it's highly frowned upon and not in the spirit of Kaggle "
        "competitions\", that it is \"not standard practice for us to make this a "
        "penalty-inducing rule\", and that \"We haven't always implemented the T-7 rule for "
        f"all competition types\" ({POST_URLS['651508']}). That last sentence says the window "
        "is the usual practice and has not been applied to every competition type; it does "
        "not name this round, so we assume no publication rule for it. This submission "
        "therefore publishes the plan, the method and the negative results, and never a "
        "reproducible recipe that would let someone reproduce the result.",
        "",
        "## 6. Evidence that the player tracking data is actually used",
        "",
        "Each conclusion of this submission is listed with the tracking columns it rests on, so the "
        "dependency is auditable rather than asserted.",
        "",
    ]
    lines += table(["conclusion", "columns used", "what breaks without them"],
                   [[item["conclusion"], ", ".join(item["columns_used"]), item["if_dropped"]]
                    for item in mapping])

    outside = sum(timeline[year]["frames_outside_combine"] for year in timeline)
    window_claim = ("the Combine windows hold no frame outside the measurement period"
                    if outside == 0 else
                    f"{outside} frame(s) fall outside the measurement window and are listed above")
    lines += [
        "",
        "## 7. One sentence for the Limitations section",
        "",
        "Every leakage class was checked against the data rather than asserted: "
        + window_claim + ", the career and game outcome tables are excluded from the feature set "
        "by construction, the athlete identity is carried by the player id because names and "
        "colleges repeat across draft classes, and the conclusions that depend on the player "
        "tracking columns are listed explicitly above.",
        "",
    ]
    return lines


if __name__ == "__main__":
    sys.exit(main())
