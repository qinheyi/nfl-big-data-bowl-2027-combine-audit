"""Layer A' — the pre-declared game-side linkage of the analysis plan (H4).

    python3 src/layer_a_prime.py [--data-dir DIR] [--out-dir DIR]
                                 [--seed N] [--n-bootstrap N]
                                 [--outcome-variant rookie|all] [--smoke]
                                 [--confirm-freeze]

Layer A' is the only place in the project where a game-side file is opened.
The plan (section 8.3.1, rule 1) reserves ``game_tracking_*.csv``,
``player_play.csv`` and ``player_career_successes.csv`` to exactly one module,
and this is it. The game kinematics are the **outcome side** of the linkage and
never a predictor (plan section 2.4).

Two pre-declared pieces, exactly as plan section 5.7 states them:

``A'-1``  the measurement side. For the first flagged drill of the frozen drill
          order, the count and the list of the rank inversions between the
          "unaffected drills only" ranking and the "flagged drill included"
          ranking, with the outcome-metric distribution of the inverted
          athletes. Counts and distributions only: **no p value, no coefficient,
          no effect size** (plan section 5.7, and ``plan/aprime_sets.json``).

``A'-2``  the outcome side, and the part that satisfies the official Gate 1
          ("Writeup explicitly links Combine sensor tracking data to
          regular-season NFL game performance"). For every drill and every draft
          year, the within-position-class Spearman rho between the drill's
          athlete-level measurement ``m(a, d, y)`` and the athlete's
          regular-season in-game top speed, with a percentile bootstrap
          interval and the **minimum detectable effect at the realised n**, so
          that "not significant" is never reported without it.

Every number this module uses comes from the frozen plan files: the outcome
metric, the cohort, the drill rule of A'-1, the two drill sets of A'-2 and the
resampling parameters from ``plan/aprime_sets.json``; the thresholds and the
resampling constants from ``plan/thresholds.json``; the drill names and their
frozen order from ``plan/drills.lock.json``. Nothing is decided in this file.

The Layer A verdicts are **read**, not redefined: the comparability verdict of
every drill is computed with the frozen rules of ``layer_a.verdicts`` on the
same cells Layer A used, and the green set of A'-2 is whatever that returns.
The green set is empty at the moment, and an empty green set is a reported
result, not an error (plan section 2.4, pre-declared object 2).

The real data are CC BY-NC 4.0 and stay on this machine. The full run refuses
to start on the repository data folder without ``--confirm-freeze``, because
plan section 10 step 4 puts the first run on real athlete identities after the
public freeze.

Only the Python standard library is used.
"""

import argparse
import csv
import json
import os
import random
import re
import sys
from array import array

#: The folder that holds ``nfl_common.py`` and the ``layer_a`` package.
_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from nfl_common import csv_header, data_files, log  # noqa: E402

from layer_a import features, run_layer_a, stats, verdicts  # noqa: E402

#: The repository root, one level above ``src``.
REPO_DIR = os.path.dirname(_SCRIPTS_DIR)

#: The folder of the frozen plan.
PLAN_DIR = os.path.join(REPO_DIR, "plan")

#: The pre-declared objects of Layer A'.
APRIME_SETS_PATH = os.path.join(PLAN_DIR, "aprime_sets.json")

#: The thresholds and the resampling constants of the frozen plan.
THRESHOLDS_PATH = os.path.join(PLAN_DIR, "thresholds.json")

#: The frozen drill list and its order.
DRILLS_LOCK_PATH = os.path.join(PLAN_DIR, "drills.lock.json")

#: The stand-in folder the command line runs on when no folder is given.
FIXTURE_DIR = os.path.join(REPO_DIR, "fixtures", "aprime")

#: The name of the result file written when an output folder is given.
RESULT_NAME = "layer_a_prime.json"

#: The value of ``games.csv``'s ``season_type`` that marks the regular season.
REGULAR_SEASON = "REG"

#: The draft years of the Combine files.
YEARS = features.YEARS


class OutcomeError(Exception):
    """Raised when the outcome side cannot be built from the files at hand.

    The module refuses rather than guesses: an outcome that silently mixed the
    pre season into the regular season would be a wrong number that looks
    right, and the plan asks for the opposite (plan section 3, "we do not
    publish a number we have not read ourselves").
    """


# --- the frozen plan files ------------------------------------------------------


def _read_json(path):
    """Read a JSON file of the frozen plan."""
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def load_aprime_sets(path=None):
    """The pre-declared objects of Layer A' (``plan/aprime_sets.json``).

    Returns the parsed file. Every number of this layer comes from here or
    from ``plan/thresholds.json``; nothing is decided in the code.
    """
    return _read_json(path or APRIME_SETS_PATH)


def load_thresholds(path=None):
    """The thresholds and the resampling constants (``plan/thresholds.json``)."""
    return _read_json(path or THRESHOLDS_PATH)


def load_drill_lock(path=None):
    """The frozen drill list and its order (``plan/drills.lock.json``)."""
    return _read_json(path or DRILLS_LOCK_PATH)


def drill_lock_entries(lock):
    """The drills of the lock file in the frozen order.

    The order of the file is the ``order_index`` of the plan; the entries are
    returned with that index, so a caller that needs the frozen order has it
    and a caller that needs the ``(drill_type, drill_name)`` sort of the
    pre-declared A'-1 rule can compute it from the same records.
    """
    entries = [dict(item) for item in lock.get("drills", [])]
    entries.sort(key=lambda item: item.get("order_index", 0))
    return entries


def drill_types(lock):
    """The ``drill_type`` of every drill of the lock file."""
    return {item["drill_name"]: item.get("drill_type") for item in lock.get("drills", [])}


def bootstrap_settings(sets, thresholds):
    """The resampling parameters of the plan.

    ``plan/aprime_sets.json`` carries the Layer A' copy of the bootstrap block
    and ``plan/thresholds.json`` carries the alpha of the intervals; the two
    files agree because they were written from the same frozen plan.
    """
    block = sets.get("bootstrap") or {}
    constants = (thresholds.get("constants") or {})
    return {
        "resamples": block.get("resamples"),
        "interval": block.get("interval"),
        "stratified_by": block.get("stratified_by"),
        "clustered_by": block.get("clustered_by"),
        "seed": block.get("seed"),
        "alpha": constants.get("ALPHA"),
    }


#: The wording of the pre-declared outcome metric that carries its percentile.
PERCENTILE_PATTERN = re.compile(r"(\d+)\s*(?:st|nd|rd|th)\s+percentile", re.IGNORECASE)


def outcome_percentile(sets):
    """The percentile of the pre-declared outcome metric, read from the plan file.

    ``plan/aprime_sets.json`` states the metric in words ("the 95th percentile
    of the athlete's in-game speed series") and carries no numeric field for
    it, so the number is read from that wording instead of being written into
    the code. A wording that states no percentile stops the layer rather than
    falling back to one.
    """
    definition = (sets.get("outcome_metric") or {}).get("definition") or ""
    match = PERCENTILE_PATTERN.search(definition)
    if not match:
        raise OutcomeError(
            "plan/aprime_sets.json states no percentile for the outcome metric, so "
            "the outcome cannot be computed"
        )
    value = int(match.group(1))
    if not 0 < value < 100:
        raise OutcomeError("the percentile of the outcome metric is not usable")
    return value / 100.0


# --- the outcome side -----------------------------------------------------------


def _to_float(value):
    """A cell of a CSV as a float, or None when it does not hold a number."""
    if value is None:
        return None
    text = value.strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def game_seasons(games_path):
    """The season and the season type of every game (``games.csv``).

    The delivered game files carry no season marker of their own: the game
    tracking files hold ``game_id`` and ``play_id``, and ``player_play.csv``
    holds ``game_id`` and ``play_id`` as well. The only place the regular
    season is written down is ``games.csv``, whose ``season_type`` column holds
    the three values of the season (REG, PRE, POST). The primary outcome of
    plan section 2.4 is the regular-season one, so the filter of this layer is
    ``season_type == REG``, joined on ``game_id``.

    Returns (by_game_id, season_type_counts).
    """
    if not games_path or not os.path.exists(games_path):
        raise OutcomeError(
            "games.csv is missing: the regular season cannot be told from the "
            "pre season and the post season without it, so the outcome side is "
            "not computed"
        )
    header = csv_header(games_path)
    if "season_type" not in header:
        raise OutcomeError(
            "games.csv carries no season_type column: the regular season cannot "
            "be told from the pre season and the post season, so the outcome "
            "side is not computed"
        )
    by_game = {}
    counts = {}
    with open(games_path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            game_id = row.get("game_id")
            if game_id is None:
                continue
            season_type = (row.get("season_type") or "").strip()
            by_game[str(game_id)] = {
                "season": (row.get("season") or "").strip(),
                "season_type": season_type,
            }
            counts[season_type] = counts.get(season_type, 0) + 1
    if not counts:
        raise OutcomeError("games.csv holds no game: the outcome side is not computed")
    return by_game, counts


def cohort_from_player_play(player_play_path):
    """The athletes with an on-field record, from ``player_play.csv``.

    The cohort of Layer A' is the 497 prospects who have on-field plays
    (plan section 3 and section 5.1); the 13 who never made it to the field
    are named in the plan and are excluded from the linkage only. The play
    level table is the measurement of "was on the field": an athlete with at
    least one row of it has an on-field record.

    Returns (by_athlete, n_games).
    """
    if not player_play_path or not os.path.exists(player_play_path):
        raise OutcomeError(
            "player_play.csv is missing: the cohort of the linkage is the set of "
            "prospects with on-field plays, so it cannot be established"
        )
    by_athlete = {}
    games = set()
    with open(player_play_path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            nfl_id = row.get("nfl_id")
            if nfl_id is None:
                continue
            key = str(nfl_id)
            record = by_athlete.setdefault(key, {"n_plays": 0, "games": set()})
            record["n_plays"] += 1
            game_id = row.get("game_id")
            if game_id is not None:
                record["games"].add(str(game_id))
                games.add(str(game_id))
    return by_athlete, games


def draft_years_from_cells(cells):
    """The draft year of every athlete, read from the Combine cells.

    The draft year is a column of the Combine tracking file, never a file name
    and never a path (plan section 3, "the draft year is read from the data").
    """
    years = {}
    for (_drill, year), cell in cells.items():
        for nfl_id in cell["athletes"]:
            years.setdefault(nfl_id, year)
    return years


def build_outcome_table(files, sets, cells, variant="rookie"):
    """The athlete level outcome: the regular-season in-game top speed.

    Streams the three game tracking files of ``plan/aprime_sets.json`` and
    keeps the speed of every **player** row of a **regular season** game. The
    outcome of an athlete is the 95th percentile of that series, which is the
    pre-declared metric of plan section 2.4 (pre-declared object 1).

    Two readings of the pre-declared metric are implemented and named:

    ``rookie``  the series of the athlete's own season, the season the Combine
                is linked to. Each cohort's outcome comes from its own season,
                so no cohort's outcome is measured in another cohort's season
                (plan section 8.3.1, rule 3).
    ``all``      the series of every delivered regular season pooled, which is
                the literal reading of "the athlete's in-game speed series".

    The rule of the file names the three sources; the season of a game comes
    from ``games.csv``, never from the name of the file.

    Returns a dictionary with the athletes and the counters of the read.
    """
    metric = sets.get("outcome_metric") or {}
    speed_column = metric.get("speed_column")
    entity_filter = metric.get("entity_type_filter")
    source_files = metric.get("source_files") or []
    if not speed_column:
        raise OutcomeError("plan/aprime_sets.json names no speed column")
    if not source_files:
        raise OutcomeError("plan/aprime_sets.json names no source file")
    if variant not in ("rookie", "all"):
        raise OutcomeError("unknown outcome variant: %s" % variant)
    percentile = outcome_percentile(sets)

    by_game, season_counts = game_seasons(files.get("games.csv"))
    play_records, _play_games = cohort_from_player_play(files.get("player_play.csv"))
    draft_years = draft_years_from_cells(cells)

    # The speed series of every athlete, per season. An array of doubles keeps
    # 22 million frames in about 180 MB, which is what makes the real run
    # possible on a laptop.
    series = {}
    games_of = {}
    file_reports = []
    fallback_used = False
    entity_filter_applied = None
    entity_note = None

    for name in source_files:
        path = files.get(name)
        if path is None:
            raise OutcomeError("the game tracking file %s is missing" % name)
        header = csv_header(path)
        columns = {column: index for index, column in enumerate(header)}
        if "nfl_id" not in columns or "game_id" not in columns:
            raise OutcomeError("%s carries no nfl_id or no game_id column" % name)
        has_speed = speed_column in columns
        if not has_speed:
            # the fallback of the frozen plan: the mean acceleration magnitude
            fallback_used = True
        entity_column = "entity_type" if "entity_type" in columns else None
        if entity_filter_applied is None:
            entity_filter_applied = entity_column is not None
            entity_note = (
                "the game tracking files carry an entity_type column, so the "
                "rows of the filter are kept"
                if entity_column is not None
                else (
                    "the game tracking files carry no entity_type column: the "
                    "ball is not tracked in them, so every row of the file is a "
                    "player row and the filter keeps all of them"
                )
            )
        rows_read = 0
        rows_kept = 0
        rows_out_of_season = 0
        rows_filtered = 0
        rows_without_speed = 0
        rows_outside_season = 0
        acceleration_column = "a" if "a" in columns else None
        with open(path, "r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            next(reader, None)
            nfl_index = columns["nfl_id"]
            game_index = columns["game_id"]
            speed_index = columns.get(speed_column)
            entity_index = columns.get(entity_column) if entity_column else None
            accel_index = columns.get(acceleration_column) if acceleration_column else None
            for row in reader:
                rows_read += 1
                if len(row) <= max(nfl_index, game_index):
                    continue
                game = by_game.get(row[game_index].strip())
                if game is None or game["season_type"] != REGULAR_SEASON:
                    rows_out_of_season += 1
                    continue
                if entity_index is not None and row[entity_index].strip() != entity_filter:
                    rows_filtered += 1
                    continue
                nfl_id = row[nfl_index].strip()
                if not nfl_id:
                    rows_filtered += 1
                    continue
                if variant == "rookie" and draft_years.get(nfl_id) != game["season"]:
                    # the outcome of the "rookie" variant is the season of the
                    # athlete, so the other seasons are dropped here rather
                    # than at the end: it halves the memory of the read
                    rows_outside_season += 1
                    continue
                value = None
                if speed_index is not None and speed_index < len(row):
                    value = _to_float(row[speed_index])
                if value is None and accel_index is not None and accel_index < len(row):
                    # the fallback of the frozen plan, the in-game mean
                    # acceleration magnitude: the acceleration is a magnitude and
                    # never negative (host post 761103), so its absolute value
                    # is the one taken
                    raw = _to_float(row[accel_index])
                    value = abs(raw) if raw is not None else None
                if value is None:
                    rows_without_speed += 1
                    continue
                key = (nfl_id, game["season"])
                bucket = series.get(key)
                if bucket is None:
                    bucket = array("d")
                    series[key] = bucket
                bucket.append(value)
                games_of.setdefault(key, set()).add(row[game_index].strip())
                rows_kept += 1
        file_reports.append(
            {
                "file": name,
                "rows_read": rows_read,
                "rows_kept": rows_kept,
                "rows_out_of_regular_season": rows_out_of_season,
                "rows_outside_the_own_season": rows_outside_season,
                "rows_filtered_out": rows_filtered,
                "rows_without_speed": rows_without_speed,
                "speed_column_present": has_speed,
            }
        )

    athletes = {}
    games_of_athlete = {}
    for (nfl_id, season), bucket in series.items():
        # the season of the athlete is already enforced while reading, so the
        # series of the athlete holds the season the outcome is read from
        record = athletes.setdefault(
            nfl_id,
            {
                "nfl_id": nfl_id,
                "value": None,
                "n_frames": 0,
                "n_series": 0,
                "n_games": 0,
                "seasons": [],
                "in_cohort": nfl_id in play_records,
                "n_plays": play_records.get(nfl_id, {}).get("n_plays", 0),
            },
        )
        record["n_frames"] += len(bucket)
        record["n_series"] += 1
        record["seasons"].append(season)
        record.setdefault("_buckets", []).extend(bucket)
        games_of_athlete.setdefault(nfl_id, set()).update(games_of.get((nfl_id, season), ()))

    for record in athletes.values():
        buckets = record.pop("_buckets", [])
        record["value"] = (
            stats.percentile(sorted(buckets), percentile) if buckets else None
        )
        record["seasons"] = sorted(record["seasons"])
        record["n_games"] = len(games_of_athlete.get(record["nfl_id"], ()))

    declared = (sets.get("cohort") or {}).get("layer_a_prime")
    measured = len(play_records)
    cohort_without_outcome = [
        nfl_id
        for nfl_id in play_records
        if (athletes.get(nfl_id) or {}).get("value") is None
    ]
    return {
        "variant": variant,
        "metric": metric.get("name"),
        "definition": metric.get("definition"),
        "percentile": percentile,
        "speed_column": speed_column,
        "entity_type_filter": entity_filter,
        "entity_filter_applied": entity_filter_applied,
        "entity_filter_note": entity_note,
        "fallback_used": fallback_used,
        "fallback_rule": metric.get("fallback_if_speed_column_absent"),
        "regular_season_marker": "games.csv season_type == %s" % REGULAR_SEASON,
        "season_type_counts": season_counts,
        "files": file_reports,
        "athletes": athletes,
        "cohort": {
            "declared": declared,
            "measured": measured,
            "agrees": declared is None or declared == measured,
            "note": (
                "the cohort of the linkage is the set of prospects with on-field "
                "plays, read from player_play.csv"
            ),
        },
        "athletes_with_outcome": len(
            [record for record in athletes.values() if record["value"] is not None]
        ),
        "cohort_athletes_without_outcome": len(cohort_without_outcome),
    }


# --- the Layer A verdicts --------------------------------------------------------


def _verdict_input(drill, result, cells, position_class, coverage, decisions):
    """The input of the section 5.2 verdict rules for one drill.

    It is assembled exactly as ``layer_a.run_layer_a.run_full`` assembles it,
    because the verdict is a Layer A result and Layer A is frozen: this layer
    reads the verdict of a drill, it does not redefine it. A change in Layer A
    would have to be mirrored here, and that is said in the module docstring
    rather than hidden in a helper.
    """
    shift_evidence = run_layer_a.rule_shift(result)
    variance_evidence = run_layer_a.rule_variance(result)
    rank_evidence = run_layer_a.rule_rank(result)
    shift_classes = (
        run_layer_a.classes_of_pair(result, shift_evidence["pair"]) if shift_evidence else {}
    )
    variance_classes = (
        run_layer_a.classes_of_pair(result, variance_evidence["pair"]) if variance_evidence else {}
    )
    rank_classes = (
        run_layer_a.classes_of_pair(result, rank_evidence["pair"]) if rank_evidence else {}
    )
    verdict_input = {
        "drill": drill,
        "coverage": coverage.get(drill, {}),
        "censoring": {},
        "single_attempt_share": {},
        "shift_classes": run_layer_a.flatten_classes(shift_classes, "shift"),
        "variance_classes": run_layer_a.flatten_classes(variance_classes, "log_vr"),
        "rank_classes": run_layer_a.flatten_classes(rank_classes, "rank"),
        "holm": {
            "shift": decisions.get("shift|%s" % drill, {}),
            "log_vr": decisions.get("log_vr|%s" % drill, {}),
            "rank": decisions.get("rank|%s" % drill, {}),
        },
    }
    summaries = {}
    for year in YEARS:
        cell = cells.get((drill, year))
        summaries[year] = features.cell_summary(cell, position_class) if cell else None
    for year in YEARS:
        summary = summaries[year]
        if summary is None:
            verdict_input["censoring"][year] = {
                "p95_flag": None,
                "p95_reason": "no attempt in this year",
                "changepoint_flag": None,
                "changepoint_reason": "no attempt in this year",
            }
            continue
        others_p95 = [
            summaries[other]["duration_p95_s"]
            for other in YEARS
            if other != year and summaries[other] is not None
        ]
        p95_flag, p95_reason = stats.p95_censoring_flag(summary["duration_p95_s"], others_p95)
        scan = stats.changepoint_scan(
            features.cell_durations(cells[(drill, year)], "player_only"),
            n_athletes=len(cells[(drill, year)]["athletes"]),
            min_athletes=verdicts.THRESHOLDS["min_class_size"],
            gap_ratio_limit=verdicts.THRESHOLDS["changepoint_gap_ratio"],
            mass_limit=verdicts.THRESHOLDS["changepoint_min_mass"],
        )
        verdict_input["censoring"][year] = {
            "p95_flag": p95_flag,
            "p95_reason": p95_reason,
            "changepoint_flag": scan["flag"],
            "changepoint_reason": scan["reason"],
        }
        verdict_input["single_attempt_share"][year] = summary["single_attempt_share"]
    return verdict_input


def compute_verdicts(cells, position_class, coverage, n_boot, seed):
    """The Layer A verdict of every drill, computed with the frozen rules.

    Returns a dictionary keyed by drill name with the verdict (RED, YELLOW or
    GREEN) and the reasons behind it. The green set of A'-2 is whatever this
    returns, so it is never written down in this file.
    """
    drills = sorted({cell["drill_name"] for cell in cells.values()})
    drill_results = [
        run_layer_a.analyse_drill(drill, cells, position_class, n_boot, seed) for drill in drills
    ]
    decisions, _p_values, _size = run_layer_a.family_decisions(drill_results)
    verdicts_by_drill = {}
    for result in drill_results:
        drill = result["drill"]
        verdict_input = _verdict_input(drill, result, cells, position_class, coverage, decisions)
        verdict, reasons = verdicts.evaluate_drill(verdict_input)
        verdicts_by_drill[drill] = {
            "drill": drill,
            "verdict": verdict,
            "reasons": reasons,
            "rules_fired": run_layer_a.fired_rules(reasons),
        }
    return verdicts_by_drill


def green_drills(verdicts_by_drill):
    """The drills Layer A judged green."""
    return sorted(
        drill for drill, record in verdicts_by_drill.items() if record["verdict"] == verdicts.GREEN
    )


def flagged_drills(verdicts_by_drill):
    """The drills Layer A judged red or yellow."""
    return sorted(
        drill
        for drill, record in verdicts_by_drill.items()
        if record["verdict"] in (verdicts.RED, verdicts.YELLOW)
    )


def first_flagged_drill(flagged, lock):
    """The flagged drill of A'-1.

    The rule of ``plan/aprime_sets.json`` is: take the one whose ``drill_type``
    sorts first in the frozen drill order, drill_type ascending and then
    drill_name ascending. The lock file also carries a plain order index, so
    the two readings are told apart in the output.
    """
    types = drill_types(lock)
    ordered = sorted(flagged, key=lambda drill: (types.get(drill) or "", drill))
    return ordered[0] if ordered else None


# --- A'-1: the rank inversions ----------------------------------------------------


def _zscore_of(values, value):
    """The standard score of one value inside a list."""
    average = stats.mean(values)
    variance = stats.sample_variance(values)
    if not variance:
        return 0.0
    return (value - average) / (variance ** 0.5)


def drill_members_by_class(cells, position_class, drill_set, year):
    """The athletes of every drill of a set, per position class.

    Returns ``{class: {drill: {nfl_id: metric}}}``. A drill that fewer than
    two athletes of the class took part in is left out: it carries no
    information about the class, and a composite built on it would be the
    measurement of one athlete.
    """
    by_class = {}
    for drill in sorted(drill_set):
        for item in features.class_members(cells, drill, year, position_class):
            name = position_class.get(item["nfl_id"])
            if not name:
                continue
            by_class.setdefault(name, {}).setdefault(drill, {})[item["nfl_id"]] = item["m"]
    usable = {}
    for name, drills in by_class.items():
        kept = {
            drill: athletes for drill, athletes in drills.items() if len(athletes) >= 2
        }
        if kept:
            usable[name] = kept
    return usable


def composite_scores(drill_metrics, drill_list):
    """The Combine-derived score of every athlete of a position class.

    The score of an athlete is the mean of the standardised values of its
    athlete-level metrics over the drills of the list. The standardisation is
    inside the position class and the draft year, because the measurement of a
    drill drifts between the drafts and that drift is the thing the flag is
    about: a score that carried the year effect would move for every athlete
    at once and would show no inversion.

    ``drill_metrics`` maps a drill to the athlete metric of that drill inside
    the class; ``drill_list`` names the drills that enter the score. An athlete
    that took none of them has no score.
    """
    values_by_athlete = {}
    for drill in drill_list:
        athletes = drill_metrics.get(drill)
        if not athletes:
            continue
        values = list(athletes.values())
        for nfl_id, metric in athletes.items():
            values_by_athlete.setdefault(nfl_id, []).append(
                _zscore_of(values, metric)
            )
    return {
        nfl_id: stats.mean(z_values) for nfl_id, z_values in values_by_athlete.items()
    }


def rank_within_class(entries):
    """The rank of every athlete inside its position class.

    Rank 1 is the highest score. The sign of the metrics is not inverted: an
    inversion is a change of the order, not a judgement of quality, and the
    count of inversions is the same under either convention.
    """
    values = [entry["score"] for entry in entries]
    ranks = stats.average_ranks(values)
    size = len(values)
    for entry, rank in zip(entries, ranks):
        entry["rank"] = size + 1 - rank
    return entries


def describe_outcome(values):
    """The distribution of the outcome metric over a list of values."""
    if not values:
        return {"n": 0, "median": None, "iqr": None, "min": None, "max": None, "values": []}
    return {
        "n": len(values),
        "median": stats.percentile(values, 0.5),
        "iqr": stats.interquartile_range(values),
        "min": min(values),
        "max": max(values),
        "values": sorted(values),
    }


def compute_a_prime_1(cells, position_class, verdicts_by_drill, lock, outcome_table):
    """A'-1: the rank inversions the first flagged drill costs.

    For the flagged drill, the athletes whose Combine-derived ranking inverts
    when the flagged drill is added to the ranking, with the outcome-metric
    distribution of those athletes. Counts and distributions only: no p value,
    no coefficient, no effect size (plan section 5.7).

    The baseline ranking is the ranking of the drills Layer A did not flag. The
    pre-declared wording is "the unaffected green drills only"; when the green
    set is empty that ranking cannot be built, so the baseline is every drill
    of the frozen list except the flagged one, and the output says which of
    the two baselines was used.

    The ranking is built inside a position class and a draft year, over the
    drills of that class in that year: a drill that fewer than two athletes of
    the class took part in carries no information about the class. The two
    rankings are built on the same athletes, the ones that took part in every
    drill of the class, so that the comparison measures the change of the
    order and not the change of the sample.
    """
    flagged = flagged_drills(verdicts_by_drill)
    drill = first_flagged_drill(flagged, lock)
    if drill is None:
        return {
            "status": "H4_null",
            "flagged_drill": None,
            "reason": "no drill is flagged red or yellow, so no ranking can invert",
            "n_rank_changes": 0,
            "n_pairwise_inversions": 0,
            "inverted_athletes": [],
            "outcome_distribution": None,
            "reporting_constraints": ["no p value", "no coefficient", "no effect size"],
        }
    green = green_drills(verdicts_by_drill)
    lock_order = [item["drill_name"] for item in drill_lock_entries(lock)]
    if green:
        baseline_drills = [name for name in lock_order if name in green]
        baseline_kind = "green"
        baseline_note = (
            "the baseline ranking is built from the %d drills Layer A judged green"
            % len(baseline_drills)
        )
    else:
        baseline_drills = [name for name in lock_order if name != drill]
        baseline_kind = "all_but_the_flagged_one"
        baseline_note = (
            "the green set is empty, so the 'unaffected green drills only' "
            "ranking cannot be built; the baseline is every drill of the frozen "
            "list except the flagged one"
        )
    union_drills = baseline_drills + [drill]

    detail = []
    changes = []
    pairwise = 0
    for year in YEARS:
        by_class = drill_members_by_class(cells, position_class, union_drills, year)
        for name in sorted(by_class):
            class_drills = by_class[name]
            if drill not in class_drills:
                # the class did not take the flagged drill, so the drill cannot
                # enter its ranking
                continue
            # The two rankings have to be built on the same athletes and on the
            # same drills, or the comparison would measure the change of the
            # sample rather than the change of the order.
            members = None
            for athletes in class_drills.values():
                ids = set(athletes)
                members = ids if members is None else (members & ids)
            members = sorted(members or [])
            if len(members) < 2:
                continue
            baseline_list = [item for item in sorted(class_drills) if item != drill]
            base_scores = composite_scores(class_drills, baseline_list)
            flag_scores = composite_scores(class_drills, sorted(class_drills))
            base_entries = [
                {"nfl_id": nfl_id, "score": base_scores[nfl_id]}
                for nfl_id in members
                if nfl_id in base_scores
            ]
            flag_entries = [
                {"nfl_id": nfl_id, "score": flag_scores[nfl_id]}
                for nfl_id in members
                if nfl_id in flag_scores
            ]
            if len(base_entries) < 2 or len(flag_entries) < 2:
                continue
            base_ranked = rank_within_class(base_entries)
            flag_ranked = rank_within_class(flag_entries)
            base_ranks = {item["nfl_id"]: item["rank"] for item in base_ranked}
            flag_ranks = {item["nfl_id"]: item["rank"] for item in flag_ranked}
            changed = []
            for nfl_id in sorted(base_ranks):
                before = base_ranks[nfl_id]
                after = flag_ranks[nfl_id]
                if before == after:
                    continue
                changed.append(
                    {
                        "nfl_id": nfl_id,
                        "rank_without_flagged_drill": before,
                        "rank_with_flagged_drill": after,
                        "rank_change": after - before,
                    }
                )
            inverted_pairs = 0
            ids = sorted(base_ranks)
            for index in range(len(ids)):
                for other in range(index + 1, len(ids)):
                    left, right = ids[index], ids[other]
                    before = base_ranks[left] < base_ranks[right]
                    after = flag_ranks[left] < flag_ranks[right]
                    if before != after:
                        inverted_pairs += 1
            pairwise += inverted_pairs
            changes.extend(changed)
            detail.append(
                {
                    "draft_year": year,
                    "position_class": name,
                    "n_athletes": len(ids),
                    "n_drills_in_the_ranking": len(class_drills),
                    "n_drills_in_the_baseline": len(baseline_list),
                    "n_rank_changes": len(changed),
                    "n_pairwise_inversions": inverted_pairs,
                    "rank_changes": changed,
                }
            )

    outcome_values = []
    for item in changes:
        record = outcome_table.get(item["nfl_id"]) or {}
        item["outcome_value"] = record.get("value")
        if record.get("value") is not None:
            outcome_values.append(record["value"])

    return {
        "status": "computed",
        "flagged_drill": drill,
        "flagged_drill_verdict": verdicts_by_drill[drill]["verdict"],
        "flagged_drill_rules": verdicts_by_drill[drill]["rules_fired"],
        "n_flagged_drills": len(flagged),
        "green_set": green,
        "baseline_set_kind": baseline_kind,
        "baseline_set_note": baseline_note,
        "baseline_drills": baseline_drills,
        "n_athletes_compared": len(changes),
        "n_rank_changes": len(changes),
        "n_pairwise_inversions": pairwise,
        "detail": detail,
        "inverted_athletes": changes,
        "outcome_distribution": describe_outcome(outcome_values),
        "reporting_constraints": ["no p value", "no coefficient", "no effect size"],
    }


# --- A'-2: the association with the outcome --------------------------------------


def within_class_rho(records):
    """The Spearman rho of two variables, ranked inside each position class.

    The ranks of both variables are taken inside the position class and the
    two centred rank vectors are pooled, so the statistic is the association
    **within** the class and not between the classes, where the classes differ
    in both the measurement and the outcome by construction.

    Returns None when the sample carries no variation or fewer than two
    athletes (plan section 4.9, D14: reported as n/a with the reason, never
    imputed).
    """
    if len(records) < 2:
        return None
    by_class = {}
    for record in records:
        by_class.setdefault(record["class"], []).append(record)
    left = []
    right = []
    for name in sorted(by_class):
        members = by_class[name]
        if len(members) < 2:
            continue
        x_ranks = stats.average_ranks([item["x"] for item in members])
        y_ranks = stats.average_ranks([item["y"] for item in members])
        x_mean = stats.mean(x_ranks)
        y_mean = stats.mean(y_ranks)
        for index in range(len(members)):
            left.append(x_ranks[index] - x_mean)
            right.append(y_ranks[index] - y_mean)
    if len(left) < 2:
        return None
    return stats.pearson(left, right)


def _class_rho(members):
    """The Spearman rho inside one position class."""
    if len(members) < 2:
        return None
    return stats.spearman([item["x"] for item in members], [item["y"] for item in members])


def bootstrap_rho(records, n_boot, seed, alpha):
    """The percentile interval of the within-class rho, and the per class ones.

    The resample is stratified by position class and clustered by athlete: an
    athlete enters the resample with its whole record, so one athlete cannot
    inflate the precision (plan section 4.4 and D10).
    """
    by_class = {}
    for record in records:
        by_class.setdefault(record["class"], []).append(record)
    rng = random.Random(seed)
    replicates = []
    class_replicates = {name: [] for name in by_class}
    for _ in range(n_boot):
        sample = []
        for name in sorted(by_class):
            members = by_class[name]
            picked = [members[rng.randrange(len(members))] for _ in range(len(members))]
            sample.extend(picked)
            value = _class_rho(picked)
            if value is not None:
                class_replicates[name].append(value)
        value = within_class_rho(sample)
        if value is not None:
            replicates.append(value)
    summary = stats.summarize_bootstrap(within_class_rho(records), replicates, alpha=alpha)
    summary["ci"] = (
        (summary["ci_low"], summary["ci_high"])
        if summary["ci_low"] is not None and summary["ci_high"] is not None
        else None
    )
    per_class = {}
    for name, values in class_replicates.items():
        class_summary = stats.summarize_bootstrap(
            _class_rho(by_class[name]), values, alpha=alpha
        )
        class_summary["ci"] = (
            (class_summary["ci_low"], class_summary["ci_high"])
            if class_summary["ci_low"] is not None and class_summary["ci_high"] is not None
            else None
        )
        per_class[name] = class_summary
    return summary, per_class


def permutation_null(records, n_boot, seed, alpha):
    """The null distribution of the rho at the realised sample, and the floor.

    The null is built by permuting the outcome inside each position class,
    which leaves the marginal distribution of the outcome and the sample of
    every class untouched and destroys only the association. The minimum
    detectable effect is the ``1 - alpha/2`` quantile of the absolute value of
    that null: an observed association below it could not have been told
    apart from no association at this sample (plan section 5.7, the reporting
    floor).
    """
    by_class = {}
    for record in records:
        by_class.setdefault(record["class"], []).append(record)
    rng = random.Random(seed)
    replicates = []
    class_replicates = {name: [] for name in by_class}
    for _ in range(n_boot):
        shuffled = []
        for name in sorted(by_class):
            members = by_class[name]
            values = [item["y"] for item in members]
            rng.shuffle(values)
            picked = []
            for member, value in zip(members, values):
                copy = dict(member)
                copy["y"] = value
                picked.append(copy)
            shuffled.extend(picked)
            value = _class_rho(picked)
            if value is not None:
                class_replicates[name].append(value)
        value = within_class_rho(shuffled)
        if value is not None:
            replicates.append(value)
    absolute = sorted(abs(value) for value in replicates)
    per_class = {}
    for name, values in class_replicates.items():
        class_absolute = sorted(abs(value) for value in values)
        per_class[name] = {
            "n_replicates": len(class_absolute),
            "min_detectable_abs_rho": (
                stats.percentile(class_absolute, 1.0 - alpha / 2.0) if class_absolute else None
            ),
            "median_abs_rho": (
                stats.percentile(class_absolute, 0.5) if class_absolute else None
            ),
        }
    return {
        "n_replicates": len(absolute),
        "min_detectable_abs_rho": (
            stats.percentile(absolute, 1.0 - alpha / 2.0) if absolute else None
        ),
        "median_abs_rho": stats.percentile(absolute, 0.5) if absolute else None,
        "per_class": per_class,
    }


def cell_records(cells, position_class, drill, year, outcome_table):
    """The athletes of one cell that carry both a measurement and an outcome."""
    records = []
    for item in features.class_members(cells, drill, year, position_class):
        outcome = outcome_table.get(item["nfl_id"]) or {}
        if not outcome.get("in_cohort"):
            # the linkage is over the cohort with on-field plays (plan section 5.1)
            continue
        value = outcome.get("value")
        if value is None:
            continue
        records.append(
            {
                "nfl_id": item["nfl_id"],
                "class": position_class.get(item["nfl_id"]),
                "x": item["m"],
                "y": value,
                "n_attempts": item["n_attempts"],
            }
        )
    return records


def _interpretability_note(verdict_value):
    """The sentence that says whether the association of a cell is readable.

    On a drill Layer A flagged, the measurement itself moved between the
    drafts, so the association on that drill is not interpretable as a link
    between the measurement and the game performance. That is the finding, and
    it is reported rather than hidden (plan section 2.4, the interpretation
    note of the pre-declared objects).
    """
    if verdict_value == verdicts.RED:
        return (
            "this drill is red: the measurement moved between the drafts, so "
            "the association on this drill is not interpretable as a link "
            "between the Combine measurement and the game performance"
        )
    if verdict_value == verdicts.YELLOW:
        return (
            "this drill is yellow: the comparability of the measurement is "
            "doubtful, so the association on this drill is not interpretable as "
            "a link between the Combine measurement and the game performance"
        )
    if verdict_value == verdicts.GREEN:
        return (
            "this drill is green: the measurement is comparable across the "
            "drafts, so the association on this drill is readable as a link "
            "between the Combine measurement and the game performance"
        )
    return "this drill carries no Layer A verdict"


def _reporting_text(cell):
    """The sentence the writeup carries for one cell of A'-2.

    The plan asks for the effect size, its interval, the count and the
    smallest effect that could have been detected, so that "not significant"
    is never reported without it (plan section 5.7, the reporting floor).
    """
    if cell["rho"] is None:
        return "%s %s: n/a (%s)" % (
            cell["drill_name"],
            cell["draft_year"],
            cell["reason"] or "not computed",
        )
    parts = [
        "%s %s: n = %d athletes, within-position-class Spearman rho = %.3f"
        % (cell["drill_name"], cell["draft_year"], cell["n_athletes"], cell["rho"])
    ]
    if cell["ci"] is not None:
        parts.append(
            " (95%% bootstrap CI %.3f to %.3f)" % (cell["ci"][0], cell["ci"][1])
        )
    if cell["min_detectable_abs_rho"] is not None:
        parts.append(
            "; the smallest absolute rho that could have been detected at this "
            "n was %.3f" % cell["min_detectable_abs_rho"]
        )
        if not cell["ci_excludes_zero"]:
            parts.append(
                ", so an interval that includes zero means 'not resolved at "
                "this sample', not 'no association'"
            )
    if cell["note"]:
        parts.append("; %s" % cell["note"])
    return "".join(parts)


def compute_a_prime_2(
    cells,
    position_class,
    verdicts_by_drill,
    lock,
    outcome_table,
    n_boot,
    seed,
    alpha,
):
    """A'-2: the association of every drill with the outcome, and the floor.

    Two drill sets, both fixed before the game side was read (plan section 2.4,
    pre-declared objects 2 and 3):

    * the primary set is every drill Layer A judged green. It is empty at the
      moment, and an empty set is reported as an empty set.
    * the second set is every drill of the frozen list, so the linkage is
      computed exhaustively on a set that was fixed in advance and cannot be
      narrowed afterwards.

    For every drill and every draft year the statistic is the within-position-
    class Spearman rho between the athlete-level measurement and the
    regular-season in-game top speed, with a percentile bootstrap interval,
    the athlete count and the minimum detectable effect at that count.
    """
    second_set = [item["drill_name"] for item in drill_lock_entries(lock)]
    green = green_drills(verdicts_by_drill)
    primary_set = [name for name in second_set if name in green]

    results = []
    for drill in second_set:
        verdict_record = verdicts_by_drill.get(drill)
        verdict_value = verdict_record["verdict"] if verdict_record else None
        for year in YEARS:
            records = cell_records(cells, position_class, drill, year, outcome_table)
            cell = {
                "drill_name": drill,
                "draft_year": year,
                "verdict": verdict_value,
                "in_primary_set": drill in primary_set,
                "n_athletes": len(records),
                "n_position_classes": len({item["class"] for item in records}),
                "rho": None,
                "ci_low": None,
                "ci_high": None,
                "ci": None,
                "ci_excludes_zero": None,
                "min_detectable_abs_rho": None,
                "null_median_abs_rho": None,
                "n_bootstrap_replicates": 0,
                "n_null_replicates": 0,
                "per_class": [],
                "reason": None,
                "note": _interpretability_note(verdict_value),
                "reporting_text": None,
            }
            if len(records) < 2:
                cell["reason"] = (
                    "fewer than two athletes carry both a measurement and an "
                    "outcome in this cell"
                )
                cell["reporting_text"] = _reporting_text(cell)
                results.append(cell)
                continue
            summary, per_class = bootstrap_rho(
                records,
                n_boot,
                run_layer_a.derive_seed(seed, "a_prime_2", drill, year, "bootstrap"),
                alpha,
            )
            null = permutation_null(
                records,
                n_boot,
                run_layer_a.derive_seed(seed, "a_prime_2", drill, year, "null"),
                alpha,
            )
            cell["rho"] = summary["estimate"]
            cell["ci_low"] = summary["ci_low"]
            cell["ci_high"] = summary["ci_high"]
            cell["ci"] = summary["ci"]
            cell["ci_excludes_zero"] = (
                None
                if summary["ci"] is None
                else bool(summary["ci"][0] > 0 or summary["ci"][1] < 0)
            )
            cell["min_detectable_abs_rho"] = null["min_detectable_abs_rho"]
            cell["null_median_abs_rho"] = null["median_abs_rho"]
            cell["n_bootstrap_replicates"] = summary["n_replicates"]
            cell["n_null_replicates"] = null["n_replicates"]
            for name in sorted(per_class):
                class_summary = per_class[name]
                class_null = null["per_class"].get(name, {})
                cell["per_class"].append(
                    {
                        "position_class": name,
                        "n_athletes": sum(1 for item in records if item["class"] == name),
                        "rho": class_summary["estimate"],
                        "ci_low": class_summary["ci_low"],
                        "ci_high": class_summary["ci_high"],
                        "ci": class_summary["ci"],
                        "min_detectable_abs_rho": class_null.get("min_detectable_abs_rho"),
                        "null_median_abs_rho": class_null.get("median_abs_rho"),
                    }
                )
            cell["reporting_text"] = _reporting_text(cell)
            results.append(cell)

    return {
        "primary_set": {
            "rule": "every drill Layer A judged green",
            "drills": primary_set,
            "empty": not primary_set,
            "note": (
                "the green set is empty; that emptiness is itself a reported "
                "result, not a reason to skip the linkage"
                if not primary_set
                else "the green set of the comparability table"
            ),
        },
        "second_set": {
            "rule": "every drill of the frozen list, so the linkage is computed exhaustively",
            "size": len(second_set),
            "drills": second_set,
        },
        "cells": results,
        "n_cells": len(results),
        "n_cells_with_an_estimate": len([cell for cell in results if cell["rho"] is not None]),
    }


# --- the run ---------------------------------------------------------------------


def repository_raw_dir():
    """The repository folder that holds the official files."""
    return os.path.join(REPO_DIR, "data", "raw")


def is_repository_raw_dir(data_dir):
    """Whether the folder is the repository folder with the official files."""
    if not data_dir:
        return False
    try:
        return os.path.realpath(data_dir) == os.path.realpath(repository_raw_dir())
    except OSError:
        return False


def default_data_dir():
    """The folder the command line runs on when none is given.

    It is the stand-in, not the official files: the first run on real athlete
    identities belongs after the public freeze (plan section 10, step 4).
    """
    return FIXTURE_DIR


def parse_args(argv):
    """The command line of the layer."""
    parser = argparse.ArgumentParser(
        prog="layer_a_prime.py",
        description="Layer A': the pre-declared game-side linkage of the analysis plan.",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="folder holding the CSVs (default: the stand-in folder fixtures/aprime)",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="folder for the result file (default: no file is written)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="seed of the resampling (default: the seed of plan/aprime_sets.json)",
    )
    parser.add_argument(
        "--n-bootstrap",
        type=int,
        default=None,
        help="number of resamples of every interval (default: the number of plan/aprime_sets.json)",
    )
    parser.add_argument(
        "--outcome-variant",
        choices=("rookie", "all"),
        default="rookie",
        help="the season the outcome is read from: the athlete's own season, or every delivered season",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="print the schema of the files and stop, no statistic is computed",
    )
    parser.add_argument(
        "--confirm-freeze",
        action="store_true",
        help="allow the full run on the repository data folder",
    )
    return parser.parse_args(argv)


def smoke(files, sets):
    """Print the schema of the files and stop.

    The smoke mode opens no file for a statistic, so it is safe on the
    official data folder: it only reads the header of each file.
    """
    for name in sorted(files):
        header = csv_header(files[name])
        log("%s: %d columns" % (name, len(header)))
        if header:
            log("    %s" % ", ".join(header))
    metric = sets.get("outcome_metric") or {}
    log("outcome metric: %s" % metric.get("name"))
    log("speed column: %s" % metric.get("speed_column"))
    log("source files: %s" % ", ".join(metric.get("source_files") or []))
    return 0


def run_layer_a_prime(data_dir, files, args, sets, thresholds, lock):
    """Read the files, compute both pieces of Layer A' and return the result.

    The result is a plain dictionary: the layer above writes the report, this
    layer only computes, so that the numbers can be checked without reading a
    prose file.
    """
    missing = _required_files(
        files,
        [
            "combine_tracking.csv",
            "combine_results.csv",
            "players.csv",
            "games.csv",
            "player_play.csv",
        ]
        + list((sets.get("outcome_metric") or {}).get("source_files") or []),
    )
    if missing:
        raise OutcomeError("the folder is missing: %s" % ", ".join(sorted(missing)))

    attempts, counters = features.load_attempts(files["combine_tracking.csv"])
    players = features.load_players(files["players.csv"])
    position_class = features.load_position_classes(files["combine_results.csv"])
    cells = features.build_cells(attempts)
    classes_by_drill = features.position_classes_by_drill(cells, position_class)
    coverage = features.compute_coverage(cells, players, position_class, classes_by_drill)

    settings = bootstrap_settings(sets, thresholds)
    seed = args.seed if args.seed is not None else settings["seed"]
    n_boot = args.n_bootstrap if args.n_bootstrap is not None else settings["resamples"]
    alpha = settings["alpha"]

    n_drills = len({cell["drill_name"] for cell in cells.values()})
    log("computing the Layer A verdicts of %d drills" % n_drills)
    verdicts_by_drill = compute_verdicts(cells, position_class, coverage, n_boot, seed)
    green = green_drills(verdicts_by_drill)
    log("green drills: %d" % len(green))

    log("building the outcome table from the game tracking files")
    outcome = build_outcome_table(files, sets, cells, variant=args.outcome_variant)
    outcome_table = outcome["athletes"]

    log("A'-1: the rank inversions")
    a_prime_1 = compute_a_prime_1(cells, position_class, verdicts_by_drill, lock, outcome_table)

    log("A'-2: the association of every drill with the outcome")
    a_prime_2 = compute_a_prime_2(
        cells,
        position_class,
        verdicts_by_drill,
        lock,
        outcome_table,
        n_boot,
        seed,
        alpha,
    )

    return {
        "layer": "A_prime",
        "data_dir": data_dir,
        "combine": {
            "attempts": counters["attempts"],
            "rows": counters["rows"],
            "cells": len(cells),
            "n_athletes": len(
                {nfl_id for cell in cells.values() for nfl_id in cell["athletes"]}
            ),
        },
        "bootstrap": {
            "resamples": n_boot,
            "seed": seed,
            "alpha": alpha,
            "interval": settings["interval"],
            "stratified_by": settings["stratified_by"],
            "clustered_by": settings["clustered_by"],
        },
        "verdicts": {
            "by_drill": {
                drill: {
                    "verdict": record["verdict"],
                    "rules_fired": record["rules_fired"],
                }
                for drill, record in sorted(verdicts_by_drill.items())
            },
            "green": green,
            "n_green": len(green),
            "n_flagged": len(flagged_drills(verdicts_by_drill)),
        },
        "outcome": outcome,
        "A_prime_1": a_prime_1,
        "A_prime_2": a_prime_2,
    }


def _required_files(files, names):
    """The files that are missing, by name."""
    return [name for name in names if name not in files]


def write_result(out_dir, result):
    """Write the result of the layer as a JSON file."""
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    path = os.path.join(out_dir, RESULT_NAME)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True, default=str)
    return path


def main(argv=None):
    """The command line of Layer A'.

    The full run refuses to start on the repository data folder without
    ``--confirm-freeze``: plan section 10 step 4 puts the first run on real
    athlete identities after the public freeze.
    """
    args = parse_args(argv)
    sets = load_aprime_sets()
    thresholds = load_thresholds()
    lock = load_drill_lock()

    data_dir = args.data_dir or default_data_dir()
    if not data_dir or not os.path.isdir(data_dir):
        log("no data folder: give --data-dir, or put the stand-in in %s" % FIXTURE_DIR)
        return 2
    files = data_files(data_dir)
    if args.smoke:
        return smoke(files, sets)
    if is_repository_raw_dir(data_dir) and not args.confirm_freeze:
        log(
            "the full run on the repository data folder needs --confirm-freeze: the "
            "analysis is pre-registered and the statistics are run only after the "
            "public freeze (plan section 10, step 4)"
        )
        return 3
    try:
        result = run_layer_a_prime(data_dir, files, args, sets, thresholds, lock)
    except OutcomeError as error:
        log("the layer did not run: %s" % error)
        return 2
    if args.out_dir:
        path = write_result(args.out_dir, result)
        log("result written: %s" % path)
    log(
        "A'-1: %s (%s)"
        % (
            result["A_prime_1"]["status"],
            result["A_prime_1"].get("flagged_drill") or "no flagged drill",
        )
    )
    log(
        "A'-2: %d cells, %d of them carry an estimate, the green set holds %d drills"
        % (
            result["A_prime_2"]["n_cells"],
            result["A_prime_2"]["n_cells_with_an_estimate"],
            result["verdicts"]["n_green"],
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
