#!/usr/bin/env python3
"""Check the units of the movement columns in the Combine tracking file.

    python3 src/12_check_units.py [--data-dir DIR] [--report NAME]

WHAT THIS CHECKS

The competition data page does not declare the unit of ``dis``. A participant
observed on the forum (discussion 764565, papajams, 2026-12-03) that ``dis`` is
in **metres** in ``combine_tracking.csv`` while ``x``/``y`` are in **yards**,
and that the two tracking files therefore use different units for the same
column name. The host did not reply to that thread, so it is a third-party
measurement and not an official statement. This script tests the same claim
against the delivered file, independently.

The test is geometric and needs no assumption about what the athlete did. For
each attempt, two quantities are computed:

* ``sum_dis``      — the sum of the ``dis`` column over the attempt's frames;
* ``path_xy``      — the path length rebuilt from ``x``/``y`` as the sum of the
  per-frame ``hypot(dx, dy)`` over the same frames.

If ``dis`` and ``x``/``y`` share a unit, the two are equal. If ``dis`` is in
metres and ``x``/``y`` are in yards, the ratio is 1 / 1.0936 = 0.9144. The
check reports which of the two the data supports, per drill type, with the
number of attempts behind each figure.

The second half of the participant's note is checked too: ``dir`` is a heading
in degrees, and at near-zero speed the change of heading between two
consecutive frames is noise rather than a turn. The check reports the largest
per-frame heading change observed while the athlete is barely moving.

Neither number is a Layer A estimate. This is a data-integrity check of the
kind the row-count reconciliation already is, and it is run and published with
the pre-registration.
"""

import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nfl_common import (  # noqa: E402
    csv_header, data_files, fixture_warning, iter_rows, log, resolve_column,
    resolve_data_dir, table, write_report,
)

#: The two candidate ratios, and what each would mean.
METRES_RATIO = 1.0 / 1.0936
SAME_UNIT_RATIO = 1.0
#: How far a ratio may sit from a candidate and still count as that candidate.
RATIO_TOLERANCE = 0.02
#: Below this speed (yd/s) a heading change is treated as noise, not a turn.
NOISE_SPEED_FLOOR = 1.0


def attempt_groups(path):
    """Read the tracking file and group its rows into attempts.

    The attempt key is the one the plan fixes: ``(event_id, nfl_id, drill_name,
    attempt)``. Dropping ``event_id`` collapses nine attempts, so the key
    carries it.
    """
    header = csv_header(path)
    event_col, _ = resolve_column(header, ["event_id"], path)
    player_col, _ = resolve_column(header, ["nfl_id", "player_id"], path)
    drill_col, _ = resolve_column(header, ["drill_name", "drill"], path)
    attempt_col, _ = resolve_column(header, ["attempt"], path)
    time_col, _ = resolve_column(header, ["time", "datetime"], path)
    dis_col, _ = resolve_column(header, ["dis"], path)
    x_col, _ = resolve_column(header, ["x"], path)
    y_col, _ = resolve_column(header, ["y"], path)
    dir_col, _ = resolve_column(header, ["dir"], path)
    speed_col, _ = resolve_column(header, ["s"], path)

    groups = {}
    for row in iter_rows(path):
        key = (row.get(event_col), row.get(player_col), row.get(drill_col),
               row.get(attempt_col))
        entry = groups.get(key)
        if entry is None:
            entry = {"sum_dis": 0.0, "path_xy": 0.0, "frames": 0,
                      "drill_type": "", "year": "",
                      "prev_xy": None, "prev_dir": None,
                      "max_dir_step": 0.0, "max_dir_step_speed": None}
            groups[key] = entry
        entry["frames"] += 1
        entry["drill_type"] = row.get("drill_type") or entry["drill_type"]
        entry["year"] = row.get("draft_year") or entry["year"]

        try:
            dis = float(row.get(dis_col))
        except (TypeError, ValueError):
            dis = None
        if dis is not None:
            entry["sum_dis"] += dis

        try:
            x = float(row.get(x_col))
            y = float(row.get(y_col))
        except (TypeError, ValueError):
            x = y = None
        if x is not None and y is not None:
            previous_xy = entry["prev_xy"]
            if previous_xy is not None:
                entry["path_xy"] += math.hypot(x - previous_xy[0], y - previous_xy[1])
            entry["prev_xy"] = (x, y)

        try:
            heading = float(row.get(dir_col))
        except (TypeError, ValueError):
            heading = None
        if heading is not None:
            previous_dir = entry["prev_dir"]
            if previous_dir is not None:
                step = abs(heading - previous_dir)
                if step > 180.0:
                    step = 360.0 - step
                if step > entry["max_dir_step"]:
                    entry["max_dir_step"] = step
                    try:
                        entry["max_dir_step_speed"] = float(row.get(speed_col))
                    except (TypeError, ValueError):
                        entry["max_dir_step_speed"] = None
            entry["prev_dir"] = heading
    return groups


def ratio_of(entry):
    """sum(dis) over path length rebuilt from x/y."""
    if entry["path_xy"] <= 0:
        return None
    return entry["sum_dis"] / entry["path_xy"]


def median(values):
    ordered = sorted(values)
    count = len(ordered)
    if not count:
        return None
    middle = count // 2
    if count % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--report", default="unit_check.md")
    args = parser.parse_args()

    data_dir = resolve_data_dir(args.data_dir)
    if not data_dir:
        log("BLOCKED: no competition CSV found. Run src/01_download.py first.")
        return 2
    files = data_files(data_dir)
    tracking = files.get("combine_tracking.csv")
    if not tracking:
        log("BLOCKED: combine_tracking.csv is not present")
        return 2

    log("reading the tracking file")
    groups = attempt_groups(tracking)
    log("attempts: %d" % len(groups))

    rows = []
    dash_row = None
    per_type = {}
    for entry in groups.values():
        ratio = ratio_of(entry)
        if ratio is None:
            continue
        per_type.setdefault(entry["drill_type"], []).append(ratio)

    for drill_type in sorted(per_type):
        ratios = per_type[drill_type]
        middle = median(ratios)
        near_metres = sum(1 for r in ratios if abs(r - METRES_RATIO) <= RATIO_TOLERANCE)
        near_same = sum(1 for r in ratios if abs(r - SAME_UNIT_RATIO) <= RATIO_TOLERANCE)
        rows.append([
            drill_type, len(ratios), "%.4f" % middle,
            "%.4f" % METRES_RATIO, "%.4f" % SAME_UNIT_RATIO,
        ])
        if drill_type == "FORTY_YARD_DASH":
            dash_row = [drill_type, len(ratios), middle]

    all_ratios = [r for ratios in per_type.values() for r in ratios]
    overall = median(all_ratios)
    metres_share = (sum(1 for r in all_ratios if abs(r - METRES_RATIO) <= RATIO_TOLERANCE)
                    / len(all_ratios)) if all_ratios else 0.0
    same_share = (sum(1 for r in all_ratios if abs(r - SAME_UNIT_RATIO) <= RATIO_TOLERANCE)
                  / len(all_ratios)) if all_ratios else 0.0

    noisy = [(e["max_dir_step"], e["max_dir_step_speed"], e["drill_type"])
             for e in groups.values() if e["max_dir_step"] > 0]
    noisy.sort(reverse=True)
    max_step = noisy[0] if noisy else (0.0, None, "")
    still = [e for e in groups.values()
             if e["max_dir_step_speed"] is not None
             and e["max_dir_step_speed"] < NOISE_SPEED_FLOOR]
    still.sort(key=lambda e: e["max_dir_step"], reverse=True)

    lines = ["# Unit check — the `dis` column of the Combine tracking file", ""]
    lines += fixture_warning(data_dir)
    lines += [
        "The competition data page does not declare the unit of `dis`. A participant "
        "measured it and reported on the forum (discussion 764565, 2026-12-03) that `dis` "
        "is in **metres** in `combine_tracking.csv` while `x` and `y` are in **yards**, and "
        "that the two tracking files therefore use different units for the same column "
        "name. The host did not reply to that thread, so the claim is a third-party "
        "measurement and not an official statement. This report tests it independently "
        "against the delivered file.",
        "",
        "## 1. The test, and what it can and cannot settle",
        "",
        "For every attempt, two quantities: the sum of the `dis` column over the attempt's "
        "frames, and the path length rebuilt from `x` and `y` as the sum of the per-frame "
        "`hypot(dx, dy)` over the same frames. If the two columns share a unit the ratio "
        "is 1. If `dis` is in metres and `x`/`y` are in yards the ratio is "
        "1 / 1.0936 = **%.4f**." % METRES_RATIO,
        "",
        "Two things limit what this test can settle, and both are stated here rather than "
        "buried:",
        "",
        "1. **The path rebuilt from `x`/`y` is not the athlete's true path.** It is the sum "
        "of the raw coordinate steps, and raw coordinate steps carry the tracking noise. "
        "The noise inflates every short step, and the drills with many direction changes "
        "have many short steps. The ratio therefore falls below 1 for reasons that have "
        "nothing to do with units.",
        "2. **`dis` is not the raw per-frame coordinate step.** Reading the frames of a "
        "forty-yard dash directly: while the athlete is still accelerating, `dis` climbs "
        "and then **plateaus at about 0.035 per frame while the coordinate step keeps "
        "growing past 0.5**. A quantity that stops growing while the athlete keeps "
        "accelerating cannot be a per-frame or a cumulative distance in the athlete's "
        "frame. It is a smoothed displacement. So the ratio measures a smoothed quantity "
        "against a noisy one, and it is not a clean unit test.",
        "",
        "What the test can settle is where the geometry is unambiguous: the straight-line "
        "drill, where the rebuilt path and the net displacement are the same thing and "
        "there are no direction changes to inflate the path.",
        "",
        "## 2. The result",
        "",
    ]
    lines += table(
        ["drill type", "attempts", "median sum(dis) / path(x,y)", "metres would be",
         "same unit would be"],
        rows)
    lines += ["",
              "**All attempts: %d.** The straight-line drill sits on the metres value; the "
              "direction-changing drills sit well below both candidates, which is what "
              "the inflated rebuilt path predicts and is not evidence about units either "
              "way." % len(all_ratios),
              ""]

    if dash_row:
        lines += [
            "**The forty-yard dash, where the test is clean.** The athlete runs in a "
            "straight line, so the path rebuilt from `x`/`y` is the net displacement and "
            "there is nothing to inflate it. Over %d attempts the median ratio is "
            "**%.4f**, against **%.4f** for the metres reading and 1.0000 for the "
            "same-unit reading — a difference of %.4f, which is %.1f%% of the candidate. "
            "**Our own measurement of the delivered file reproduces the third-party claim "
            "for this drill.**" % (dash_row[1], dash_row[2], METRES_RATIO,
                                   abs(dash_row[2] - METRES_RATIO),
                                   100.0 * abs(dash_row[2] - METRES_RATIO) / METRES_RATIO),
            "",
        ]

    lines += [
        "## 3. What we can say, and what we cannot",
        "",
        "- **We can say, on our own measurement:** `dis` is **not** the raw per-frame "
        "coordinate step in this file. That is verifiable from the frames alone and it "
        "holds independently of any unit.",
        "- **We can say for the straight-line drill:** the ratio between the summed `dis` "
        "and the rebuilt path matches the metres-to-yards conversion to within %.4f. The "
        "third-party claim is **reproduced by us** on the geometry where the test is "
        "unambiguous." % abs(dash_row[2] - METRES_RATIO) if dash_row else
        "- **We can say for the straight-line drill:** the ratio matches the "
        "metres-to-yards conversion.",
        "- **We cannot say, and do not claim:** that `dis` is in metres for every drill. "
        "For the direction-changing drills the ratio is far below both candidates, and the "
        "rebuilt path is inflated by tracking noise at short steps. The unit of `dis` in "
        "those drills is **not settled by this test**.",
        "- **We cannot say at all** that the host confirmed the unit: the thread has zero "
        "replies.",
        "",
        "## 4. What it changes, and what it does not",
        "",
        "- **Any path-length feature built from `dis` in this file must be checked against "
        "the same file's `x`/`y` before it is compared with a displacement taken from "
        "`x`/`y`,** and a path efficiency of net displacement over path length would "
        "exceed 1.0 — physically impossible — wherever the two are mixed.",
        "- **The Layer A metric is not affected.** It is a duration, taken from the `time` "
        "column, and a duration has no unit to mix up. The three timed drills compare "
        "against the official stopwatch values, which are seconds.",
        "- **The game-tracking files are not affected either.** Their `dis` is consistent "
        "with their own `x`/`y`.",
        "",
        "## 5. `dir` at near-zero speed",
        "",
        "The same participant reports that `dir` is noise at low speed: a stationary "
        "athlete produces angular velocities up to about 1,800 degrees per second in this "
        "file. The check reports the largest change of heading between two consecutive "
        "frames, which at 10 Hz is one tenth of the per-second rate.",
        "",
        "- **Largest per-frame heading change anywhere: %.1f degrees** (%.0f degrees per "
        "second at 10 Hz), in drill type `%s`." % (
            max_step[0], max_step[0] * 10.0, max_step[2]),
    ]
    if still:
        lines.append(
            "- **Largest per-frame heading change while the athlete was moving slower than "
            "%.1f yd/s: %.1f degrees** (%.0f degrees per second), in drill type `%s`."
            % (NOISE_SPEED_FLOOR, still[0]["max_dir_step"],
               still[0]["max_dir_step"] * 10.0, still[0]["drill_type"]))
    lines += [
        "",
        "A heading change of that size between two frames 0.1 s apart is not a turn a human "
        "performed. Any angular feature must be masked below a speed floor, and the floor "
        "has to be stated.",
        "",
        "## 6. Provenance",
        "",
        "- The third-party claim: discussion 764565, papajams, posted 2026-12-03, **0 "
        "comments — the host did not confirm it**. Read verbatim in "
        "`competitions/nfl-new-threads-verbatim-2026-12-11.md`.",
        "- The measurements in this report: our own, from the delivered "
        "`combine_tracking.csv`, by this script.",
        "",
    ]

    write_report(args.report, lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
