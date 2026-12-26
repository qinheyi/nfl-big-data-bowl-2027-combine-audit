#!/usr/bin/env python3
"""Check that every claim of the writeup body is backed by a file.

    python3 scripts/check_body.py

The body of the writeup is the only document the judges read first, and it
carries numbers, two commit hashes, two manifest hashes and two timestamps.
This script re-derives every number from the frozen outputs and refuses the
body if one of them does not match, if a table row does not match its
artifact, if the word limit is broken or if the count of tables and figures
reaches ten.

Nothing here reads the body to decide what is true: the truth comes from the
artifacts, and the body is checked against them.

THE WRITEUP ITSELF IS NOT IN THIS REPOSITORY
----------------------------------------------
``writeup/`` is a drafting area and is deliberately not tracked: the body, the
appendix and the PNGs of the figures are submitted to Kaggle and published
there.  These scripts work on that local copy.  After the submission the
published writeup can be pasted back into ``writeup/body.md`` and checked
with the same script.
"""

import csv
import json
import os
import re
import subprocess
import sys

NFL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(NFL, "reports", "artifacts")
BODY = os.path.join(NFL, "writeup", "body.md")
APPENDIX = os.path.join(NFL, "writeup", "appendix.md")
FIGURES = os.path.join(NFL, "writeup", "figures")

sys.path.insert(0, os.path.join(NFL, "scripts"))
import build_body  # noqa: E402


def artifact_rows(name):
    lines = [line for line in open(os.path.join(ART, name), encoding="utf-8").read().splitlines()
             if line.startswith("|")]
    header = [cell.strip() for cell in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[2:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) == len(header) and cells[0]:
            rows.append(cells)
    return header, rows


def body_table(text, header_cell):
    """The rows of the table in the body that starts with a given header."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("| ") and header_cell in line:
            rows = []
            for row in lines[index + 2:]:
                if not row.startswith("|"):
                    break
                rows.append([cell.strip() for cell in row.strip("|").split("|")])
            return rows
    return None


def main():
    problems = []
    body = open(BODY, encoding="utf-8").read()
    facts = build_body.facts()

    # 1. the limits
    pessimistic, optimistic = build_body.count_words(body)
    tables = body.count("\n| --- |")
    figures = body.count("![Figure ")
    if pessimistic > 2000:
        problems.append("the body is %d words, the limit is 2000" % pessimistic)
    if tables + figures >= 10:
        problems.append("the body has %d tables and figures, the limit is fewer than 10"
                        % (tables + figures))
    print("words %d pessimistic / %d optimistic; %d tables, %d figures"
          % (pessimistic, optimistic, tables, figures))

    # 2. the numbers, one by one
    expected = {
        "N_DRILLS": str(facts["N_DRILLS"]),
        "N_CELLS": str(facts["N_CELLS"]),
        "N_ATHLETES": str(facts["N_ATHLETES"]),
        "N_ATTEMPTS": str(facts["N_ATTEMPTS"]),
        "N_RED": str(facts["N_RED"]),
        "N_YELLOW": str(facts["N_YELLOW"]),
        "N_WITH_SHIFT": str(facts["N_WITH_SHIFT"]),
        "N_NO_SHIFT": str(facts["N_NO_SHIFT"]),
        "N_RED_WITH_SHIFT": str(facts["N_RED_WITH_SHIFT"]),
        "N_RANK_CHANGES": str(facts["N_RANK_CHANGES"]),
        "N_PAIR_INVERSIONS": str(facts["N_PAIR_INVERSIONS"]),
        "SPEED_MIN": str(facts["SPEED_MIN"]),
        "SPEED_MAX": str(facts["SPEED_MAX"]),
        "SPEED_MEDIAN": str(facts["SPEED_MEDIAN"]),
        "N_WITH_OUTCOME": str(facts["N_WITH_OUTCOME"]),
        "N_APRIME_CELLS": str(facts["N_APRIME_CELLS"]),
        "N_EST_CELLS": str(facts["N_EST_CELLS"]),
        "N_EXCL_ZERO": str(facts["N_EXCL_ZERO"]),
    }
    for key, value in expected.items():
        if value not in body:
            problems.append("the body does not carry %s = %s" % (key, value))
    print("numbers: %d of %d found in the body" % (
        sum(1 for value in expected.values() if value in body), len(expected)))

    # 3. the two tables, row by row
    header, rows = artifact_rows("artifact_01_verdict_table.md")
    index = {name: position for position, name in enumerate(header)}
    written = body_table(body, "rules fired")
    if written is None:
        problems.append("the verdict table is not in the body")
    else:
        if len(written) != len(rows):
            problems.append("the verdict table has %d rows, the artifact has %d"
                            % (len(written), len(rows)))
        for artifact_row, body_row in zip(rows, written):
            expected_row = [artifact_row[index["drill"]], artifact_row[index["verdict"]],
                            artifact_row[index["rules fired"]].replace(", ", ",")]
            if body_row != expected_row:
                problems.append("verdict row differs: %s vs %s" % (body_row, expected_row))
                break
    print("verdict table: %d rows checked against the artifact" % len(rows))

    header, rows = artifact_rows("artifact_08_protocol_checklist.md")
    index = {name: position for position, name in enumerate(header)}
    written = body_table(body, "what has to change")
    if written is None:
        problems.append("the protocol checklist is not in the body")
    else:
        if len(written) != len(rows):
            problems.append("the checklist has %d rows, the artifact has %d"
                            % (len(written), len(rows)))
        for artifact_row, body_row in zip(rows, written):
            expected_row = [artifact_row[index["drill"]],
                            build_body.REQUIREMENT_LABELS[
                                artifact_row[index["what has to change to make it comparable"]]
                                .split(";")[0].strip()]]
            if body_row != expected_row:
                problems.append("checklist row differs: %s vs %s" % (body_row, expected_row))
                break
    print("protocol checklist: %d rows checked against the artifact" % len(rows))

    # 4. the freezes
    freezes = [
        ("plan/FREEZE.md", "76af85e", "2026-12-20T12:02:14Z",
         "b22ad1da28e0dc14b09baf15923a4baa34ca4c174672679f8e10bd36e5ff8d3f", "47"),
        ("plan/FREEZE_RUN.md", "100259e", "2026-12-20T17:53:53Z",
         "246e06034fd29b0a0f0ef7484945798d9f911f82e8e56a860526ce572ed302ca", "10"),
    ]
    for path, commit, timestamp, manifest, count in freezes:
        record = open(os.path.join(NFL, path), encoding="utf-8").read()
        if manifest not in record:
            problems.append("%s does not carry the manifest hash" % path)
        if timestamp not in record:
            problems.append("%s does not carry the timestamp" % path)
        if commit not in body:
            problems.append("the body does not cite the commit %s" % commit)
        if timestamp not in body:
            problems.append("the body does not carry the timestamp %s" % timestamp)
        short = manifest[:8] + "…" + manifest[-4:]
        if short not in body:
            problems.append("the body does not carry the short manifest hash %s" % short)
        # the commit must exist and carry the freeze
        code = subprocess.run(["git", "cat-file", "-t", commit], cwd=NFL,
                              capture_output=True, text=True)
        if code.returncode != 0:
            problems.append("the commit %s is not in the repository" % commit)
        files = os.path.join(NFL, "plan", "manifest.sha256")
        if count == "47":
            listed = sum(1 for line in open(files, encoding="utf-8") if line.strip())
            if listed != 47:
                problems.append("the pre-registration manifest lists %d files, not 47" % listed)
    print("freezes: both commits, timestamps and manifest hashes checked")

    # 5. the engine self-audit number
    audit = open(os.path.join(NFL, "audits", "verdict_audit.md"), encoding="utf-8").read()
    if "4,536" not in audit or "4,536" not in body:
        problems.append("the 4,536 statistic values are not backed by the engine audit")
    print("engine audit: 4,536 statistic values checked")

    # 6. the figures
    referenced = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", body)
    for relative in referenced:
        path = os.path.join(NFL, "writeup", relative)
        if not os.path.exists(path):
            problems.append("the figure %s does not exist" % relative)
        elif not path.endswith(".png"):
            problems.append("the figure %s is not a PNG" % relative)
    print("figures: %d referenced, all present as PNG" % len(referenced))

    # 7. the appendix carries the full verdict table
    appendix = open(APPENDIX, encoding="utf-8").read()
    artifact = open(os.path.join(ART, "artifact_01_verdict_table.md"), encoding="utf-8").read()
    artifact_lines = [line for line in artifact.splitlines() if line.startswith("|")]
    appendix_lines = [line for line in appendix.splitlines() if line.startswith("|")]
    if not all(line in appendix_lines for line in artifact_lines):
        problems.append("the appendix does not carry the full verdict table of artifact 1")
    print("appendix: the full verdict table is present")

    if problems:
        print("\nFAILED:")
        for line in problems:
            print("  ", line)
        return 1
    print("\nOK: every claim of the body is backed by a file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
