#!/usr/bin/env python3
"""The verdict comparison between two runs of the Layer A pipeline.

    python3 nfl/audits/compare_runs.py OLD_DIR NEW_DIR

Prints the table that goes into the CHANGELOG: for every drill of the 56, the
verdict before and after, the rules that fired before and after, and the
statistics that the rules read.  The comparison is what the CHANGELOG needs to
show that no threshold was moved and that every change of verdict has a name.
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def read(directory):
    path = os.path.join(directory, "layer_a_cells.csv")
    by_drill = {}
    with open(path, encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            by_drill.setdefault(row["drill_name"], row)
    return by_drill


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    old = read(argv[1])
    new = read(argv[2])
    names = sorted(set(old) | set(new))

    print("%-46s %-8s %-8s %-6s %s" % (
        "drill", "before", "after", "change", "rules before -> after"))
    print("-" * 150)
    changed = []
    for name in names:
        before = old.get(name, {})
        after = new.get(name, {})
        verdict_before = before.get("verdict", "?")
        verdict_after = after.get("verdict", "?")
        rules_before = before.get("verdict_rules", "")
        rules_after = after.get("verdict_rules", "")
        mark = "" if verdict_before == verdict_after else "CHANGED"
        if mark:
            changed.append((name, verdict_before, verdict_after, rules_before, rules_after))
        print("%-46s %-8s %-8s %-6s %s -> %s" % (
            name, verdict_before, verdict_after, mark, rules_before, rules_after))

    print()
    print("%d drills, %d verdicts changed" % (len(names), len(changed)))
    print()
    print("the changed drills")
    print("%-46s %-8s %-8s %s" % ("drill", "before", "after", "rules before -> after"))
    for name, verdict_before, verdict_after, rules_before, rules_after in changed:
        print("%-46s %-8s %-8s %s -> %s" % (
            name, verdict_before, verdict_after, rules_before, rules_after))

    print()
    print("the statistics the rules read, for the changed drills")
    for name, _b, _a, _rb, _ra in changed:
        before = old.get(name, {})
        after = new.get(name, {})
        for key in (
            "class_mean_shift_sd", "class_mean_shift_p_value",
            "variance_ratio_log", "variance_ratio_p_value",
            "rank_separation_r", "rank_separation_p_value",
            "holm_class_mean_shift_reject", "holm_variance_ratio_reject",
            "holm_rank_separation_reject", "holm_family_size",
            "censoring_p95_flag", "changepoint_flag", "changepoint_gap_ratio",
            "changepoint_mass_above",
        ):
            print("   %-46s %-30s %-14s -> %s" % (
                name, key, before.get(key, ""), after.get(key, "")))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
