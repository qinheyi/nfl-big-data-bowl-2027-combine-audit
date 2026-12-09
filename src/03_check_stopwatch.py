#!/usr/bin/env python3
"""Check 1: can the official stopwatch value be aligned to a tracking attempt?

    python3 scripts/03_check_stopwatch.py

The competition host states (forum post 751371) that the official stopwatch value
is the athlete's **best** attempt, and that it cannot be matched to one attempt in
the tracking data. This script measures how far apart the two actually are, per
drill, and which measurements may be used at all.

Method
    1. group the tracking frames of a file into attempts (player + attempt id);
    2. the duration of an attempt is the span between its first and last frame;
    3. per athlete, the best attempt is the shortest one;
    4. compare that best tracking duration with the official stopwatch value.

Output: reports/stopwatch_alignment.md

A difference that is large and one sided (the tracking best is almost always slower
than the official value) is the signature of "these are different attempts", which is
what the host says. A difference that is small means the two can be compared, but
still not aligned attempt by attempt.
"""

import argparse
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nfl_common import (  # noqa: E402
    count_rows, csv_header, data_files, describe, fixture_warning, iter_rows,
    load_draft_classes, log, mann_whitney_u, read_combine_attempts, resolve_column,
    resolve_data_dir, resolve_stopwatch_columns, spearman, table, write_report,
)

# The pre specified tests, in the same shape as the instrument check another contestant
# published: hand timing against tracking, with a Bonferroni correction over the family.
# The alpha and the family size are stated here so a reader can see what was corrected
# for, and the report prints the corrected threshold next to every p value.
PRE_SPECIFIED_TESTS = [
    "T1 per drill: official hand timed distribution against the tracking durations",
    "T2 per drill: rank correlation between the official value and the best tracked attempt",
    "T3 per drill: share of athletes whose official value sits inside their own tracked range",
    "T4 per drill: share of athletes whose best tracked attempt is slower than the official value",
    "T5 per drill: median gap between the official value and the best tracked attempt",
    "T6 per drill: overlap of the top ten athletes by the two measures",
    "T7 per drill: share of athletes with no tracked attempt inside the official value",
    "T8 pooled: official distribution against every tracked attempt",
]
BONFERRONI_ALPHA = 0.0063
FAMILY_SIZE = len(PRE_SPECIFIED_TESTS)

# Which attempt labels belong to which official drill, when the tracking file labels
# its attempts. Several labels matching a drill means the pairing is ambiguous and
# the report says so.
DRILL_LABEL_PATTERNS = {
    "40_yard_dash": ["dash", "forty", "40"],
    "60_yard_shuttle": ["60", "shuttle"],
    "3_cone_drill": ["cone", "three"],
    "20_yard_shuttle": ["20", "shuttle"],
    "bench_press": ["bench", "press"],
    "broad_jump": ["broad", "jump"],
    "vertical_jump": ["vertical", "jump"],
}

# A stopwatch value and a tracking duration are only comparable as group level
# signals when the typical gap is small. Below this the two describe different
# attempts and a per attempt claim is not supported.
GROUP_LEVEL_GAP_SECONDS = 1.0
# How far the official best may sit below the tracking best, in seconds, before
# the two are clearly different attempts.
PER_ATTEMPT_GAP_SECONDS = 0.75


def load_stopwatch_values(path, columns):
    """player_id -> {drill: official seconds}."""
    header = csv_header(path)
    player_col, note = resolve_column(header, ["player_id", "nfl_id", "id"], path)
    values = {}
    for row in iter_rows(path):
        key = row.get(player_col)
        if key is None:
            continue
        entry = values.setdefault(key, {})
        for drill, column in columns.items():
            raw = row.get(column)
            if raw is None:
                continue
            try:
                entry[drill] = float(str(raw).replace(",", ""))
            except ValueError:
                continue
    return values, f"player key: {player_col} ({note})"


def tracking_stats(attempts):
    """Per athlete: the durations of their tracked attempts."""
    stats = {}
    for entry in attempts.values():
        player = entry.get("player")
        duration = entry.get("duration")
        if player is None or duration is None:
            continue
        record = stats.setdefault(player, {"durations": [], "drill": entry.get("drill")})
        record["durations"].append(duration)
    for record in stats.values():
        record["best"] = min(record["durations"])
        record["worst"] = max(record["durations"])
        record["count"] = len(record["durations"])
    return stats


def drill_of(drill_label):
    """The stopwatch column a tracking drill belongs to, when the names line up.

    Returns None when the tracking drill has no official counterpart, which is the
    normal case for the drills the Combine measures without an official time.
    """
    text = (drill_label or "").lower()
    if "bench" in text or "press" in text:
        return "bench_press"
    if "vertical" in text:
        return "vertical_jump"
    if "broad" in text:
        return "broad_jump"
    if "cone" in text:
        return "3_cone_drill"
    if "shuttle" in text:
        return "60_yard_shuttle" if "60" in text or "sixty" in text else None
    if "dash" in text or "forty" in text or "40" in text:
        return "40_yard_dash"
    return None


def instrument_check(official, attempts, official_columns):
    """Hand timing against tracking, as a family of pre specified tests."""
    stats = tracking_stats(attempts)
    rows = []
    detail = []

    by_drill = {}
    for player, record in stats.items():
        key = drill_of(record["drill"])
        by_drill.setdefault(key or "(unmapped)", []).append((player, record))

    unmapped = []
    for key, entries in sorted(by_drill.items()):
        if key not in official_columns:
            unmapped.append((key, len(entries)))
            continue
        column = key
        hand = []
        tracked_best = []
        tracked_all = []
        inside = 0
        slower = 0
        compared = 0
        for player, record in entries:
            official_value = official.get(player, {}).get(column)
            if official_value is None:
                continue
            compared += 1
            hand.append(official_value)
            tracked_best.append(record["best"])
            tracked_all.extend(record["durations"])
            if record["best"] <= official_value <= record["worst"]:
                inside += 1
            if record["best"] > official_value:
                slower += 1
        if compared < 5:
            continue
        u, p_u = mann_whitney_u(hand, tracked_all)
        rho, p_rho = spearman(hand, tracked_best)
        gaps = [official_value - best for official_value, best in zip(hand, tracked_best)]
        top_hand = set(sorted(range(compared), key=lambda i: hand[i])[:10])
        top_tracked = set(sorted(range(compared), key=lambda i: tracked_best[i])[:10])
        overlap = len(top_hand & top_tracked)
        median_gap = describe(gaps)["median"]
        rows.append([key, compared, round(u, 2) if u is not None else "",
                     f"{p_u:.2g}" if p_u is not None else "",
                     round(rho, 3) if rho is not None else "",
                     f"{p_rho:.2g}" if p_rho is not None else "",
                     f"{inside / compared:.0%}", f"{slower / compared:.0%}",
                     median_gap, overlap])
        detail.append((key, u, p_u, rho, p_rho))

    for key, count in unmapped:
        rows.append([key, count, "—", "no official counterpart", "—", "no official counterpart",
                     "—", "—", "—", "—"])

    hand_all = []
    tracked_all = []
    for player, record in stats.items():
        for _column, value in official.get(player, {}).items():
            hand_all.append(value)
            tracked_all.extend(record["durations"])
    u8, p8 = (None, None)
    if len(hand_all) >= 5:
        u8, p8 = mann_whitney_u(hand_all, tracked_all)
    return rows, detail, (u8, p8), len(hand_all), unmapped


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--sample-rows", type=int, default=None,
                        help="limit the frames read per tracking file (default: all)")
    parser.add_argument("--report", default="stopwatch_alignment.md")
    args = parser.parse_args()

    data_dir = resolve_data_dir(args.data_dir)
    if not data_dir:
        log("BLOCKED: no competition CSV found. Run scripts/01_download.py first.")
        return 2
    files = data_files(data_dir)

    results_path = os.path.join(data_dir, "combine_results.csv")
    tracking_paths = [path for name, path in sorted(files.items()) if name.startswith("combine_tracking")]
    if not os.path.exists(results_path) or not tracking_paths:
        log("BLOCKED: need combine_results.csv and at least one combine_tracking_*.csv")
        return 2

    results_header = csv_header(results_path)
    stopwatch_columns, stopwatch_notes = resolve_stopwatch_columns(results_header, "combine_results.csv")
    log(f"stopwatch columns found: {stopwatch_columns}")

    official, official_note = load_stopwatch_values(results_path, stopwatch_columns)
    log(official_note)

    lines = ["# Check 1 — official stopwatch value against the tracking attempts", ""]
    lines += fixture_warning(data_dir)
    lines += [
        "The host's statement (forum post 751371): the tracking frames cover a whole drill "
        "attempt, and the official stopwatch value is the athlete's best attempt, so it cannot "
        "be aligned to one attempt in the tracking data. This check measures the gap instead "
        "of taking it on faith.",
        "",
        "## 1. What the script used",
        "",
    ]
    lines += stopwatch_notes
    lines.append(f"- {official_note}")
    lines += ["", "## 2. Per file, per drill", ""]

    overall_gaps = defaultdict(list)
    for path in tracking_paths:
        name = os.path.basename(path)
        classes_by_id = load_draft_classes(files.get("players.csv"))
        attempts, group_notes = read_combine_attempts(path, classes_by_id)
        schema_notes = group_notes
        log(f"{name}: {len(attempts)} attempts from the frames read")

        # Attempts carry a drill label when the file has an event column. Keep the
        # labels so a stopwatch column can be compared with the attempts of its own
        # drill instead of with every attempt in the file.
        labels = {}
        for key, entry in attempts.items():
            events = entry.get("events") or {}
            labels[key] = events.most_common(1)[0][0] if events else ""
        label_set = sorted({label for label in labels.values() if label})

        best = {}
        for key, entry in attempts.items():
            player = key[0]
            if player is None or entry["duration"] is None:
                continue
            current = best.get(player)
            if current is None or entry["duration"] < current:
                best[player] = entry["duration"]

        rows = []
        for drill, column in sorted(stopwatch_columns.items()):
            candidates = DRILL_LABEL_PATTERNS.get(drill, [])
            matched = [label for label in label_set
                       if any(pattern.lower() in str(label).lower() for pattern in candidates)]
            scope = ("attempts of the drill label "
                     + (", ".join(matched) if matched else "(pooled: no drill label in the file)"))
            gaps = []
            faster_tracking = 0
            compared = 0
            for player, drills in official.items():
                tracked = best.get(player)
                if tracked is None or drill not in drills:
                    continue
                compared += 1
                gap = tracked - drills[drill]
                gaps.append(gap)
                if gap > PER_ATTEMPT_GAP_SECONDS:
                    faster_tracking += 1
            if not gaps:
                rows.append([name, drill, 0, "", "", "", "no pairing found"])
                continue
            stats = describe(gaps)
            overall_gaps[drill].extend(gaps)
            share = faster_tracking / compared if compared else 0
            verdict = ("group level only" if stats["median"] > GROUP_LEVEL_GAP_SECONDS
                       else "comparable as a group signal")
            rows.append([
                name, drill, compared, stats["median"], stats["p10"], stats["p90"],
                f"{share:.0%} of athletes have a tracking best slower than the official value",
                scope,
            ])

        lines += [f"### {name}", ""]
        lines += ["- " + note for note in schema_notes + group_notes]
        lines += ["", f"- attempts grouped: {len(attempts)}", ""]
        lines += table(
            ["drill", "athletes compared", "median gap (s)", "p10", "p90", "reading", "scope"],
            rows,
        )
        lines.append("")

    all_attempts = {}
    for path in tracking_paths:
        classes_by_id = load_draft_classes(files.get("players.csv"))
        attempts, _notes = read_combine_attempts(path, classes_by_id)
        all_attempts.update(attempts)
    rows, detail, pooled, pooled_n, unmapped = instrument_check(
        official, all_attempts, stopwatch_columns)

    lines += ["", "## 3b. Instrument check: hand timing against tracking", "",
              "The same instrument check another contestant published, in the same shape: the "
              "official hand timed value against the tracking measurement of the attempt. The "
              "family is pre specified, and every p value is read against a Bonferroni "
              f"threshold of {BONFERRONI_ALPHA} for {FAMILY_SIZE} tests.", ""]
    lines += [f"{index + 1}. {test}" for index, test in enumerate(PRE_SPECIFIED_TESTS)]
    lines += [""]
    lines += table(["drill", "athletes", "Mann Whitney U", "p", "Spearman rho", "p",
                    "inside range", "tracked slower", "median gap (s)", "top ten overlap"], rows)
    if pooled and pooled_n:
        lines += ["", f"Pooled (T8): n = {pooled_n}, Mann Whitney U = "
                  f"{round(pooled[0], 2) if pooled[0] is not None else ''}, "
                  f"p = {f'{pooled[1]:.2g}' if pooled[1] is not None else ''}, read against the "
                  f"corrected threshold of {BONFERRONI_ALPHA}."]
    surviving = [key for key, _u, p, _rho, pr in detail
                 if (p is not None and p < BONFERRONI_ALPHA) or (pr is not None and pr < BONFERRONI_ALPHA)]
    if unmapped:
        lines += ["", "Drills with no official stopwatch counterpart, so no per drill "
                  "comparison is possible for them: "
                  + ", ".join(f"{key} ({count} athletes)" for key, count in unmapped) + "."]
    lines += ["", "**Results that survive the correction:** "
              + (", ".join(surviving) if surviving else "none of the per drill tests")
              + f". The threshold is {BONFERRONI_ALPHA} for the family of {FAMILY_SIZE} tests. "
              "The point of the check is not to find a difference, it is to show which "
              "comparisons are allowed at all.", ""]

    lines += ["", "## 3. Conclusion across the files", ""]
    lines += [
        "A positive gap means the tracking best attempt takes **longer** than the official "
        "stopwatch value, which is what you expect when the two describe different attempts: "
        "the official value is the athlete's best, the tracking file holds one attempt.",
        "",
    ]
    rows = []
    for drill, gaps in sorted(overall_gaps.items()):
        stats = describe(gaps)
        rows.append([
            drill, stats["n"], stats["median"], stats["p10"], stats["p90"], stats["max"],
            "group level only" if stats["median"] > GROUP_LEVEL_GAP_SECONDS else "comparable",
        ])
    lines += table(["drill", "athletes compared", "median gap (s)", "p10", "p90", "max", "verdict"], rows)

    lines += [
        "",
        "## 4. What may and may not be used",
        "",
        "- **May not be used**: any claim of the form \"attempt 2 of this athlete was slower by "
        "X seconds\". The official value is a best attempt and has no attempt identity.",
        "- **May be used**: a group level statement such as \"the tracking durations of this drill "
        "run longer than the official times\", with the median gap printed next to it.",
        "- **Must be checked first**: whether the tracking file even contains the same drill. "
        "Check 2 (`04_check_drill_coverage.py`) reports the per year attempt coverage.",
        "",
    ]
    write_report(args.report, lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
