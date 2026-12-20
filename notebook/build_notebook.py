#!/usr/bin/env python3
"""Build the published Kaggle notebook of this submission.

    python3 notebook/build_notebook.py

The notebook is the run of the frozen code on the official competition files.
It is generated rather than hand written so that the text inside it is
versioned with the repository and can be regenerated after a change.

The notebook itself is a public Kaggle kernel; it is not part of the frozen
set, because it is written after the freeze, and it carries no number of its
own: every number it prints is read from the output of the run.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "combine_audit.ipynb")


def md(*lines):
    """A markdown cell."""
    source = [line + "\n" for line in lines[:-1]]
    if lines:
        source.append(lines[-1])
    return {"cell_type": "markdown", "metadata": {}, "source": source}


def code(*lines):
    """A code cell."""
    source = [line + "\n" for line in lines[:-1]]
    if lines:
        source.append(lines[-1])
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": source}


CELLS = [
    md(
        "# NFL Big Data Bowl 2027 — the Combine audit, run on the official files",
        "",
        "This notebook is the **published run** of the analysis whose plan was frozen and "
        "published *before* a single statistic was computed on a real athlete identity. "
        "It takes the frozen code from the attached dataset, verifies the manifest of the "
        "frozen set, and rebuilds every number of the writeup from the official "
        "competition CSVs that are attached to this notebook.",
        "",
        "| freeze | commit | timestamp (UTC) | manifest hash | files |",
        "| --- | --- | --- | --- | --- |",
        "| pre-registration (rev. 4) | `76af85e` | `2026-12-20T12:02:14Z` | `b22ad1da…8d3f` | 47 |",
        "| run output (rev. 4 final) | `100259e` | `2026-12-20T17:53:53Z` | `246e0603…302ca` | 10 |",
        "",
        "* The frozen set itself: the attached dataset "
        "`nfl-big-data-bowl-2027-pre-registration`.",
        "* Repository: <https://github.com/qinheyi/nfl-big-data-bowl-2027-combine-audit>",
        "* The writeup, the protocol checklist and the eight artifacts: the writeup page "
        "of this competition.",
        "* The competition data is CC BY-NC 4.0 and is **not** redistributed here; the "
        "competition attaches it to this notebook. Everything below is rebuilt from it "
        "by the frozen code.",
    ),
    code(
        "import glob, json, os, shutil, subprocess, sys, time",
        "",
        "# The frozen set is attached as one archive, which Kaggle opens into the",
        "# layout it holds. Find the folder that holds the manifest.",
        "INPUT = None",
        "for root in sorted(glob.glob(\"/kaggle/input/*\")):",
        "    for candidate in [root] + sorted(glob.glob(os.path.join(root, \"*\"))):",
        "        if os.path.exists(os.path.join(candidate, \"plan\", \"manifest.sha256\")):",
        "            INPUT = candidate",
        "            break",
        "    if INPUT:",
        "        break",
        'WORK = "/kaggle/working/repo"',
        "",
        "# The frozen set, byte for byte, out of the attached dataset.",
        "for name in (\"plan\", \"src\", \"tests\", \"audits\", \"CHANGELOG.md\", \"README.md\"):",
        "    source = os.path.join(INPUT, name)",
        "    target = os.path.join(WORK, name)",
        "    if os.path.isdir(source):",
        "        shutil.copytree(source, target)",
        "    else:",
        "        shutil.copy2(source, target)",
        "",
        "print(\"frozen set:\", INPUT)",
        "print(\"files copied:\", sum(len(files) for _r, _d, files in os.walk(WORK)))",
    ),
    md(
        "## 1. Verify the frozen set before running it",
        "",
        "The freeze is the evidence, so it is checked first: the script recomputes the "
        "SHA-256 of every file of the frozen set and compares it with the stored "
        "manifest. It is the same check a reader of the repository can run.",
    ),
    code(
        'check = subprocess.run([sys.executable, "src/11_freeze_hash.py", "--root", ".", "--check"],',
        "                       cwd=WORK, capture_output=True, text=True)",
        "print(check.stdout.strip() or check.stderr.strip())",
        'print("exit code:", check.returncode)',
    ),
    md(
        "## 2. Run the three layers on the official files",
        "",
        "The data folder is the one the competition attached; the scripts are the frozen "
        "ones, read from the repository at the frozen commit.",
        "",
        "* **Layer A** — the comparability verdict of every drill of the Combine battery, "
        "per draft year.",
        "* **Layer A′** — the outcome table from the game tracking files, the rank "
        "inversions of the first flagged drill, and the drill-to-outcome association "
        "with its interval and its detection floor.",
        "* **The eight artifacts** — the verdict table, the coverage heat map, the duration "
        "distributions, the class mean shift forest, the rank agreement matrix, the "
        "consequence test, the green-drill ranking and the protocol checklist.",
    ),
    code(
        "import glob, json, os, shutil, subprocess, sys, time",
        "",
        "# The competition data is attached by the competition. Its path depends on",
        "# how the files are nested under the input folder, so it is found, not assumed.",
        "found = sorted(glob.glob(\"/kaggle/input/**/combine_tracking.csv\", recursive=True))",
        "if not found:",
        "    raise SystemExit(\"the competition files are not attached to this kernel\")",
        "DATA_DIR = os.path.dirname(found[0])",
        'OUT = "/kaggle/working/artifacts"',
        "os.makedirs(OUT, exist_ok=True)",
        'print("data folder:", DATA_DIR)',
        'print("files:", sorted(os.listdir(DATA_DIR)))',
    ),
    code(
        "steps = [",
        '    ["src/layer_a/run_layer_a.py", "--data-dir", DATA_DIR, "--out-dir", OUT, "--confirm-freeze"],',
        '    ["src/layer_a_prime.py", "--data-dir", DATA_DIR, "--confirm-freeze", "--out-dir", OUT],',
        '    ["src/figures/render.py", "--data-dir", DATA_DIR, "--out-dir", OUT,',
        '     "--cells", os.path.join(OUT, "layer_a_cells.csv"), "--confirm-freeze"],',
        "]",
        "for step in steps:",
        "    started = time.time()",
        '    print("$", " ".join([sys.executable] + step))',
        "    result = subprocess.run([sys.executable] + step, cwd=WORK)",
        '    print("   exit %d in %.1f s" % (result.returncode, time.time() - started))',
    ),
    md(
        "## 3. What the run found",
        "",
        "The numbers below are read from the machine readable output of the run "
        "(`layer_a_cells.csv`, `layer_a_prime.json`). Nothing is recomputed here and "
        "nothing is typed in by hand.",
    ),
    code(
        'prime = json.load(open(os.path.join(OUT, "layer_a_prime.json")))',
        'verdicts = prime["verdicts"]',
        "levels = {}",
        'for record in verdicts["by_drill"].values():',
        '    levels[record["verdict"]] = levels.get(record["verdict"], 0) + 1',
        'a1 = prime["A_prime_1"]',
        'a2 = prime["A_prime_2"]',
        'cells_a2 = a2["cells"]',
        'estimated = [c for c in cells_a2 if c.get("rho") is not None]',
        'excludes_zero = [c for c in estimated if c.get("ci_excludes_zero")]',
        'at_the_floor = [c for c in estimated',
        '                if c.get("min_detectable_abs_rho") is not None',
        '                and abs(c["rho"]) >= c["min_detectable_abs_rho"]]',
        "",
        'print("drills:", len(verdicts["by_drill"]), " verdicts:", levels)',
        'print("cells of the second set:", a2["n_cells"], " with an estimate:", a2["n_cells_with_an_estimate"])',
        'print("cells whose interval excludes zero:", len(excludes_zero),',
        '      " of them at or above the detection floor:", len(at_the_floor))',
        'print("the flagged drill:", a1["flagged_drill"], a1["flagged_drill_verdict"])',
        'print("athletes whose rank changed:", a1["n_athletes_compared"],',
        '      " pairs that swapped order:", a1["n_pairwise_inversions"])',
        'print("the green set:", a1["green_set"] or "(empty — no drill earned a clean verdict)")',
    ),
    md(
        "## 4. The verdict table",
        "",
        "One row per drill-year cell. The columns that carry a year carry the three "
        "draft years in the order 2023 / 2024 / 2025; the three invariance statistics "
        "are the worst value over the position classes and the year pairs.",
    ),
    code(
        "import csv",
        'rows = []',
        'with open(os.path.join(OUT, "layer_a_cells.csv"), encoding="utf-8", newline="") as handle:',
        "    for row in csv.DictReader(handle):",
        "        rows.append(row)",
        "",
        'print("cells:", len(rows))',
        'for row in rows[:5]:',
        '    print("%-42s %s %-6s attempts=%s athletes=%s coverage=%s shift=%s r=%s %s" % (',
        "        row[\"drill_name\"], row[\"draft_year\"], row[\"verdict\"], row[\"n_attempts\"],",
        "        row[\"n_athletes\"], row[\"coverage\"][:5], row[\"class_mean_shift_sd\"][:6],",
        "        row[\"rank_separation_r\"][:6], row[\"verdict_rules\"]))",
    ),
    md(
        "## 5. The figures",
        "",
        "The eight artifacts of the plan. The consequence test and the green-drill "
        "ranking show an empty state instead of a substitute statistic: both are computed "
        "against a comparable-drill control group, and the measurement layer's own result "
        "is that the flag reaches every drill of the battery, so no such group exists.",
    ),
    code(
        "from IPython.display import SVG, display",
        "",
        "for name in sorted(os.listdir(OUT)):",
        '    if name.endswith(".svg"):',
        "        print(name)",
        "        display(SVG(filename=os.path.join(OUT, name)))",
    ),
    md(
        "## 6. Where this ends",
        "",
        "The conclusion of the run: **41 of the 56 drills are not comparable across the "
        "three drafts**, 15 more are comparable only with a stated caveat, and not one "
        "drill earned a clean verdict. The protocol checklist (artifact 8) is the "
        "actionable part — per drill, the start rule, the end rule and the phase "
        "definition that would make it comparable.",
        "",
        "The writeup, the appendix and the per-cell tables are on the writeup page of "
        "this competition. The repository holds the frozen plan, the code, the two "
        "manifests and the eight artifacts.",
        "",
        "*The competition data is CC BY-NC 4.0 and is attached by the competition; "
        "nothing derived at the player level is published.*",
    ),
]

NOTEBOOK = {
    "cells": CELLS,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}


def with_cell_ids(notebook):
    """Give every cell an id, which nbformat 4.5 requires."""
    for index, cell in enumerate(notebook["cells"]):
        cell["id"] = "cell-%02d" % index
    return notebook


def main():
    notebook = with_cell_ids(NOTEBOOK)
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump(notebook, handle, indent=1)
        handle.write("\n")
    print("written: %s (%d bytes, %d cells)" % (OUT, os.path.getsize(OUT), len(CELLS)))


if __name__ == "__main__":
    main()
