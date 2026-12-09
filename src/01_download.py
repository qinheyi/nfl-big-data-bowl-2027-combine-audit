#!/usr/bin/env python3
"""Download the NFL Big Data Bowl 2027 data and organise it locally.

    python3 scripts/01_download.py              # precheck, download, inventory
    python3 scripts/01_download.py --verify     # only re-check the files on disk
    python3 scripts/01_download.py --force      # re-download even if files exist

What it does
    1. checks that there is enough free disk before anything is fetched;
    2. checks that a Kaggle client and credentials are present, and says exactly
       what is missing when they are not;
    3. downloads with the Kaggle CLI into data/raw, resuming by keeping the files
       that are already complete and only fetching what is missing;
    4. unzips an archive if that is what the competition serves;
    5. records every file with its size and SHA-256 into data/manifest.json and
       reports/download_manifest.md.

Licence: the competition data is CC BY-NC 4.0. It stays on this machine. The
derived tables under data/derived/ are work on that data and must not be published
either.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nfl_common import (  # noqa: E402
    COMPETITION, DATA_DIR, DERIVED_DIR, EXPECTED_FILES, NFL_DIR, RAW_DIR,
    expected_files_status,
    REPORT_DIR, data_files, disk_free_bytes, ensure_dirs, human_bytes,
    kaggle_available, log, sha256_file, write_report,
)

# The project venv carries the Kaggle CLI, so the system Python does not need it.
VENV_KAGGLE = os.path.join(NFL_DIR, ".venv", "bin", "kaggle")
CREDENTIAL_PATHS = [
    os.path.expanduser("~/.kaggle/kaggle.json"),
    os.path.join(NFL_DIR, "kaggle.json"),
]


def kaggle_binary():
    """The Kaggle CLI to call: the project venv first, then the system one."""
    if os.path.exists(VENV_KAGGLE):
        return VENV_KAGGLE
    return shutil.which("kaggle")


def credential_path():
    for path in CREDENTIAL_PATHS:
        if os.path.exists(path):
            return path
    return None

TOTAL_EXPECTED_BYTES = 2.2 * 1024 ** 3  # about 2.2 GiB, from the competition data page


def precheck(require_bytes):
    """Disk space and credential check. Returns True when the download may start."""
    ensure_dirs()
    free = disk_free_bytes(RAW_DIR)
    needed = require_bytes
    log(f"disk free at {RAW_DIR}: {human_bytes(free)}")
    log(f"space required:        {human_bytes(needed)}")
    if free < needed:
        log(f"BLOCKED: not enough free space, short by {human_bytes(needed - free)}")
        return False

    binary = kaggle_binary()
    credentials = credential_path()
    if binary is None:
        log("BLOCKED: no Kaggle CLI. The project venv should carry it at")
        log(f"  {VENV_KAGGLE}")
        log("  otherwise: pip install kaggle")
        return False
    if credentials is None:
        log("BLOCKED: no Kaggle credentials. Put the token at one of:")
        for path in CREDENTIAL_PATHS:
            log(f"  - {path}")
        log('  content: {"username": "<your kaggle user>", "key": "<your kaggle api key>"}')
        log("  the key comes from https://www.kaggle.com/settings/account")
        log("  then: chmod 600 <that file>")
        return False
    log(f"Kaggle CLI:  {binary}")
    log(f"credentials: {credentials}")
    os.environ["KAGGLE_CONFIG_DIR"] = os.path.dirname(credentials)
    return True


def download(destination, force=False):
    """Fetch the competition files. Returns True on success."""
    os.makedirs(destination, exist_ok=True)
    present = data_files(destination)
    if present and not force:
        log(f"{len(present)} file(s) already in {destination}, keeping them (use --force to re-download)")
    command = [kaggle_binary(), "competitions", "download", "-c", COMPETITION, "-p", destination]
    if force:
        command.append("--force")
    log("running: " + " ".join(command))
    result = subprocess.run(command)
    if result.returncode != 0:
        log(f"BLOCKED: the Kaggle download failed with exit code {result.returncode}")
        return False
    return True


def extract_archives(destination):
    """Unpack any zip the competition served."""
    for name in sorted(os.listdir(destination)):
        if not name.lower().endswith(".zip"):
            continue
        path = os.path.join(destination, name)
        log(f"extracting {name}")
        with zipfile.ZipFile(path) as archive:
            archive.extractall(destination)
        os.remove(path)


def inventory(destination):
    """Size and checksum of every file, plus the licence notice."""
    files = data_files(destination)
    records = []
    for name, path in sorted(files.items()):
        size = os.path.getsize(path)
        log(f"hashing {name} ({human_bytes(size)})")
        records.append({
            "file": name,
            "bytes": size,
            "sha256": sha256_file(path),
            "rows_are_in": "n/a",
        })
    missing = [name for name, ok in expected_files_status(files) if not ok]
    manifest = {
        "competition": COMPETITION,
        "licence": "CC BY-NC 4.0 - derived tables must not be published",
        "data_dir": destination,
        "total_bytes": sum(record["bytes"] for record in records),
        "files": records,
        "expected_files": EXPECTED_FILES,
        "missing_files": missing,
        "checksum_algorithm": "sha256",
    }
    path = os.path.join(DATA_DIR, "manifest.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)

    lines = [
        "# Download manifest — NFL Big Data Bowl 2027",
        "",
        f"- Competition: `{COMPETITION}`",
        f"- Folder: `{destination}`",
        f"- Total: {human_bytes(manifest['total_bytes'])} in {len(records)} files",
        "- Licence: **CC BY-NC 4.0**. The files and every derived table stay on this "
        "machine; nothing derived from them may be uploaded to a public repository.",
        "",
    ]
    if missing:
        lines.append(f"> {len(missing)} expected file(s) are missing: {', '.join(missing)}")
        lines.append("")
    lines.append("| file | size | sha256 |")
    lines.append("| --- | --- | --- |")
    for record in records:
        lines.append(f"| {record['file']} | {human_bytes(record['bytes'])} | `{record['sha256'][:16]}…` |")
    write_report("download_manifest.md", lines)
    log(f"manifest written: {path}")
    return manifest


def verify(destination):
    """Re-hash what is on disk and compare with the stored manifest."""
    path = os.path.join(DATA_DIR, "manifest.json")
    if not os.path.exists(path):
        log("no manifest yet, nothing to verify")
        return False
    with open(path, "r", encoding="utf-8") as handle:
        manifest = json.load(handle)
    known = {record["file"]: record for record in manifest["files"]}
    ok = True
    for name, file_path in sorted(data_files(destination).items()):
        if name not in known:
            log(f"  {name}: not in the manifest")
            ok = False
            continue
        digest = sha256_file(file_path)
        same = digest == known[name]["sha256"]
        log(f"  {name}: {'ok' if same else 'CHANGED'}")
        ok = ok and same
    return ok


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", default=RAW_DIR, help="where the CSVs go")
    parser.add_argument("--require-gib", type=float, default=3.0,
                        help="free disk space required in GiB (default 3.0, about 2.2 GiB of data plus margin)")
    parser.add_argument("--force", action="store_true", help="re-download even if the files exist")
    parser.add_argument("--verify", action="store_true", help="only verify the checksums on disk")
    args = parser.parse_args()

    ensure_dirs()
    destination = os.path.abspath(args.dest)

    if args.verify:
        return 0 if verify(destination) else 1

    if not precheck(args.require_gib * 1024 ** 3):
        log("")
        log("Nothing was downloaded. The scripts below are ready to run once the data is here:")
        log("  python3 scripts/02_profile.py")
        log("  python3 scripts/03_check_stopwatch.py")
        log("  python3 scripts/04_check_drill_coverage.py")
        log("  python3 scripts/05_check_entity_aliases.py")
        log("  python3 scripts/06_build_data_dictionary.py")
        return 2

    if not download(destination, force=args.force):
        return 2
    extract_archives(destination)
    inventory(destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
