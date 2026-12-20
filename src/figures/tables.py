"""The two markdown tables of the writeup (artifacts 1 and 8).

Both tables have **one row per drill**, so that a reader can act on a row
without reading the prose, and so that the number of rows of a table is the
number of drills the verdict table carries.

Every number is read from the machine readable output of the frozen Layer A
estimator; the thresholds and the rule names come from the frozen module
``layer_a.verdicts``.  Nothing is decided here.

Only the standard library is used.
"""

import os
import sys

_SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from nfl_common import table  # noqa: E402

from layer_a import verdicts  # noqa: E402

from figures import layer_b  # noqa: E402

#: What a club would have to ask for, per rule of the plan, section 5.2.
ACTIONS = {
    "protocol": "publish the window rule of this drill (start, end and phase)",
    "a": "release the tracking quality filter, or publish the coverage of every draft year",
    "b": "publish the attempt filter and the duration window: the release is cut at the top",
    "c": "publish the position class protocol: the measured quantity moved between the drafts",
    "shift": "publish the position class protocol: the measured quantity moved between the drafts",
    "variance": "publish the position class protocol: the spread of the measurement moved",
    "rank": "publish the position class protocol: the order of the athletes moved between the drafts",
    "attempts": "release more than one attempt per athlete, or publish the attempt count",
    "d": "treat the two repetitions of this drill as two different tasks",
}

#: The action of a drill that fired no rule.
NO_ACTION = "nothing to change: the drill is comparable as it is measured"


def _number(value, digits=3):
    """A number of the table, or n/a."""
    if value is None:
        return "n/a"
    return ("%%.%df" % digits) % value


def _percent(value):
    """A coverage value as a percentage, or n/a."""
    if value is None:
        return "n/a"
    return "%d%%" % int(round(100 * value))


def _triple(values, formatter):
    """The three draft years of a value in one cell."""
    return " / ".join(formatter(values.get(year)) for year in ("2023", "2024", "2025"))


def _cells_by_drill(cells):
    """The cells of the canonical file, grouped by drill."""
    grouped = {}
    for cell in cells:
        grouped.setdefault(cell.get("drill_name"), {})[cell.get("draft_year")] = cell
    return grouped


def _protocol_state(drill):
    """The protocol state of a drill, from the frozen drill lock file."""
    protocol = verdicts.PROTOCOL_BY_DRILL.get(drill)
    if protocol is None:
        return "not in the drill lock file"
    if protocol == "known":
        return "published by the host"
    return "not published by the host"


def _fired_rules(drill_entry):
    """The rules that fired for a drill, as a list."""
    text = drill_entry.get("verdict_rules") or ""
    if not text or text == "none":
        return []
    return [part.strip() for part in text.split(",") if part.strip()]


def _action(rules):
    """The action of a drill, from the rules that fired."""
    if not rules:
        return NO_ACTION
    actions = []
    for rule in rules:
        text = ACTIONS.get(rule)
        if text and text not in actions:
            actions.append(text)
    return "; ".join(actions) if actions else NO_ACTION


def _largest_class(context, drill):
    """The largest position class of a drill, over the three years."""
    sizes = (context.get("class_sizes") or {}).get(drill) or {}
    best = 0
    for year in sizes:
        for _name, count in sizes[year].items():
            best = max(best, count)
    return best


def _athletes_of_drill(context, drill):
    """The number of athletes of a drill, over the three years."""
    sizes = (context.get("class_sizes") or {}).get(drill) or {}
    total = 0
    for year in sizes:
        total += sum(sizes[year].values())
    return total


def _pooled_sd(context, drill):
    """The largest pooled standard deviation of a drill, in seconds."""
    best = None
    for pair in (context.get("pairs") or {}).get(drill, {}).values():
        for record in (pair.get("classes") or {}).values():
            value = record.get("pooled_sd_s")
            if value and (best is None or value > best):
                best = value
    return best


def comparability_table(context):
    """Artifact 1: the comparability verdict table, one row per drill."""
    grouped = _cells_by_drill(context["cells"])
    rows = []
    for entry in context["drills"]:
        drill = entry.get("drill_name")
        cells = grouped.get(drill, {})
        coverage = {year: cells[year].get("coverage") for year in cells}
        median = {year: cells[year].get("duration_median_s") for year in cells}
        iqr = {year: cells[year].get("duration_iqr_s") for year in cells}
        # the counts of a drill row pool the three years; the three draft
        # cohorts do not overlap, so the pooled athletes are the athletes of
        # the drill.
        attempts = sum((cells[year].get("n_attempts") or 0) for year in cells)
        athletes = sum((cells[year].get("n_athletes") or 0) for year in cells)
        classes = set()
        for year in cells:
            for name in (context.get("class_sizes") or {}).get(drill, {}).get(year, {}):
                classes.add(name)
        rows.append([
            drill,
            entry.get("verdict") or "n/a",
            entry.get("verdict_rules") or "none",
            attempts,
            athletes,
            len(classes),
            (attempts / float(athletes)) if athletes else None,
            _triple(coverage, _percent),
            _triple(median, lambda value: _number(value, 2)),
            _triple(iqr, lambda value: _number(value, 2)),
            _number(entry.get("class_mean_shift_sd"), 3),
            _number(entry.get("variance_ratio_log"), 3),
            _number(entry.get("rank_separation_r"), 3),
            _number(entry.get("detection_limit_sd"), 3),
        ])
    headers = [
        "drill",
        "verdict",
        "rules fired",
        "n_attempts",
        "n_athletes",
        "n_positions",
        "attempts/athlete",
        "coverage 2023/2024/2025",
        "duration median 2023/2024/2025 (s)",
        "duration IQR 2023/2024/2025 (s)",
        "class mean shift (SD)",
        "log variance ratio",
        "rank separation r",
        "detection floor (SD)",
    ]
    lines = []
    lines.append("# Artifact 1 — comparability verdict table (drill x year)")
    lines.append("")
    lines.append(
        "One row per drill; the columns that carry a year carry the three draft "
        "years in the order 2023 / 2024 / 2025. The counts, the coverage and the "
        "duration distribution are the numbers of the drill's cells, the three "
        "invariance statistics are the worst value over the position classes and "
        "the year pairs, and the verdict is the more severe of the three levels "
        "(red beats yellow beats green; one red year makes the drill red)."
    )
    lines.append("")
    lines.append(
        "* **Cohort**: every athlete of the Combine tracking file of the three "
        "drafts (%d athletes, %d attempts, %d drills). The game side is not part "
        "of this table."
        % (context.get("n_athletes", 0), context.get("counters", {}).get("attempts", 0),
           len(context.get("drills", [])))
    )
    lines.append(
        "* **Units**: coverage is the share of the eligible athletes of the year "
        "who did the drill; the durations are attempt durations in seconds on the "
        "player only basis (the span of the tracking frames of the attempt); the "
        "class mean shift is in pooled standard deviations of the athlete level "
        "metric; the detection floor is the smallest class mean shift the test "
        "can detect at 80% power at the sample sizes of the cell."
    )
    lines.append(
        "* **Rules** (plan section 5.2): `protocol` no written protocol of the "
        "host, `a` coverage of a year below 80% (yellow) or 50% (red) of the "
        "median of the other two years, `b` the duration distribution of a year "
        "cut at the top, `c` / `shift` / `variance` / `rank` the three "
        "inferential rules with the Holm-Bonferroni correction, `attempts` more "
        "than 40% of the athletes of a year with a single attempt, `d` one of the "
        "two drills the host named as not repetition-consistent."
    )
    lines.append("")
    lines += table(headers, rows)
    lines.append("")
    lines.append(
        "*Generated from the machine readable output of the Layer A estimator "
        "(`layer_a_cells.csv`), seed %d, %d bootstrap resamples. The numbers of "
        "this table are recomputed by the published run; this file is the "
        "stand-in of that run.*" % (context.get("seed", 0), context.get("n_bootstrap", 0))
    )
    lines.append("")
    return "\n".join(lines)


def protocol_checklist(context):
    """Artifact 8: the standardised protocol checklist, one row per drill."""
    rows = []
    for entry in context["drills"]:
        drill = entry.get("drill_name")
        rules = _fired_rules(entry)
        needed = layer_b.needed_class_size(_pooled_sd(context, drill))
        rows.append([
            drill,
            entry.get("verdict") or "n/a",
            _protocol_state(drill),
            entry.get("verdict_rules") or "none",
            _action(rules),
            needed if needed else "n/a",
            _largest_class(context, drill),
            _athletes_of_drill(context, drill),
        ])
    headers = [
        "drill",
        "verdict",
        "official written protocol",
        "rules fired",
        "what has to change to make it comparable",
        "athletes per position class and year needed (0.30 SD, 80% power)",
        "largest position class now",
        "athletes of the drill",
    ]
    lines = []
    lines.append("# Artifact 8 — standardised protocol checklist")
    lines.append("")
    lines.append(
        "One row per drill. The column that says what has to change is the "
        "actionable output of the audit: it names, per drill, the requirement a "
        "club would have to put to the Combine operator (or the release) to make "
        "the drill comparable across the three drafts. The row of a green drill "
        "says so in words."
    )
    lines.append("")
    lines.append(
        "* **Sample size column**: the smallest number of athletes per position "
        "class and per draft year for which the class mean test of the plan can "
        "detect a 0.30 SD shift at 80% power and the 5% level, computed from the "
        "measured standard deviation of the drill's cells with the detection "
        "floor of the plan. The floor is a multiple of the measured standard "
        "deviation, so the number is the same for every drill; it is the number "
        "a downstream question has to reach before the rules can see a 0.30 SD "
        "shift at all."
    )
    lines.append(
        "* **Verdict colours are never the only signal**: the verdict, the rule "
        "that fired and the action are written out in every row."
    )
    lines.append("")
    lines += table(headers, rows)
    lines.append("")
    counts = {verdicts.RED: 0, verdicts.YELLOW: 0, verdicts.GREEN: 0}
    for entry in context["drills"]:
        value = entry.get("verdict")
        if value in counts:
            counts[value] += 1
    lines.append(
        "*Verdicts of this run: **%d red**, **%d yellow**, **%d green** over %d "
        "drills.*" % (counts[verdicts.RED], counts[verdicts.YELLOW],
                      counts[verdicts.GREEN], len(context.get("drills", [])))
    )
    lines.append("")
    return "\n".join(lines)
