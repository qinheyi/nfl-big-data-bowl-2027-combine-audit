#!/usr/bin/env python3
"""Hash the frozen set of the pre-registration and write the manifest.

    python3 scripts/11_freeze_hash.py --root .            # hash the frozen set
    python3 scripts/11_freeze_hash.py --root . --check    # verify against the manifest

WHAT THIS PRODUCES

Two files, both under ``plan/``:

``plan/manifest.sha256``
    One line per file of the frozen set, in the form
    ``<sha256>  <relative path>``, sorted by path. This is the per-file hash list
    that the analysis plan's step 2 asks for.

``plan/manifest.json``
    The same content as structured data, plus the **manifest hash**: the SHA-256
    of the exact bytes of ``manifest.sha256``. A single hash over a sorted list is
    what makes the set verifiable with one line of shell.

WHY THE MANIFEST HASH IS OVER THE SORTED LIST AND NOT OVER THE DIRECTORY

A hash over a directory is not reproducible: the order in which a filesystem hands
back its entries is not defined, and a zip archive stores them in its own order. So
the manifest hash is taken over a text file whose contents are fixed by the sort
order, and that text file is itself part of the frozen set.

WHAT IS IN THE FROZEN SET

The set is stated explicitly by ``FROZEN_PATHS`` below rather than discovered by
walking a directory. A walk would pick up whatever happens to be lying around —
a stray editor backup, a ``__pycache__`` directory, a notebook checkpoint — and the
freeze would then differ from what its author thought they froze.

    python3 scripts/11_freeze_hash.py --root . --check

recomputes every hash and compares it with the stored manifest, and exits non-zero
if any file changed, was added or was removed. It is the check a reader of the
repository can run before trusting a number in the writeup.

Licence: the competition data is CC BY-NC 4.0 and is not part of the frozen set.
The frozen set is code, the plan, the locked parameters and the documentation.
"""

import argparse
import hashlib
import json
import os
import sys

# The frozen set, stated rather than discovered.
FROZEN_PATHS = [
    "CHANGELOG.md",
    "README.md",
    "audits",
    "plan/analysis_plan.md",
    # The pre-declared objects of Layer A' (outcome metric, cohort, the A'-1
    # drill rule, the A'-2 drill sets, the resampling parameters). They are
    # hashed because "we fixed it before we looked" is only true if the file
    # that says so is in the freeze.
    "plan/aprime_sets.json",
    "plan/drills.lock.json",
    "plan/environment.md",
    "plan/hypotheses.json",
    "plan/requirements.lock.txt",
    "plan/thresholds.json",
    "src",
    "tests",
]

# Files that are never hashed even when they sit inside a frozen directory.
EXCLUDED_NAMES = {".DS_Store", "__pycache__", ".pytest_cache"}
EXCLUDED_SUFFIXES = (".pyc", ".pyo", ".swp")
# A path element whose name starts with an underscore holds a run artefact, not
# a source file. The audit keeps the two real-data runs of the verdict engine
# there so the before-and-after comparison can be reproduced, and it keeps the
# per-athlete attempt durations it built from the real file. Those are derived
# from the competition data, which is CC BY-NC 4.0, so they are neither hashed
# into the freeze nor committed to the repository.
EXCLUDED_DIR_PREFIXES = ("_",)

MANIFEST_TEXT = "plan/manifest.sha256"
MANIFEST_JSON = "plan/manifest.json"


def is_excluded(name):
    return name in EXCLUDED_NAMES or name.endswith(EXCLUDED_SUFFIXES)


def collect_files(root, paths):
    """Every file of the frozen set, as (absolute path, path relative to root).

    Sorted by the relative path, so the order never depends on the filesystem.
    """
    collected = []
    for entry in paths:
        absolute = os.path.join(root, entry)
        if os.path.isfile(absolute):
            collected.append((absolute, entry))
            continue
        if not os.path.isdir(absolute):
            continue
        for directory, subdirectories, names in os.walk(absolute):
            subdirectories[:] = sorted(
                d for d in subdirectories
                if not is_excluded(d) and not d.startswith(EXCLUDED_DIR_PREFIXES))
            for name in sorted(names):
                if is_excluded(name) or name.startswith(EXCLUDED_DIR_PREFIXES):
                    continue
                full = os.path.join(directory, name)
                relative = os.path.relpath(full, root).replace(os.sep, "/")
                collected.append((full, relative))
    collected.sort(key=lambda pair: pair[1])
    return collected


def sha256_file(path, chunk_size=1024 * 1024):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(root):
    files = collect_files(root, FROZEN_PATHS)
    if not files:
        raise SystemExit("the frozen set is empty: nothing to hash")
    lines = []
    records = []
    for absolute, relative in files:
        digest = sha256_file(absolute)
        lines.append("%s  %s" % (digest, relative))
        records.append({"path": relative, "sha256": digest,
                        "bytes": os.path.getsize(absolute)})
    text = "\n".join(lines) + "\n"
    manifest_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return text, manifest_hash, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), help="the root of the frozen repository")
    parser.add_argument("--check", action="store_true",
                        help="verify the files against the stored manifest")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    text, manifest_hash, records = build(root)
    text_path = os.path.join(root, MANIFEST_TEXT)
    json_path = os.path.join(root, MANIFEST_JSON)

    if args.check:
        if not os.path.exists(text_path):
            print("BLOCKED: %s does not exist, so there is nothing to check against"
                  % MANIFEST_TEXT)
            return 2
        with open(text_path, "r", encoding="utf-8") as handle:
            stored = handle.read()
        if stored != text:
            stored_lines = stored.splitlines()
            new_lines = text.splitlines()
            changed = []
            for line in stored_lines:
                if line not in new_lines:
                    changed.append("changed or removed: %s" % line)
            for line in new_lines:
                if line not in stored_lines:
                    changed.append("added: %s" % line)
            print("FAILED: the frozen set does not match its manifest")
            for entry in changed[:40]:
                print("  " + entry)
            if len(changed) > 40:
                print("  ... and %d more" % (len(changed) - 40))
            return 1
        with open(json_path, "r", encoding="utf-8") as handle:
            stored_json = json.load(handle)
        if stored_json.get("manifest_sha256") != manifest_hash:
            print("FAILED: the manifest hash in %s does not match the file list"
                  % MANIFEST_JSON)
            return 1
        print("OK: %d files match, manifest hash %s" % (len(records), manifest_hash))
        return 0

    os.makedirs(os.path.dirname(text_path), exist_ok=True)
    with open(text_path, "w", encoding="utf-8") as handle:
        handle.write(text)
    payload = {
        "manifest_sha256": manifest_hash,
        "manifest_sha256_of": MANIFEST_TEXT,
        "file_count": len(records),
        "frozen_paths": FROZEN_PATHS,
        "hash_algorithm": "sha256",
        "files": records,
    }
    with open(json_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print("files hashed: %d" % len(records))
    print("manifest hash: %s" % manifest_hash)
    print("written: %s" % text_path)
    print("written: %s" % json_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
