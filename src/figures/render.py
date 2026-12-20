"""Command line entry point of the writeup artifacts.

    python3 src/figures/render.py --data-dir DIR --out-dir DIR
                                  [--cells FILE] [--seed N] [--n-bootstrap N]
                                  [--confirm-freeze]

The eight artifacts of the plan (section 6) are written into the output
folder:

    artifact_01_verdict_table.md          the comparability verdict table
    artifact_02_coverage_heatmap.svg      the coverage heatmap
    artifact_03_duration_distributions.svg the attempt duration distributions
    artifact_04_class_mean_shift_forest.svg the class mean shift forest plot
    artifact_05_rank_agreement_matrix.svg the cross year rank agreement matrix
    artifact_06_h2_consequence.svg        the H2 consequence test
    artifact_07_green_drill_ranking.svg   the green drill information and cost ranking
    artifact_08_protocol_checklist.md     the standardised protocol checklist

The figures read the machine readable output of the frozen Layer A estimator
(``layer_a_cells.csv``), which the script runs itself when ``--cells`` is not
given.  The Layer A run keeps the freeze guard of the plan: a run on the
repository data folder needs ``--confirm-freeze``, because the statistics of
this layer are run only after the public freeze.

Only the standard library is used.
"""

import argparse
import os
import sys

_SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from nfl_common import log, resolve_data_dir  # noqa: E402

from layer_a import stats  # noqa: E402

from figures import charts, layer_a_data, layer_b, tables  # noqa: E402

#: The repository root, one level above ``src``.
REPO_DIR = os.path.dirname(_SCRIPTS_DIR)

#: The eight artifacts, in the order of the plan.
ARTIFACTS = (
    "artifact_01_verdict_table.md",
    "artifact_02_coverage_heatmap.svg",
    "artifact_03_duration_distributions.svg",
    "artifact_04_class_mean_shift_forest.svg",
    "artifact_05_rank_agreement_matrix.svg",
    "artifact_06_h2_consequence.svg",
    "artifact_07_green_drill_ranking.svg",
    "artifact_08_protocol_checklist.md",
)


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="render.py",
        description="The eight writeup artifacts of the analysis plan, section 6.",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="folder holding the Combine CSVs (default: the repository data folder)",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="folder the eight artifacts are written into (default: reports/artifacts)",
    )
    parser.add_argument(
        "--cells",
        default=None,
        help="an existing layer_a_cells.csv to read instead of running Layer A for the "
             "cells; the per year pair detail is still computed from the data folder",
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
        "--confirm-freeze",
        action="store_true",
        help="allow the Layer A run on the repository data folder",
    )
    return parser.parse_args(argv)


def resolve_folder(explicit):
    """The data folder, given on the command line or by the environment."""
    if explicit:
        candidates = [explicit, os.path.join(REPO_DIR, explicit)]
        for candidate in candidates:
            if os.path.isdir(candidate):
                return os.path.abspath(candidate)
        raise SystemExit("the data folder %s does not exist" % explicit)
    folder = resolve_data_dir(None)
    if not folder:
        raise SystemExit("no data folder with CSV files was found")
    return folder


def compute_costs(context):
    """The three cost columns of every drill (plan section 5.6).

    They are reported separately and never merged into one number: the
    coverage per athlete, the attempts per athlete and the reporting effort
    proxy.
    """
    grouped = {}
    for cell in context["cells"]:
        grouped.setdefault(cell.get("drill_name"), []).append(cell)
    costs = {}
    for drill, cells in grouped.items():
        coverage = [cell.get("coverage") for cell in cells if cell.get("coverage") is not None]
        attempts = sum(cell.get("n_attempts") or 0 for cell in cells)
        athletes = sum(cell.get("n_athletes") or 0 for cell in cells)
        ball = any((cell.get("n_attempts_with_ball") or 0) > 0 for cell in cells)
        costs[drill] = {
            "coverage_mean": (sum(coverage) / float(len(coverage))) if coverage else None,
            "coverage_min": min(coverage) if coverage else None,
            "attempts_per_athlete": (attempts / float(athletes)) if athletes else None,
            "n_attempts": attempts,
            "n_athletes": athletes,
            "reporting_effort": layer_b.REPORTING_EFFORT_BASE + (1 if ball else 0),
        }
    return costs


def compute_layer_b(context, cells, position_class):
    """The information value and the stability of the green drills.

    Nothing is computed when the green set is empty: the ranking of the plan
    is conditional on it, and an empty set is a reported result.
    """
    green = [
        entry.get("drill_name") for entry in context["drills"]
        if entry.get("verdict") == "GREEN"
    ]
    if not green:
        return {
            "values": {},
            "ranking": [],
            "stability": {"folds": [], "stable": False, "by_drill": {}},
            "green": [],
        }
    years = list(context["years"])
    estimate = layer_b.information_values(cells, position_class, green, years)
    ranking = layer_b.ranking(estimate["values"])
    stability = layer_b.lodo_stability(cells, position_class, green, years, ranking)
    by_drill = {}
    for drill, _value in ranking:
        ranks = []
        for fold in stability["folds"]:
            ranks.append((fold.get("ranks") or {}).get(drill))
        by_drill[drill] = {"folds": ranks, "stable": stability["stable"]}
    return {
        "values": estimate["values"],
        "ranking": ranking,
        "profile_r2": estimate.get("profile_r2"),
        "n_athletes": estimate.get("n_athletes"),
        "stability": {"folds": stability["folds"], "stable": stability["stable"],
                      "by_drill": by_drill},
        "green": green,
    }


def write_text(path, content):
    """Write a text file."""
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
    return path


def main(argv=None):
    args = parse_args(argv)
    data_dir = resolve_folder(args.data_dir)
    out_dir = args.out_dir or os.path.join(REPO_DIR, "reports", "artifacts")
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)

    log("data folder: %s" % data_dir)
    log("output folder: %s" % out_dir)
    log("running the Layer A estimator for the machine readable input")
    try:
        context = layer_a_data.collect(
            data_dir,
            n_boot=args.n_bootstrap,
            seed=args.seed,
            confirm_freeze=args.confirm_freeze,
            cells_csv=args.cells,
        )
    except RuntimeError as error:
        log("the figures cannot be rendered: %s" % error)
        return 2
    log("drills: %d, athletes: %d, attempts: %d" % (
        len(context["drills"]), context["n_athletes"],
        context["counters"].get("attempts", 0),
    ))

    context["cost"] = compute_costs(context)
    context["layer_b"] = compute_layer_b(
        context, context["built_cells"], context["position_class"])
    log("green drills: %d" % len(context["layer_b"]["green"]))

    written = []
    written.append(write_text(
        os.path.join(out_dir, ARTIFACTS[0]), tables.comparability_table(context)))
    written.append(write_text(
        os.path.join(out_dir, ARTIFACTS[1]), charts.coverage_heatmap(context)))
    written.append(write_text(
        os.path.join(out_dir, ARTIFACTS[2]), charts.duration_distributions(context)))
    written.append(write_text(
        os.path.join(out_dir, ARTIFACTS[3]), charts.class_mean_shift_forest(context)))
    written.append(write_text(
        os.path.join(out_dir, ARTIFACTS[4]), charts.rank_agreement_matrix(context)))
    written.append(write_text(
        os.path.join(out_dir, ARTIFACTS[5]), charts.h2_consequence(context)))
    written.append(write_text(
        os.path.join(out_dir, ARTIFACTS[6]), charts.green_drill_ranking(context)))
    written.append(write_text(
        os.path.join(out_dir, ARTIFACTS[7]), tables.protocol_checklist(context)))

    for path in written:
        log("written: %s" % path)
    log("%d artifacts written" % len(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
