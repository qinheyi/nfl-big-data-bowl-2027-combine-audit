#!/usr/bin/env python3
"""The oracle and shortcut cases of the Layer A verdict rules (section 5.2).

The plan freezes ten verdict conditions: four RED and six YELLOW.  This file
builds, for every one of them, a case whose answer is known in advance.

**Two states of this harness.** It was written against the frozen engine
(`1d3b573`, manifest `5f795cfa...ef4d7e1`), where **45 of the 50 cases passed
and 5 failed** — the 5 failures were the defects the audit found.  After the
rev. 4 fixes (D1, D2, D3, D4, D5, D7; D6 is a disclosure and is not fixed)
**all 50 pass**.

* an **oracle** — a state in which the rule must NOT fire, so a rule that
  fires on it is a false positive;
* a **shortcut** — a state in which the rule MUST fire, so a rule that stays
  silent on it is a false negative.

Every case is ``{inputs, expected, tolerance, failure_message}``.

Two levels of cases:

``unit``
    the rule is driven directly, through ``verdicts.evaluate_drill`` and the
    statistics of ``stats``.  The inputs are dictionaries in the shape the
    frozen code reads, so the case measures the rule and nothing else.

``integration``
    the whole frozen pipeline is run over a Combine file set that is built on
    the real files of `nfl/data/raw/` (real athletes, real drill names, real
    measured durations; the frame rows are synthetic and labelled as such in
    `realcase.py`).  These cases measure the wiring: does the rule fire on the
    way out of the pipeline, on real data.

Run:

    python3 nfl/audits/verdict_cases.py            # every case
    python3 nfl/audits/verdict_cases.py --unit     # the unit cases only
    python3 nfl/audits/verdict_cases.py --list     # the table, no run

The exit code is the number of failed cases.
"""

import csv
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
NFL_DIR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(NFL_DIR, "src"))
sys.path.insert(0, HERE)

import realcase  # noqa: E402
from layer_a import run_layer_a, stats, verdicts  # noqa: E402

YEARS = ("2023", "2024", "2025")

#: The drills the host named, and the drills whose protocol the host wrote
#: out.  Both come from `plan/drills.lock.json`, the frozen drill file.
DRILLS_LOCK = json.load(
    open(os.path.join(NFL_DIR, "plan", "drills.lock.json"), encoding="utf-8")
)
HOST_NAMED = [
    item["drill_name"]
    for item in DRILLS_LOCK["drills"]
    if item.get("host_named_not_repetition_consistent")
]
PROTOCOL_KNOWN = [
    item["drill_name"]
    for item in DRILLS_LOCK["drills"]
    if item.get("official_written_protocol") != "not_documented"
]
PROTOCOL_UNKNOWN = [
    item["drill_name"]
    for item in DRILLS_LOCK["drills"]
    if item.get("official_written_protocol") == "not_documented"
]
#: the drills whose protocol the host wrote out and that the host did NOT name
#: as not repetition consistent, so that only the protocol rule can fire on them
PROTOCOL_KNOWN_PLAIN = [
    item["drill_name"]
    for item in DRILLS_LOCK["drills"]
    if item.get("official_written_protocol") != "not_documented"
    and not item.get("host_named_not_repetition_consistent")
]


# --- the input builders --------------------------------------------------------


def base_result(drill="THREE_CONE_DRILL"):
    """A drill in which nothing fires: the oracle state of every rule."""
    return {
        "drill": drill,
        "coverage": {
            year: {"coverage": 1.0, "participants": 40, "eligible": 40, "reason": None}
            for year in YEARS
        },
        "censoring": {
            year: {
                "p95_flag": False,
                "p95_reason": "",
                "changepoint_flag": False,
                "changepoint_reason": "",
            }
            for year in YEARS
        },
        "single_attempt_share": {year: 0.0 for year in YEARS},
        "shift_classes": [],
        "variance_classes": [],
        "rank_classes": [],
        "holm": {
            "shift": {"reject": False},
            "log_vr": {"reject": False},
            "rank": {"reject": False},
        },
    }


def class_record(estimate, ci=(0.10, 0.40), p_value=0.001, eligible=True, name="DB"):
    return {
        "class": name,
        "eligible": eligible,
        "estimate": estimate,
        "ci": list(ci) if ci is not None else None,
        "p_value": p_value,
    }


def holm(**rejects):
    return {
        "shift": {"reject": rejects.get("shift", False)},
        "log_vr": {"reject": rejects.get("log_vr", False)},
        "rank": {"reject": rejects.get("rank", False)},
    }


def fired(reasons, rule):
    return any(reason["rule"] == rule for reason in reasons)


def fired_non_green(reasons, rule):
    return any(reason["rule"] == rule and reason["level"] != verdicts.GREEN for reason in reasons)


# --- the case registry ---------------------------------------------------------

CASES = []


def case(cid, rule, level, kind, expected, tolerance, failure_message, inputs=None, check=None):
    """Register one case.

    ``expected`` is the verdict the case must produce (``GREEN``, ``YELLOW``
    or ``RED``); ``check`` is an optional extra assertion on the reasons.
    """
    CASES.append(
        {
            "id": cid,
            "rule": rule,
            "level": level,
            "kind": kind,  # "oracle" or "shortcut"
            "expected": expected,
            "tolerance": tolerance,
            "failure_message": failure_message,
            "inputs": inputs,
            "check": check,
        }
    )


# =============================================================================
# RED 1 — coverage below 50% of the median of the other two years
# =============================================================================

case(
    "RED1-ORACLE", "RED-1 coverage<50%", "RED", "oracle", verdicts.GREEN, "exact",
    "the coverage of every year is equal, so rule a must not fire",
    inputs={
        "coverage": {year: 1.0 for year in YEARS},
        "label": "all three years at coverage 1.000",
    },
)

case(
    "RED1-SHORTCUT", "RED-1 coverage<50%", "RED", "shortcut", verdicts.RED, "exact",
    "a year whose coverage is 40% of the median of the other two years must be RED",
    inputs={
        "coverage": {"2023": 1.0, "2024": 0.40, "2025": 1.0},
        "label": "2024 at 0.400 against a median of 1.000 (the case the task names)",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "a"),
)

case(
    "RED1-BOUNDARY-050", "RED-1 coverage<50%", "RED", "oracle", verdicts.YELLOW, "exact",
    "a coverage of exactly 50% of the median is not below 50%, so rule a must not be RED",
    inputs={
        "coverage": {"2023": 1.0, "2024": 0.50, "2025": 1.0},
        "label": "2024 at exactly 0.500 against a median of 1.000",
    },
    check=lambda verdict, reasons: not fired_non_green(reasons, "a"),
)

case(
    "RED1-BOUNDARY-0499", "RED-1 coverage<50%", "RED", "shortcut", verdicts.RED, "exact",
    "a coverage just below 50% of the median must be RED",
    inputs={
        "coverage": {"2023": 1.0, "2024": 0.4999, "2025": 1.0},
        "label": "2024 at 0.4999 against a median of 1.000",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "a"),
)

# =============================================================================
# RED 2 — the upper tail of the duration distribution of a year is cut
# =============================================================================

case(
    "RED2A-ORACLE", "RED-2a p95 truncation", "RED", "oracle", False, "exact",
    "a year whose p95 matches the other two years must not be flagged",
    inputs={
        "p95": 10.0,
        "others": [10.0, 10.0],
        "label": "p95 10.000 against a median of 10.000",
    },
)

case(
    "RED2A-SHORTCUT", "RED-2a p95 truncation", "RED", "shortcut", True, "exact",
    "a p95 below 75% of the median of the other two years must be flagged",
    inputs={
        "p95": 7.0,
        "others": [10.0, 10.0],
        "label": "p95 7.000 against 0.75 x 10.000 = 7.500",
    },
)

case(
    "RED2A-BOUNDARY", "RED-2a p95 truncation", "RED", "oracle", False, "exact",
    "a p95 exactly at 75% of the median of the other two years must not be flagged",
    inputs={
        "p95": 7.5,
        "others": [10.0, 10.0],
        "label": "p95 7.500 against exactly 0.75 x 10.000",
    },
)

# a distribution that is cut at the top and one that only has a long tail
CEILING_VALUES = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] * 4 + [12.0] * 40
LONG_TAIL_VALUES = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] * 4 + [100.0]

case(
    "RED2B-SHORTCUT", "RED-2b hard ceiling", "RED", "shortcut", True, "exact",
    "a distribution with a hard ceiling and enough attempts above it must be flagged",
    inputs={
        "values": CEILING_VALUES,
        "label": "80 attempts: a body up to 10.0 and 40 attempts at 12.0",
    },
)

case(
    "RED2B-ORACLE-TAIL", "RED-2b hard ceiling", "RED", "oracle", False, "exact",
    "a distribution with a long tail but fewer than 5% of the attempts above the "
    "gap must NOT be flagged: a long tail is not a ceiling",
    inputs={
        "values": LONG_TAIL_VALUES,
        "label": "41 attempts: a body up to 10.0 and one attempt at 100.0",
    },
)

case(
    "RED2B-TAIL-MASS", "RED-2b hard ceiling", "RED", "shortcut", True, "exact",
    "a long tail that carries 5% of the attempts IS flagged, because the "
    "pre-registered rule (D11) reads the largest gap and the mass above it",
    inputs={
        "values": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0] * 9 + [100.0] * 10,
        "label": "100 attempts: a body up to 10.0 and 10 attempts at 100.0 (10% of the mass)",
    },
)

# the distribution of the real SHORT_SHUTTLE cell of 2023, read out of the real
# file: one short attempt at 3.00 s and a continuous body from 4.40 s to 6.80 s.
# The largest gap is at the BOTTOM of the distribution, so there is no ceiling.
SHORT_SHUTTLE_2023 = (
    [3.0] + [round(4.4 + 0.0375 * index, 4) for index in range(64)]
)

case(
    "RED2B-ORACLE-BOTTOM-GAP", "RED-2b hard ceiling", "RED", "oracle", False, "exact",
    "a distribution whose largest gap is at the BOTTOM (one short attempt, the "
    "bulk of the cell above it) has no ceiling and must NOT be flagged; the "
    "frozen scan flags it and calls it a hard ceiling",
    inputs={
        "values": SHORT_SHUTTLE_2023,
        "label": "the shape of the real SHORT_SHUTTLE 2023 cell: 1 short attempt "
        "and a continuous body above it",
    },
)

case(
    "RED2B-ORACLE-SMALL-CELL", "RED-2b hard ceiling", "RED", "oracle", None, "exact",
    "a cell of three attempts cannot establish a ceiling: the scan is not "
    "evaluated for a cell that holds fewer than ten athletes (the floor the "
    "plan puts on the pass/fail rules)",
    inputs={
        "values": [11.2, 12.3, 12.7],
        "n_athletes": 3,
        "min_athletes": 10,
        "label": "the three attempts of the real FOUR_BAG_SHUFFLE_DRILL 2023 cell",
    },
)

# =============================================================================
# RED 3 — the class mean shift
# =============================================================================

case(
    "RED3-SHORTCUT", "RED-3 shift>=0.30 in 2 classes", "RED", "shortcut", verdicts.RED, "exact",
    "a shift of 0.30 pooled SD with an interval that excludes zero, in two "
    "position classes, must be RED",
    inputs={
        "shift_classes": [
            class_record(0.35, (0.20, 0.50), name="DB"),
            class_record(0.32, (0.18, 0.46), name="WR"),
        ],
        "holm": holm(shift=True),
        "label": "DB 0.35 and WR 0.32, both intervals away from zero",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "c"),
)

case(
    "RED3-ORACLE-ONECLASS", "RED-3 shift>=0.30 in 2 classes", "RED", "oracle", verdicts.YELLOW, "exact",
    "a shift of 0.30 pooled SD in one position class only is not RED: the rule "
    "needs two classes",
    inputs={
        "shift_classes": [class_record(0.35, (0.20, 0.50), name="DB")],
        "holm": holm(shift=True),
        "label": "DB 0.35 only",
    },
)

case(
    "RED3-ORACLE-CI", "RED-3 shift>=0.30 in 2 classes", "RED", "oracle", verdicts.GREEN, "exact",
    "a shift of 0.30 pooled SD whose interval crosses zero is not RED",
    inputs={
        "shift_classes": [
            class_record(0.35, (-0.10, 0.80), name="DB"),
            class_record(0.32, (-0.05, 0.70), name="WR"),
        ],
        "holm": holm(shift=True),
        "label": "DB and WR at 0.35 with intervals that cross zero",
    },
)

case(
    "RED3-BOUNDARY-030", "RED-3 shift>=0.30 in 2 classes", "RED", "oracle", verdicts.YELLOW, "exact",
    "a shift of exactly 0.30 pooled SD reaches the red limit (the comparison is "
    ">=) but in one class it is YELLOW, not RED",
    inputs={
        "shift_classes": [class_record(0.30, (0.20, 0.40), name="DB")],
        "holm": holm(shift=True),
        "label": "DB at exactly 0.300",
    },
)

case(
    "RED3-ORACLE-INELIGIBLE", "RED-3 shift>=0.30 in 2 classes", "RED", "oracle", verdicts.GREEN, "exact",
    "a class with fewer than 10 athletes in one of the two years is reported but "
    "excluded from the pass/fail rules (D9)",
    inputs={
        "shift_classes": [
            class_record(0.90, (0.80, 1.00), eligible=False, name="DB"),
            class_record(0.80, (0.70, 0.90), eligible=False, name="WR"),
        ],
        "holm": holm(shift=True),
        "label": "two classes at 0.90 and 0.80, both excluded for size",
    },
)

# =============================================================================
# RED 4 — the drills the host names as not repetition consistent
# =============================================================================

for _index, _drill in enumerate(HOST_NAMED):
    case(
        "RED4-SHORTCUT-%s" % _drill, "RED-4 host named drill", "RED", "shortcut",
        verdicts.RED, "exact",
        "the drill is RED whatever the numbers say, because the host states that "
        "the repeated attempts of this drill are not the same task",
        inputs={
            "drill": _drill,
            "label": "the drill %s, named by the host" % _drill,
        },
        check=lambda verdict, reasons: fired_non_green(reasons, "d"),
    )

case(
    "RED4-ORACLE", "RED-4 host named drill", "RED", "oracle", verdicts.GREEN, "exact",
    "a drill the host does not name must not be RED on rule d",
    inputs={
        "drill": "FORTY_YARD_DASH",
        "label": "FORTY_YARD_DASH, not named by the host and with a documented protocol",
    },
    check=lambda verdict, reasons: not fired_non_green(reasons, "d"),
)

# =============================================================================
# YELLOW 1 — the class mean shift
# =============================================================================

case(
    "YEL1-SHORTCUT", "YEL-1 shift>=0.15", "YELLOW", "shortcut", verdicts.YELLOW, "exact",
    "a shift of 0.15 pooled SD with an interval that excludes zero must be YELLOW",
    inputs={
        "shift_classes": [class_record(0.20, (0.10, 0.30), name="DB")],
        "holm": holm(shift=True),
        "label": "DB 0.20, interval away from zero",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "shift"),
)

case(
    "YEL1-BOUNDARY-015", "YEL-1 shift>=0.15", "YELLOW", "shortcut", verdicts.YELLOW, "exact",
    "a shift of exactly 0.15 pooled SD reaches the yellow limit (the comparison "
    "is >=) and must be YELLOW",
    inputs={
        "shift_classes": [class_record(0.15, (0.05, 0.25), name="DB")],
        "holm": holm(shift=True),
        "label": "DB at exactly 0.150",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "shift"),
)

case(
    "YEL1-ORACLE-014", "YEL-1 shift>=0.15", "YELLOW", "oracle", verdicts.GREEN, "exact",
    "a shift of 0.14 pooled SD is below the yellow limit and must not fire",
    inputs={
        "shift_classes": [class_record(0.14, (0.05, 0.25), name="DB")],
        "holm": holm(shift=True),
        "label": "DB 0.14",
    },
)

case(
    "YEL1-ORACLE-CI", "YEL-1 shift>=0.15", "YELLOW", "oracle", verdicts.GREEN, "exact",
    "a shift of 0.20 whose interval crosses zero must not fire",
    inputs={
        "shift_classes": [class_record(0.20, (-0.05, 0.45), name="DB")],
        "holm": holm(shift=True),
        "label": "DB 0.20 with an interval that crosses zero",
    },
)

# =============================================================================
# YELLOW 2 — the log variance ratio
# =============================================================================

case(
    "YEL2-SHORTCUT", "YEL-2 |log VR|>=0.20", "YELLOW", "shortcut", verdicts.YELLOW, "exact",
    "a log variance ratio of 0.20 with an interval that excludes zero must be YELLOW",
    inputs={
        "variance_classes": [class_record(0.25, (0.10, 0.40), name="DB")],
        "holm": holm(log_vr=True),
        "label": "DB log VR 0.25",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "variance"),
)

case(
    "YEL2-BOUNDARY-020", "YEL-2 |log VR|>=0.20", "YELLOW", "oracle", verdicts.YELLOW, "exact",
    "a log variance ratio of exactly 0.20 reaches the limit (>=) and must be YELLOW",
    inputs={
        "variance_classes": [class_record(0.20, (0.05, 0.35), name="DB")],
        "holm": holm(log_vr=True),
        "label": "DB log VR at exactly 0.200",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "variance"),
)

case(
    "YEL2-ORACLE", "YEL-2 |log VR|>=0.20", "YELLOW", "oracle", verdicts.GREEN, "exact",
    "a log variance ratio of 0.19 must not fire",
    inputs={
        "variance_classes": [class_record(0.19, (0.05, 0.35), name="DB")],
        "holm": holm(log_vr=True),
        "label": "DB log VR 0.19",
    },
)

# =============================================================================
# YELLOW 3 — the rank separation
# =============================================================================

case(
    "YEL3-SHORTCUT", "YEL-3 |r|>=0.10 and Holm rejects", "YELLOW", "shortcut",
    verdicts.YELLOW, "exact",
    "a rank separation of 0.10 whose test survives the family correction must be YELLOW",
    inputs={
        "rank_classes": [class_record(0.40, None, p_value=0.0001, name="DB")],
        "holm": holm(rank=True),
        "label": "DB rank separation 0.40, p 0.0001, Holm rejects",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "rank"),
)

case(
    "YEL3-BOUNDARY-010", "YEL-3 |r|>=0.10 and Holm rejects", "YELLOW", "oracle",
    verdicts.YELLOW, "exact",
    "a rank separation of exactly 0.10 reaches the limit (>=) and must be YELLOW",
    inputs={
        "rank_classes": [class_record(0.10, None, p_value=0.0001, name="DB")],
        "holm": holm(rank=True),
        "label": "DB rank separation at exactly 0.100",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "rank"),
)

case(
    "YEL3-ORACLE-SMALL", "YEL-3 |r|>=0.10 and Holm rejects", "YELLOW", "oracle",
    verdicts.GREEN, "exact",
    "a rank separation below 0.10 must not fire, however small its p value",
    inputs={
        "rank_classes": [class_record(0.0999, None, p_value=0.0001, name="DB")],
        "holm": holm(rank=True),
        "label": "DB rank separation 0.0999",
    },
)

case(
    "YEL3-ORACLE-NOHOLM", "YEL-3 |r|>=0.10 and Holm rejects", "YELLOW", "oracle",
    verdicts.GREEN, "exact",
    "a rank separation of 0.40 whose test does not survive the family correction "
    "must not fire",
    inputs={
        "rank_classes": [class_record(0.40, None, p_value=0.04, name="DB")],
        "holm": holm(rank=False),
        "label": "DB rank separation 0.40, Holm does not reject",
    },
)

# the same distribution and a clearly separated one, computed by the statistics
SAME_Y1 = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
SAME_Y2 = list(SAME_Y1)
SEPARATED_Y2 = [value + 20.0 for value in SAME_Y1]

case(
    "YEL3-ORACLE-SAMEDIST", "YEL-3 |r|>=0.10 and Holm rejects", "YELLOW", "oracle",
    0.0, "1e-9",
    "two cohorts that hold the same values must have a rank separation of exactly "
    "zero and a p value of one",
    inputs={
        "y1": SAME_Y1,
        "y2": SAME_Y2,
        "label": "the same ten values in both years",
    },
)

case(
    "YEL3-SHORTCUT-SEPARATED", "YEL-3 |r|>=0.10 and Holm rejects", "YELLOW", "shortcut",
    1.0, "1e-9",
    "two cohorts that do not overlap at all must have a rank separation of one",
    inputs={
        "y1": SAME_Y1,
        "y2": SEPARATED_Y2,
        "label": "the second year entirely above the first",
    },
)

case(
    "YEL3-ORACLE-NOP", "YEL-3 |r|>=0.10 and Holm rejects", "YELLOW", "oracle",
    verdicts.GREEN, "exact",
    "a rank separation without a p value cannot be tested and must not fire",
    inputs={
        "rank_classes": [class_record(0.40, None, p_value=None, name="DB")],
        "holm": holm(rank=True),
        "label": "DB rank separation 0.40 with no p value",
    },
)

# =============================================================================
# YELLOW 4 — coverage below 80% of the median of the other two years
# =============================================================================

case(
    "YEL4-SHORTCUT", "YEL-4 coverage<80%", "YELLOW", "shortcut", verdicts.YELLOW, "exact",
    "a coverage of 79% of the median of the other two years must be YELLOW",
    inputs={
        "coverage": {"2023": 1.0, "2024": 0.79, "2025": 1.0},
        "label": "2024 at 0.790 against a median of 1.000",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "a"),
)

case(
    "YEL4-BOUNDARY-080", "YEL-4 coverage<80%", "YELLOW", "oracle", verdicts.GREEN, "exact",
    "a coverage of exactly 80% of the median is not below 80%, so rule a must "
    "not fire: this is the 80% boundary the task names",
    inputs={
        "coverage": {"2023": 1.0, "2024": 0.80, "2025": 1.0},
        "label": "2024 at exactly 0.800 against a median of 1.000",
    },
    check=lambda verdict, reasons: not fired_non_green(reasons, "a"),
)

case(
    "YEL4-BOUNDARY-0799", "YEL-4 coverage<80%", "YELLOW", "shortcut", verdicts.YELLOW, "exact",
    "a coverage just below 80% of the median must be YELLOW",
    inputs={
        "coverage": {"2023": 1.0, "2024": 0.7999, "2025": 1.0},
        "label": "2024 at 0.7999 against a median of 1.000",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "a"),
)

# =============================================================================
# YELLOW 5 — more than 40% of the athletes contribute a single attempt
# =============================================================================

case(
    "YEL5-SHORTCUT", "YEL-5 single attempt share>40%", "YELLOW", "shortcut",
    verdicts.YELLOW, "exact",
    "a single attempt share of 41% must be YELLOW",
    inputs={
        "single_attempt_share": {"2023": 0.0, "2024": 0.41, "2025": 0.0},
        "label": "2024 at 0.410",
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "attempts"),
)

case(
    "YEL5-BOUNDARY-040", "YEL-5 single attempt share>40%", "YELLOW", "oracle",
    verdicts.GREEN, "exact",
    "a single attempt share of exactly 40% is not more than 40%, so rule "
    "'attempts' must not fire",
    inputs={
        "single_attempt_share": {"2023": 0.0, "2024": 0.40, "2025": 0.0},
        "label": "2024 at exactly 0.400",
    },
    check=lambda verdict, reasons: not fired_non_green(reasons, "attempts"),
)

# =============================================================================
# YELLOW 6 — the drill has no official written protocol
# =============================================================================

case(
    "YEL6-ORACLE-KNOWN", "YEL-6 no official written protocol", "YELLOW", "oracle",
    verdicts.GREEN, "exact",
    "a drill whose protocol the host wrote out must not fire the protocol rule",
    inputs={
        "drill": PROTOCOL_KNOWN_PLAIN[0],
        "protocol": "known",
        "label": "%s, protocol documented by the host" % PROTOCOL_KNOWN_PLAIN[0],
    },
)

case(
    "YEL6-SHORTCUT-UNKNOWN", "YEL-6 no official written protocol", "YELLOW", "shortcut",
    verdicts.YELLOW, "exact",
    "a drill whose protocol the host did NOT write out must be YELLOW: its window "
    "rule is ours, not theirs (plan 4.1 and 5.2)",
    inputs={
        "drill": PROTOCOL_UNKNOWN[0],
        "protocol": "not_documented",
        "label": "%s, protocol not documented by the host" % PROTOCOL_UNKNOWN[0],
    },
    check=lambda verdict, reasons: fired_non_green(reasons, "protocol"),
)

# =============================================================================
# the precedence of the levels
# =============================================================================

case(
    "PREC-RED-OVER-YELLOW", "precedence", "RED", "oracle", verdicts.RED, "exact",
    "a red in any year makes the drill red, whatever else fires",
    inputs={
        "coverage": {"2023": 1.0, "2024": 0.40, "2025": 1.0},
        "single_attempt_share": {"2023": 0.75, "2024": 0.0, "2025": 0.0},
        "label": "a red coverage and a yellow single attempt share",
    },
)

# =============================================================================
# the family of the Holm correction
# =============================================================================


# --- the runners ----------------------------------------------------------------


def run_unit(case_entry):
    """Run one unit case against the frozen code."""
    inputs = case_entry["inputs"]
    rule = case_entry["rule"]

    if rule == "RED-1 coverage<50%" or rule == "YEL-4 coverage<80%":
        result = base_result()
        result["coverage"] = {
            year: {"coverage": value, "participants": 40, "eligible": 40, "reason": None}
            for year, value in inputs["coverage"].items()
        }
        verdict, reasons = verdicts.evaluate_drill(result)
        expected = case_entry["expected"]
        ok = verdict == expected
        return ok, "verdict %s, expected %s" % (verdict, expected)

    if rule == "RED-2a p95 truncation":
        flag, reason = stats.p95_censoring_flag(inputs["p95"], inputs["others"])
        ok = flag is case_entry["expected"]
        return ok, "flag %s, expected %s (%s)" % (flag, case_entry["expected"], reason)

    if rule == "RED-2b hard ceiling":
        scan = stats.changepoint_scan(
            inputs["values"],
            n_athletes=inputs.get("n_athletes"),
            min_athletes=inputs.get("min_athletes"),
        )
        ok = scan["flag"] is case_entry["expected"]
        return ok, "flag %s, expected %s (gap_ratio %.4f, mass_above %.4f)" % (
            scan["flag"], case_entry["expected"], scan["gap_ratio"] or 0.0,
            scan["mass_above"] or 0.0,
        )

    if rule in ("RED-3 shift>=0.30 in 2 classes", "YEL-1 shift>=0.15"):
        result = base_result()
        result["shift_classes"] = inputs["shift_classes"]
        result["holm"] = inputs["holm"]
        verdict, reasons = verdicts.evaluate_drill(result)
        ok = verdict == case_entry["expected"]
        return ok, "verdict %s, expected %s" % (verdict, case_entry["expected"])

    if rule == "RED-4 host named drill":
        result = base_result(drill=inputs["drill"])
        verdict, reasons = verdicts.evaluate_drill(result)
        ok = verdict == case_entry["expected"]
        return ok, "verdict %s, expected %s" % (verdict, case_entry["expected"])

    if rule == "YEL-2 |log VR|>=0.20":
        result = base_result()
        result["variance_classes"] = inputs["variance_classes"]
        result["holm"] = inputs["holm"]
        verdict, reasons = verdicts.evaluate_drill(result)
        ok = verdict == case_entry["expected"]
        return ok, "verdict %s, expected %s" % (verdict, case_entry["expected"])

    if rule == "YEL-3 |r|>=0.10 and Holm rejects":
        if "y1" in inputs:
            # the statistics themselves
            estimate = stats.rank_separation_r(inputs["y1"], inputs["y2"])
            p_value = stats.mann_whitney_p_value(inputs["y1"], inputs["y2"])
            expected = float(case_entry["expected"])
            tolerance = float(case_entry["tolerance"])
            ok = abs(estimate - expected) <= tolerance
            return ok, "r %.6f, expected %.6f (p %.6f)" % (estimate, expected, p_value)
        result = base_result()
        result["rank_classes"] = inputs["rank_classes"]
        result["holm"] = inputs["holm"]
        verdict, reasons = verdicts.evaluate_drill(result)
        ok = verdict == case_entry["expected"]
        return ok, "verdict %s, expected %s" % (verdict, case_entry["expected"])

    if rule == "YEL-5 single attempt share>40%":
        result = base_result()
        result["single_attempt_share"] = inputs["single_attempt_share"]
        verdict, reasons = verdicts.evaluate_drill(result)
        ok = verdict == case_entry["expected"]
        return ok, "verdict %s, expected %s" % (verdict, case_entry["expected"])

    if rule == "YEL-6 no official written protocol":
        result = base_result(drill=inputs["drill"])
        verdict, reasons = verdicts.evaluate_drill(result)
        ok = verdict == case_entry["expected"]
        return ok, "verdict %s, expected %s; the reasons carry %s" % (
            verdict, case_entry["expected"], sorted({r["rule"] for r in reasons}),
        )

    if rule == "precedence":
        result = base_result()
        result["coverage"] = {
            year: {"coverage": value, "participants": 40, "eligible": 40, "reason": None}
            for year, value in inputs["coverage"].items()
        }
        result["single_attempt_share"] = inputs["single_attempt_share"]
        verdict, reasons = verdicts.evaluate_drill(result)
        ok = verdict == case_entry["expected"]
        return ok, "verdict %s, expected %s" % (verdict, case_entry["expected"])

    return None, "no runner for this rule"


def run_holm_family():
    """Decide the real family both ways: as the code does and as the plan says.

    The plan (4.9 D10) and `plan/thresholds.json` both name the family
    ``drill_x_metric``.  The frozen code builds one family per metric
    (`run_layer_a.py` lines 1357-1369), so every test is compared against
    alpha / (number of drills) instead of alpha / (3 x number of drills).
    """
    path = os.path.join(HERE, "_realrun", "layer_a_cells.csv")
    if not os.path.isfile(path):
        return None, "the real run output is not there; run the real data first"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    by_drill = {}
    for row in rows:
        by_drill[row["drill_name"]] = row

    code_decisions = {}
    families = {}
    pooled = {}
    for metric, column in (
        ("shift", "class_mean_shift_p_value"),
        ("log_vr", "variance_ratio_p_value"),
        ("rank", "rank_separation_p_value"),
    ):
        family = {}
        for drill, row in by_drill.items():
            value = row.get(column, "")
            family[drill] = float(value) if value not in ("", None) else None
        families[metric] = family
        code_decisions[metric] = stats.holm_bonferroni(family, alpha=stats.ALPHA)
        for drill, value in family.items():
            pooled["%s|%s" % (metric, drill)] = value

    plan_decisions = stats.holm_bonferroni(pooled, alpha=stats.ALPHA)

    differ = []
    for metric in code_decisions:
        for drill, decision in code_decisions[metric].items():
            other = plan_decisions["%s|%s" % (metric, drill)]
            if decision["reject"] != other["reject"]:
                differ.append((metric, drill, decision, other))
    sizes = {
        metric: len([v for v in family.values() if v is not None])
        for metric, family in families.items()
    }
    plan_size = len([v for v in pooled.values() if v is not None])
    detail = (
        "the code corrects over %s tests (one family per metric), the plan over "
        "%d (drill x metric); %d of the %d decisions differ"
        % (
            ", ".join("%s: %d" % item for item in sorted(sizes.items())),
            plan_size, len(differ), plan_size,
        )
    )
    if differ:
        metric, drill, decision, other = differ[0]
        detail += "; e.g. %s of %s: p=%.6g, the code rejects at %.6g, the plan " \
            "family rejects at %.6g" % (
                metric, drill, decision["p_value"], decision["threshold"],
                other["threshold"],
            )
    ok = not differ
    return ok, detail


def run_family_check(workdir):
    """The family of the correction must be the drill x metric family.

    The pipeline is run over a real data derived file set, the p values of the
    output are collected, and the family is decided both ways: once as ONE
    family over drill x metric, which is what `plan/thresholds.json` names,
    and once as three families of one metric each, which is what the code did
    before the fix.  The decisions of the output must be the ones of the
    single family.
    """
    dataset = os.path.join(workdir, "FAMILY-CHECK")
    drills = ["GAUNTLET_DRILL", "FORTY_YARD_DASH", "SHORT_SHUTTLE"]
    plan = {drill: {year: "exchangeable" for year in YEARS} for drill in drills}
    realcase.build_dataset(dataset, drills, plan)
    out_dir = os.path.join(dataset, "out")
    os.makedirs(out_dir, exist_ok=True)
    code = run_layer_a.main([
        "--data-dir", dataset,
        "--out-dir", out_dir,
        "--seed", "20261210",
        "--n-bootstrap", "300",
    ])
    if code != 0:
        return False, "the pipeline returned %s" % code
    rows = list(csv.DictReader(
        open(os.path.join(out_dir, run_layer_a.CELLS_NAME), encoding="utf-8")
    ))
    by_drill = {}
    for row in rows:
        by_drill[row["drill_name"]] = row

    columns = {
        "shift": ("class_mean_shift_p_value", "holm_class_mean_shift_reject"),
        "log_vr": ("variance_ratio_p_value", "holm_variance_ratio_reject"),
        "rank": ("rank_separation_p_value", "holm_rank_separation_reject"),
    }
    pooled = {}
    separate = {}
    for metric, (column, _flag) in columns.items():
        family = {}
        for drill, row in by_drill.items():
            value = row.get(column, "")
            family[drill] = float(value) if value not in ("", None) else None
            pooled["%s|%s" % (metric, drill)] = family[drill]
        separate[metric] = stats.holm_bonferroni(family, alpha=stats.ALPHA)
    one_family = stats.holm_bonferroni(pooled, alpha=stats.ALPHA)

    wrong = []
    for metric, (_column, flag_column) in columns.items():
        for drill, row in by_drill.items():
            expected = one_family["%s|%s" % (metric, drill)]["reject"]
            found = row.get(flag_column, "")
            if (found == "True") != bool(expected):
                wrong.append("%s of %s" % (metric, drill))
    differ = [
        (metric, drill)
        for metric in separate
        for drill in separate[metric]
        if separate[metric][drill]["reject"] != one_family["%s|%s" % (metric, drill)]["reject"]
    ]
    detail = (
        "the output carries the decisions of the single drill x metric family of %d tests; "
        "%d decisions differ from the three families of one metric each"
        % (len([v for v in pooled.values() if v is not None]), len(differ))
    )
    if wrong:
        detail += "; but these decisions are wrong: %s" % ", ".join(wrong)
    return (not wrong), detail


def run_integration(case_entry, workdir):
    """Run one integration case: the frozen pipeline over a real data file set."""
    plan = case_entry["plan"]
    drills = sorted(plan)
    dataset = os.path.join(workdir, case_entry["id"])
    realcase.build_dataset(dataset, drills, plan)
    out_dir = os.path.join(dataset, "out")
    os.makedirs(out_dir, exist_ok=True)
    code = run_layer_a.main([
        "--data-dir", dataset,
        "--out-dir", out_dir,
        "--seed", "20261210",
        "--n-bootstrap", "300",
    ])
    if code != 0:
        return False, "the pipeline returned %s" % code
    path = os.path.join(out_dir, run_layer_a.CELLS_NAME)
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    by_drill = {}
    for row in rows:
        by_drill.setdefault(row["drill_name"], []).append(row)
    ok = True
    details = []
    for drill, expectations in case_entry["expect"].items():
        rows_of_drill = sorted(by_drill.get(drill, []), key=lambda item: item["draft_year"])
        if not rows_of_drill:
            return False, "the drill %s is not in the output" % drill
        row = rows_of_drill[0]
        verdict = row["verdict"]
        rules = set(item.strip() for item in row["verdict_rules"].split(",") if item.strip())
        if "verdict" in expectations:
            if verdict != expectations["verdict"]:
                ok = False
                details.append("%s: verdict %s, expected %s" % (drill, verdict, expectations["verdict"]))
        for rule in expectations.get("rules_include", []):
            if rule not in rules:
                ok = False
                details.append("%s: the rule %s did not fire (fired: %s)" % (drill, rule, row["verdict_rules"]))
        for rule in expectations.get("rules_exclude", []):
            if rule in rules:
                ok = False
                details.append("%s: the rule %s fired but must not (%s)" % (drill, rule, row["verdict_rules"]))
        for key, (low, high) in expectations.get("within", {}).items():
            value = row.get(key, "")
            if value == "":
                ok = False
                details.append("%s: %s is empty" % (drill, key))
                continue
            value = float(value)
            if not (low <= value <= high):
                ok = False
                details.append("%s: %s = %s, expected %s..%s" % (drill, key, value, low, high))
        details.append(
            "%s: %s [%s] shift=%s rank=%s p95=%s cp=%s"
            % (
                drill,
                verdict,
                row["verdict_rules"],
                row["class_mean_shift_sd"],
                row["rank_separation_r"],
                row["censoring_p95_flag"],
                row["changepoint_flag"],
            )
        )
    return ok, "; ".join(details)


# --- the integration cases ------------------------------------------------------

INTEGRATION_CASES = [
    {
        "id": "INT-ORACLE-EXCHANGEABLE",
        "rule": "oracle of the whole engine",
        "kind": "oracle",
        "plan": {
            "GAUNTLET_DRILL": {year: "exchangeable" for year in YEARS},
            "FORTY_YARD_DASH": {year: "exchangeable" for year in YEARS},
        },
        "expect": {
            "GAUNTLET_DRILL": {
                # the host published no protocol for this drill, so the plan
                # grades it yellow even when every number is comparable
                "verdict": verdicts.YELLOW,
                "rules_include": ["protocol"],
                "rules_exclude": ["a", "b", "c", "d", "shift", "variance", "rank", "attempts"],
                "within": {
                    "class_mean_shift_sd": (0.0, 0.0),
                    "variance_ratio_log": (0.0, 0.0),
                    "rank_separation_r": (0.0, 0.0),
                },
            },
            "FORTY_YARD_DASH": {
                # the host published a protocol for this drill: GREEN
                "verdict": verdicts.GREEN,
                "rules_exclude": ["a", "b", "c", "d", "shift", "variance", "rank", "attempts", "protocol"],
            },
        },
        "failure_message": "three exchangeable years must give a zero shift, a zero log "
        "variance ratio and a zero rank separation; the drill whose protocol the host "
        "published is GREEN and the one it did not is yellow on the protocol rule alone",
    },
    {
        "id": "INT-SHORTCUT-COVERAGE",
        "rule": "RED-1 coverage<50%",
        "kind": "shortcut",
        "plan": {
            "GAUNTLET_DRILL": {
                "2023": "exchangeable",
                "2024": "exchangeable+drop:40%",
                "2025": "exchangeable",
            }
        },
        "expect": {
            "GAUNTLET_DRILL": {
                "verdict": verdicts.RED,
                "rules_include": ["a"],
            }
        },
        "failure_message": "a year with 40% of the participants of the other years must "
        "be RED on the coverage rule",
    },
    {
        "id": "INT-SHORTCUT-TRUNCATION",
        "rule": "RED-2a p95 truncation",
        "kind": "shortcut",
        "plan": {
            "GAUNTLET_DRILL": {
                "2023": "exchangeable",
                "2024": "exchangeable+truncate:50%",
                "2025": "exchangeable",
            }
        },
        "expect": {
            "GAUNTLET_DRILL": {
                "verdict": verdicts.RED,
                "rules_include": ["b"],
            }
        },
        "failure_message": "a year whose durations are cut in half must be RED on the "
        "truncation rule",
    },
    {
        "id": "INT-ORACLE-LONG-TAIL",
        "rule": "RED-2a/2b truncation vs long tail",
        "kind": "oracle",
        "plan": {
            "GAUNTLET_DRILL": {
                "2023": "exchangeable",
                "2024": "exchangeable+longtail",
                "2025": "exchangeable",
            }
        },
        "expect": {
            "GAUNTLET_DRILL": {
                "verdict": verdicts.YELLOW,
                "rules_include": ["protocol"],
                "rules_exclude": ["b"],
            }
        },
        "failure_message": "a long tail is not a cut: the truncation rule must not fire "
        "on a distribution whose upper tail is long rather than cut",
    },
    {
        "id": "INT-SHORTCUT-SHIFT-RED",
        "rule": "RED-3 shift>=0.30 in 2 classes",
        "kind": "shortcut",
        "plan": {
            "FORTY_YARD_DASH": {
                "2023": "exchangeable",
                "2024": "exchangeable",
                "2025": "exchangeable+addsd:0.60",
            }
        },
        "expect": {
            "FORTY_YARD_DASH": {
                "verdict": verdicts.RED,
                "rules_include": ["c"],
            }
        },
        "failure_message": "a class mean shift of 0.60 pooled SD that holds in two "
        "position classes must be RED on rule c",
    },
    {
        "id": "INT-SHORTCUT-RANK",
        "rule": "YEL-3 |r|>=0.10 and Holm rejects",
        "kind": "shortcut",
        "plan": {
            "FORTY_YARD_DASH": {
                "2023": "exchangeable",
                "2024": "exchangeable",
                "2025": "exchangeable+addsd:0.50",
            }
        },
        "expect": {
            "FORTY_YARD_DASH": {
                # a separation of 0.40 rank units is about 0.74 pooled SD, so it
                # also trips the class mean shift rule of section 5.2; the rule
                # under test still has to fire
                "verdict": verdicts.RED,
                "rules_include": ["rank", "c"],
                "within": {"rank_separation_r": (0.30, 0.50)},
            }
        },
        "failure_message": "two clearly separated cohorts with a rank separation of "
        "about 0.40 must fire the rank rule",
    },
    {
        "id": "INT-SHORTCUT-PROTOCOL",
        "rule": "YEL-6 no official written protocol",
        "kind": "shortcut",
        "plan": {
            "GAUNTLET_DRILL": {year: "exchangeable" for year in YEARS},
        },
        "expect": {
            "GAUNTLET_DRILL": {
                "verdict": verdicts.YELLOW,
                "rules_include": ["protocol"],
            }
        },
        "failure_message": "GAUNTLET_DRILL has no official written protocol, so the "
        "plan grades it YELLOW even when every number is comparable",
    },
]


# --- the report -----------------------------------------------------------------

def print_table():
    print("%-30s %-34s %-8s %-9s %s" % ("case", "rule", "level", "kind", "expectation"))
    print("-" * 110)
    for entry in CASES:
        print("%-30s %-34s %-8s %-9s %s" % (
            entry["id"], entry["rule"], entry["level"], entry["kind"],
            entry["failure_message"][:60],
        ))
    for entry in INTEGRATION_CASES:
        print("%-30s %-34s %-8s %-9s %s" % (
            entry["id"], entry["rule"], "-", entry["kind"],
            entry["failure_message"][:60],
        ))


def main(argv):
    if "--list" in argv:
        print_table()
        return 0
    only_unit = "--unit" in argv
    only_integration = "--integration" in argv
    workdir = tempfile.mkdtemp(prefix="verdict-audit-")
    failures = []
    executed = 0
    try:
        if not only_integration:
            print("=" * 110)
            print("UNIT CASES -- the rules driven directly")
            print("=" * 110)
            for entry in CASES:
                executed += 1
                ok, detail = run_unit(entry)
                status = "PASS" if ok else "FAIL"
                if not ok:
                    failures.append((entry["id"], entry["failure_message"], detail))
                print("%-4s %-30s %-34s %s" % (status, entry["id"], entry["rule"], detail))
        if not only_unit:
            print()
            print("=" * 110)
            print("INTEGRATION CASES -- the frozen pipeline over real data derived file sets")
            print("=" * 110)
            executed += 1
            ok, detail = run_family_check(workdir)
            status = "PASS" if ok else "FAIL"
            if not ok:
                failures.append((
                    "FAMILY-CHECK",
                    "the family of the family correction must be the drill x metric family",
                    detail,
                ))
            print("%-4s %-30s %s" % (status, "FAMILY-CHECK", detail))
            for entry in INTEGRATION_CASES:
                executed += 1
                ok, detail = run_integration(entry, workdir)
                status = "PASS" if ok else "FAIL"
                if not ok:
                    failures.append((entry["id"], entry["failure_message"], detail))
                print("%-4s %-30s %s" % (status, entry["id"], detail))
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    print()
    print("=" * 110)
    print("%d cases executed, %d failed" % (executed, len(failures)))
    if failures:
        print()
        for cid, message, detail in failures:
            print("FAILED %s" % cid)
            print("   rule      : %s" % message)
            print("   observed  : %s" % detail)
    return len(failures)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
