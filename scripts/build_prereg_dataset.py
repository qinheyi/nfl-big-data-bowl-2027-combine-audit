#!/usr/bin/env python3
"""Assemble the Kaggle dataset that carries the pre-registration.

Plan section 10, step 3: the plan text, the file list with hashes, the
manifest hash, the freeze timestamp, the reserved clause and the commitment
block go into the public repository, into the writeup itself, and into a
timestamped Kaggle notebook or dataset version that is made public at
submission. The repository already carries the first two, so this script
builds the third: a private dataset whose version history holds Kaggle's own
timestamp, independent of ours.

The copy is taken from the frozen repository, byte for byte, so the dataset
and the repository cannot disagree. Nothing from the competition data goes in:
the data is CC BY-NC 4.0 and is never redistributed.

    python3 scripts/build_prereg_dataset.py
    kaggle datasets create -p nfl/kaggle/dataset
    kaggle datasets version -p nfl/kaggle/dataset -m "..."
"""

import json
import os
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "kaggle", "dataset")

PLAN_FILES = [
    "plan/analysis_plan.md",
    "plan/manifest.sha256",
    "plan/manifest.json",
    "plan/thresholds.json",
    "plan/hypotheses.json",
    "plan/drills.lock.json",
    "plan/aprime_sets.json",
    "plan/environment.md",
    "plan/requirements.lock.txt",
]

CARD = """# NFL Big Data Bowl 2027 — the pre-registration, as a timestamped artefact

This dataset is the pre-registration of an analysis of the Combine tracking
battery, and it is here so that a reader can check the freeze without trusting
the authors.

**What it holds.** The analysis plan as frozen, the manifest that lists the
SHA-256 of every file of the frozen set, the locked thresholds, hypotheses,
drill list and the pre-declared objects of the game-side linkage, the change
log, and the code that produces every published number.

**Why a version matters.** The version history of this dataset carries Kaggle's
own timestamps, independent of the authors'. The freeze was taken before the
analysis was run on real athlete identities, so the order of the two is
checkable from the outside.

**What it does not hold.** The competition data. It is CC BY-NC 4.0 and is
never redistributed; every published number is rebuilt from the official CSVs
by running the code in this dataset.

The same freeze is in the public GitHub repository, and the writeup cites the
commit hash and the date from both places.
"""


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    for relative in PLAN_FILES + ["CHANGELOG.md", "LICENSE"]:
        source = os.path.join(REPO, relative)
        if not os.path.exists(source):
            sys.exit("missing from the frozen repository: %s" % relative)
        target = os.path.join(OUT, relative)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(source, target)

    # The code goes in as it stands in the frozen commit.
    shutil.copytree(os.path.join(REPO, "src"), os.path.join(OUT, "src"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as handle:
        handle.write(CARD)

    metadata = {
        "title": "NFL Big Data Bowl 2027 — the pre-registration of a Combine measurement audit",
        "id": "qinheyi/nfl-big-data-bowl-2027-pre-registration",
        "licenses": [{"name": "MIT"}],
        "keywords": ["nfl", "combine", "tracking", "measurement", "preregistration"],
        "subtitle": "The frozen analysis plan, its manifest and the code that produced the numbers",
        "description": (
            "The pre-registration of an analysis of the NFL Combine tracking battery: "
            "which drills can be compared across the 2023, 2024 and 2025 drafts. The "
            "plan was frozen and hashed before the analysis was run on real athlete "
            "identities; the version history of this dataset carries Kaggle's own "
            "timestamps. The competition data is CC BY-NC 4.0 and is not included."
        ),
    }
    with open(os.path.join(OUT, "dataset-metadata.json"), "w", encoding="utf-8") as handle:
        json.dump(metadata, handle, ensure_ascii=False, indent=2)

    total = 0
    for root, _dirs, names in os.walk(OUT):
        for name in names:
            total += os.path.getsize(os.path.join(root, name))
    print("dataset assembled: %s (%.0f KB, %d files)"
          % (OUT, total / 1024.0,
             sum(len(names) for _r, _d, names in os.walk(OUT))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
