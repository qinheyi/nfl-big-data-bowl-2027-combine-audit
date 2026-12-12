"""Command line entry point of Layer A.

    python3 nfl/scripts/layer_a/run_layer_a.py [--data-dir DIR] [--out-dir DIR]
                                              [--seed N] [--smoke]

The layer reads the official Combine CSVs, builds the attempt and athlete level
features, computes the comparability statistics and writes

* ``nfl/reports/layer_a_comparability.md`` — the report for a reader
* ``nfl/data/derived/layer_a_cells.csv`` — the same content for a program

``--out-dir`` sends both files to one directory instead.

``--smoke`` only parses the schema and counts rows, attempts, athletes and
position classes. It computes no statistic and writes no file.

The statistics of this layer are run on the official data. Because the analysis
is pre-registered, the full run refuses to start on the repository data folder
unless ``--confirm-freeze`` is given.
"""

import argparse
import csv
import datetime
import os
import sys

_SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from nfl_common import csv_header, data_files, human_bytes, iter_rows, log, resolve_data_dir, table

from layer_a import features, stats, verdicts

#: Where the two outputs go when no output directory is given.
REPORT_DIR = os.path.join(os.path.dirname(_SCRIPTS_DIR), "reports")
DERIVED_DIR = os.path.join(os.path.dirname(_SCRIPTS_DIR), "data", "derived")
REPORT_NAME = "layer_a_comparability.md"
CELLS_NAME = "layer_a_cells.csv"

#: The official figures of the Combine tracking file, from the competition data page.
OFFICIAL_ATTEMPT_COUNT = 6310
OFFICIAL_TRACKING_COLUMNS = 14


def repository_raw_dir():
    """The repository data folder that holds the official files."""
    return os.path.join(os.path.dirname(_SCRIPTS_DIR), "data", "raw")


def is_repository_raw_dir(data_dir):
    """Whether the folder is the repository folder with the official files."""
    try:
        return os.path.realpath(data_dir) == os.path.realpath(repository_raw_dir())
    except OSError:
        return False


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="run_layer_a.py",
        description="Layer A: cross year comparability of the Combine drill attempts.",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="folder holding the official Combine CSVs (default: the repository data folder)",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="folder for the report and the cells file (default: the repository folders)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=stats.DEFAULT_SEED,
        help="seed of the resampling (default: %d)" % stats.DEFAULT_SEED,
    )
    parser.add_argument(
        "--n-bootstrap",
        type=int,
        default=stats.N_BOOTSTRAP,
        help="number of resamples of every interval (default: %d)" % stats.N_BOOTSTRAP,
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="parse the schema and count only, no statistic and no file is written",
    )
    parser.add_argument(
        "--confirm-freeze",
        action="store_true",
        help="allow the full run on the repository data folder",
    )
    return parser.parse_args(argv)


def pick_file(files, name, prefix=None):
    """Find a file by exact name, then by prefix."""
    if name in files:
        return files[name]
    if prefix:
        candidates = sorted(key for key in files if key.startswith(prefix))
        if candidates:
            return files[candidates[0]]
    return None


def require_file(files, name, prefix=None):
    path = pick_file(files, name, prefix)
    if path is None:
        log("missing required file: %s in the data folder" % name)
        return None
    return path


# --- smoke --------------------------------------------------------------------


def count_rows(path):
    """Number of data rows of a CSV, without the header."""
    total = 0
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        for _ in reader:
            total += 1
    return max(total - 1, 0)


def smoke(data_dir, files):
    """Parse the schema and count. No statistic is computed and no file is written."""
    log("smoke mode: schema parsing and counting only")
    log("data directory: %s" % data_dir)
    log("csv files in the folder: %d" % len(files))
    lines = []
    for name in sorted(files):
        path = files[name]
        header = csv_header(path)
        rows = count_rows(path)
        lines.append(
            {
                "file": name,
                "columns": len(header),
                "rows": rows,
                "size": human_bytes(os.path.getsize(path)),
            }
        )
    for entry in lines:
        log(
            "  %-28s columns=%2d rows=%9d size=%s"
            % (entry["file"], entry["columns"], entry["rows"], entry["size"])
        )

    tracking = pick_file(files, "combine_tracking.csv", "combine_tracking")
    results = pick_file(files, "combine_results.csv", "combine_results")
    players = pick_file(files, "players.csv")
    if tracking is None or results is None or players is None:
        log("smoke: the tracking, results or players file is missing, counts of the layer are skipped")
        return 1

    log("reading %s" % os.path.basename(tracking))
    rows = 0
    keys_with_event = set()
    keys_without_event = set()
    drills = set()
    athletes = set()
    entity_types = {}
    years = {}
    for row in iter_rows(tracking):
        rows += 1
        keys_with_event.add(features.attempt_key(row, True))
        keys_without_event.add(features.attempt_key(row, False))
        drills.add(row.get("drill_name"))
        athletes.add(row.get("nfl_id"))
        entity_type = row.get("entity_type")
        entity_types[entity_type] = entity_types.get(entity_type, 0) + 1
        year = row.get("draft_year")
        years[year] = years.get(year, 0) + 1

    log("tracking rows: %d" % rows)
    log("tracking columns: %d" % len(csv_header(tracking)))
    log("attempts with the event id in the key: %d" % len(keys_with_event))
    log("attempts without the event id in the key: %d" % len(keys_without_event))
    log("distinct drill names: %d" % len(drills))
    log("distinct athletes in the tracking file: %d" % len(athletes))
    log("rows by entity type: %s" % ", ".join("%s=%d" % (k, v) for k, v in sorted(entity_types.items())))
    log("rows by draft year: %s" % ", ".join("%s=%d" % (k, v) for k, v in sorted(years.items())))

    log("reading %s" % os.path.basename(results))
    result_rows = 0
    classes = {}
    for row in iter_rows(results):
        result_rows += 1
        name = (row.get("combine_position") or "").strip()
        classes[name] = classes.get(name, 0) + 1
    log("result rows: %d" % result_rows)
    log("position classes: %d (%s)" % (len(classes), ", ".join("%s:%d" % (k, v) for k, v in sorted(classes.items()))))

    log("reading %s" % os.path.basename(players))
    player_rows = 0
    positions = {}
    player_years = {}
    for row in iter_rows(players):
        player_rows += 1
        name = row.get("nfl_position")
        positions[name] = positions.get(name, 0) + 1
        year = row.get("draft_year")
        player_years[year] = player_years.get(year, 0) + 1
    log("player rows: %d" % player_rows)
    log("fine positions: %d" % len(positions))
    log("players by draft year: %s" % ", ".join("%s=%d" % (k, v) for k, v in sorted(player_years.items())))
    log("smoke mode finished: no statistic was computed and no file was written")
    return 0


# --- the analysis -------------------------------------------------------------


def derive_seed(base, *parts):
    """A reproducible stream per drill and year pair, derived from the base seed."""
    return "%d|%s" % (base, "|".join(str(part) for part in parts))


def analyse_pair(drill, pair, class_table, n_boot, base_seed):
    """The comparability statistics of one drill and one year pair (D9, D10, D12)."""
    y1, y2 = pair
    label = "%s-%s" % (y1, y2)
    classes = sorted(class_table)
    records = []
    for name in classes:
        members_y1 = class_table[name][y1]
        members_y2 = class_table[name][y2]
        records.append(
            {
                "name": name,
                "y1": members_y1,
                "y2": members_y2,
                "n_y1": len(members_y1),
                "n_y2": len(members_y2),
            }
        )
    usable = [record for record in records if record["n_y1"] >= 2 and record["n_y2"] >= 2]

    bootstrap_input = [
        {"name": record["name"], "y1": record["y1"], "y2": record["y2"]} for record in usable
    ]
    replicates = stats.bootstrap_classes(
        bootstrap_input, n_boot=n_boot, seed=derive_seed(base_seed, drill, label), alpha=stats.ALPHA
    )

    output = {}
    for record in usable:
        name = record["name"]
        values_y1 = [item["m"] for item in record["y1"]]
        values_y2 = [item["m"] for item in record["y2"]]
        shift_point = stats.class_mean_shift(values_y1, values_y2)
        variance_point = stats.log_variance_ratio(values_y1, values_y2)
        rank_point = stats.rank_separation_r(values_y1, values_y2)
        rank_p_value = stats.mann_whitney_p_value(values_y1, values_y2)
        auxiliary_point = stats.rank_correlation_across_years(values_y1, values_y2)
        scale = stats.pooled_sd(values_y1, values_y2)
        limit = stats.min_detectable_shift(record["n_y1"], record["n_y2"], scale)
        eligible = (
            record["n_y1"] >= verdicts.THRESHOLDS["min_class_size"]
            and record["n_y2"] >= verdicts.THRESHOLDS["min_class_size"]
        )
        shift = stats.summarize_bootstrap(shift_point, replicates[name]["shift"])
        variance = stats.summarize_bootstrap(variance_point, replicates[name]["log_vr"])
        rank = stats.summarize_bootstrap(rank_point, replicates[name]["rank"])
        # the p value of the rank separation is the normal approximation of the
        # Mann-Whitney test with continuity correction, not the one of the
        # bootstrap; the bootstrap p value is kept beside it.
        rank["bootstrap_p_value"] = rank["p_value"]
        rank["p_value"] = rank_p_value
        rank["auxiliary"] = auxiliary_point
        for summary in (shift, variance, rank):
            summary["ci"] = (
                (summary["ci_low"], summary["ci_high"])
                if summary["ci_low"] is not None and summary["ci_high"] is not None
                else None
            )
        output[name] = {
            "class": name,
            "eligible": eligible,
            "excluded_reason": None
            if eligible
            else "fewer than %d athletes in one of the two years" % verdicts.THRESHOLDS["min_class_size"],
            "n_y1": record["n_y1"],
            "n_y2": record["n_y2"],
            "shift": shift,
            "log_vr": variance,
            "rank": rank,
            "detection_limit_sd": (limit / scale) if (limit is not None and scale) else None,
            "detection_limit_s": limit,
            "pooled_sd_s": scale,
        }
    excluded = []
    for name in classes:
        if name in output:
            continue
        record = [item for item in records if item["name"] == name][0]
        excluded.append(
            {
                "class": name,
                "pair": label,
                "n_y1": record["n_y1"],
                "n_y2": record["n_y2"],
                "reason": "fewer than two athletes in one of the two years",
            }
        )
    return {
        "pair": label,
        "y1": y1,
        "y2": y2,
        "classes": output,
        "n_classes": len(classes),
        "n_usable_classes": len(usable),
        "status": "ok" if len(usable) >= stats.MIN_POSITION_CLASSES_PER_PAIR else "n/a",
        "reason": None
        if len(usable) >= stats.MIN_POSITION_CLASSES_PER_PAIR
        else (
            "the year pair holds fewer than %d position classes with at least two athletes"
            % stats.MIN_POSITION_CLASSES_PER_PAIR
        ),
        "excluded": excluded,
    }


def family_decisions(drill_results):
    """The Holm-Bonferroni decisions of the drill x metric family (D10).

    The family is ONE family over drill x metric, as `plan/thresholds.json`
    names it: the three metrics are corrected together, not separately.  The
    test of a drill and a metric is the p value of the class that carries the
    rule of that metric (see :func:`qualifying_record`); a drill and a metric
    without such a class are not part of the family.

    Returns the decisions, the p values and the size of the family.
    """
    p_values = {}
    for result in drill_results:
        drill = result["drill"]
        for metric, picker in (
            ("shift", rule_shift),
            ("log_vr", rule_variance),
            ("rank", rule_rank),
        ):
            record = picker(result)
            p_values["%s|%s" % (metric, drill)] = record["p_value"] if record else None
    decisions = stats.holm_bonferroni(p_values, alpha=stats.ALPHA)
    family_size = len([value for value in p_values.values() if value is not None])
    return decisions, p_values, family_size


def analyse_drill(drill, cells, position_class, n_boot, base_seed):
    """Every statistic of one drill."""
    class_table = features.drill_class_table(cells, drill, position_class)
    pairs = []
    for pair in verdicts.YEAR_PAIRS:
        pairs.append(analyse_pair(drill, pair, class_table, n_boot, base_seed))
    return {"drill": drill, "class_table": class_table, "pairs": pairs}


def worst_shift(drill_result):
    """The largest absolute class mean shift over the position classes and the pairs."""
    best = None
    for pair in drill_result["pairs"]:
        if pair["status"] != "ok":
            continue
        for name in sorted(pair["classes"]):
            record = pair["classes"][name]
            if not record["eligible"]:
                continue
            estimate = record["shift"]["estimate"]
            if estimate is None:
                continue
            if best is None or abs(estimate) > abs(best["estimate"]):
                best = {
                    "estimate": estimate,
                    "class": name,
                    "pair": pair["pair"],
                    "ci": record["shift"]["ci"],
                    "ci_low": record["shift"]["ci_low"],
                    "ci_high": record["shift"]["ci_high"],
                    "p_value": record["shift"]["p_value"],
                    "bootstrap_se": record["shift"]["bootstrap_se"],
                }
    return best


def qualifying_record(drill_result, key, threshold, needs_interval):
    """The class record that carries the rule of one metric for one drill.

    Section 5.2 states that the class mean shift persists *in at least two
    position classes*.  The test that enters the family correction therefore
    cannot be the p value of the class with the largest effect whatever its
    interval: a class whose interval crosses zero carries no evidence, and it
    must not veto the classes that do carry it.

    The record returned is the class with the largest effect among the classes
    that satisfy the metric's own conditions (the effect has to reach the
    threshold of the metric, and the interval has to exclude zero; for the rank
    separation the p value has to exist).  The year pair it belongs to is the
    pair the verdict rules count the classes in, so that the classes named in
    the reason and the test that enters the family come from the same pair.

    ``None`` when no class of the drill carries the metric.
    """
    best = None
    for pair in drill_result["pairs"]:
        if pair["status"] != "ok":
            continue
        for name in sorted(pair["classes"]):
            record = pair["classes"][name]
            if not record["eligible"]:
                continue
            summary = record[key]
            estimate = summary.get("estimate")
            if estimate is None:
                continue
            if abs(estimate) < threshold:
                continue
            if needs_interval:
                interval = summary.get("ci")
                if interval is None or interval[0] is None or interval[1] is None:
                    continue
                if not (interval[0] > 0 or interval[1] < 0):
                    continue
            elif summary.get("p_value") is None:
                continue
            if best is None or abs(estimate) > abs(best["estimate"]):
                best = {
                    "estimate": estimate,
                    "class": name,
                    "pair": pair["pair"],
                    "ci": summary.get("ci"),
                    "ci_low": summary.get("ci_low"),
                    "ci_high": summary.get("ci_high"),
                    "p_value": summary.get("p_value"),
                    "bootstrap_se": summary.get("bootstrap_se"),
                }
    return best


def rule_shift(drill_result):
    """The class that carries the class mean shift rule of a drill."""
    return qualifying_record(
        drill_result, "shift", verdicts.THRESHOLDS["shift_yellow"], True
    )


def rule_variance(drill_result):
    """The class that carries the log variance ratio rule of a drill."""
    return qualifying_record(
        drill_result, "log_vr", verdicts.THRESHOLDS["variance_ratio_yellow"], True
    )


def rule_rank(drill_result):
    """The class that carries the rank separation rule of a drill."""
    return qualifying_record(
        drill_result, "rank", verdicts.THRESHOLDS["rank_separation_yellow"], False
    )


def worst_variance(drill_result):
    """The largest absolute log variance ratio over the position classes and the pairs."""
    best = None
    for pair in drill_result["pairs"]:
        if pair["status"] != "ok":
            continue
        for name in sorted(pair["classes"]):
            record = pair["classes"][name]
            if not record["eligible"]:
                continue
            estimate = record["log_vr"]["estimate"]
            if estimate is None:
                continue
            if best is None or abs(estimate) > abs(best["estimate"]):
                best = {
                    "estimate": estimate,
                    "class": name,
                    "pair": pair["pair"],
                    "ci": record["log_vr"]["ci"],
                    "ci_low": record["log_vr"]["ci_low"],
                    "ci_high": record["log_vr"]["ci_high"],
                    "p_value": record["log_vr"]["p_value"],
                    "bootstrap_se": record["log_vr"]["bootstrap_se"],
                }
    return best


def worst_rank(drill_result):
    """The largest rank separation over the position classes and the pairs.

    The rule of the plan fires when the separation of two years reaches the
    limit, so the worst value of a drill is the pair and class that separate the
    two years the most.
    """
    best = None
    for pair in drill_result["pairs"]:
        if pair["status"] != "ok":
            continue
        for name in sorted(pair["classes"]):
            record = pair["classes"][name]
            if not record["eligible"]:
                continue
            estimate = record["rank"]["estimate"]
            if estimate is None:
                continue
            if best is None or abs(estimate) > abs(best["estimate"]):
                best = {
                    "estimate": estimate,
                    "class": name,
                    "pair": pair["pair"],
                    "ci": record["rank"]["ci"],
                    "ci_low": record["rank"]["ci_low"],
                    "ci_high": record["rank"]["ci_high"],
                    "p_value": record["rank"]["p_value"],
                    "bootstrap_p_value": record["rank"].get("bootstrap_p_value"),
                    "auxiliary": record["rank"].get("auxiliary"),
                }
    return best


def cell_class_counts(cell, position_class):
    """How many athletes of the cell sit in each position class."""
    counts = {}
    if cell is None:
        return counts
    for record in cell["athletes"].values():
        name = position_class.get(record["nfl_id"])
        if name:
            counts[name] = counts.get(name, 0) + 1
    return counts


def excluded_classes_of_cell(counts):
    """The position classes of a cell that the minimum cell rule keeps out."""
    limit = verdicts.THRESHOLDS["min_class_size"]
    names = [
        "%s (%d athletes)" % (name, counts[name])
        for name in sorted(counts)
        if counts[name] < limit
    ]
    return ", ".join(names) if names else "none"


def excluded_classes_by_pair(drill_result):
    """The position classes of every year pair that the rules leave out."""
    parts = []
    for pair in drill_result["pairs"]:
        names = []
        for name in sorted(pair["classes"]):
            record = pair["classes"][name]
            if not record["eligible"]:
                names.append("%s (%d/%d athletes)" % (name, record["n_y1"], record["n_y2"]))
        for item in pair.get("excluded", []):
            names.append("%s (%d/%d athletes)" % (item["class"], item["n_y1"], item["n_y2"]))
        if names:
            parts.append("%s: %s" % (pair["pair"], ", ".join(names)))
    return "; ".join(parts) if parts else "none"


def fired_rules(reasons):
    """The rules of section 5.2 that fired for a drill."""
    rules = []
    for reason in reasons:
        if reason["level"] != verdicts.GREEN and reason["rule"] not in rules:
            rules.append(reason["rule"])
    return ", ".join(rules) if rules else "none"


def classes_of_pair(drill_result, pair_label):
    """The class records of one year pair, for the rules that count classes."""
    for pair in drill_result["pairs"]:
        if pair["pair"] == pair_label:
            return pair["classes"]
    return {}


def flatten_classes(classes, key):
    """The class records in the shape the verdict rules read them."""
    flat = []
    for name in sorted(classes):
        record = classes[name]
        flat.append(
            {
                "class": name,
                "eligible": record["eligible"],
                "estimate": record[key]["estimate"],
                "ci": record[key]["ci"],
                "p_value": record[key].get("p_value"),
            }
        )
    return flat


# --- output -------------------------------------------------------------------


def format_number(value, digits=3):
    if value is None:
        return "n/a"
    return ("%%.%df" % digits) % value


def format_interval(interval):
    if not interval or interval[0] is None or interval[1] is None:
        return "n/a"
    return "[%.3f, %.3f]" % (interval[0], interval[1])


def build_report(context):
    """The report for a reader."""
    lines = []
    lines.append("# Layer A - cross year comparability of the Combine drill attempts")
    lines.append("")
    lines.append(
        "This layer decides, for every drill of the Combine tracking file, whether the "
        "attempts of the three draft years may be compared with each other. It reports "
        "what was measured and the verdict that follows; it does not convert the "
        "measurements into anything else."
    )
    lines.append("")
    lines.append("## 1. What was run")
    lines.append("")
    lines.append(
        "* Code: `nfl/scripts/layer_a/`, run with `python3 nfl/scripts/layer_a/run_layer_a.py`."
    )
    lines.append(
        "* The run on the repository data folder needs the flag `--confirm-freeze`, because "
        "the analysis is pre-registered and the statistics of this layer are run only after "
        "the public freeze. `--smoke` parses the schema and counts only, writes no file and "
        "computes no statistic."
    )
    lines.append("* Data: the official Combine CSVs in the data folder, listed in section 2.")
    lines.append(
        "* Seed of the resampling: **%d**. Number of resamples of every interval: **%d**. "
        "Interval level: **%.0f%%** percentile bootstrap."
        % (context["seed"], context["n_bootstrap"], 100 * stats.ALPHA)
    )
    lines.append("* Run at: %s." % context["run_time"])
    lines.append(
        "* Every number in this report is measured by this script from the official files "
        "unless a line says otherwise. The two host statements in section 12 are quoted "
        "from the competition discussion threads they name."
    )
    lines.append("")
    lines.append("## 2. Data read")
    lines.append("")
    lines += table(
        ["file", "role", "rows", "unit"],
        [
            ["combine_tracking.csv", "tracking frames of the drill attempts", context["rows_tracking"], "rows"],
            ["combine_results.csv", "position class of every athlete", context["rows_results"], "rows"],
            ["players.csv", "draft class and fine position of every athlete", context["rows_players"], "rows"],
        ],
    )
    lines.append("")
    lines.append(
        "The tracking file holds **%s** rows, which is our own measurement of the file and "
        "not an official figure. The official figure published on the competition data page "
        "is **%s** drill attempts, one attempt being a distinct "
        "(event_id, nfl_id, drill_name, attempt) group; the attempt count measured here is "
        "**%s**. The attempt key needs the event id: without it the same file yields **%s** "
        "groups, and the two counts differ whenever one attempt appears under more than one "
        "event."
        % (
            "{:,}".format(context["rows_tracking"]),
            "{:,}".format(OFFICIAL_ATTEMPT_COUNT),
            "{:,}".format(context["attempts_with_event"]),
            "{:,}".format(context["attempts_without_event"]),
        )
    )
    lines.append("")
    lines.append(
        "* Athletes in the tracking file: **%d**. Athletes in `players.csv`: **%d**. "
        "Athletes in `combine_results.csv`: **%d**. Athletes without a position class: **%d**."
        % (
            context["athletes_tracking"],
            context["athletes_players"],
            context["athletes_results"],
            context["athletes_without_class"],
        )
    )
    lines.append(
        "* Position classes: **%d** (%s). The finer `nfl_position` of `players.csv` is not "
        "used for stratification."
        % (context["n_position_classes"], ", ".join(context["position_classes"]))
    )
    lines.append(
        "* Distinct drill names: **%d**. Cells `(drill_name, draft_year)`: **%d**. Attempts "
        "that carry a ball frame: **%d**."
        % (context["n_drills"], context["n_cells"], context["attempts_with_ball"])
    )
    lines.append("")
    lines.append("## 3. Definitions, units and what each number means")
    lines.append("")
    lines.append(
        "* **Cell** - one `(drill_name, draft_year)` pair. A drill of the tables is one row; "
        "the numbers of a drill row are the totals of its cells unless the column says "
        "otherwise."
    )
    lines.append(
        "* **Attempt** - one distinct `(event_id, nfl_id, drill_name, attempt)` group of rows. "
        "The event id belongs to the key: the same athlete, drill and attempt number occurs "
        "under more than one event."
    )
    lines.append(
        "* **Attempt duration** - `max(time) - min(time)` of the attempt, in **seconds**. The "
        "timestamps are parsed into numbers before the subtraction, so an attempt that "
        "crosses midnight keeps its true length. The unit is the span of the tracking "
        "frames of one attempt at the 10 Hz sampling rate of the file. It is not the clock "
        "time of a whole drill and it is not the published duration of a drill."
    )
    lines.append(
        "* **Two durations per attempt** - the combined span keeps every row of the attempt, "
        "the player only span keeps the rows of the athlete and drops the rows of the ball "
        "the athlete carries. Both are reported. The three timed drills "
        "(`FORTY_YARD_DASH`, `THREE_CONE_DRILL`, `SHORT_SHUTTLE`) carry no ball frame, so "
        "the two spans are equal there."
    )
    lines.append(
        "* **Athlete metric `m(a, d, y)`** - the median of the athlete's player only attempt "
        "durations inside one cell. With a single attempt the metric is that attempt's "
        "duration. Every comparability statistic below is computed on this metric, never on "
        "the raw attempt durations. The duration median and the duration inter quartile "
        "range are the two exceptions: they are computed on attempt durations and are "
        "labelled as such."
    )
    lines.append(
        "* **Counts** - `n_attempts` is the number of attempts of the cell, `n_athletes` the "
        "number of athletes with at least one attempt in it, `attempts_per_athlete` their "
        "ratio and `n_positions` the number of position classes that hold at least one "
        "athlete of the cell."
    )
    lines.append(
        "* **Position class** - `combine_position` of `combine_results.csv`: DB, DL, OL, TE, WR."
    )
    lines.append(
        "* **Coverage** - the athletes of the year who did the drill over the athletes of the "
        "same draft year whose position class is one of the classes the drill draws on. The "
        "set of eligible position classes `P(d)` is a property of the drill and is built "
        "from its participants in any year, so it does not change with the year; the "
        "denominator counts the athletes of **that year** inside that set. The denominator "
        "therefore does not follow the participation of the year, and the three years of a "
        "drill are built on the same eligible population. A year in which the drill does not "
        "appear has a coverage of zero over the eligible athletes of that year; a year "
        "without eligible athletes has a coverage of n/a."
    )
    lines.append(
        "* **Class mean shift** - `(mean(m | p, y2) - mean(m | p, y1)) / pooled SD`, with the "
        "pooled SD the square root of the mean of the two sample variances of the class. "
        "The unit is pooled standard deviations of the athlete metric."
    )
    lines.append(
        "* **Log variance ratio** - `log(var(m | p, y2) / var(m | p, y1))` of the athlete "
        "metric inside a position class. The unit is the natural logarithm of a ratio, so "
        "0.20 is a factor of about 1.22 on the variance."
    )
    lines.append(
        "* **Rank separation `rank_separation_r`** - the rank-biserial correlation of the "
        "athlete metric between two years inside one position class: the metric of both "
        "years is pooled and ranked, and `r = 2U / (n1 * n2) - 1` with `U` the Mann-Whitney "
        "count of the pairs in which an athlete of the second year beats an athlete of the "
        "first year, ties counted as half a pair. The value lies in [-1, 1]; 0 means the two "
        "years are indistinguishable in the rank order of the class. The three draft classes "
        "do not overlap, so no athlete is measured twice and no individual level pairing "
        "between two years exists; the statistic therefore compares the rank order of the "
        "two cohorts rather than the same athletes. The p value is the normal approximation "
        "of the Mann-Whitney test with continuity correction and the correction of the "
        "tied ranks. Section 13 gives the auxiliary scale that sits beside it and the "
        "derivation of the threshold."
    )
    lines.append(
        "* **Year pairs** - the three unordered pairs of the draft years 2023, 2024 and 2025. "
        "Every statistic is reported for each pair; the columns of the drill table hold the "
        "worst value over the pairs."
    )
    lines.append(
        "* **Year pairs without a position class** - a year pair carries the invariance "
        "statistics of a drill as soon as one position class has usable members in it. A "
        "pair with no usable class is reported as n/a with the reason and is listed in "
        "section 10. The skill drills are grouped by position, so a year pair usually holds "
        "a single position class: **%d** of the **%d** drills of this run have only single "
        "class pairs, and **%d** have a pair without any usable class at all."
        % (
            context["n_drills_single_class"],
            context["n_drills"],
            context["n_drills_without_pair"],
        )
    )
    lines.append(
        "* **Small cells** - a position class with fewer than %d athletes in one of the two "
        "years is reported but kept out of the pass and fail rules. The excluded classes and "
        "the reason are listed in section 10 and marked in the tables of sections 4 and 5."
        % verdicts.THRESHOLDS["min_class_size"]
    )
    lines.append(
        "* **Intervals** - every interval is the percentile interval of **%d** resamples. "
        "The resampling is stratified by position class and the athlete is the unit that is "
        "drawn, so all the attempts of one athlete move together and one athlete cannot "
        "inflate the precision." % context["n_bootstrap"]
    )
    lines.append(
        "* **Family correction** - the Holm-Bonferroni step down correction is applied to the "
        "family of drill by metric tests of the three inferential statistics, the class mean "
        "shift, the log variance ratio and the rank separation. The coverage rules and the "
        "censoring rules are data integrity checks and are not corrected."
    )
    lines.append(
        "* **Detection limit** - the smallest class mean difference the test can detect with "
        "%.0f%% power at the %.0f%% level, from the measured variance and the measured "
        "sample sizes of the two years of the class."
        % (100 * stats.DETECTION_POWER, 100 * stats.ALPHA)
    )
    lines.append(
        "* **Censoring** - a year is cut at the top when its 95th percentile of the attempt "
        "durations is below %.0f%% of the median of the 95th percentiles of the other two "
        "years, or when the largest gap between neighbouring sorted durations takes more "
        "than %.0f%% of the range of the distribution and at least %.0f%% of the attempts "
        "still sit above that gap. A comparison of two durations carries a tolerance of "
        "%g seconds, the resolution of the timestamps of the file, so a value that ties with "
        "a limit is not flagged."
        % (
            100 * verdicts.THRESHOLDS["censoring_p95_ratio"],
            100 * verdicts.THRESHOLDS["changepoint_gap_ratio"],
            100 * verdicts.THRESHOLDS["changepoint_min_mass"],
            stats.FLOAT_TOLERANCE,
        )
    )
    lines.append(
        "* **Empty cells** - a statistic that cannot be computed is written as n/a with the "
        "reason. No cell is dropped and nothing is imputed."
    )
    lines.append("")
    lines.append("## 4. Cell table, one row per drill and year")
    lines.append("")
    lines.append(
        "One row per `(drill_name, draft_year)` cell. `coverage` is the share of the "
        "eligible athletes of that year who did the drill, `coverage_eligible` the number of "
        "those athletes. `duration_median` and `duration_iqr` are attempt durations in "
        "**seconds** on the player only basis. `censored` is the censoring check of the "
        "cell. The last column names the position classes of the cell that the minimum cell "
        "rule keeps out of the rules."
    )
    lines.append("")
    rows = []
    for entry in context["cell_rows"]:
        rows.append(
            [
                entry["drill_name"],
                entry["draft_year"],
                entry["n_attempts"],
                entry["n_athletes"],
                entry["n_positions"],
                format_number(entry["coverage"], 3),
                entry["coverage_eligible"],
                format_number(entry["duration_median_s"], 2),
                format_number(entry["duration_iqr_s"], 2),
                format_number(entry["attempts_per_athlete"], 2),
                entry["censored_text"],
                entry["excluded_classes_text"],
            ]
        )
    lines += table(
        [
            "drill_name",
            "draft_year",
            "n_attempts",
            "n_athletes",
            "n_positions",
            "coverage",
            "coverage_eligible",
            "duration_median (s)",
            "duration_iqr (s)",
            "attempts_per_athlete",
            "censored",
            "classes kept out of the rules",
        ],
        rows,
    )
    lines.append("")
    lines.append("## 5. Drill table, one row per drill")
    lines.append("")
    lines.append(
        "One row per drill. `n_attempts`, `n_athletes`, `n_positions` and "
        "`attempts_per_athlete` pool the three years of the drill. `coverage` is the "
        "smallest coverage of the three years and names the year it belongs to. "
        "`duration_median` and `duration_iqr` are attempt durations in **seconds**, pooled "
        "over the three years. `class_mean_shift_sd` is in pooled standard deviations, "
        "`variance_ratio_log` is a natural logarithm and `rank_separation_r` is the "
        "rank-biserial correlation of section 3; the three of them are the worst value over "
        "the three year pairs. `rules` names the rules that fired."
    )
    lines.append("")
    rows = []
    for entry in context["drills"]:
        rows.append(
            [
                entry["drill"],
                entry["n_attempts"],
                entry["n_athletes"],
                entry["n_positions"],
                entry["coverage_text"],
                format_number(entry["duration_median_s"], 2),
                format_number(entry["duration_iqr_s"], 2),
                format_number(entry["class_mean_shift_sd"], 3),
                format_number(entry["variance_ratio_log"], 3),
                format_number(entry["rank_separation_r"], 3),
                format_number(entry["attempts_per_athlete"], 2),
                entry["verdict"],
                entry["rules_text"],
                entry["excluded_classes_text"],
            ]
        )
    lines += table(
        [
            "drill",
            "n_attempts",
            "n_athletes",
            "n_positions",
            "coverage",
            "duration_median (s)",
            "duration_iqr (s)",
            "class_mean_shift_sd",
            "variance_ratio_log",
            "rank_separation_r",
            "attempts_per_athlete",
            "verdict",
            "rules",
            "classes kept out of the rules",
        ],
        rows,
    )
    lines.append("")
    lines.append(
        "The verdict is the more severe of the three levels: red beats yellow beats green, "
        "and one red year makes the drill red."
    )
    lines.append("")
    lines.append("## 6. Duration distribution of every cell")
    lines.append("")
    lines.append(
        "One row per drill and year. The durations are attempt durations in **seconds** on "
        "the player only basis; the columns with the suffix `combined` keep the rows of the "
        "carried ball as well. `p95_censored` and `ceiling` are the two censoring checks of "
        "the definitions."
    )
    lines.append("")
    rows = []
    for entry in context["year_rows"]:
        rows.append(
            [
                entry["drill_name"],
                entry["draft_year"],
                entry["n_attempts"],
                entry["n_athletes"],
                entry["coverage_text"],
                entry["coverage_numerator"],
                entry["coverage_denominator"],
                format_number(entry["duration_median_s"], 2),
                format_number(entry["duration_iqr_s"], 2),
                format_number(entry["duration_p10_s"], 2),
                format_number(entry["duration_p90_s"], 2),
                format_number(entry["duration_p95_s"], 2),
                format_number(entry["duration_median_s_combined"], 2),
                format_number(entry["duration_iqr_s_combined"], 2),
                entry["censoring_p95_text"],
                entry["changepoint_text"],
                format_number(entry["single_attempt_share"], 2),
            ]
        )
    lines += table(
        [
            "drill",
            "year",
            "n_attempts",
            "n_athletes",
            "coverage",
            "participants",
            "eligible",
            "duration_median (s)",
            "duration_iqr (s)",
            "duration_p10 (s)",
            "duration_p90 (s)",
            "duration_p95 (s)",
            "duration_median_combined (s)",
            "duration_iqr_combined (s)",
            "p95_censored",
            "ceiling",
            "single_attempt_share",
        ],
        rows,
    )
    lines.append("")
    lines.append("## 7. Intervals and the family correction")
    lines.append("")
    lines.append(
        "One row per drill and statistic. The interval is the percentile interval of "
        "**%d** resamples. The p value of the class mean shift and of the log variance "
        "ratio is the normal approximation built from the bootstrap standard error of the "
        "same resampling; the p value of the rank separation is the normal approximation of "
        "the Mann-Whitney test with continuity correction. The family holds every drill by "
        "metric test of the three inferential statistics (**%d** tests, Holm-Bonferroni at "
        "the %.0f%% level). The family holds the %s."
        % (
            context["n_bootstrap"],
            context["family_size"],
            100 * stats.ALPHA,
            ", ".join(verdicts.HOLM_FAMILY_METRICS),
        )
    )
    lines.append("")
    rows = []
    for entry in context["drills"]:
        rows.append(
            [
                entry["drill"],
                entry["shift_class_text"],
                entry["shift_pair"],
                format_number(entry["class_mean_shift_sd"], 3),
                entry["shift_ci_text"],
                format_number(entry["shift_p_value"], 4),
                entry["shift_holm_text"],
                entry["shift_class_count_text"],
                entry["variance_class_text"],
                entry["variance_pair"],
                format_number(entry["variance_ratio_log"], 3),
                entry["variance_ci_text"],
                format_number(entry["variance_p_value"], 4),
                entry["variance_holm_text"],
                entry["rank_class_text"],
                entry["rank_pair"],
                format_number(entry["rank_separation_r"], 3),
                entry["rank_ci_text"],
                format_number(entry["rank_p_value"], 4),
                entry["rank_holm_text"],
            ]
        )
    lines += table(
        [
            "drill",
            "shift class",
            "shift pair",
            "class_mean_shift_sd",
            "shift interval",
            "shift p",
            "shift family decision",
            "classes at or above the shift limit",
            "variance class",
            "variance pair",
            "variance_ratio_log",
            "variance interval",
            "variance p",
            "variance family decision",
            "rank class",
            "rank pair",
            "rank_separation_r",
            "rank interval",
            "rank p",
            "rank family decision",
        ],
        rows,
    )
    lines.append("")
    lines.append("## 8. Detection limit")
    lines.append("")
    lines.append(
        "One row per drill, year pair and position class. The limit is the smallest class "
        "mean difference the test can detect with %.0f%% power from the measured variance "
        "and the measured sample sizes. `limit_sd` is in pooled standard deviations of the "
        "athlete metric, `limit_s` in **seconds** of attempt duration."
        % (100 * stats.DETECTION_POWER)
    )
    lines.append("")
    rows = []
    for entry in context["detection_rows"]:
        rows.append(
            [
                entry["drill"],
                entry["pair"],
                entry["class"],
                entry["n_y1"],
                entry["n_y2"],
                format_number(entry["pooled_sd_s"], 3),
                format_number(entry["detection_limit_sd"], 3),
                format_number(entry["detection_limit_s"], 3),
                entry["eligible_text"],
            ]
        )
    lines += table(
        [
            "drill",
            "pair",
            "position class",
            "athletes y1",
            "athletes y2",
            "pooled SD (s)",
            "limit_sd",
            "limit_s",
            "in the rules",
        ],
        rows,
    )
    lines.append("")
    lines.append("## 9. Position class detail")
    lines.append("")
    lines.append(
        "One row per drill, year pair and position class. `shift` is in pooled standard "
        "deviations, `log_vr` a natural logarithm and `rank` the rank-biserial "
        "correlation. The classes kept out of the rules are marked."
    )
    lines.append("")
    rows = []
    for entry in context["class_rows"]:
        rows.append(
            [
                entry["drill"],
                entry["pair"],
                entry["class"],
                entry["n_y1"],
                entry["n_y2"],
                format_number(entry["shift"], 3),
                entry["shift_ci_text"],
                format_number(entry["log_vr"], 3),
                entry["log_vr_ci_text"],
                format_number(entry["rank"], 3),
                entry["rank_ci_text"],
                format_number(entry["rank_p_value"], 4),
                entry["eligible_text"],
                entry["excluded_reason"] or "",
            ]
        )
    lines += table(
        [
            "drill",
            "pair",
            "position class",
            "athletes y1",
            "athletes y2",
            "class_mean_shift_sd",
            "shift interval",
            "variance_ratio_log",
            "variance interval",
            "rank_separation_r",
            "rank interval",
            "rank p",
            "in the rules",
            "excluded because",
        ],
        rows,
    )
    lines.append("")
    lines.append("## 10. Excluded cells and the statistics that are n/a")
    lines.append("")
    lines.append(
        "Nothing is dropped. Every cell, class and pair that cannot carry a statistic is "
        "listed here with the reason."
    )
    lines.append("")
    if context["excluded_rows"]:
        lines += table(
            ["drill", "pair", "position class", "athletes y1", "athletes y2", "reason"],
            context["excluded_rows"],
        )
    else:
        lines.append("No cell was excluded.")
    lines.append("")
    lines.append("## 11. The verdict rules")
    lines.append("")
    lines.append(
        "* **RED (a) coverage** - the coverage of a year below %.0f%% of the median coverage "
        "of the other two years."
        % (100 * verdicts.THRESHOLDS["coverage_red_ratio"])
    )
    lines.append(
        "* **RED (b) censoring** - the duration distribution of a year cut at the top."
    )
    lines.append(
        "* **RED (c) class mean shift** - a class mean shift of at least %.2f pooled standard "
        "deviations with a bootstrap interval that excludes zero, holding in at least two "
        "position classes." % verdicts.THRESHOLDS["shift_red"]
    )
    lines.append(
        "* **RED (d) host statement** - the drill is one of the two the host named in "
        "section 12."
    )
    lines.append(
        "* **YELLOW (shift) class mean shift** - a class mean shift of at least %.2f pooled "
        "standard deviations with a bootstrap interval that excludes zero."
        % verdicts.THRESHOLDS["shift_yellow"]
    )
    lines.append(
        "* **YELLOW (variance) log variance ratio** - a log variance ratio of at least %.2f in "
        "absolute value with a bootstrap interval that excludes zero."
        % verdicts.THRESHOLDS["variance_ratio_yellow"]
    )
    lines.append(
        "* **YELLOW (rank) rank separation** - a rank separation of at least %.2f in absolute "
        "value whose test survives the family correction."
        % verdicts.THRESHOLDS["rank_separation_yellow"]
    )
    lines.append(
        "* **YELLOW (a) coverage** - the coverage of a year below %.0f%% of the median "
        "coverage of the other two years."
        % (100 * verdicts.THRESHOLDS["coverage_yellow_ratio"])
    )
    lines.append(
        "* **YELLOW (attempts) single attempt** - more than %.0f%% of the athletes of a year "
        "with a single attempt."
        % (100 * verdicts.THRESHOLDS["single_attempt_yellow_share"])
    )
    lines.append("* **GREEN** - otherwise. The more severe level wins.")
    lines.append(
        "* The three inferential rules, the class mean shift, the log variance ratio and "
        "the rank separation, are corrected over the family of drill by metric tests with "
        "the Holm-Bonferroni step down procedure. The coverage rules and the censoring "
        "rules are data integrity checks and are not corrected."
    )
    lines.append(
        "* The requirement of two position classes holds for the red rule of the class mean "
        "shift only. It is the only place where a shift has to persist in more than one "
        "position class."
    )
    lines.append("")
    lines.append("## 12. The two drills the host named")
    lines.append("")
    lines.append(
        "These two drills are red whatever the numbers say. The host states that the "
        "repeated attempts of these drills are not the same task, and the file holds no "
        "field that tells the two repetitions apart."
    )
    lines.append("")
    for drill in sorted(verdicts.HOST_NAMED_DRILLS):
        record = verdicts.HOST_NAMED_DRILLS[drill]
        lines.append("* **%s** - host post %s, %s" % (drill, record["post"], record["url"]))
        lines.append("  > %s" % record["verbatim"])
    lines.append("")
    lines.append("## 13. Appendix: the rank separation and its threshold")
    lines.append("")
    lines.append(
        "**The statistic.** The three draft classes do not overlap, so no athlete is "
        "measured twice and a paired rank correlation between two years does not exist. The "
        "statistic of the rules is the rank-biserial correlation of the athlete metric "
        "between two years inside one position class, `r = 2U / (n1 * n2) - 1`, with `U` the "
        "Mann-Whitney count of the pairs in which an athlete of the second year beats an "
        "athlete of the first year, ties counted as half a pair on the pooled ranks. The "
        "value lies in [-1, 1] and reaches 1 when the two years do not overlap at all."
    )
    lines.append("")
    lines.append(
        "**The auxiliary scale.** Beside it the report keeps the correlation of the pooled "
        "ranks with the year label. Both read the same separation of the two cohorts, but "
        "the auxiliary scale cannot exceed "
        "`sqrt(3 * n1 * n2 / (N * N - 1))`, which stays below 0.9 for the class sizes of "
        "this layer, so it cannot carry a threshold of its own. The rules and the threshold "
        "use the rank-biserial correlation; the auxiliary scale is printed in the appendix "
        "table below for reading only."
    )
    lines.append("")
    lines.append(
        "**Where the threshold comes from.** For two samples of equal size drawn from a "
        "normal distribution whose means differ by `d` standard deviations, the share of "
        "pairs in which the second year wins is `Phi(d / sqrt(2))`, so "
        "`r = 2 * Phi(d / sqrt(2)) - 1`. Reversing it gives the limit of the rule in the "
        "unit of the other two rules: `d = 0.15` standard deviations gives `r = 0.085`, "
        "`d = 0.30` standard deviations gives `r = 0.168`, and `r = 0.10` corresponds to "
        "`d = 0.18` standard deviations. The threshold of **%.2f** therefore sits between "
        "the 0.15 and the 0.30 standard deviation limits of the class mean shift."
        % verdicts.THRESHOLDS["rank_separation_yellow"]
    )
    lines.append("")
    lines.append(
        "One row per drill, year pair and position class, with the auxiliary scale beside "
        "the statistic of the rules."
    )
    lines.append("")
    rows = []
    for entry in context["class_rows"]:
        rows.append(
            [
                entry["drill"],
                entry["pair"],
                entry["class"],
                entry["n_y1"],
                entry["n_y2"],
                format_number(entry["rank"], 3),
                format_number(entry["auxiliary_rank"], 3),
                entry["eligible_text"],
            ]
        )
    lines += table(
        [
            "drill",
            "pair",
            "position class",
            "athletes y1",
            "athletes y2",
            "rank_separation_r",
            "auxiliary pooled rank and year scale",
            "in the rules",
        ],
        rows,
    )
    lines.append("")
    lines.append("## 14. Where the numbers come from")
    lines.append("")
    lines.append(
        "* Every count, duration, coverage and statistic of this report is measured by this "
        "script from the official CSVs listed in section 2."
    )
    lines.append(
        "* The attempt count published on the competition data page, %s attempts, is the "
        "official figure and is quoted as such in section 2."
        % "{:,}".format(OFFICIAL_ATTEMPT_COUNT)
    )
    lines.append(
        "* The two host statements of section 12 are quoted from the competition discussion "
        "threads they name."
    )
    lines.append(
        "* No other published figure is used. The durations of the discussion threads are "
        "not used, they are the measurement of a participant and not a figure of the "
        "competition."
    )
    lines.append("")
    return lines


CELLS_COLUMNS = [
    "drill_name",
    "draft_year",
    "cell_present",
    "n_attempts",
    "n_athletes",
    "n_positions",
    "attempts_per_athlete",
    "athletes_without_position_class",
    "n_attempts_with_ball",
    "athletes_with_single_attempt",
    "single_attempt_share",
    "coverage",
    "coverage_numerator",
    "coverage_denominator",
    "coverage_status",
    "duration_basis",
    "duration_unit",
    "duration_median_s",
    "duration_iqr_s",
    "duration_p10_s",
    "duration_p90_s",
    "duration_p95_s",
    "duration_min_s",
    "duration_max_s",
    "duration_median_s_combined",
    "duration_iqr_s_combined",
    "duration_p95_s_combined",
    "censoring_p95_flag",
    "censoring_p95_reason",
    "changepoint_gap_ratio",
    "changepoint_mass_above",
    "changepoint_flag",
    "changepoint_reason",
    "class_mean_shift_sd",
    "class_mean_shift_class",
    "class_mean_shift_pair",
    "class_mean_shift_ci_low",
    "class_mean_shift_ci_high",
    "class_mean_shift_p_value",
    "class_mean_shift_classes_at_red_limit",
    "class_mean_shift_classes_at_yellow_limit",
    "variance_ratio_log",
    "variance_ratio_class",
    "variance_ratio_pair",
    "variance_ratio_ci_low",
    "variance_ratio_ci_high",
    "variance_ratio_p_value",
    "rank_separation_r",
    "rank_separation_class",
    "rank_separation_pair",
    "rank_separation_ci_low",
    "rank_separation_ci_high",
    "rank_separation_p_value",
    "auxiliary_rank_year_correlation",
    "detection_limit_sd",
    "detection_limit_s",
    "detection_limit_class",
    "detection_limit_pair",
    "holm_family_size",
    "holm_class_mean_shift_reject",
    "holm_variance_ratio_reject",
    "holm_rank_separation_reject",
    "verdict",
    "verdict_rules",
    "verdict_reasons",
]


def round_value(value):
    """A float of the cells file is written with six decimals.

    The timestamps of the file are seconds of the epoch, so a duration carries
    about half a microsecond of rounding. Six decimals keep that resolution and
    drop nothing that the 10 Hz sampling of the file can resolve.
    """
    if isinstance(value, float):
        return round(value, 6)
    return value


def write_cells_csv(path, rows):
    """The machine readable file: one row per drill and year."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CELLS_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: round_value(value) for key, value in row.items()})
    return path


# --- the run ------------------------------------------------------------------


def run_full(data_dir, files, args):
    """Read the files, compute the layer and write the two outputs."""
    tracking = require_file(files, "combine_tracking.csv", "combine_tracking")
    results = require_file(files, "combine_results.csv", "combine_results")
    players_path = require_file(files, "players.csv")
    if not tracking or not results or not players_path:
        return 2

    log("reading %s" % os.path.basename(tracking))
    attempts, counters = features.load_attempts(tracking)
    log("attempts: %d" % counters["attempts"])

    log("reading %s" % os.path.basename(players_path))
    players = features.load_players(players_path)
    log("reading %s" % os.path.basename(results))
    position_class = features.load_position_classes(results)

    cells = features.build_cells(attempts)
    classes_by_drill = features.position_classes_by_drill(cells, position_class)
    coverage = features.compute_coverage(cells, players, position_class, classes_by_drill)
    log("cells: %d" % len(cells))

    drills = sorted({cell["drill_name"] for cell in cells.values()})
    log("computing the comparability statistics of %d drills" % len(drills))
    drill_results = []
    for drill in drills:
        drill_results.append(analyse_drill(drill, cells, position_class, args.n_bootstrap, args.seed))

    # the family of drill by metric tests of the inferential statistics: the
    # class mean shift, the log variance ratio and the rank separation (D10).
    decisions, p_values, family_size = family_decisions(drill_results)

    drill_entries = []
    year_rows = []
    cell_report_rows = []
    class_rows = []
    detection_rows = []
    excluded_rows = []
    cell_rows = []
    n_drills_without_pair = 0
    n_drills_single_class = 0
    verdict_summary = {verdicts.RED: 0, verdicts.YELLOW: 0, verdicts.GREEN: 0}

    for result in drill_results:
        drill = result["drill"]
        shift = worst_shift(result)
        variance = worst_variance(result)
        rank = worst_rank(result)

        # the classes the verdict rules count are the classes of the pair that
        # carries the rule of the metric: the test that enters the family and
        # the classes named in the reason come from the same year pair.
        shift_evidence = rule_shift(result)
        variance_evidence = rule_variance(result)
        rank_evidence = rule_rank(result)

        shift_classes = classes_of_pair(result, shift_evidence["pair"]) if shift_evidence else {}
        variance_classes = (
            classes_of_pair(result, variance_evidence["pair"]) if variance_evidence else {}
        )
        rank_classes = classes_of_pair(result, rank_evidence["pair"]) if rank_evidence else {}

        # the table keeps the worst case over the classes and the pairs (D9).
        shift_table_classes = classes_of_pair(result, shift["pair"]) if shift else {}

        if not any(pair["status"] == "ok" for pair in result["pairs"]):
            n_drills_without_pair += 1
        if result["pairs"] and all(
            pair.get("n_usable_classes", 0) <= 1 for pair in result["pairs"]
        ):
            n_drills_single_class += 1

        shift_red_count = 0
        shift_yellow_count = 0
        for name in sorted(shift_table_classes):
            record = shift_table_classes[name]
            if not record["eligible"]:
                continue
            estimate = record["shift"]["estimate"]
            interval = record["shift"]["ci"]
            if estimate is None or not interval:
                continue
            excludes_zero = interval[0] > 0 or interval[1] < 0
            if not excludes_zero:
                continue
            if abs(estimate) >= verdicts.THRESHOLDS["shift_red"]:
                shift_red_count += 1
            elif abs(estimate) >= verdicts.THRESHOLDS["shift_yellow"]:
                shift_yellow_count += 1

        verdict_input = {
            "drill": drill,
            "coverage": coverage.get(drill, {}),
            "censoring": {},
            "single_attempt_share": {},
            "shift_classes": flatten_classes(shift_classes, "shift"),
            "variance_classes": flatten_classes(variance_classes, "log_vr"),
            "rank_classes": flatten_classes(rank_classes, "rank"),
            "holm": {
                "shift": decisions.get("shift|%s" % drill, {}),
                "log_vr": decisions.get("log_vr|%s" % drill, {}),
                "rank": decisions.get("rank|%s" % drill, {}),
            },
        }

        # the largest detection limit of the drill, the class that carries it.
        detection_best = None
        for pair in result["pairs"]:
            for name in sorted(pair["classes"]):
                record = pair["classes"][name]
                if record["detection_limit_sd"] is None or not record["eligible"]:
                    continue
                if (
                    detection_best is None
                    or record["detection_limit_sd"] > detection_best["detection_limit_sd"]
                ):
                    detection_best = {
                        "class": name,
                        "pair": pair["pair"],
                        "detection_limit_sd": record["detection_limit_sd"],
                        "detection_limit_s": record["detection_limit_s"],
                    }

        # the three years of the drill, with their censoring checks.
        year_entries = []
        for year in features.YEARS:
            cell = cells.get((drill, year))
            summary = features.cell_summary(cell, position_class) if cell else None
            coverage_record = coverage.get(drill, {}).get(year, {})
            counts = cell_class_counts(cell, position_class)
            year_entries.append(
                {
                    "year": year,
                    "cell": cell,
                    "summary": summary,
                    "coverage": coverage_record,
                    "class_counts": counts,
                    "excluded_classes_text": excluded_classes_of_cell(counts),
                    "p95_flag": None,
                    "p95_reason": "no attempt in this year",
                    "changepoint_flag": None,
                    "changepoint_reason": "no attempt in this year",
                    "gap_ratio": None,
                    "mass_above": None,
                }
            )
        for entry in year_entries:
            year = entry["year"]
            summary = entry["summary"]
            others_p95 = [
                other["summary"]["duration_p95_s"]
                for other in year_entries
                if other["year"] != year and other["summary"] is not None
            ]
            if summary is not None:
                flag, reason = stats.p95_censoring_flag(summary["duration_p95_s"], others_p95)
                entry["p95_flag"] = flag
                entry["p95_reason"] = reason
                scan = stats.changepoint_scan(
                    features.cell_durations(entry["cell"], "player_only"),
                    n_athletes=len(entry["cell"]["athletes"]),
                    min_athletes=verdicts.THRESHOLDS["min_class_size"],
                    gap_ratio_limit=verdicts.THRESHOLDS["changepoint_gap_ratio"],
                    mass_limit=verdicts.THRESHOLDS["changepoint_min_mass"],
                )
                entry["changepoint_flag"] = scan["flag"]
                entry["changepoint_reason"] = scan["reason"]
                entry["gap_ratio"] = scan["gap_ratio"]
                entry["mass_above"] = scan["mass_above"]
                verdict_input["single_attempt_share"][year] = summary["single_attempt_share"]
            verdict_input["censoring"][year] = {
                "p95_flag": entry["p95_flag"],
                "p95_reason": entry["p95_reason"],
                "changepoint_flag": entry["changepoint_flag"],
                "changepoint_reason": entry["changepoint_reason"],
            }

        verdict, reasons = verdicts.evaluate_drill(verdict_input)
        verdict_summary[verdict] = verdict_summary.get(verdict, 0) + 1
        rules_text = fired_rules(reasons)
        excluded_pair_text = excluded_classes_by_pair(result)

        detection_best = None
        for entry in year_entries:
            summary = entry["summary"]
            if summary is None:
                year_rows.append(
                    {
                        "drill_name": drill,
                        "draft_year": entry["year"],
                        "n_attempts": 0,
                        "n_athletes": 0,
                        "coverage_text": format_number(entry["coverage"].get("coverage"), 3),
                        "coverage_numerator": entry["coverage"].get("participants", 0),
                        "coverage_denominator": entry["coverage"].get("eligible", 0),
                        "duration_median_s": None,
                        "duration_iqr_s": None,
                        "duration_p10_s": None,
                        "duration_p90_s": None,
                        "duration_p95_s": None,
                        "duration_median_s_combined": None,
                        "duration_iqr_s_combined": None,
                        "censoring_p95_text": "n/a",
                        "changepoint_text": "n/a",
                        "single_attempt_share": None,
                    }
                )
            else:
                year_rows.append(
                    {
                        "drill_name": drill,
                        "draft_year": entry["year"],
                        "n_attempts": summary["n_attempts"],
                        "n_athletes": summary["n_athletes"],
                        "coverage_text": format_number(entry["coverage"].get("coverage"), 3),
                        "coverage_numerator": entry["coverage"].get("participants", 0),
                        "coverage_denominator": entry["coverage"].get("eligible", 0),
                        "duration_median_s": summary["duration_median_s"],
                        "duration_iqr_s": summary["duration_iqr_s"],
                        "duration_p10_s": summary["duration_p10_s"],
                        "duration_p90_s": summary["duration_p90_s"],
                        "duration_p95_s": summary["duration_p95_s"],
                        "duration_median_s_combined": summary["duration_median_s_combined"],
                        "duration_iqr_s_combined": summary["duration_iqr_s_combined"],
                        "censoring_p95_text": "yes"
                        if entry["p95_flag"]
                        else ("no" if entry["p95_flag"] is False else "n/a"),
                        "changepoint_text": "yes"
                        if entry["changepoint_flag"]
                        else ("no" if entry["changepoint_flag"] is False else "n/a"),
                        "single_attempt_share": summary["single_attempt_share"],
                    }
                )

            censored_text = (
                "yes"
                if (entry["p95_flag"] or entry["changepoint_flag"])
                else (
                    "n/a"
                    if (entry["p95_flag"] is None and entry["changepoint_flag"] is None)
                    else "no"
                )
            )
            cell_report_rows.append(
                {
                    "drill_name": drill,
                    "draft_year": entry["year"],
                    "n_attempts": summary["n_attempts"] if summary else 0,
                    "n_athletes": summary["n_athletes"] if summary else 0,
                    "n_positions": summary["n_positions"] if summary else 0,
                    "coverage": entry["coverage"].get("coverage"),
                    "coverage_eligible": entry["coverage"].get("eligible", 0),
                    "duration_median_s": summary["duration_median_s"] if summary else None,
                    "duration_iqr_s": summary["duration_iqr_s"] if summary else None,
                    "attempts_per_athlete": summary["attempts_per_athlete"] if summary else None,
                    "censored_text": censored_text,
                    "excluded_classes_text": entry["excluded_classes_text"],
                }
            )

            cell_rows.append(
                {
                    "drill_name": drill,
                    "draft_year": entry["year"],
                    "cell_present": "yes" if summary is not None else "no",
                    "n_attempts": summary["n_attempts"] if summary else 0,
                    "n_athletes": summary["n_athletes"] if summary else 0,
                    "n_positions": summary["n_positions"] if summary else 0,
                    "attempts_per_athlete": summary["attempts_per_athlete"] if summary else None,
                    "athletes_without_position_class": summary["athletes_without_position_class"]
                    if summary
                    else 0,
                    "n_attempts_with_ball": summary["n_attempts_with_ball"] if summary else 0,
                    "athletes_with_single_attempt": summary["athletes_with_single_attempt"] if summary else 0,
                    "single_attempt_share": summary["single_attempt_share"] if summary else None,
                    "coverage": entry["coverage"].get("coverage"),
                    "coverage_numerator": entry["coverage"].get("participants", 0),
                    "coverage_denominator": entry["coverage"].get("eligible", 0),
                    "coverage_status": entry["coverage"].get("reason") or "ok",
                    "duration_basis": "attempt frame span, player only",
                    "duration_unit": "seconds",
                    "duration_median_s": summary["duration_median_s"] if summary else None,
                    "duration_iqr_s": summary["duration_iqr_s"] if summary else None,
                    "duration_p10_s": summary["duration_p10_s"] if summary else None,
                    "duration_p90_s": summary["duration_p90_s"] if summary else None,
                    "duration_p95_s": summary["duration_p95_s"] if summary else None,
                    "duration_min_s": summary["duration_min_s"] if summary else None,
                    "duration_max_s": summary["duration_max_s"] if summary else None,
                    "duration_median_s_combined": summary["duration_median_s_combined"] if summary else None,
                    "duration_iqr_s_combined": summary["duration_iqr_s_combined"] if summary else None,
                    "duration_p95_s_combined": summary["duration_p95_s_combined"] if summary else None,
                    "censoring_p95_flag": entry["p95_flag"],
                    "censoring_p95_reason": entry["p95_reason"],
                    "changepoint_gap_ratio": entry["gap_ratio"],
                    "changepoint_mass_above": entry["mass_above"],
                    "changepoint_flag": entry["changepoint_flag"],
                    "changepoint_reason": entry["changepoint_reason"],
                    "class_mean_shift_sd": shift["estimate"] if shift else None,
                    "class_mean_shift_class": shift["class"] if shift else None,
                    "class_mean_shift_pair": shift["pair"] if shift else None,
                    "class_mean_shift_ci_low": shift["ci_low"] if shift else None,
                    "class_mean_shift_ci_high": shift["ci_high"] if shift else None,
                    "class_mean_shift_p_value": shift["p_value"] if shift else None,
                    "class_mean_shift_classes_at_red_limit": shift_red_count,
                    "class_mean_shift_classes_at_yellow_limit": shift_yellow_count,
                    "variance_ratio_log": variance["estimate"] if variance else None,
                    "variance_ratio_class": variance["class"] if variance else None,
                    "variance_ratio_pair": variance["pair"] if variance else None,
                    "variance_ratio_ci_low": variance["ci_low"] if variance else None,
                    "variance_ratio_ci_high": variance["ci_high"] if variance else None,
                    "variance_ratio_p_value": variance["p_value"] if variance else None,
                    "rank_separation_r": rank["estimate"] if rank else None,
                    "rank_separation_class": rank["class"] if rank else None,
                    "rank_separation_pair": rank["pair"] if rank else None,
                    "rank_separation_ci_low": rank["ci_low"] if rank else None,
                    "rank_separation_ci_high": rank["ci_high"] if rank else None,
                    "rank_separation_p_value": rank["p_value"] if rank else None,
                    "auxiliary_rank_year_correlation": rank["auxiliary"] if rank else None,
                    "detection_limit_sd": detection_best["detection_limit_sd"] if detection_best else None,
                    "detection_limit_s": detection_best["detection_limit_s"] if detection_best else None,
                    "detection_limit_class": detection_best["class"] if detection_best else None,
                    "detection_limit_pair": detection_best["pair"] if detection_best else None,
                    "holm_family_size": family_size,
                    "holm_class_mean_shift_reject": decisions.get("shift|%s" % drill, {}).get("reject"),
                    "holm_variance_ratio_reject": decisions.get("log_vr|%s" % drill, {}).get("reject"),
                    "holm_rank_separation_reject": decisions.get("rank|%s" % drill, {}).get("reject"),
                    "verdict": verdict,
                    "verdict_rules": rules_text,
                    "verdict_reasons": "; ".join(reason["text"] for reason in reasons),
                }
            )

        # the class detail, the detection limit and the excluded classes.
        for pair in result["pairs"]:
            if pair["status"] != "ok":
                excluded_rows.append([drill, pair["pair"], "-", "-", "-", pair["reason"]])
            for name in sorted(pair["classes"]):
                record = pair["classes"][name]
                class_rows.append(
                    {
                        "drill": drill,
                        "pair": pair["pair"],
                        "class": name,
                        "n_y1": record["n_y1"],
                        "n_y2": record["n_y2"],
                        "shift": record["shift"]["estimate"],
                        "shift_ci_text": format_interval(record["shift"]["ci"]),
                        "log_vr": record["log_vr"]["estimate"],
                        "log_vr_ci_text": format_interval(record["log_vr"]["ci"]),
                        "rank": record["rank"]["estimate"],
                        "rank_ci_text": format_interval(record["rank"]["ci"]),
                        "rank_p_value": record["rank"]["p_value"],
                        "auxiliary_rank": record["rank"].get("auxiliary"),
                        "eligible_text": "yes" if record["eligible"] else "no",
                        "excluded_reason": record["excluded_reason"],
                    }
                )
                if record["detection_limit_sd"] is not None and record["eligible"]:
                    detection_rows.append(
                        {
                            "drill": drill,
                            "pair": pair["pair"],
                            "class": name,
                            "n_y1": record["n_y1"],
                            "n_y2": record["n_y2"],
                            "pooled_sd_s": record["pooled_sd_s"],
                            "detection_limit_sd": record["detection_limit_sd"],
                            "detection_limit_s": record["detection_limit_s"],
                            "eligible_text": "yes",
                        }
                    )
            for item in pair.get("excluded", []):
                excluded_rows.append(
                    [
                        drill,
                        item["pair"],
                        item["class"],
                        item["n_y1"],
                        item["n_y2"],
                        item["reason"],
                    ]
                )
            for name in sorted(pair["classes"]):
                record = pair["classes"][name]
                if not record["eligible"] and record["excluded_reason"]:
                    excluded_rows.append(
                        [
                            drill,
                            pair["pair"],
                            name,
                            record["n_y1"],
                            record["n_y2"],
                            record["excluded_reason"],
                        ]
                    )

        pooled_durations = []
        pooled_classes = set()
        pooled_athletes = set()
        pooled_attempts = 0
        for year in features.YEARS:
            cell = cells.get((drill, year))
            if cell is None:
                continue
            pooled_durations.extend(features.cell_durations(cell, "player_only"))
            pooled_classes.update(
                position_class.get(record["nfl_id"])
                for record in cell["athletes"].values()
                if position_class.get(record["nfl_id"])
            )
            pooled_athletes.update(cell["athletes"].keys())
            pooled_attempts += len(cell["attempts"])
        coverage_values = [
            coverage.get(drill, {}).get(year, {}).get("coverage") for year in features.YEARS
        ]
        coverage_pairs = [
            (year, value) for year, value in zip(features.YEARS, coverage_values) if value is not None
        ]
        if coverage_pairs:
            coverage_year, coverage_value = min(coverage_pairs, key=lambda item: item[1])
            coverage_text = "%s (%s)" % (format_number(coverage_value, 3), coverage_year)
        else:
            coverage_text = "n/a"

        drill_entries.append(
            {
                "drill": drill,
                "n_attempts": pooled_attempts,
                "n_athletes": len(pooled_athletes),
                "n_positions": len(pooled_classes),
                "attempts_per_athlete": (pooled_attempts / float(len(pooled_athletes)))
                if pooled_athletes
                else None,
                "coverage_text": coverage_text,
                "duration_median_s": stats.percentile(pooled_durations, 0.5),
                "duration_iqr_s": stats.interquartile_range(pooled_durations),
                "class_mean_shift_sd": shift["estimate"] if shift else None,
                "variance_ratio_log": variance["estimate"] if variance else None,
                "rank_separation_r": rank["estimate"] if rank else None,
                "shift_class_text": shift["class"] if shift else "n/a",
                "shift_pair": shift["pair"] if shift else "n/a",
                "shift_ci_text": format_interval(shift["ci"]) if shift else "n/a",
                "shift_p_value": shift["p_value"] if shift else None,
                "shift_holm_text": _decision_text(decisions.get("shift|%s" % drill)),
                "shift_class_count_text": "%d at or above %.2f, %d at or above %.2f"
                % (
                    shift_red_count,
                    verdicts.THRESHOLDS["shift_red"],
                    shift_yellow_count,
                    verdicts.THRESHOLDS["shift_yellow"],
                ),
                "variance_class_text": variance["class"] if variance else "n/a",
                "variance_pair": variance["pair"] if variance else "n/a",
                "variance_ci_text": format_interval(variance["ci"]) if variance else "n/a",
                "variance_p_value": variance["p_value"] if variance else None,
                "variance_holm_text": _decision_text(decisions.get("log_vr|%s" % drill)),
                "rank_class_text": rank["class"] if rank else "n/a",
                "rank_pair": rank["pair"] if rank else "n/a",
                "rank_ci_text": format_interval(rank["ci"]) if rank else "n/a",
                "rank_p_value": rank["p_value"] if rank else None,
                "rank_holm_text": _decision_text(decisions.get("rank|%s" % drill)),
                "verdict": verdict,
                "rules_text": rules_text,
                "excluded_classes_text": excluded_pair_text,
                "verdict_reasons": reasons,
            }
        )

    context = {
        "seed": args.seed,
        "n_bootstrap": args.n_bootstrap,
        "run_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "rows_tracking": counters["rows"],
        "rows_results": len(position_class),
        "rows_players": len(players),
        "attempts_with_event": counters["attempts"],
        "attempts_without_event": counters["attempts_without_event"],
        "athletes_tracking": len({attempt["nfl_id"] for attempt in attempts.values()}),
        "athletes_players": len(players),
        "athletes_results": len(position_class),
        "athletes_without_class": len({attempt["nfl_id"] for attempt in attempts.values()
                                       if not position_class.get(attempt["nfl_id"])}),
        "n_position_classes": len({value for value in position_class.values() if value}),
        "position_classes": sorted({value for value in position_class.values() if value}),
        "n_drills": len(drills),
        "n_drills_without_pair": n_drills_without_pair,
        "n_drills_single_class": n_drills_single_class,
        "n_cells": len(cells),
        "attempts_with_ball": sum(1 for attempt in attempts.values() if attempt["has_ball"]),
        "family_size": family_size,
        "drills": drill_entries,
        "cell_rows": cell_report_rows,
        "year_rows": year_rows,
        "class_rows": class_rows,
        "detection_rows": detection_rows,
        "excluded_rows": excluded_rows,
    }

    out_dir = args.out_dir
    if out_dir:
        report_path = os.path.join(out_dir, REPORT_NAME)
        cells_path = os.path.join(out_dir, CELLS_NAME)
    else:
        report_path = os.path.join(REPORT_DIR, REPORT_NAME)
        cells_path = os.path.join(DERIVED_DIR, CELLS_NAME)
    for path in (report_path, cells_path):
        directory = os.path.dirname(os.path.abspath(path))
        if directory and not os.path.isdir(directory):
            os.makedirs(directory)
    with open(report_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(build_report(context)).rstrip() + "\n")
    log("report written: %s" % report_path)
    write_cells_csv(cells_path, cell_rows)
    log("cells written: %s" % cells_path)
    log(
        "verdicts: red %d, yellow %d, green %d"
        % (
            verdict_summary.get(verdicts.RED, 0),
            verdict_summary.get(verdicts.YELLOW, 0),
            verdict_summary.get(verdicts.GREEN, 0),
        )
    )
    return 0


def _decision_text(decision):
    if not decision or decision.get("p_value") is None:
        return "n/a"
    if decision.get("reject"):
        return "reject (p %.4f <= %.4f)" % (decision["p_value"], decision["threshold"])
    return "keep (p %.4f > %.4f)" % (decision["p_value"], decision["threshold"])


def main(argv=None):
    args = parse_args(argv)
    data_dir = resolve_data_dir(args.data_dir)
    if not data_dir:
        log("no data folder with CSV files was found")
        return 2
    files = data_files(data_dir)
    if args.smoke:
        return smoke(data_dir, files)
    if is_repository_raw_dir(data_dir) and not args.confirm_freeze:
        log(
            "the full run on the repository data folder needs --confirm-freeze: the analysis "
            "is pre-registered and the statistics are run only after the public freeze"
        )
        return 3
    return run_full(data_dir, files, args)


if __name__ == "__main__":
    sys.exit(main())
