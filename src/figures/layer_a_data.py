"""The machine readable Layer A input of the figures.

The figures never read a markdown table and never read the numbers of the
Layer A report by eye.  They read

* the **canonical cells file** of Layer A (``layer_a_cells.csv``), which is the
  machine readable output of the frozen estimator: one row per drill and draft
  year with the counts, the coverage, the duration distribution, the three
  invariance statistics and the verdict;
* the **per year pair detail**, computed with the same functions of the frozen
  estimator (``layer_a.run_layer_a.analyse_drill``) and the same seed, so the
  numbers are the ones the estimator would produce again.

The verdict of a drill is never recomputed here: it is read from the canonical
file, so a figure can never disagree with the report.

Only the standard library is used.
"""

import csv
import os
import shutil
import sys
import tempfile

_SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from layer_a import features, run_layer_a, stats, verdicts  # noqa: E402

from figures import data as figures_data  # noqa: E402

#: The name of the machine readable Layer A file.
CELLS_NAME = "layer_a_cells.csv"

#: The draft years of the Combine files.
YEARS = features.YEARS


# --- the canonical cells file ----------------------------------------------------


def _number(value):
    """A cell of the canonical file as a float, or None."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _integer(value):
    """A cell of the canonical file as an integer, or None."""
    number = _number(value)
    if number is None:
        return None
    return int(round(number))


def _flag(value):
    """A cell of the canonical file as a flag, or None when it was not evaluated."""
    text = str(value or "").strip().lower()
    if text in ("true", "yes", "1"):
        return True
    if text in ("false", "no", "0"):
        return False
    return None


def _text(value):
    """A cell of the canonical file as text, or None."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


CELL_TYPES = {
    "drill_name": _text,
    "draft_year": _text,
    "cell_present": _text,
    "n_attempts": _integer,
    "n_athletes": _integer,
    "n_positions": _integer,
    "attempts_per_athlete": _number,
    "athletes_without_position_class": _integer,
    "n_attempts_with_ball": _integer,
    "athletes_with_single_attempt": _integer,
    "single_attempt_share": _number,
    "coverage": _number,
    "coverage_numerator": _integer,
    "coverage_denominator": _integer,
    "coverage_status": _text,
    "duration_basis": _text,
    "duration_unit": _text,
    "duration_median_s": _number,
    "duration_iqr_s": _number,
    "duration_p10_s": _number,
    "duration_p90_s": _number,
    "duration_p95_s": _number,
    "duration_min_s": _number,
    "duration_max_s": _number,
    "duration_median_s_combined": _number,
    "duration_iqr_s_combined": _number,
    "duration_p95_s_combined": _number,
    "censoring_p95_flag": _flag,
    "censoring_p95_reason": _text,
    "changepoint_gap_ratio": _number,
    "changepoint_mass_above": _number,
    "changepoint_flag": _flag,
    "changepoint_reason": _text,
    "class_mean_shift_sd": _number,
    "class_mean_shift_class": _text,
    "class_mean_shift_pair": _text,
    "class_mean_shift_ci_low": _number,
    "class_mean_shift_ci_high": _number,
    "class_mean_shift_p_value": _number,
    "class_mean_shift_classes_at_red_limit": _integer,
    "class_mean_shift_classes_at_yellow_limit": _integer,
    "variance_ratio_log": _number,
    "variance_ratio_class": _text,
    "variance_ratio_pair": _text,
    "variance_ratio_ci_low": _number,
    "variance_ratio_ci_high": _number,
    "variance_ratio_p_value": _number,
    "rank_separation_r": _number,
    "rank_separation_class": _text,
    "rank_separation_pair": _text,
    "rank_separation_ci_low": _number,
    "rank_separation_ci_high": _number,
    "rank_separation_p_value": _number,
    "auxiliary_rank_year_correlation": _number,
    "detection_limit_sd": _number,
    "detection_limit_s": _number,
    "detection_limit_class": _text,
    "detection_limit_pair": _text,
    "holm_family_size": _integer,
    "holm_class_mean_shift_reject": _flag,
    "holm_variance_ratio_reject": _flag,
    "holm_rank_separation_reject": _flag,
    "verdict": _text,
    "verdict_rules": _text,
    "verdict_reasons": _text,
}


def read_cells(path):
    """The canonical cells file as a list of typed dictionaries."""
    cells = []
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            record = {}
            for key, value in row.items():
                if key is None:
                    continue
                converter = CELL_TYPES.get(key, _text)
                record[key] = converter(value)
            cells.append(record)
    cells.sort(key=lambda item: (item.get("drill_name") or "", item.get("draft_year") or ""))
    return cells


# --- the collection --------------------------------------------------------------


def run_estimator(data_dir, out_dir, n_boot, seed, confirm_freeze=False):
    """Run the frozen Layer A estimator and return the path of its cells file.

    The estimator is called through its own command line, so the freeze guard
    of the plan applies to the figures as well: a run on the repository data
    folder needs ``--confirm-freeze``.
    """
    argv = [
        "--data-dir", data_dir,
        "--out-dir", out_dir,
        "--seed", str(seed),
        "--n-bootstrap", str(n_boot),
    ]
    if confirm_freeze:
        argv.append("--confirm-freeze")
    code = run_layer_a.main(argv)
    if code != 0:
        raise RuntimeError(
            "the Layer A estimator refused to run on %s (exit code %d); the "
            "figures need its machine readable output" % (data_dir, code)
        )
    cells_path = os.path.join(out_dir, CELLS_NAME)
    if not os.path.exists(cells_path):
        raise RuntimeError("the Layer A estimator wrote no cells file to %s" % out_dir)
    return cells_path


def _class_records(pair):
    """The per class records of one year pair, in the shape the figures read."""
    records = {}
    for name, record in (pair.get("classes") or {}).items():
        records[name] = {
            "class": name,
            "eligible": bool(record.get("eligible")),
            "n_y1": record.get("n_y1"),
            "n_y2": record.get("n_y2"),
            "shift": _summary(record.get("shift")),
            "log_vr": _summary(record.get("log_vr")),
            "rank": _summary(record.get("rank")),
            "detection_limit_sd": record.get("detection_limit_sd"),
            "detection_limit_s": record.get("detection_limit_s"),
            "pooled_sd_s": record.get("pooled_sd_s"),
        }
    return records


def _summary(summary):
    """One statistic summary in the shape the figures read."""
    summary = summary or {}
    return {
        "estimate": summary.get("estimate"),
        "ci_low": summary.get("ci_low"),
        "ci_high": summary.get("ci_high"),
        "p_value": summary.get("p_value"),
        "bootstrap_p_value": summary.get("bootstrap_p_value"),
        "auxiliary": summary.get("auxiliary"),
    }


def collect(data_dir, n_boot=stats.N_BOOTSTRAP, seed=stats.DEFAULT_SEED,
            confirm_freeze=False, cells_csv=None, work_dir=None):
    """Collect everything the eight artifacts need.

    Returns a dictionary with

    ``cells``       the canonical cells, one per drill and draft year
    ``drills``      the per drill entries, one per drill, in the order of the
                    canonical file
    ``pairs``       the per drill, per year pair, per position class detail
    ``durations``   the attempt durations of every cell, for the distribution
                    figure
    ``class_sizes`` the number of athletes of every position class in every
                    cell
    """
    files = figures_data.find_files(data_dir)
    missing = [
        name for name in (figures_data.TRACKING_NAME, figures_data.RESULTS_NAME,
                          figures_data.PLAYERS_NAME)
        if name not in files
    ]
    if missing:
        raise RuntimeError(
            "the folder %s holds no %s" % (data_dir, ", ".join(sorted(missing)))
        )

    owns_work_dir = work_dir is None
    if owns_work_dir:
        work_dir = tempfile.mkdtemp(prefix="nfl_figures_")
    try:
        materialised = figures_data.materialise(files, os.path.join(work_dir, "schema"))
        if materialised.get("schema") == "unknown":
            raise RuntimeError(
                "the Combine files of %s carry neither the official schema nor "
                "the schema of the stand-in" % data_dir
            )

        if cells_csv:
            cells_path = cells_csv
        else:
            cells_path = run_estimator(
                materialised.get("directory") or data_dir,
                os.path.join(work_dir, "layer_a"),
                n_boot,
                seed,
                confirm_freeze=confirm_freeze,
            )
        cells = read_cells(cells_path)
        if not cells:
            raise RuntimeError("the cells file %s holds no row" % cells_path)

        # the same raw material the estimator used, for the detail the cells
        # file does not carry.
        attempts, counters = features.load_attempts(materialised[figures_data.TRACKING_NAME])
        players = features.load_players(materialised[figures_data.PLAYERS_NAME])
        position_class = features.load_position_classes(materialised[figures_data.RESULTS_NAME])
        built = features.build_cells(attempts)

        drills = sorted({cell["drill_name"] for cell in built.values()})
        drill_results = []
        for drill in drills:
            drill_results.append(
                run_layer_a.analyse_drill(drill, built, position_class, n_boot, seed)
            )
        decisions, _p_values, family_size = run_layer_a.family_decisions(drill_results)

        pairs = {}
        for result in drill_results:
            pairs[result["drill"]] = {
                pair["pair"]: {
                    "pair": pair["pair"],
                    "y1": pair["y1"],
                    "y2": pair["y2"],
                    "status": pair.get("status"),
                    "reason": pair.get("reason"),
                    "classes": _class_records(pair),
                }
                for pair in result["pairs"]
            }

        durations = {}
        class_sizes = {}
        for (drill, year), cell in built.items():
            durations.setdefault(drill, {})[year] = features.cell_durations(cell, "player_only")
            sizes = {}
            for record in cell["athletes"].values():
                name = position_class.get(record["nfl_id"])
                if name:
                    sizes[name] = sizes.get(name, 0) + 1
            class_sizes.setdefault(drill, {})[year] = sizes

        drill_entries = _drill_entries(cells)
        return {
            "schema": materialised.get("schema"),
            "data_dir": os.path.abspath(data_dir),
            "years": list(YEARS),
            "seed": seed,
            "n_bootstrap": n_boot,
            "family_size": family_size,
            "cells": cells,
            "drills": drill_entries,
            "pairs": pairs,
            "durations": durations,
            "class_sizes": class_sizes,
            "counters": counters,
            "built_cells": built,
            "position_class": position_class,
            "n_athletes": len({attempt["nfl_id"] for attempt in attempts.values()}),
            "n_players": len(players),
            "holm": decisions,
            "thresholds": verdicts.THRESHOLDS,
        }
    finally:
        if owns_work_dir:
            shutil.rmtree(work_dir, ignore_errors=True)


def _drill_entries(cells):
    """One entry per drill, taken from the rows of the canonical file.

    The drill level numbers of the canonical file are repeated on the three
    year rows of the drill, so the first row of the drill carries them.
    """
    entries = []
    seen = set()
    for cell in cells:
        drill = cell.get("drill_name")
        if drill in seen:
            continue
        seen.add(drill)
        entries.append(cell)
    return entries


def coverage_level(cell, thresholds, median_others):
    """The level of the coverage rule for one year.

    The thresholds are the ones of the frozen module
    (``layer_a.verdicts.THRESHOLDS``); the comparison itself is the coverage
    block of ``layer_a.verdicts.evaluate_drill``.  It is repeated here because
    the figures need the level **per year**, and the canonical file carries
    the verdict of the drill but not the level of every year.
    """
    value = cell.get("coverage")
    if value is None or median_others is None:
        return None
    if value < thresholds["coverage_red_ratio"] * median_others:
        return verdicts.RED
    if value < thresholds["coverage_yellow_ratio"] * median_others:
        return verdicts.YELLOW
    return verdicts.GREEN


def median_of_others(values, year):
    """The median of the values of the other years."""
    others = [value for other, value in values.items() if other != year and value is not None]
    if len(others) < 2:
        return None
    return stats.percentile(others, 0.5)
