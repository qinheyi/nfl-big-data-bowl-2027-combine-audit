#!/usr/bin/env python3
"""Build the card image of the writeup (560 x 280).

    python3 scripts/make_card.py

The card is the image the competition shows next to the writeup. It is drawn
from the published output of the run -- ``reports/artifacts/layer_a_cells.csv``
-- and carries no number of its own: every figure on it is a value that the
writeup already states.

The card is not one of the eight artifacts of plan section 6. It is the
image of the submission form, it is not part of the body of the writeup, and it
adds no statistic: it is the verdict of the 56 drills as a strip of 56 blocks,
one per drill, coloured by its verdict.
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NFL_DIR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(NFL_DIR, "src"))

from figures import palette, svg  # noqa: E402

CELLS = os.path.join(NFL_DIR, "reports", "artifacts", "layer_a_cells.csv")
OUT_SVG = os.path.join(NFL_DIR, "reports", "card", "writeup_card.svg")
OUT_PNG = os.path.join(NFL_DIR, "reports", "card", "writeup_card.png")

WIDTH = 560
HEIGHT = 280


def read_drills():
    """One row per drill: its verdict and the worst class mean shift it had."""
    per_drill = {}
    with open(CELLS, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            name = row["drill_name"]
            shift = row["class_mean_shift_sd"]
            value = None
            if shift not in ("", None, "n/a"):
                try:
                    value = float(shift)
                except ValueError:
                    value = None
            record = per_drill.setdefault(name, {"verdict": row["verdict"], "shift": None})
            if value is not None and (record["shift"] is None or abs(value) > abs(record["shift"])):
                record["shift"] = value
    return per_drill


def draw(per_drill):
    canvas = svg.Canvas(
        WIDTH, HEIGHT,
        title="Which Combine drills can be compared across the three drafts?",
        description=("One block per drill of the Combine tracking battery, coloured by "
                     "its comparability verdict: 41 red, 15 yellow, none green."))

    canvas.rect(0, 0, WIDTH, HEIGHT, fill="#ffffff")
    canvas.rect(0, 0, WIDTH, 4, fill=palette.VERDICT_COLORS["RED"])

    canvas.text(24, 38, "Which Combine drills can be compared across the three drafts?",
                size=15.0, weight="bold", fill=palette.TEXT)
    canvas.text(24, 57, "56 drills of the Combine tracking battery, 140 drill-year cells, "
                        "drafts of 2023, 2024 and 2025",
                size=10.0, fill=palette.TEXT_SOFT)

    names = sorted(per_drill)
    left = 24.0
    width = (WIDTH - 48.0) / len(names)
    top = 78.0
    height = 26.0
    for index, name in enumerate(names):
        verdict = per_drill[name]["verdict"]
        canvas.rect(left + index * width, top, width - 1.6, height,
                    fill=palette.VERDICT_COLORS.get(verdict, "#dddddd"), rx=1.5)

    counts = {}
    for name in names:
        verdict = per_drill[name]["verdict"]
        counts[verdict] = counts.get(verdict, 0) + 1

    y = 128.0
    legend = (("RED", 24.0, "not comparable across drafts"),
              ("YELLOW", 196.0, "comparable only with a caveat"),
              ("GREEN", 420.0, "comparable"))
    for verdict, x, word in legend:
        count = counts.get(verdict, 0)
        canvas.rect(x, y - 9.0, 11.0, 11.0, fill=palette.VERDICT_COLORS[verdict], rx=2.0)
        canvas.text(x + 16.0, y, "%d %s" % (count, word.lower()), size=9.5,
                    fill=palette.TEXT if count else palette.TEXT_FAINT)

    movers = sorted(((name, record["shift"]) for name, record in per_drill.items()
                     if record["shift"] is not None),
                    key=lambda item: abs(item[1]), reverse=True)[:3]
    canvas.text(24, 162, "the drills that moved the most between the drafts",
                size=9.5, fill=palette.TEXT_FAINT)
    y = 178.0
    for name, shift in movers:
        canvas.text(24.0, y, name, size=9.5, fill=palette.TEXT, family="monospace")
        canvas.text(536.0, y, "%+.2f SD" % shift, size=9.5, fill=palette.TEXT, anchor="end")
        y += 15.0

    canvas.line(24.0, 236.0, 536.0, 236.0, stroke=palette.GRID, stroke_width=1.0)
    canvas.text(24, 252, "measured by the frozen plan before the analysis was run; "
                        "the run reproduces byte for byte on a second machine",
                size=9.0, fill=palette.TEXT_SOFT)
    canvas.text(24, 266, "kaggle.com/competitions/nfl-big-data-bowl-2027  -  "
                        "the analysis, the plan and the code are public",
                size=9.0, fill=palette.TEXT_FAINT)
    return canvas


def main():
    per_drill = read_drills()
    if len(per_drill) != 56:
        sys.exit("expected 56 drills, found %d" % len(per_drill))
    os.makedirs(os.path.dirname(OUT_SVG), exist_ok=True)
    canvas = draw(per_drill)
    with open(OUT_SVG, "w", encoding="utf-8") as handle:
        handle.write(canvas.to_svg())
    print("written: %s" % OUT_SVG)

    print()
    print("The form wants a PNG of exactly %d x %d. Rasterise the SVG at that" % (WIDTH, HEIGHT))
    print("size -- for example in a browser canvas, which draws an SVG at the")
    print("size of the canvas, or with any SVG rasteriser.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
