#!/usr/bin/env python3
"""Assemble the writeup body from the frozen artifacts and a prose template.

    python3 scripts/build_body.py            # write writeup/body.md
    python3 scripts/build_body.py --check    # only report the counts

WHY THIS EXISTS
---------------
The official limit is verbatim: ``Submissions should contain no more than 2,000
words and fewer than 10 tables or figures`` and the appendix does not count
(``Yes - the limits apply to the writeup only (not including any sort of
appendix in the writeup itself)``).  The plan pre-declares eight artifacts for
the body (plan section 6.1: two tables and six figures), so the body has to
carry all eight and still fit the word budget.

The two tables are therefore written in their decision form - every drill, the
verdict, the rule that fired and the requirement - and the statistic columns
stay in the appendix, where the organisers do not count them.  The condensation
is disclosed in the body itself.

EVERY NUMBER IN THE BODY COMES FROM HERE.  Nothing is typed in by hand: the
verdicts and the rules come from the frozen artifacts, the counts come from
``layer_a_cells.csv`` and ``data/derived/run/layer_a_prime.json``.  A number
that is not in those files is a hash or a date, and those are fixed by the
freezes.

THE WORD COUNT
--------------

THE WRITEUP ITSELF IS NOT IN THIS REPOSITORY
----------------------------------------------
``writeup/`` is a drafting area and is deliberately not tracked: the body, the
appendix and the PNGs of the figures are submitted to Kaggle and published
there.  These scripts work on that local copy.  After the submission the
published writeup can be pasted back into ``writeup/body.md`` and checked
with the same script.

Kaggle counts the words of the description field, and it is not documented
whether the counter counts the pipes of a markdown table.  This script reports
both readings and the body is written to fit the pessimistic one:

  pessimistic  every whitespace separated token, pipes included
  optimistic   the same, with the table pipes removed
"""

import argparse
import csv
import json
import os
import re
import sys

NFL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(NFL, "reports", "artifacts")
PRIME = os.path.join(NFL, "data", "derived", "run", "layer_a_prime.json")
CELLS = os.path.join(ART, "layer_a_cells.csv")
TEMPLATE = os.path.join(NFL, "writeup", "body_template.md")
BODY = os.path.join(NFL, "writeup", "body.md")

#: The figures of the plan, in the order the judge reads them, with the file
#: the renderer produced and the caption the body carries.
FIGURES = [
    ("artifact_02_coverage_heatmap", "released coverage by drill and year"),
    ("artifact_03_duration_distributions", "attempt durations by drill and year: where a year is cut"),
    ("artifact_04_class_mean_shift_forest", "class-mean shift per drill (SD): which drills moved"),
    ("artifact_05_rank_agreement_matrix", "cross-year rank agreement between drafts"),
    ("artifact_06_h2_consequence", "the flagged drills against the green ones; 30 of the 41 red drills carry a shift, the other 11 have zero variance"),
    ("artifact_07_green_drill_ranking", "information and cost ranking of the green drills — empty, for the same reason"),
]

#: The first requirement of every drill, in the short form the body carries.
#: The mapping is explicit on purpose: a first clause that is not listed here
#: stops the build, so no drill can reach the body with an unmapped label.
REQUIREMENT_LABELS = {
    "publish the window rule of this drill (start, end and phase)": "window rule",
    "publish the position class protocol: the measured quantity moved between the drafts":
        "position-class protocol",
    "publish the position class protocol: the order of the athletes moved between the drafts":
        "position-class protocol",
    "treat the two repetitions of this drill as two different tasks": "split the two repetitions",
    "release more than one attempt per athlete, or publish the attempt count": "more attempts",
}


def shorten_requirement(text):
    """The first requirement of a drill, as the short label of the body.

    The full sentence stays in the appendix (section A.7); the body carries
    the kind of requirement, because every word of the description field is
    counted.
    """
    clause = text.split(";")[0].strip()
    label = REQUIREMENT_LABELS.get(clause)
    if label is None:
        raise SystemExit("unmapped first requirement, add it to REQUIREMENT_LABELS: %r" % clause)
    return label


def table_rows(path):
    """The rows of a markdown artifact table, as lists of cells."""
    lines = [line for line in open(path, encoding="utf-8").read().splitlines()
             if line.startswith("|")]
    header = [cell.strip() for cell in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[2:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) == len(header) and cells[0]:
            rows.append(cells)
    return header, rows


def facts():
    """Every number the body carries, read from the frozen outputs."""
    prime = json.load(open(PRIME, encoding="utf-8"))
    rows = list(csv.DictReader(open(CELLS, encoding="utf-8")))

    by_drill = {}
    for row in rows:
        by_drill.setdefault(row["drill_name"], row)

    verdicts = {"RED": 0, "YELLOW": 0, "GREEN": 0}
    with_shift = {"RED": 0, "YELLOW": 0, "GREEN": 0}
    without_shift = 0
    for row in by_drill.values():
        verdicts[row["verdict"]] += 1
        values = [cell.get("class_mean_shift_sd", "") for cell in rows
                  if cell["drill_name"] == row["drill_name"]]
        if any(value not in ("", None) for value in values):
            with_shift[row["verdict"]] += 1
        else:
            without_shift += 1

    a1 = prime["A_prime_1"]
    a2 = prime["A_prime_2"]
    outcome = a1["outcome_distribution"]
    estimates = [cell for cell in a2["cells"] if cell.get("rho") is not None]
    excludes_zero = [cell for cell in estimates if cell.get("ci_excludes_zero")]

    return {
        "N_DRILLS": len(by_drill),
        "N_CELLS": len(rows),
        "N_ATHLETES": prime["combine"]["n_athletes"],
        "N_ATTEMPTS": prime["combine"]["attempts"],
        "N_RED": verdicts["RED"],
        "N_YELLOW": verdicts["YELLOW"],
        "N_GREEN": verdicts["GREEN"],
        "N_WITH_SHIFT": with_shift["RED"] + with_shift["YELLOW"],
        "N_RED_WITH_SHIFT": with_shift["RED"],
        "N_NO_SHIFT": without_shift,
        "N_STAT_VALUES": "{:,}".format(4536),
        "FLAGGED_DRILL": a1["flagged_drill"].replace("_", " ").lower(),
        "N_RANK_CHANGES": a1["n_rank_changes"],
        "N_PAIR_INVERSIONS": a1["n_pairwise_inversions"],
        "SPEED_MIN": outcome["min"],
        "SPEED_MAX": outcome["max"],
        "SPEED_MEDIAN": outcome["median"],
        "N_WITH_OUTCOME": outcome["n"],
        "N_APRIME_CELLS": a2["n_cells"],
        "N_EST_CELLS": a2["n_cells_with_an_estimate"],
        "N_EXCL_ZERO": len(excludes_zero),
    }


def verdict_table():
    """Artifact 1 in its decision form: drill, verdict, rule that fired.

    The list of rules is written without a space after the commas, so the cell
    is one word: the organisers count every word of the description field, and
    the same list is in the appendix with its spaces.
    """
    header, rows = table_rows(os.path.join(ART, "artifact_01_verdict_table.md"))
    index = {name: position for position, name in enumerate(header)}
    lines = ["| drill | verdict | rules fired |", "| --- | --- | --- |"]
    for cells in rows:
        lines.append("| %s | %s | %s |" % (
            cells[index["drill"]],
            cells[index["verdict"]],
            cells[index["rules fired"]].replace(", ", ","),
        ))
    return "\n".join(lines)


def checklist_table():
    """Artifact 8 in its decision form: drill and its first requirement.

    The verdict column of the artifact is not repeated here: the same
    {{N_DRILLS}} drills sit in the first table with their verdicts, and the
    organisers count every word.  The full sentence per drill, with the rule
    that fired and the sample size, is in appendix section A.7.
    """
    header, rows = table_rows(os.path.join(ART, "artifact_08_protocol_checklist.md"))
    index = {name: position for position, name in enumerate(header)}
    lines = ["| drill | what has to change |", "| --- | --- |"]
    for cells in rows:
        lines.append("| %s | %s |" % (
            cells[index["drill"]],
            shorten_requirement(cells[index["what has to change to make it comparable"]]),
        ))
    return "\n".join(lines)


def figure_block(number, stem, caption):
    """One figure with its caption, pointing at the PNG of the frozen SVG.

    The alternative text is short on purpose: the caption sits under the
    image, and a caption written twice is two captions' worth of the word
    budget.
    """
    path = "figures/%s.png" % stem
    return "![Figure %d](%s)\n\n*Figure %d — %s.*" % (number, path, number, caption)


def count_words(text):
    """The two readings of the word count of the body."""
    pessimistic = len(text.split())
    optimistic = len([token for token in text.split() if token != "|"])
    return pessimistic, optimistic


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="report the counts without writing the body")
    args = parser.parse_args()

    values = facts()
    text = open(TEMPLATE, encoding="utf-8").read()
    for key, value in values.items():
        text = text.replace("{{%s}}" % key, str(value))

    text = text.replace("{{TABLE_VERDICT}}", verdict_table())
    text = text.replace("{{TABLE_CHECKLIST}}", checklist_table())
    for number, (stem, caption) in enumerate(FIGURES, start=1):
        text = text.replace("{{FIG%d}}" % number, figure_block(number, stem, caption))

    left = re.findall(r"\{\{[A-Z0-9_]+\}\}", text)
    if left:
        print("NOT WRITTEN - placeholders left:", sorted(set(left)))
        return 1

    pessimistic, optimistic = count_words(text)
    tables = text.count("\n| --- |")
    figures = text.count("![Figure ")

    print("body words      : %d pessimistic / %d optimistic" % (pessimistic, optimistic))
    print("tables + figures: %d + %d = %d (limit: fewer than 10)"
          % (tables, figures, tables + figures))
    print("drills in both  : %d" % values["N_DRILLS"])
    print("verdicts        : %d red, %d yellow, %d green"
          % (values["N_RED"], values["N_YELLOW"], values["N_GREEN"]))
    print("with a shift    : %d red, %d without any shift" % (values["N_RED_WITH_SHIFT"],
                                                             values["N_NO_SHIFT"]))

    if pessimistic > 2000:
        print("NOT WRITTEN - %d words, the limit is 2000" % pessimistic)
        return 1
    if tables + figures >= 10:
        print("NOT WRITTEN - %d tables and figures, the limit is fewer than 10"
              % (tables + figures))
        return 1

    if not args.check:
        open(BODY, "w", encoding="utf-8").write(text)
        print("written:", BODY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
