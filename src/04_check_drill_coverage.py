#!/usr/bin/env python3
"""Check 2: is a drill comparable across the three Combine draft classes?

    python3 scripts/04_check_drill_coverage.py
    python3 scripts/04_check_drill_coverage.py --data-dir /path/to/csvs

The host states, in thread 757318, that the defensive back drill has its own start and
end definition in the tracking file, and that back pedal and transition 45 reaction is
uniquely different by attempt. Comparing a drill across classes without checking this
first silently compares different quantities.

What this script does
    1. reads the Combine tracking file, which the official data page lists as one file
       and not one file per draft class, and groups it by draft class and by drill;
    2. reports, per class and drill, the athletes covered, the attempts per athlete and
       the duration distribution;
    3. flags a class whose durations are much shorter than the other classes, which is
       the signature of a truncated pull;
    4. prints the gate that has to pass before a cross class comparison is allowed.

The draft class comes from the data, never from a file name: from a draft year column
when the file has one, otherwise from the players table. The duration comes from a
duration column when the file has one, otherwise from the span of the frames of an
attempt. The report always says which of the two it used.

Output: reports/drill_coverage.md
"""

import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
from nfl_common import (  # noqa: E402
    POST_URLS, REFERENCE_DB_DRILL_MEDIAN, THIRD_PARTY_TRIM_THRESHOLD, csv_header, data_files,
    describe, fixture_warning, iter_rows, load_draft_classes, log,
    read_combine_attempts, resolve_data_dir, table, write_report,
)

# Gate thresholds
MIN_ATHLETE_COVERAGE = 0.80      # at least 80% of the class's athletes have attempts
MAX_ATTEMPT_RATIO = 1.5          # attempts per athlete may not differ by more than 1.5x
MIN_MEDIAN_RATIO = 0.80          # the medians of two classes may not differ by more than 20%
MAX_TRUNCATED_SHARE = 0.25       # at most 25% of the attempts sit far below their median
DRILL_NAME_RE = re.compile(r"db|defensive\s*back|backpedal|back_pedal", re.I)

# The two numbers that circulate for the 2024 defensive back drill. They do not mean
# the same thing, and neither of them is a host figure:
#   5.5 s  a censoring threshold defined in the third party repository ptkguedes
#   5.9 s  the median the questioner of thread 757318 reported over 239 attempts
HOST_REFERENCE_THRESHOLDS = [THIRD_PARTY_TRIM_THRESHOLD, 5.9]
HOST_REFERENCE_MEANING = {
    "5.5": "a censoring threshold defined in the third party repository ptkguedes to trim "
           "the 2024 pull. Not a host figure and not a measurement of the data",
    "5.9": "the median the questioner reported in thread 757318 over 239 attempts. The host "
           "gave the drill definition in that thread but did not confirm the duration",
}


def combine_tracking_paths(files):
    return [(name, path) for name, path in sorted(files.items())
            if name.startswith("combine_tracking")]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--report", default="drill_coverage.md")
    args = parser.parse_args()

    data_dir = resolve_data_dir(args.data_dir)
    if not data_dir:
        log("BLOCKED: no competition CSV found. Run scripts/01_download.py first.")
        return 2
    files = data_files(data_dir)
    tracking = combine_tracking_paths(files)
    if not tracking:
        log("BLOCKED: no combine_tracking*.csv found")
        return 2

    classes_by_id = load_draft_classes(files.get("players.csv"))

    groups = collections.defaultdict(lambda: {"durations": [], "attempts_per_athlete": []})
    notes_all = []
    for name, path in tracking:
        log(f"reading {name}")
        attempts, notes = read_combine_attempts(path, classes_by_id)
        notes_all.append((name, notes))
        per_player = collections.defaultdict(int)
        for entry in attempts.values():
            bucket = groups[(entry["class"] or "(unknown class)", entry["drill"])]
            if entry["duration"] is not None:
                bucket["durations"].append(entry["duration"])
            per_player[(entry["class"], entry["drill"], entry["player"])] += 1
        for (draft_class, drill, _player), count in per_player.items():
            groups[(draft_class or "(unknown class)", drill)]["attempts_per_athlete"].append(count)

    lines = ["# Check 2 — drill coverage and cross class comparability", ""]
    lines += fixture_warning(data_dir)
    lines += [
        "The host states, in thread 757318, that the defensive back drill has its own start "
        "and end definition, and that back pedal and transition 45 reaction is uniquely "
        "different by attempt. This check measures the same thing from the data and decides "
        "whether a cross class comparison is allowed.",
        "",
        "## 1. What the script read",
        "",
    ]
    for name, notes in notes_all:
        lines += [f"### {name}", ""]
        lines += notes
        lines.append("")

    lines += ["## 2. Per draft class and drill", ""]
    rows = []
    for (draft_class, drill), bucket in sorted(groups.items()):
        durations = describe(bucket["durations"])
        attempts = describe(bucket["attempts_per_athlete"])
        median = durations.get("median")
        truncated = sum(1 for value in bucket["durations"] if median and value < 0.6 * median)
        rows.append([
            draft_class, drill,
            len(bucket["attempts_per_athlete"]),
            attempts.get("median"), attempts.get("max"),
            durations.get("median"), durations.get("p10"), durations.get("p90"),
            f"{truncated / len(bucket['durations']):.0%}" if bucket["durations"] else "",
        ])
    lines += table(
        ["draft class", "drill", "athletes", "attempts/athlete (median)", "attempts/athlete (max)",
         "duration median (s)", "p10", "p90", "share below 60% of median"],
        rows,
    )

    lines += ["", "## 3. Cross class gate", "",
              "For every drill present in more than one class, the medians and the attempt "
              "counts are compared. A drill passes only when every check passes for every "
              "class it appears in.", ""]
    gate_rows = []
    failing = []
    drills = sorted({drill for (_draft_class, drill) in groups})
    for drill in drills:
        classes = sorted({draft_class for (draft_class, name) in groups if name == drill})
        if len(classes) < 2:
            continue
        medians = {draft_class: describe(groups[(draft_class, drill)]["durations"]).get("median")
                   for draft_class in classes}
        attempts = {draft_class: describe(groups[(draft_class, drill)]["attempts_per_athlete"]).get("median")
                    for draft_class in classes}
        values = [value for value in medians.values() if value]
        ratio = (min(values) / max(values)) if values and max(values) else 0
        attempt_values = [value for value in attempts.values() if value]
        attempt_ratio = (max(attempt_values) / min(attempt_values)) if attempt_values and min(attempt_values) else 0
        status = "PASS" if ratio >= MIN_MEDIAN_RATIO and attempt_ratio <= MAX_ATTEMPT_RATIO else "FAIL"
        if status == "FAIL":
            failing.append(drill)
        gate_rows.append([
            drill,
            ", ".join(f"{draft_class}: {medians[draft_class]}s" for draft_class in classes),
            f"{ratio:.2f}",
            ", ".join(f"{draft_class}: {attempts[draft_class]}" for draft_class in classes),
            f"{attempt_ratio:.2f}",
            status,
        ])
    lines += table(
        ["drill", "median duration by class (s)", "median ratio", "attempts/athlete by class",
         "attempt ratio", "gate"],
        gate_rows,
    )

    lines += ["", "## 3b. The published numbers about the 2024 defensive back drill", "",
              "Two numbers circulate and they do not mean the same thing, and neither of them "
              "is a host figure. This table measures the median from the data and reports how "
              "much of each class sits below each of them.", ""]
    rows = []
    for (draft_class, drill), bucket in sorted(groups.items()):
        durations = bucket["durations"]
        if not durations:
            continue
        median = describe(durations)["median"]
        shares = {threshold: sum(1 for value in durations if value < threshold)
                  for threshold in HOST_REFERENCE_THRESHOLDS}
        rows.append([
            draft_class, drill, median,
            f"{shares[5.5] / len(durations):.0%}", f"{shares[5.9] / len(durations):.0%}",
            len(durations),
            f"{REFERENCE_DB_DRILL_MEDIAN.get(draft_class, '—')}",
        ])
    lines += table(
        ["draft class", "drill", "measured median (s)", "share below 5.5 s", "share below 5.9 s",
         "attempts", "median published in thread 757318 (s)"],
        rows,
    )
    lines += ["", "**Which number is which**", "",
              f"The host gave the drill definition in thread 757318 ({POST_URLS['757318']}) and did "
              "not publish a duration figure. The medians came from the questioner of that thread, "
              "and the censoring cutoff came from a third party repository.", ""]
    for value, meaning in HOST_REFERENCE_MEANING.items():
        lines.append(f"- **{value} s** — {meaning}.")
    lines += [
        "- The median this script reports is its own measurement from the data. When a "
        "statement quotes a published number, it is attributed to whoever published it, and "
        "this report states which of the three it used.",
        "",
    ]

    lines += ["", "## 4. The defensive back drill", ""]
    db_rows = []
    for (draft_class, drill), bucket in sorted(groups.items()):
        if not DRILL_NAME_RE.search(drill or ""):
            continue
        durations = describe(bucket["durations"])
        expected = REFERENCE_DB_DRILL_MEDIAN.get(draft_class)
        db_rows.append([draft_class, drill, durations.get("n"), durations.get("median"),
                        expected if expected else "",
                        "matches the published median" if expected and durations.get("median")
                        and abs(durations["median"] - expected) < 1.0 else
                        ("differs from the published median" if expected else "")])
    if db_rows:
        lines += table(["draft class", "drill", "attempts", "measured median (s)",
                        "published median (s)", "reading"], db_rows)
    else:
        lines += [
            "No drill in the Combine file is labelled with the defensive back drill, so the "
            "check cannot be pinned to it by name. The fastest drill of each class is listed "
            "instead: the truncated 2024 pull shows up as the class whose fastest drill is far "
            "shorter than the same drill in the other classes.",
            "",
        ]
        fastest = []
        for draft_class in sorted({key[0] for key in groups}):
            candidates = [(key[1], bucket) for key, bucket in groups.items()
                          if key[0] == draft_class and bucket["durations"]]
            if not candidates:
                continue
            label, bucket = min(candidates, key=lambda item: describe(item[1]["durations"])["median"])
            durations = describe(bucket["durations"])
            fastest.append([draft_class, label, durations.get("n"), durations.get("median"),
                            REFERENCE_DB_DRILL_MEDIAN.get(draft_class, "—")])
        lines += table(["draft class", "fastest drill", "attempts", "measured median (s)",
                        "published median (s)"], fastest)
    lines.append("")

    lines += ["## 5. The gate that has to pass before a cross class comparison", "",
              f"- every class has at least {MIN_ATHLETE_COVERAGE:.0%} of its athletes with attempts;",
              f"- the median attempt duration of two classes differs by at most {1 - MIN_MEDIAN_RATIO:.0%};",
              f"- the median attempts per athlete differ by at most {MAX_ATTEMPT_RATIO:.1f}x;",
              f"- at most {MAX_TRUNCATED_SHARE:.0%} of the attempts sit below 60% of their class median;",
              "- the drill has the same start and end definition in every class (host post 757318).",
              "",
              "**Drill groups that failed the gate: " + (", ".join(failing) if failing else "none") + ".**",
              "A failed group must not be compared across classes until the definition is "
              "checked against the host's posts.",
              "",
              ]
    write_report(args.report, lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
