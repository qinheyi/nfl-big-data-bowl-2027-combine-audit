#!/usr/bin/env python3
"""Freeze the output of the published run, as a second hash set and a second
commit (plan section 10, Step 4).

    python3 scripts/freeze_run.py

WHAT IT DOES, IN ORDER

1. **Verifies the pre-registration freeze.** The first hash set must still
   match its own manifest; a second freeze on top of a broken first freeze
   would be worthless.
2. **Runs the test suite.** The code in the first freeze must still pass.
3. **Hashes the run output set** -- the eight artifacts of plan section 6, the
   comparability report and the machine readable cell file -- into
   ``plan/manifest_run.sha256``, and writes the manifest hash and the file
   count into ``plan/manifest_run.json``.
4. **Writes ``plan/FREEZE_RUN.md``** with the timestamp in UTC, the manifest
   hash, the file count and the commit this freeze sits on. Like
   ``plan/FREEZE.md``, the file is written after the manifest is verified and
   is deliberately not part of any hashed set, so that recording the freeze
   cannot invalidate the manifest it records.
5. **Commits**, with the timestamp, the manifest hash and the file count in
   the commit message.

The run output set holds aggregate statistics only. The player level derived
records stay out of the repository: the competition data is CC BY-NC 4.0 and
the plan keeps that layer local.

This script does **not** push anything anywhere. Publishing is a separate,
deliberate step.
"""

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NFL_DIR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(NFL_DIR, "src"))

RUN_PATHS = ["reports/artifacts"]

MANIFEST_TEXT = "plan/manifest_run.sha256"
MANIFEST_JSON = "plan/manifest_run.json"
FREEZE_TEXT = "plan/FREEZE_RUN.md"

EXCLUDED_NAMES = {".DS_Store", "__pycache__", ".pytest_cache"}
EXCLUDED_SUFFIXES = (".pyc", ".pyo", ".swp")


def run(command, cwd=NFL_DIR, capture=True):
    result = subprocess.run(command, cwd=cwd, capture_output=capture, text=True)
    return result.returncode, (result.stdout or "") + (result.stderr or "")


def collect(root, paths):
    """Every file of the given paths, sorted by its path relative to the root."""
    found = []
    for path in paths:
        absolute = os.path.join(root, path)
        if os.path.isfile(absolute):
            found.append(path)
            continue
        for directory, dirnames, filenames in os.walk(absolute):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith("_"))
            for name in sorted(filenames):
                if name in EXCLUDED_NAMES or name.endswith(EXCLUDED_SUFFIXES):
                    continue
                relative = os.path.relpath(os.path.join(directory, name), root)
                found.append(relative)
    return sorted(found)


def sha256_file(path, chunk_size=1024 * 1024):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def compute(root):
    """Build the run manifest in memory: its text, its hash and the file list."""
    files = collect(root, RUN_PATHS)
    if not files:
        raise SystemExit("the run output set is empty: nothing to freeze")
    lines = []
    for relative in files:
        digest = sha256_file(os.path.join(root, relative))
        lines.append("%s  %s" % (digest, relative))
    text = "\n".join(lines) + "\n"
    manifest_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    payload = {
        "manifest_sha256": manifest_hash,
        "manifest_sha256_of": MANIFEST_TEXT,
        "file_count": len(files),
        "run_paths": RUN_PATHS,
        "files": files,
    }
    return text, manifest_hash, len(files), files, payload


def write_manifest(root, text, payload):
    """Write the manifest and its json beside the plan."""
    with open(os.path.join(root, MANIFEST_TEXT), "w", encoding="utf-8") as handle:
        handle.write(text)
    with open(os.path.join(root, MANIFEST_JSON), "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")


def verify_first_freeze():
    code, output = run([sys.executable, os.path.join(NFL_DIR, "src", "11_freeze_hash.py"),
                        "--root", NFL_DIR, "--check"])
    print(output.strip())
    return code == 0


def run_tests():
    code, output = run([sys.executable, "-m", "unittest", "discover",
                        "-s", os.path.join(NFL_DIR, "tests")])
    print(output.strip().splitlines()[-1] if output.strip() else "(no test output)")
    return code == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="verify and print, but write nothing and commit nothing")
    args = parser.parse_args()

    stamp = datetime.datetime.now(datetime.timezone.utc)
    utc_text = stamp.strftime("%Y-%m-%dT%H:%M:%SZ")
    local_text = stamp.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    print("run freeze timestamp: %s (%s)" % (utc_text, local_text))

    print("\n[1/4] verifying the pre-registration freeze")
    if not verify_first_freeze():
        print("BLOCKED: the pre-registration freeze does not match its manifest.")
        return 2

    print("\n[2/4] running the test suite")
    if not run_tests():
        print("BLOCKED: the test suite failed. Nothing was frozen.")
        return 2

    code, git_output = run(["git", "rev-parse", "--short", "HEAD"])
    base_commit = git_output.strip()
    print("base commit: %s" % base_commit)

    print("\n[3/4] writing the run manifest")
    text, manifest_hash, file_count, files, payload = compute(NFL_DIR)
    print("manifest hash: %s" % manifest_hash)
    print("files in the run output set: %d" % file_count)

    body = """# Freeze of the published run (rev. 4 final)

| item | value |
| --- | --- |
| **freeze timestamp (UTC)** | `{utc}` |
| **freeze timestamp (local)** | `{local}` |
| **manifest hash (SHA-256)** | `{manifest}` |
| **files in the run output set** | {count} |
| **the commit this freeze sits on** | `{base}` |

This is the **second** hash set of the project. The first one is the
pre-registration: `plan/manifest.sha256`, manifest hash
`{first}`, frozen at `{first_utc}` and committed as `{first_commit}`.

The plan (section 10, Step 4) asks for both: the method is fixed and published
before a single statistic is computed on a real athlete identity, and the
output of the run is then frozen again with its own timestamp, its own manifest
hash and its own commit. **Both commit hashes and both dates are cited in the
writeup.**

The run output set is:

{listing}

It holds aggregate statistics only -- the eight artifacts of plan section 6,
the comparability report and the machine readable cell file. The player level
derived records stay out of the repository: the competition data is CC BY-NC
4.0 and the rules forbid redistributing it.

The manifest is verified by:

```bash
python3 scripts/freeze_run.py --dry-run
```

Like `plan/FREEZE.md`, this file is written **after** the manifest is verified
and is deliberately not part of any hashed set, so that recording the freeze
cannot invalidate the manifest it records.
""".format(utc=utc_text, local=local_text, manifest=manifest_hash,
           count=file_count, base=base_commit,
           first="b22ad1da28e0dc14b09baf15923a4baa34ca4c174672679f8e10bd36e5ff8d3f",
           first_utc="2026-12-20T12:02:14Z", first_commit="76af85e",
           listing="\n".join("* `%s`" % name for name in files))

    freeze_path = os.path.join(NFL_DIR, FREEZE_TEXT)
    if args.dry_run:
        print("dry run: nothing written, nothing committed")
        print(body)
        return 0
    write_manifest(NFL_DIR, text, payload)
    with open(freeze_path, "w", encoding="utf-8") as handle:
        handle.write(body)
    print("written: %s" % freeze_path)

    print("\n[4/4] committing")
    message = ("Freeze the output of the published run (rev. 4 final)\n\n"
               "Freeze timestamp (UTC): {utc}\n"
               "Freeze timestamp (local): {local}\n"
               "Manifest hash (SHA-256): {manifest}\n"
               "Files in the run output set: {count}\n\n"
               "This is the second hash set of the project. The first one is the\n"
               "pre-registration (manifest hash\n"
               "b22ad1da28e0dc14b09baf15923a4baa34ca4c174672679f8e10bd36e5ff8d3f,\n"
               "frozen at 2026-12-20T12:02:14Z, commit 76af85e). The plan asks for\n"
               "both: the method is fixed and published before a statistic is computed on\n"
               "a real athlete identity, and the output of the run is frozen again with\n"
               "its own timestamp, its own manifest hash and its own commit. The\n"
               "writeup cites both commit hashes and both dates.\n\n"
               "The run output set holds aggregate statistics only. The player level\n"
               "derived records stay out of this repository: the competition data is\n"
               "CC BY-NC 4.0 and the rules forbid redistributing it.\n"
               ).format(utc=utc_text, local=local_text, manifest=manifest_hash,
                        count=file_count)
    message_path = "/tmp/nfl_run_freeze_commit_message.txt"
    with open(message_path, "w", encoding="utf-8") as handle:
        handle.write(message)
    code, output = run(["git", "add", "-A"])
    if code != 0:
        print(output.strip())
        return 2
    code, output = run(["git", "commit", "-F", message_path])
    if code != 0:
        print(output.strip())
        print("BLOCKED: the commit failed. The freeze file was written; the commit was not.")
        return 1
    code, output = run(["git", "log", "-1", "--format=%H%n%cI"])
    print(output.strip())
    print("\nThe run output is committed. Publishing it is a separate step and is not done here.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
