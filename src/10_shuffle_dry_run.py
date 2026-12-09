#!/usr/bin/env python3
"""Step 0 of the pre-registration freeze protocol: the shuffled dry run.

The plan freezes the analysis before any result exists. Before anything is
published, the whole pipeline is run once against a shuffled and anonymised
copy of the competition data: the identifiers and the group labels are replaced,
so the copy cannot be read as a result, while the measurements stay exactly what
they are, so the code still meets the real shapes of the real files.

    python3 scripts/10_shuffle_dry_run.py
    python3 scripts/10_shuffle_dry_run.py --seed 20261210 --run-pipeline

What the copy replaces
    nfl_id                a new integer, from a range the original ids never use
    display_name         Prospect 0001 ... (one synthetic name per original name)
    draft_year           the three labels permuted, in every file at the same time
    game_id, play_id, game_key    new values, the same value everywhere it appears
    college_name         College 01 ...
    college_conference   Conference 01 ...
    team columns         Team 01 ...
    play_description     replaced: the free text carries the surnames of real athletes

What the copy keeps
    every measurement: coordinates, speeds, accelerations, the timestamps, the body
    metrics, and the shape of every table, row for row and column for column.

Nothing in the copy is a finding. No number in it may be quoted, analysed or
reported, and the copy is not an input to any analysis.

Outputs
    data/shuffled/<the same nine file names>       the copy
    data/shuffled/SHUFFLE_MANIFEST.json             seed, rows, hashes, what was replaced
"""

import argparse
import csv
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(HERE, "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from nfl_common import data_files, log, resolve_data_dir  # noqa: E402

DEFAULT_SEED = 20261210
DEFAULT_OUT_DIR = os.path.join(HERE, "data", "shuffled")
MANIFEST_NAME = "SHUFFLE_MANIFEST.json"
SANDBOX_NAME = "_pipeline_dry_run"

# The competition files the dry run needs. The game tracking files are matched
# by prefix, because the seasons are named after the years.
REQUIRED_CSVS = [
    "players.csv",
    "combine_results.csv",
    "combine_tracking.csv",
    "games.csv",
    "player_play.csv",
    "player_career_successes.csv",
]
TRACKING_PREFIX = "game_tracking"

# The check scripts the dry run exercises, in the order the project runs them.
PIPELINE_SCRIPTS = [
    ("02_profile.py", "dry_run_data_profile.md", None),
    ("02b_reconcile_row_counts.py", "dry_run_row_count_reconciliation.md", None),
    ("03_check_stopwatch.py", "dry_run_stopwatch_alignment.md", None),
    ("04_check_drill_coverage.py", "dry_run_drill_coverage.md", None),
    ("05_check_entity_aliases.py", "dry_run_entity_aliases.md", None),
    ("06_build_data_dictionary.py", "dry_run_data_dictionary.md", None),
    ("check_leakage.py", "dry_run_leakage_report.md", "dry_run_leakage_statement.md"),
]

# What happens to a column, by column name. A column that is not in this table
# is kept exactly as it is: the copy changes identifiers and group labels, not
# measurements.
COLUMN_POLICIES = {
    "nfl_id": "player_id",
    "player_id": "player_id",
    "display_name": "player_name",
    "player_name": "player_name",
    "draft_year": "draft_year",
    "college_name": "college",
    "college": "college",
    "college_conference": "conference",
    "conference": "conference",
    "game_id": "game_id",
    "play_id": "play_id",
    "game_key": "game_key",
    "team_abbr": "team",
    "team": "team",
    "home_team_abbr": "team",
    "home_team": "team",
    "visitor_team_abbr": "team",
    "away_team_abbr": "team",
    "away_team": "team",
    "opponent": "team",
    "possession_team": "team",
    "play_description": "redact",
}

# Columns that are kept but counted, so the self check can prove that the shape
# of the copy is the shape of the original.
COUNTED_COLUMNS = {
    "nfl_position": "position",
    "combine_position": "position",
    "lined_up_position": "position",
    "position": "position",
}

# The kinds of value the copy collects before it builds the replacements.
COLLECTED_KINDS = ["player_id", "game_id", "play_id", "game_key", "draft_year",
                   "player_name", "college", "conference", "team", "position"]

# The kinds whose original values must not survive in the copy. The draft year
# labels are not in this list: they are permuted among themselves on purpose.
ANONYMITY_KINDS = ["player_name", "college", "conference", "team",
                   "player_id", "game_id", "play_id", "game_key"]

# The value the play description is replaced with. The original text names real
# athletes, so it cannot travel with the copy.
REDACTED_TEXT = "PLAY"

# The new identifiers are drawn from ranges the original values never reach, so
# a new value can never be read as an old one.
ID_BASES = {
    "player_id": 1000000,
    "game_id": 3000000000,
    "play_id": 900000,
    "game_key": 700000,
}
# The synthetic names. The width is the number of digits in the counter.
NAME_SHAPES = {
    "player_name": ("Prospect", 4),
    "college": ("College", 2),
    "conference": ("Conference", 2),
    "team": ("Team", 2),
}

DISCLAIMER = (
    "This folder holds a shuffled, anonymised copy of the competition data. The identifiers "
    "and the group labels have been replaced; the measurements are the original ones. No "
    "number in this folder is a finding or a conclusion, none of it may be quoted or "
    "analysed, and it is not an input to any analysis. / 本目录是打乱并匿名化后的数据副本："
    "标识与分组标签已被替换，测量值仍是原值。这里的任何数字都不是结论，不得被引用、分析或"
    "报告，本目录不是任何分析的数据输入。"
)


# --- small helpers ----------------------------------------------------------------


def sha256_file(path, chunk_size=1024 * 1024):
    """The SHA-256 of a file, read in chunks so a large file stays out of memory."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def policy_for(column):
    """What happens to a column, by name. Unknown columns are kept."""
    return COLUMN_POLICIES.get(str(column).strip().lower())


def read_header(path):
    """The header of a CSV, its raw form, its policies and its format.

    The raw header is kept so the copy can carry the same quoting style as the
    original, and the line ending and the byte order mark are read from the
    file so the copy is written the same way.
    """
    with open(path, "rb") as handle:
        head = handle.read(65536)
    has_bom = head.startswith(b"\xef\xbb\xbf")
    first_line = head.split(b"\n", 1)[0]
    terminator = "\r\n" if first_line.endswith(b"\r") else "\n"
    quoting = csv.QUOTE_ALL if first_line.lstrip().startswith(b'"') else csv.QUOTE_MINIMAL

    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        for row in reader:
            header_raw = row
            break
        else:
            header_raw = []
    header = [column.strip() for column in header_raw]
    return header_raw, header, terminator, quoting, has_bom


def build_plan(header):
    """The column indices the counters need, worked out once per file."""
    collect = []
    for index, column in enumerate(header):
        name = str(column).strip().lower()
        kind = policy_for(name)
        if kind is None:
            kind = COUNTED_COLUMNS.get(name)
        if kind in COLLECTED_KINDS:
            collect.append((index, kind))
    game = header.index("game_id") if "game_id" in header else None
    play = header.index("play_id") if "play_id" in header else None
    attempt = None
    if all(name in header for name in ("event_id", "nfl_id", "drill_name", "attempt")):
        attempt = (header.index("event_id"), header.index("nfl_id"),
                   header.index("drill_name"), header.index("attempt"))
    return {"collect": collect, "game": game, "play": play, "attempt": attempt}


def new_stats():
    """The per file counters the self check compares."""
    return {
        "rows": 0,
        "ragged_rows": 0,
        "values": {kind: set() for kind in COLLECTED_KINDS},
        "pairs": set(),
        "attempts": set(),
    }


def update_stats(stats, plan, row):
    """Count one row into the counters of its file."""
    stats["rows"] += 1
    for index, kind in plan["collect"]:
        if index < len(row) and row[index] != "":
            stats["values"][kind].add(row[index])
    if plan["game"] is not None and plan["play"] is not None:
        stats["pairs"].add((row[plan["game"]], row[plan["play"]]))
    if plan["attempt"] is not None:
        event, player, drill, attempt = plan["attempt"]
        stats["attempts"].add((row[event], row[player], row[drill], row[attempt]))


# --- step 1: read the source, collect the value spaces ------------------------------


def collect_source(paths):
    """One pass over the source files: the value spaces and the source counters.

    The ids are collected over every file at once, so the replacement of a
    value is the same in every file it appears in.
    """
    universes = {kind: set() for kind in COLLECTED_KINDS}
    stats = {}
    for name in sorted(paths):
        path = paths[name]
        _raw, header, _t, _q, _b = read_header(path)
        plan = build_plan(header)
        file_stats = new_stats()
        with open(path, "r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            next(reader, None)  # the header is not a row
            for row in reader:
                if len(row) != len(header):
                    file_stats["ragged_rows"] += 1
                update_stats(file_stats, plan, row)
        stats[name] = file_stats
        for kind in COLLECTED_KINDS:
            universes[kind] |= file_stats["values"][kind]
        log("  read %-28s %10d rows" % (name, file_stats["rows"]))
    return universes, stats


# --- step 2: build the replacements ---------------------------------------------------


def build_id_map(values, base, rng):
    """A new integer for every old one, one to one, from a disjoint range."""
    ordered = sorted(values)
    shuffled = list(ordered)
    rng.shuffle(shuffled)
    numbers = [int(value) for value in ordered if str(value).isdigit()]
    if numbers:
        base = max(base, max(numbers) + 1000)
    return {old: str(base + index) for index, old in enumerate(shuffled)}, base


def build_name_map(values, shape, rng):
    """A synthetic name for every original value, one to one."""
    prefix, width = shape
    ordered = sorted(values)
    shuffled = list(ordered)
    rng.shuffle(shuffled)
    return {old: "%s %s" % (prefix, str(index + 1).zfill(width))
            for index, old in enumerate(shuffled)}


def build_year_map(values, rng):
    """A permutation of the draft year labels in which no label keeps its value.

    A label that kept its own value would leave that class of athletes exactly
    as they were, so only permutations without a fixed point are used.
    """
    labels = sorted(values)
    count = len(labels)
    if count < 2:
        return {label: label for label in labels}, False
    order = list(labels)
    for _attempt in range(1000):
        rng.shuffle(order)
        if all(order[index] != labels[index] for index in range(count)):
            return dict(zip(labels, order)), True
    rotated = labels[1:] + labels[:1]
    return dict(zip(labels, rotated)), True


def build_maps(universes, seed):
    """Every replacement the copy needs, all of them derived from the seed."""
    maps = {}
    bases = {}
    for kind, base in ID_BASES.items():
        mapping, used_base = build_id_map(universes[kind], base,
                                          random.Random("%d:%s" % (seed, kind)))
        maps[kind] = mapping
        bases[kind] = used_base
    for kind, shape in NAME_SHAPES.items():
        maps[kind] = build_name_map(universes[kind], shape,
                                    random.Random("%d:%s" % (seed, kind)))
    year_map, deranged = build_year_map(universes["draft_year"],
                                        random.Random("%d:draft_year" % seed))
    maps["draft_year"] = year_map
    return maps, bases, deranged


# --- step 3: write the copy -------------------------------------------------------------


def transform(policy, value, maps):
    """The value of one cell in the copy."""
    if policy is None or value == "":
        return value
    if policy == "redact":
        return REDACTED_TEXT
    mapping = maps.get(policy)
    if mapping is None or value not in mapping:
        raise KeyError("%s value %r is not covered by the replacement table"
                       % (policy, value))
    return mapping[value]


def write_copy(source, target, maps):
    """Write the copy of one file: the header first, then the rows."""
    header_raw, header, terminator, quoting, has_bom = read_header(source)
    policies = [policy_for(column) for column in header]
    plan = build_plan(header)
    stats = new_stats()
    encoding = "utf-8-sig" if has_bom else "utf-8"
    with open(source, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header_raw = next(reader, header_raw)
        with open(target, "w", encoding=encoding, newline="") as out:
            writer = csv.writer(out, lineterminator=terminator, quoting=quoting)
            writer.writerow(header_raw)
            for row in reader:
                if len(row) != len(header):
                    stats["ragged_rows"] += 1
                new_row = [transform(policies[index] if index < len(policies) else None,
                                     value, maps)
                           for index, value in enumerate(row)]
                writer.writerow(new_row)
                update_stats(stats, plan, new_row)
    return header, policies, stats


# --- step 4: the self check ---------------------------------------------------------------


def compare_stats(source_stats, copy_stats):
    """The differences between a source file and its copy."""
    problems = []
    if source_stats["rows"] != copy_stats["rows"]:
        problems.append("rows: source %d, copy %d"
                        % (source_stats["rows"], copy_stats["rows"]))
    if source_stats["ragged_rows"] != copy_stats["ragged_rows"]:
        problems.append("ragged rows: source %d, copy %d"
                        % (source_stats["ragged_rows"], copy_stats["ragged_rows"]))
    if len(source_stats["pairs"]) != len(copy_stats["pairs"]):
        problems.append("distinct (game_id, play_id) pairs: source %d, copy %d"
                        % (len(source_stats["pairs"]), len(copy_stats["pairs"])))
    if len(source_stats["attempts"]) != len(copy_stats["attempts"]):
        problems.append("distinct drill attempts: source %d, copy %d"
                        % (len(source_stats["attempts"]), len(copy_stats["attempts"])))
    for kind in COLLECTED_KINDS:
        source_count = len(source_stats["values"][kind])
        copy_count = len(copy_stats["values"][kind])
        if source_count != copy_count:
            problems.append("distinct %s values: source %d, copy %d"
                            % (kind, source_count, copy_count))
    return problems


def check_anonymity(source_stats, copy_stats, maps):
    """No original name, institution or identifier may survive in the copy."""
    problems = []
    for kind in ANONYMITY_KINDS:
        source_values = set()
        for file_stats in source_stats.values():
            source_values |= file_stats["values"][kind]
        copy_values = set()
        for file_stats in copy_stats.values():
            copy_values |= file_stats["values"][kind]
        leaked = source_values & copy_values
        if leaked:
            problems.append("%d original %s values survive in the copy (for example %r)"
                            % (len(leaked), kind, sorted(leaked)[0]))
        replaced = set(maps[kind].values())
        untouched = copy_values - replaced
        if untouched:
            problems.append("%d copied %s values were not replaced (for example %r)"
                            % (len(untouched), kind, sorted(untouched)[0]))
    return problems


# --- step 5: the pipeline over the copy -----------------------------------------------------


def prepare_sandbox(out_dir):
    """A folder for the pipeline to write into, away from the real reports.

    The check scripts write their reports into a fixed folder and one of them
    writes a derived table into another fixed folder, both derived from the
    location of the shared helper module. Running them from a folder of their
    own keeps the real report folder and the real derived folder untouched.
    """
    sandbox = os.path.join(out_dir, SANDBOX_NAME)
    os.makedirs(os.path.join(sandbox, "reports"), exist_ok=True)
    os.makedirs(os.path.join(sandbox, "data", "derived"), exist_ok=True)
    link = os.path.join(sandbox, "scripts")
    if os.path.islink(link):
        os.remove(link)
    elif os.path.isdir(link):
        shutil.rmtree(link)
    try:
        os.symlink(SCRIPTS_DIR, link)
    except OSError:
        shutil.copytree(SCRIPTS_DIR, link)
    return sandbox


def run_pipeline(out_dir):
    """Run the check scripts against the copy and report the exit codes."""
    sandbox = prepare_sandbox(out_dir)
    reports = os.path.join(sandbox, "reports")
    environment = dict(os.environ)
    environment["NFL_DATA_DIR"] = out_dir
    results = []
    for script, report, statement in PIPELINE_SCRIPTS:
        command = [sys.executable, os.path.join(sandbox, "scripts", script),
                   "--report", os.path.join(reports, report)]
        if statement:
            command += ["--statement", os.path.join(reports, statement)]
        code = None
        out = ""
        err = ""
        elapsed = 0.0
        timed_out = False
        for attempt in (1, 2):
            started = time.time()
            timed_out = False
            try:
                completed = subprocess.run(command, cwd=sandbox, env=environment,
                                           capture_output=True, text=True, timeout=7200)
                code = completed.returncode
                out = completed.stdout or ""
                err = completed.stderr or ""
            except subprocess.TimeoutExpired:
                code = -1
                timed_out = True
                out = ""
                err = "the script did not finish within the time limit"
            elapsed = time.time() - started
            if code >= 0 or timed_out:
                break
            log("  %-32s was killed by signal %d, running it again"
                % (script, -code))
        results.append({"script": script, "exit_code": code, "seconds": round(elapsed, 1)})
        log("  %-32s exit %s  (%.1fs)" % (script, code, elapsed))
        for line in (out.strip().splitlines() or ["(no output)"])[-6:]:
            log("      | %s" % line)
        for line in (err.strip().splitlines() or [])[-4:]:
            log("      ! %s" % line)
    return results


# --- the manifest --------------------------------------------------------------------------


def write_manifest(out_dir, seed, source_dir, maps, bases, file_records, deranged,
                   pipeline_results, checks, problems):
    """The record of what the copy is: the seed, the rows, the hashes, the rules."""
    manifest = {
        "manifest_version": 1,
        "tool": "nfl/scripts/10_shuffle_dry_run.py",
        "seed": seed,
        "source_dir": source_dir,
        "target_dir": out_dir,
        "python": sys.version.split()[0],
        "files": file_records,
        "replacements": {
            "id_ranges": {
                kind: {"base": bases[kind], "count": len(maps[kind]),
                       "rule": "one new value per old value, from a range the original "
                               "values never use"}
                for kind in sorted(ID_BASES)
            },
            "draft_year": {
                "rule": "the labels are permuted over every file at once, and no label "
                        "keeps its own value",
                "derangement": deranged,
            },
            "names": {
                kind: {"prefix": NAME_SHAPES[kind][0], "digits": NAME_SHAPES[kind][1],
                       "example": "%s %s" % (NAME_SHAPES[kind][0],
                                             "0" * (NAME_SHAPES[kind][1] - 1) + "1"),
                       "count": len(maps[kind]),
                       "rule": "one synthetic name per original value"}
                for kind in sorted(NAME_SHAPES)
            },
            "play_description": {
                "rule": "the free text is replaced, because it carries the surnames of "
                        "real athletes",
                "value": REDACTED_TEXT,
            },
        },
        "columns_by_policy": COLUMN_POLICIES,
        "self_check": checks,
        "dry_run_pipeline": pipeline_results,
        "disclaimer": DISCLAIMER,
    }
    if problems:
        manifest["self_check"]["problems"] = problems
    path = os.path.join(out_dir, MANIFEST_NAME)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, ensure_ascii=False, sort_keys=False)
        handle.write("\n")
    return path


# --- the driver ------------------------------------------------------------------------------


def missing_files(paths):
    """The competition files the dry run needs and does not find."""
    missing = [name for name in REQUIRED_CSVS if name not in paths]
    if not any(name.startswith(TRACKING_PREFIX) for name in paths):
        missing.append(TRACKING_PREFIX + "*.csv")
    return missing


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Build a shuffled and anonymised copy of the competition data and "
                    "optionally run the check scripts against it.")
    parser.add_argument("--data-dir", default=None,
                        help="folder with the competition CSVs (default: NFL_DATA_DIR, "
                             "then data/raw, then data)")
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR,
                        help="where the copy goes (default: data/shuffled)")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED,
                        help="the seed of the copy (default: %d)" % DEFAULT_SEED)
    parser.add_argument("--run-pipeline", action="store_true",
                        help="run the check scripts against the copy afterwards")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    if args.data_dir:
        if not os.path.isdir(args.data_dir):
            log("BLOCKED: the data folder %s does not exist." % args.data_dir)
            log("  Point --data-dir at the folder with the competition CSVs, or leave it "
                "out to use NFL_DATA_DIR / data/raw.")
            return 2
        data_dir = os.path.abspath(args.data_dir)
    else:
        data_dir = resolve_data_dir(None)
    if not data_dir:
        log("BLOCKED: no competition CSV folder found.")
        log("  Run scripts/01_download.py first, or point --data-dir / NFL_DATA_DIR at the "
            "folder with the competition CSVs.")
        return 2

    paths = data_files(data_dir)
    missing = missing_files(paths)
    if missing:
        log("BLOCKED: the data folder %s is missing %s." % (data_dir, ", ".join(missing)))
        log("  The dry run needs the whole set, because it compares the copy against the "
            "original file by file.")
        return 2

    out_dir = os.path.abspath(args.out_dir)
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as error:
        log("BLOCKED: cannot create the output folder %s (%s)." % (out_dir, error))
        return 2

    log("shuffled dry run")
    log("  source: %s" % data_dir)
    log("  target: %s" % out_dir)
    log("  seed:   %d" % args.seed)
    log("reading the source")

    universes, source_stats = collect_source(paths)

    log("building the replacements")
    maps, bases, deranged = build_maps(universes, args.seed)
    log("  ids:   %s" % ", ".join("%s x%d" % (kind, len(maps[kind]))
                                  for kind in sorted(ID_BASES)))
    log("  names: %s" % ", ".join("%s x%d" % (kind, len(maps[kind]))
                                  for kind in sorted(NAME_SHAPES)))
    log("  draft year labels: %s" % ", ".join(
        "%s -> %s" % (old, new) for old, new in sorted(maps["draft_year"].items())))

    log("writing the copy")
    copy_stats = {}
    file_records = []
    for name in sorted(paths):
        target = os.path.join(out_dir, name)
        try:
            header, policies, stats = write_copy(paths[name], target, maps)
        except KeyError as error:
            log("FAILED: in %s, a %s is not covered by the replacement table."
                % (name, error.args[0]))
            return 1
        copy_stats[name] = stats
        file_records.append({
            "name": name,
            "rows": stats["rows"],
            "columns": len(header),
            "header": header,
            "ragged_rows": stats["ragged_rows"],
            "transformed_columns": {column: policy for column, policy in zip(header, policies)
                                     if policy is not None},
            "source_sha256": sha256_file(paths[name]),
            "shuffled_sha256": sha256_file(target),
        })
        log("  %-28s %10d rows" % (name, stats["rows"]))

    for name in sorted(os.listdir(out_dir)):
        if name.lower().endswith(".csv") and name not in paths:
            os.remove(os.path.join(out_dir, name))
            log("  removed the stale copy %s" % name)

    problems = []
    log("self check")
    for name in sorted(paths):
        found = compare_stats(source_stats[name], copy_stats[name])
        if found:
            problems.append("%s: %s" % (name, "; ".join(found)))
            log("  FAILED %s: %s" % (name, "; ".join(found)))
        else:
            log("  %-28s %10d rows, identical" % (name, source_stats[name]["rows"]))

    players_source = source_stats.get("players.csv", new_stats())
    players_copy = copy_stats.get("players.csv", new_stats())
    tracking_source = source_stats.get("combine_tracking.csv", new_stats())
    tracking_copy = copy_stats.get("combine_tracking.csv", new_stats())
    attempts_source = len(tracking_source["attempts"])
    attempts_copy = len(tracking_copy["attempts"])
    players_source_count = len(players_source["values"]["player_id"])
    players_copy_count = len(players_copy["values"]["player_id"])
    positions_source = len(players_source["values"]["position"])
    positions_copy = len(players_copy["values"]["position"])
    log("  drill attempts: %d -> %d" % (attempts_source, attempts_copy))
    log("  players:       %d -> %d" % (players_source_count, players_copy_count))
    log("  position levels in players.csv: %d -> %d" % (positions_source, positions_copy))

    anonymity = check_anonymity(source_stats, copy_stats, maps)
    problems.extend(anonymity)
    for problem in anonymity:
        log("  FAILED anonymity: %s" % problem)
    if not anonymity:
        log("  no original name, institution or identifier survives in the copy")

    pipeline_results = []
    if args.run_pipeline:
        log("running the check scripts against the copy")
        pipeline_results = run_pipeline(out_dir)

    checks = {
        "files": {name: {"rows": source_stats[name]["rows"],
                         "copy_rows": copy_stats[name]["rows"],
                         "equal": source_stats[name]["rows"] == copy_stats[name]["rows"]}
                  for name in sorted(paths)},
        "drill_attempts": {"source": attempts_source, "copy": attempts_copy,
                           "equal": attempts_source == attempts_copy},
        "players": {"source": players_source_count, "copy": players_copy_count,
                    "equal": players_source_count == players_copy_count},
        "position_levels": {"source": positions_source, "copy": positions_copy,
                            "equal": positions_source == positions_copy},
        "distinct_names": {"source": len(players_source["values"]["player_name"]),
                           "copy": len(players_copy["values"]["player_name"])},
        "anonymity_ok": not anonymity,
    }
    checks["ok"] = not problems

    manifest_path = write_manifest(out_dir, args.seed, data_dir, maps, bases, file_records,
                                   deranged, pipeline_results, checks, problems)
    log("manifest written: %s" % manifest_path)

    if problems:
        log("FAILED: the copy does not match the source. The problems are listed above "
            "and in the manifest.")
        return 1
    log("self check passed")
    if args.run_pipeline:
        failed = [item for item in pipeline_results if item["exit_code"] != 0]
        if failed:
            log("FAILED: %d of %d check scripts did not exit 0." % (len(failed),
                                                                    len(pipeline_results)))
            for item in failed:
                log("  %s exited %s" % (item["script"], item["exit_code"]))
            return 1
        log("every check script exited 0 against the copy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
