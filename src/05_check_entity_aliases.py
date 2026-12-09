#!/usr/bin/env python3
"""Check 3: name aliases and join stability across the tables.

    python3 scripts/05_check_entity_aliases.py

The same class of defect was found on another project: two different brands whose
names share most of their characters (湃力维 and 维力维) were collapsed into one
row, so a brand the write up talked about simply did not exist in the data. The
same can happen here with player names and team names.

What this script checks
    1. alias clusters: one canonical name, several raw spellings;
    2. near collisions: two different names that are one or two characters apart,
       which is what a fuzzy join will silently merge;
    3. id stability: one player id carrying several names, and one name carrying
       several ids, inside a file and across files;
    4. team names: whether the game tables use full names or abbreviations, and
       whether they can be matched at all.

Output: reports/entity_aliases.md, and a local mapping table under
data/derived/canonical_entities.csv. The derived table stays local: the
competition data is CC BY-NC 4.0.

Use the id as the join key, never the name. This script tells you how far that
rule can be trusted and where it breaks.
"""

import argparse
import csv
import difflib
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nfl_common import (  # noqa: E402
    DERIVED_DIR, data_files, fixture_warning, iter_rows, log, normalize_entity,
    resolve_column, resolve_data_dir, table, write_report,
)

# The official data page lists one combine_tracking.csv and one game_tracking.csv, so
# the files are looked up by role rather than by a hard coded list of names.
NAME_FILE_ROLES = {
    "players": ["players.csv"],
    "combine_results": ["combine_results.csv"],
    "combine_tracking": ["combine_tracking.csv"],
    "player_play": ["player_play.csv"],
    "player_career_successes": ["player_career_successes.csv"],
    # The game tracking frames arrive one file per season, so the role is a prefix.
    "game_tracking": ["game_tracking*.csv"],
    "games": ["games.csv"],
}
# Two names this similar are the ones a fuzzy matcher merges.
NEAR_COLLISION_CUTOFF = 0.78

# The columns that may hold a player name. The official files call it
# display_name, so that name has to be in the list or the whole alias check runs
# against nothing.
NAME_COLUMN_CANDIDATES = ["player_name", "display_name", "name", "player_full_name"]

# The columns that may hold a team.
TEAM_COLUMN_CANDIDATES = ["team", "home_team", "away_team", "visitor_team",
                          "opponent", "club", "team_abbr", "team_name"]

# A column with more distinct values than this is not a list of teams, whatever
# its header says. The check reports it and leaves it alone instead of comparing
# every value with every other one.
MAX_PLAUSIBLE_TEAM_VALUES = 200


def resolve_team_columns(header):
    """The columns of a file that hold a team, resolved strictly.

    A team column is a column whose header ends with the candidate's tokens:
    ``team``, ``team_abbr``, ``home_team``, ``home_team_abbr``,
    ``visitor_team_abbr``, ``opponent_team``. The candidate has to be the tail
    of the header, not merely somewhere inside it.

    A general substring rule is not safe here. ``player_play.csv`` carries
    ``pre_snap_home_team_win_probability``, ``home_team_win_probability_added``
    and ``team_coverage_type``; a substring rule reads all three as team
    columns, and the check then treats a third of a million floating point win
    probabilities as team names and compares every one of them with every other
    one.
    """
    found = []
    for column in header:
        tokens = column.lower().split("_")
        for candidate in TEAM_COLUMN_CANDIDATES:
            candidate_tokens = candidate.split("_")
            if len(candidate_tokens) > len(tokens):
                continue
            if tokens[-len(candidate_tokens):] == candidate_tokens:
                found.append(column)
                break
    return found


def name_columns(path):
    """The name and id columns of a file, resolved from its header."""
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        header = next(csv.reader(handle), [])
    name_col, _ = resolve_column(header, NAME_COLUMN_CANDIDATES, path)
    id_col, _ = resolve_column(header, ["player_id", "nfl_id", "id"], path)
    team_cols = resolve_team_columns(header)
    return header, name_col, id_col, team_cols


def collect(path):
    """Raw and canonical names of a file, and the name to id mapping."""
    header, name_col, id_col, team_cols = name_columns(path)
    raw_names = set()
    canonical = defaultdict(set)
    name_to_ids = defaultdict(set)
    id_to_names = defaultdict(set)
    team_values = defaultdict(set)
    if not name_col and not team_cols:
        # Nothing to collect from this file. The game tracking files carry no name
        # column at all, and reading twenty two million rows of them to learn
        # that is a cost with no return.
        return {
            "file": os.path.basename(path),
            "name_col": name_col,
            "id_col": id_col,
            "team_cols": team_cols,
            "raw_names": raw_names,
            "canonical": canonical,
            "name_to_ids": name_to_ids,
            "id_to_names": id_to_names,
            "team_values": team_values,
        }
    for row in iter_rows(path):
        if name_col:
            raw = row.get(name_col)
            if raw:
                raw_names.add(raw)
                key = normalize_entity(raw)
                canonical[key].add(raw)
                identifier = row.get(id_col) if id_col else None
                if identifier:
                    name_to_ids[key].add(identifier)
                    id_to_names[identifier].add(key)
        for column in team_cols:
            value = row.get(column)
            if value:
                team_values[column].add(value)
    # A column with far too many distinct values is not a list of teams. The
    # header said it might be; the values say otherwise, and the values win.
    for column in list(team_values):
        if len(team_values[column]) > MAX_PLAUSIBLE_TEAM_VALUES:
            log(f"skipping {os.path.basename(path)}: {column} has "
                f"{len(team_values[column])} distinct values, which is not a team list")
            del team_values[column]
    return {
        "file": os.path.basename(path),
        "name_col": name_col,
        "id_col": id_col,
        "team_cols": team_cols,
        "raw_names": raw_names,
        "canonical": canonical,
        "name_to_ids": name_to_ids,
        "id_to_names": id_to_names,
        "team_values": team_values,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--report", default="entity_aliases.md")
    args = parser.parse_args()

    data_dir = resolve_data_dir(args.data_dir)
    if not data_dir:
        log("BLOCKED: no competition CSV found. Run scripts/01_download.py first.")
        return 2
    files = data_files(data_dir)

    profiles = []
    seen = set()
    for role, candidates in NAME_FILE_ROLES.items():
        for name in candidates:
            if name.endswith("*"):
                matched = [f for f in sorted(files) if f.startswith(name[:-1])]
            else:
                matched = [f for f in sorted(files) if f == name]
            for found in matched:
                if found in seen:
                    continue
                seen.add(found)
                log(f"reading {found} ({role})")
                profiles.append(collect(files[found]))
    if not profiles:
        log("BLOCKED: none of the expected files are present")
        return 2

    lines = ["# Check 3 — name aliases, near collisions and join stability", ""]
    lines += fixture_warning(data_dir)
    lines += [
        "The rule this file exists to protect: **join on the id, never on the name.** "
        "Two entities with almost the same name are exactly what breaks a name join, and "
        "the same defect has already cost one project a brand.",
        "",
        "## 1. What each file joins on",
        "",
    ]
    lines += table(
        ["file", "name column", "id column", "distinct raw names", "distinct canonical names"],
        [[profile["file"], profile["name_col"] or "(none)", profile["id_col"] or "(none)",
          len(profile["raw_names"]), len(profile["canonical"])] for profile in profiles],
    )

    lines += ["", "## 2. Alias clusters (one canonical name, several raw spellings)", "",
              "These are the same entity written in more than one way. Normalising them is "
              "safe; matching them by exact string is not.", ""]
    cluster_rows = []
    for profile in profiles:
        for canonical, raws in sorted(profile["canonical"].items()):
            if len(raws) > 1:
                cluster_rows.append([profile["file"], canonical, " | ".join(sorted(raws))])
    lines += table(["file", "canonical form", "raw spellings"], cluster_rows) if cluster_rows else ["(none)"]

    lines += ["", "## 3. Near collisions (different entities, almost the same name)", "",
              "A fuzzy join or a human reading a table will merge these. Each pair is a "
              "concrete wrong-association risk.", ""]
    collision_rows = []
    seen = set()
    for profile in profiles:
        canonical_list = sorted(profile["canonical"])
        for index, left in enumerate(canonical_list):
            for right in difflib.get_close_matches(left, canonical_list[index + 1:], n=3,
                                                    cutoff=NEAR_COLLISION_CUTOFF):
                if (profile["file"], left, right) in seen:
                    continue
                seen.add((profile["file"], left, right))
                left_ids = sorted(profile["name_to_ids"].get(left, []))
                right_ids = sorted(profile["name_to_ids"].get(right, []))
                collision_rows.append([
                    profile["file"], left, right,
                    ", ".join(left_ids[:3]) or "-", ", ".join(right_ids[:3]) or "-",
                    "DIFFERENT ids" if left_ids and right_ids and not set(left_ids) & set(right_ids)
                    else "same id" if set(left_ids) & set(right_ids) else "no id found",
                ])
    lines += table(
        ["file", "name A", "name B", "ids of A", "ids of B", "relation"], collision_rows,
    ) if collision_rows else ["(none)"]

    lines += ["", "## 4. Id stability", "",
              "One id with several names means the same player is spelled differently inside "
              "one file. One name with several ids means the name is not a key.", ""]
    stability_rows = []
    for profile in profiles:
        for identifier, names in sorted(profile["id_to_names"].items()):
            if len(names) > 1:
                stability_rows.append([profile["file"], "one id, several names", identifier,
                                       " | ".join(sorted(names))])
        for name, ids in sorted(profile["name_to_ids"].items()):
            if len(ids) > 1:
                stability_rows.append([profile["file"], "one name, several ids", name,
                                       " | ".join(sorted(ids))])
    lines += table(["file", "kind", "key", "values"], stability_rows) if stability_rows else ["(none)"]

    lines += ["", "## 5. Cross file id agreement", "",
              "The same player id appearing in two files with different canonical names is a "
              "join that will not match on name.", ""]
    cross = defaultdict(lambda: defaultdict(set))
    for profile in profiles:
        for identifier, names in profile["id_to_names"].items():
            for name in names:
                cross[identifier][profile["file"]].add(name)
    cross_rows = []
    for identifier, per_file in sorted(cross.items()):
        if len(per_file) < 2:
            continue
        all_names = set()
        for names in per_file.values():
            all_names |= names
        if len(all_names) > 1:
            cross_rows.append([
                identifier,
                " | ".join(f"{file}: {'/'.join(sorted(names))}" for file, names in sorted(per_file.items())),
            ])
    lines += table(["player id", "name per file"], cross_rows) if cross_rows else [
        "(none: every shared id carries the same canonical name everywhere)"]

    lines += ["", "## 6. Team names in the game tables", "",
              "If the game tables use abbreviations and the games table uses full names, a "
              "join on the team name fails silently.", ""]
    team_rows = []
    team_values = defaultdict(set)
    for profile in profiles:
        for column, values in profile["team_values"].items():
            team_values[column] |= values
    all_teams = sorted({value for values in team_values.values() for value in values})
    for value in all_teams:
        close = difflib.get_close_matches(normalize_entity(value),
                                           [normalize_entity(other) for other in all_teams
                                            if other != value], n=2, cutoff=0.8)
        team_rows.append([value, normalize_entity(value), " | ".join(close) or "-"])
    lines += table(["raw team value", "canonical", "near matches"], team_rows) if team_rows else ["(none)"]

    lines += ["", "## 7. Conclusion", "",
              "- Join player tables on `player_id`. Never on the name.",
              "- The near collision table above lists the pairs that a name based join would "
              "merge. If one of those pairs shows up in the write up, check it by hand.",
              "- The alias clusters are safe to merge, but keep the raw value in the output so a "
              "reader can trace the row back to the source file.",
              "- The canonical mapping table is written to data/derived/canonical_entities.csv. "
              "It is derived work on CC BY-NC 4.0 data and stays on this machine.",
              "",
              ]

    os.makedirs(DERIVED_DIR, exist_ok=True)
    mapping_path = os.path.join(DERIVED_DIR, "canonical_entities.csv")
    with open(mapping_path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["file", "canonical_name", "raw_name"])
        for profile in profiles:
            for canonical, raws in sorted(profile["canonical"].items()):
                for raw in sorted(raws):
                    writer.writerow([profile["file"], canonical, raw])
    log(f"canonical mapping written: {mapping_path}")

    write_report(args.report, lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
