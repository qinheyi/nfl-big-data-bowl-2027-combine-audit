#!/usr/bin/env python3
"""Make the pre-registration freeze: verify, stamp, commit.

    python3 src/13_freeze.py --layer A

WHAT IT DOES, IN ORDER

1. **Verifies the frozen set.** It recomputes every file hash in
   ``plan/manifest.sha256`` and refuses to continue if anything differs. A freeze
   of a set that does not match its own manifest is not a freeze.
2. **Runs the test suite.** The freeze is only meaningful if the code in the set
   is the code that passes its own tests.
3. **Writes ``plan/FREEZE.md``** with the freeze timestamp in UTC, the manifest
   hash, the file count, and the commit the freeze sits on. The file is written
   **after** the manifest is verified and is deliberately **not** part of the
   hashed set, so adding it cannot invalidate the manifest it records.
4. **Commits**, with the timestamp, the manifest hash and the file count in the
   commit message, so the commit itself carries the evidence even if the file is
   never opened.

WHY A SCRIPT AND NOT A HAND-WRITTEN COMMIT

The timestamp is the whole point of the freeze, and a hand-typed timestamp is
the easiest thing in the project to get wrong: the wrong time zone, the wrong
day, or a timestamp that disagrees with the commit's own date. This script takes
the clock from the machine, writes it in UTC, and puts the same string in the
file and in the commit message.

This script does **not** push anything anywhere. Publishing the freeze is a
separate, deliberate step.
"""

import argparse
import datetime
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NFL_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def run(command, cwd=NFL_DIR, capture=True):
    result = subprocess.run(command, cwd=cwd, capture_output=capture, text=True)
    return result.returncode, (result.stdout or "") + (result.stderr or "")


def verify_manifest():
    """Recompute the manifest and compare it with the stored one."""
    code, output = run([sys.executable, os.path.join(HERE, "11_freeze_hash.py"),
                        "--root", NFL_DIR, "--check"])
    if code != 0:
        print(output.strip())
        print("BLOCKED: the frozen set does not match its manifest. "
              "Nothing was frozen.")
        return None
    print(output.strip())
    return output


def run_tests():
    """The tests have to pass before the set is worth freezing."""
    code, output = run([sys.executable, "-m", "unittest", "discover",
                        "-s", os.path.join(NFL_DIR, "tests")])
    print(output.strip().splitlines()[-1] if output.strip() else "(no test output)")
    if code != 0:
        print(output.strip())
        print("BLOCKED: the test suite failed. Nothing was frozen.")
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layer", default="A", help="which freeze this is (A, or rev. 4)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify and print, but write nothing and commit nothing")
    args = parser.parse_args()

    stamp = datetime.datetime.now(datetime.timezone.utc)
    utc_text = stamp.strftime("%Y-%m-%dT%H:%M:%SZ")
    local_text = stamp.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")

    print("freeze timestamp: %s (%s)" % (utc_text, local_text))

    print("\n[1/4] verifying the frozen set")
    if verify_manifest() is None:
        return 2

    print("\n[2/4] running the test suite")
    if not run_tests():
        return 2

    code, git_output = run(["git", "rev-parse", "--short", "HEAD"])
    base_commit = git_output.strip()
    print("base commit: %s" % base_commit)

    # The manifest hash and the file count are read from the manifest itself.
    # Reading them back out of the verification output would be fragile: that
    # output carries a commit hash too, and the two are not the same thing.
    import json
    manifest_json = os.path.join(NFL_DIR, "plan", "manifest.json")
    manifest_hash = ""
    file_count = ""
    if os.path.exists(manifest_json):
        with open(manifest_json, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
        manifest_hash = payload.get("manifest_sha256", "")
        file_count = str(payload.get("file_count", ""))

    print("\n[3/4] writing plan/FREEZE.md")
    body = """# Freeze {layer}

| item | value |
| --- | --- |
| **freeze timestamp (UTC)** | `{utc}` |
| **freeze timestamp (local)** | `{local}` |
| **manifest hash (SHA-256)** | `{manifest}` |
| **files in the frozen set** | {count} |
| **the commit this freeze sits on** | `{base}` |

The manifest hash is the SHA-256 of `plan/manifest.sha256`, which lists the
SHA-256 of every file of the frozen set, sorted by path. It is verified by:

```bash
python3 src/11_freeze_hash.py --root . --check
```

The frozen set is the plan, the locked parameters, the code, the tests, the
environment note and the change log. **The competition data is not in it and is
not in this repository**: the data is CC BY-NC 4.0 and the rules forbid
redistributing it. Every published number is rebuilt from the official CSVs by
the code in this set.

This file is written **after** the manifest is verified and is deliberately not
part of the hashed set, so that recording the freeze cannot invalidate the
manifest it records.

## What was frozen, and what was not

- **Frozen:** the hypotheses and their explicit nulls, the drill list and its
  order, every threshold and the seed, the operational definitions of the
  statistics, the code that computes them, and the test suite.
- **Not frozen:** the results. The frozen set fixes the method; it contains no
  reported number. The estimator refuses to run on real athlete identities
  without an explicit confirmation flag, which is what keeps the plan's ordering
  (§10 Step 4) — and the one time that gate was opened is recorded rather than
  hidden: see `CHANGELOG.md`, 2026-12-12, "a deviation", and the writeup's
  Limitations.
- **Not in this repository:** the competition data, and the player-level derived
  table that is work on it.
""".format(layer=args.layer, utc=utc_text, local=local_text,
           manifest=manifest_hash, count=file_count, base=base_commit)
    freeze_path = os.path.join(NFL_DIR, "plan", "FREEZE.md")
    if args.dry_run:
        print("dry run: nothing written, nothing committed")
        print(body)
        return 0
    with open(freeze_path, "w", encoding="utf-8") as handle:
        handle.write(body)
    print("written: %s" % freeze_path)

    print("\n[4/4] committing")
    message = ("Freeze {layer} of the analysis plan\n\n"
               "Freeze timestamp (UTC): {utc}\n"
               "Freeze timestamp (local): {local}\n"
               "Manifest hash (SHA-256): {manifest}\n"
               "Files in the frozen set: {count}\n\n"
               "The analysis plan, the locked parameters, the drill list, the code and\n"
               "the test suite are frozen at this timestamp. This freeze fixes the\n"
               "method; it contains no reported number. The competition data is not\n"
               "part of this repository: it is CC BY-NC 4.0 and the rules forbid\n"
               "redistributing it, so every published number is rebuilt from the official\n"
               "CSVs by the code in this set.\n\n"
               "One deviation from the plan's ordering is recorded rather than hidden:\n"
               "during the engine audit the frozen estimator was run on real athlete\n"
               "identities, before the freeze was public. See CHANGELOG.md and the\n"
               "writeup's Limitations.\n\n"
               "Verify with: python3 src/11_freeze_hash.py --root . --check\n"
               ).format(layer=args.layer, utc=utc_text, local=local_text,
                        manifest=manifest_hash, count=file_count)
    message_path = "/tmp/nfl_freeze_commit_message.txt"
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
    print("\nThe freeze is committed. Publishing it is a separate step and is not done here.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
