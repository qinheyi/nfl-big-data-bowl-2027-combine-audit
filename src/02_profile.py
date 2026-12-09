#!/usr/bin/env python3
"""Profile every competition file: fields, types, missing rates, keys and joinability.

    python3 scripts/02_profile.py
    python3 scripts/02_profile.py --sample-rows 50000

Output: reports/data_profile.md

Column statistics are computed over a bounded sample (default 200,000 rows) so the
2.2 GiB of tracking data does not have to be read end to end; the row count is
counted over the whole file. Distinct-value counts are exact for small files and
sampled for large ones, and the report says which it is.
"""

import argparse
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nfl_common import (  # noqa: E402
    EXPECTED_FILES, count_rows, csv_header, data_files, describe, expected_files_status,
    fixture_warning,
    infer_type, iter_rows, log, normalize_entity, resolve_data_dir, table,
    write_report,
)

# Columns that usually carry a key. The profiler reports what it finds instead of
# assuming these are the keys.
KEY_HINTS = ["id", "game_id", "play_id", "player_id", "nfl_id", "uid", "frame_id"]


def profile_file(path, sample_rows):
    """Per file: header, row count and per column statistics."""
    header = csv_header(path)
    total_rows, count_kind = count_rows(path)
    seen = {column: 0 for column in header}
    missing = {column: 0 for column in header}
    values = {column: [] for column in header}
    distinct = {column: set() for column in header}
    distinct_overflow = {column: False for column in header}
    numeric = {column: [] for column in header}

    sampled = 0
    for row in iter_rows(path, limit=sample_rows):
        sampled += 1
        for column in header:
            value = row.get(column)
            if value is None:
                missing[column] += 1
                continue
            seen[column] += 1
            if len(values[column]) < 5000:
                values[column].append(value)
            if len(distinct[column]) <= 20000:
                distinct[column].add(value)
            else:
                distinct_overflow[column] = True
            try:
                numeric[column].append(float(str(value).replace(",", "")))
            except (TypeError, ValueError):
                pass

    columns = []
    for column in header:
        present = seen[column]
        rate = (missing[column] / sampled) if sampled else 0.0
        distinct_count = "20000+" if distinct_overflow[column] else len(distinct[column])
        numeric_values = numeric[column]
        stats = describe(numeric_values) if len(numeric_values) == present and present > 0 else {}
        columns.append({
            "name": column,
            "type": infer_type(values[column]),
            "present": present,
            "missing_rate": rate,
            "distinct": distinct_count,
            "stats": stats,
            "samples": values[column][:3],
        })
    return {
        "file": os.path.basename(path),
        "header": header,
        "rows": total_rows,
        "count_kind": count_kind,
        "sampled": sampled,
        "columns": columns,
    }


def key_findings(profiles):
    """Primary key candidates and cross file join candidates."""
    all_columns = {}
    for profile in profiles:
        for column in profile["columns"]:
            all_columns.setdefault(column["name"], []).append(profile["file"])

    primaries = []
    for profile in profiles:
        for column in profile["columns"]:
            if column["missing_rate"] == 0 and column["distinct"] != "20000+":
                try:
                    unique = int(column["distinct"]) == profile["sampled"] and profile["sampled"] > 0
                except (TypeError, ValueError):
                    unique = False
                if unique:
                    primaries.append((profile["file"], column["name"]))

    joins = []
    for profile in profiles:
        for column in profile["columns"]:
            if column["name"] in all_columns and len(all_columns[column["name"]]) > 1:
                joins.append((profile["file"], column["name"], all_columns[column["name"]]))
    return primaries, joins


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--sample-rows", type=int, default=200000)
    parser.add_argument("--report", default="data_profile.md")
    args = parser.parse_args()

    data_dir = resolve_data_dir(args.data_dir)
    if not data_dir:
        log("BLOCKED: no competition CSV found.")
        log("  Run scripts/01_download.py first, or point NFL_DATA_DIR at the folder.")
        log("  For a pipeline dry run without the real data: NFL_DATA_DIR=fixtures")
        return 2

    files = data_files(data_dir)
    log(f"data folder: {data_dir}")
    log(f"files: {len(files)}")

    profiles = []
    for name, path in sorted(files.items()):
        log(f"profiling {name}")
        profiles.append(profile_file(path, args.sample_rows))

    primaries, joins = key_findings(profiles)

    lines = ["# Data profile — NFL Big Data Bowl 2027", ""]
    lines += fixture_warning(data_dir)
    lines += [
        f"- Folder: `{data_dir}`",
        f"- Column statistics over a sample of up to {args.sample_rows:,} rows per file; "
        "row counts cover the whole file.",
        "",
        "## 1. Files at a glance",
        "",
    ]
    lines += table(
        ["file", "rows", "row count method", "columns", "bytes"],
        [[profile["file"], f"{profile['rows']:,}", profile["count_kind"],
          len(profile["header"]), os.path.getsize(os.path.join(data_dir, profile["file"]))]
         for profile in profiles],
    )

    lines += ["", "## 2. Expected files", ""]
    lines += table(["file", "present"],
                   [[name, "yes" if ok else "NO"] for name, ok in expected_files_status(files)])

    for profile in profiles:
        lines += ["", f"## 3.{profiles.index(profile) + 1} `{profile['file']}`", ""]
        lines += [f"Rows: {profile['rows']:,} ({profile['count_kind']}). "
                  f"Profiled sample: {profile['sampled']:,} rows.", ""]
        lines += table(
            ["column", "type", "missing", "distinct", "min", "median", "max", "sample values"],
            [[column["name"], column["type"], f"{column['missing_rate']:.1%}", column["distinct"],
              column["stats"].get("min", ""), column["stats"].get("median", ""),
              column["stats"].get("max", ""),
              ", ".join(str(value)[:28] for value in column["samples"][:2])]
             for column in profile["columns"]],
        )

    lines += ["", "## 4. Primary key candidates", "",
              "A column with no missing value and as many distinct values as sampled rows.", ""]
    lines += table(["file", "column"], primaries) if primaries else ["(none found)"]

    lines += ["", "## 5. Join candidates (the same column name in more than one file)", "",
              "These are the columns a join can be built on. Check the alias report before "
              "trusting any of them.", ""]
    lines += table(["file", "column", "also in"], joins) if joins else ["(none found)"]

    write_report(args.report, lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
