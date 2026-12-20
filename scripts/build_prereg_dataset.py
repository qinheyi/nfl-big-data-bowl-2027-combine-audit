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
import zipfile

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

ARCHIVE_FILES = [
    "plan",
    "src",
    "tests",
    "audits",
    "CHANGELOG.md",
    "README.md",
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

    # The test suite and the audit of the verdict engine are part of the frozen
    # set, so the dataset carries them: the manifest check of the frozen set
    # only passes when every file of it is here, and a reader who wants to
    # recompute the manifest needs them.  The derived files of the audit --
    # the ones whose name starts with an underscore -- stay out: they are built
    # from the competition data, which is never redistributed.
    shutil.copytree(os.path.join(REPO, "tests"), os.path.join(OUT, "tests"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copytree(os.path.join(REPO, "audits"), os.path.join(OUT, "audits"),
                    ignore=lambda directory, names: [
                        name for name in names
                        if name.startswith("_") or name in ("__pycache__", ".DS_Store")
                    ])

    # The card of the dataset is the frozen README.md of the repository, byte
    # for byte: the manifest check of the frozen set only passes when every
    # file of it is here, and the README is one of them. The card text of the
    # dataset is written beside it as DATASET_CARD.md, which is not part of the
    # frozen set and does not disturb the manifest.
    shutil.copy2(os.path.join(REPO, "README.md"), os.path.join(OUT, "README.md"))
    with open(os.path.join(OUT, "DATASET_CARD.md"), "w", encoding="utf-8") as handle:
        handle.write(CARD)

    # The frozen set goes into the dataset as one archive. The upload of this
    # network is the flakiest step of the whole project -- one file per upload
    # meant dozens of resumable uploads, each of which can stall -- and
    # Kaggle opens a zip of a dataset into the layout it holds, so one archive
    # of the frozen set arrives as the frozen set, with the paths the manifest
    # names. The archive holds the repository root as its base.
    archive = os.path.join(OUT, "preregistration.zip")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for name in ARCHIVE_FILES:
            source = os.path.join(OUT, name)
            if os.path.isdir(source):
                for directory, _dirs, files in os.walk(source):
                    for entry in sorted(files):
                        path = os.path.join(directory, entry)
                        bundle.write(path, os.path.relpath(path, OUT))
            else:
                bundle.write(source, name)
    for name in ARCHIVE_FILES:
        target = os.path.join(OUT, name)
        if os.path.isdir(target):
            shutil.rmtree(target)
        else:
            os.remove(target)

    metadata = {
        "title": "NFL Big Data Bowl 2027 — the pre-registration of a Combine measurement audit",
        "id": "qinheyieason/nfl-big-data-bowl-2027-pre-registration",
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
