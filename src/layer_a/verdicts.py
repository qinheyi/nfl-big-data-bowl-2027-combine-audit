"""The section 5.2 verdict rules of the frozen Layer A plan.

Every rule of the plan is implemented here and nowhere else, so that the verdict
of a drill can be traced back to the rule that produced it. The rules return a
level (RED, YELLOW or GREEN) and the reasons behind it.

Thresholds are the ones written in the plan; none of them is chosen here.
"""

import json
import os
import sys

_SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from . import stats

RED = "RED"
YELLOW = "YELLOW"
GREEN = "GREEN"

#: red beats yellow beats green.
SEVERITY = {GREEN: 0, YELLOW: 1, RED: 2}

#: The thresholds of the plan.
THRESHOLDS = {
    # class mean shift, in pooled standard deviation units
    "shift_red": 0.30,
    "shift_yellow": 0.15,
    # log of the variance ratio
    "variance_ratio_yellow": 0.20,
    # rank separation of two years, the rank-biserial correlation
    "rank_separation_yellow": 0.10,
    # coverage of one year against the median of the other two years
    "coverage_red_ratio": 0.50,
    "coverage_yellow_ratio": 0.80,
    # share of the athletes of a year that contributed a single attempt
    "single_attempt_yellow_share": 0.40,
    # a position class below this size in either year is reported but excluded
    # from the pass and fail rules
    "min_class_size": 10,
    # the number of position classes in which the class mean shift has to hold
    # for the red rule
    "min_classes_for_red_shift": 2,
    # censoring scan (D11)
    "censoring_p95_ratio": 0.75,
    "changepoint_gap_ratio": 0.15,
    "changepoint_min_mass": 0.05,
}

#: The two drills the host named as repeated attempts that are not the same task.
HOST_NAMED_DRILLS = {
    "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION": {
        "post": "757318",
        "url": "https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/757318",
        "verbatim": (
            "While most drills are consistent across attempts, back pedal and transition 45 "
            "reaction is uniquely different by attempt."
        ),
    },
    "PASS_RUSH_DROP": {
        "post": "751165",
        "url": "https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/751165",
        "verbatim": (
            "The pass rush drop drill is done two times, one from right and one from left. This "
            "difference between repetitions is unique (almost every other drill's repetitions "
            "are the same)."
        ),
    },
}

#: The three unordered pairs of draft years.
YEAR_PAIRS = (("2023", "2024"), ("2023", "2025"), ("2024", "2025"))

#: The metrics whose tests form the family of the Holm-Bonferroni correction.
HOLM_FAMILY_METRICS = ("class_mean_shift", "log_variance_ratio", "rank_separation")


def _load_protocol_map():
    """Which drills the host wrote a protocol out for.

    The drill lock file of the frozen plan carries, for every drill of the
    delivered file, whether the host published an official written protocol.
    Section 4.1 of the plan says so itself: "The host writes these protocols
    out for only a limited number of drills, and says so ... whether a drill
    has an official written protocol is itself a graded property ... and that
    difference is one of the yellow conditions in section 5.2".

    A drill that is not in the lock file is not a drill of the delivered file,
    so the question does not apply to it and the rule stays not evaluated.
    """
    path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "plan",
        "drills.lock.json",
    )
    try:
        with open(path, encoding="utf-8") as handle:
            blob = json.load(handle)
    except (OSError, ValueError):
        return {}
    return {
        item["drill_name"]: item.get("official_written_protocol")
        for item in blob.get("drills", [])
    }


#: drill name -> "known" or "not_documented", from the frozen drill lock file.
PROTOCOL_BY_DRILL = _load_protocol_map()


def _pair_label(pair):
    return "%s-%s" % (pair[0], pair[1])


def _worse(current, level):
    """Keep the more severe of two levels."""
    if SEVERITY.get(level, 0) > SEVERITY.get(current, 0):
        return level
    return current


def evaluate_drill(result):
    """Apply the section 5.2 rules to one drill.

    ``result`` is the dictionary assembled for one drill and holds

    ``drill``               name of the drill
    ``coverage``            year -> coverage record with the participants, the
                            eligible athletes and the coverage itself
    ``censoring``           year -> record with the two censoring checks of D11
    ``single_attempt_share`` year -> share of the athletes with one attempt
    ``shift_classes``       list of per class records of the class mean shift
    ``variance_classes``    list of per class records of the log variance ratio
    ``rank_classes``        list of per class records of the rank separation
    ``holm``                family correction decision per metric

    Returns (verdict, reasons). Every reason carries the rule it comes from.
    """
    drill = result["drill"]
    reasons = []
    verdict = GREEN

    # rule — the drill has no official written protocol (section 5.2, YELLOW).
    # The host writes protocols out for only a limited number of drills, so the
    # window rule of a drill the host did not document is ours rather than
    # theirs, and the plan grades that drill yellow.
    protocol = PROTOCOL_BY_DRILL.get(drill)
    if protocol is not None and protocol != "known":
        reasons.append(
            {
                "rule": "protocol",
                "level": YELLOW,
                "text": (
                    "the host published no official written protocol for this drill, so its "
                    "window rule is ours rather than theirs (host post 751165)"
                ),
            }
        )
        verdict = _worse(verdict, YELLOW)
    elif protocol is None:
        reasons.append(
            {
                "rule": "protocol",
                "level": GREEN,
                "text": (
                    "the official written protocol of %s is n/a: the drill is not in the "
                    "drill lock file of the delivered file" % drill
                ),
            }
        )

    # rule d — the drills the host named are red whatever the numbers say.
    host_record = HOST_NAMED_DRILLS.get(drill)
    if host_record is not None:
        reasons.append(
            {
                "rule": "d",
                "level": RED,
                "text": (
                    "the host states that the repeated attempts of this drill are not the same "
                    "task (post %s: %s)" % (host_record["post"], host_record["verbatim"])
                ),
            }
        )
        verdict = _worse(verdict, RED)

    # rule a — coverage of one year against the median of the other two years.
    coverage = result.get("coverage") or {}
    for year in sorted(coverage):
        record = coverage[year]
        value = record.get("coverage")
        others = [
            coverage[other].get("coverage")
            for other in coverage
            if other != year and coverage[other].get("coverage") is not None
        ]
        if value is None:
            reasons.append(
                {
                    "rule": "a",
                    "level": GREEN,
                    "text": "coverage of %s is n/a: %s" % (year, record.get("reason") or "no denominator"),
                }
            )
            continue
        if len(others) < 2:
            reasons.append(
                {
                    "rule": "a",
                    "level": GREEN,
                    "text": "coverage of %s is not compared: fewer than two other years have a coverage" % year,
                }
            )
            continue
        median_others = stats.percentile(others, 0.5)
        if value < THRESHOLDS["coverage_red_ratio"] * median_others:
            reasons.append(
                {
                    "rule": "a",
                    "level": RED,
                    "text": (
                        "coverage of %s is %.3f, below %.0f%% of the median coverage of the other "
                        "two years (%.3f)"
                        % (
                            year,
                            value,
                            100 * THRESHOLDS["coverage_red_ratio"],
                            median_others,
                        )
                    ),
                }
            )
            verdict = _worse(verdict, RED)
        elif value < THRESHOLDS["coverage_yellow_ratio"] * median_others:
            reasons.append(
                {
                    "rule": "a",
                    "level": YELLOW,
                    "text": (
                        "coverage of %s is %.3f, below %.0f%% of the median coverage of the other "
                        "two years (%.3f)"
                        % (
                            year,
                            value,
                            100 * THRESHOLDS["coverage_yellow_ratio"],
                            median_others,
                        )
                    ),
                }
            )
            verdict = _worse(verdict, YELLOW)
        else:
            reasons.append(
                {
                    "rule": "a",
                    "level": GREEN,
                    "text": "coverage of %s is %.3f against a median of %.3f for the other two years"
                    % (year, value, median_others),
                }
            )

    # rule b — the upper tail of the duration distribution of a year is cut.
    censoring = result.get("censoring") or {}
    for year in sorted(censoring):
        record = censoring[year]
        if record.get("p95_flag"):
            reasons.append(
                {
                    "rule": "b",
                    "level": RED,
                    "text": "the duration distribution of %s is cut at the top: %s" % (year, record.get("p95_reason")),
                }
            )
            verdict = _worse(verdict, RED)
        elif record.get("changepoint_flag"):
            reasons.append(
                {
                    "rule": "b",
                    "level": RED,
                    "text": "the duration distribution of %s has a hard ceiling: %s" % (year, record.get("changepoint_reason")),
                }
            )
            verdict = _worse(verdict, RED)
        else:
            reasons.append(
                {
                    "rule": "b",
                    "level": GREEN,
                    "text": "no censoring found in %s" % year,
                }
            )

    # rule c — the class mean shift, and the two rules that use it.
    shift_classes = result.get("shift_classes") or []
    holm_shift = (result.get("holm") or {}).get("shift") or {}
    shift_red_classes = []
    shift_yellow_classes = []
    for record in shift_classes:
        if not record.get("eligible"):
            continue
        estimate = record.get("estimate")
        if estimate is None:
            continue
        interval = record.get("ci")
        excludes_zero = bool(interval and interval[0] is not None and interval[1] is not None
                             and (interval[0] > 0 or interval[1] < 0))
        if not excludes_zero:
            continue
        if abs(estimate) >= THRESHOLDS["shift_yellow"]:
            shift_yellow_classes.append(record)
            if abs(estimate) >= THRESHOLDS["shift_red"]:
                shift_red_classes.append(record)
    if len(shift_red_classes) >= THRESHOLDS["min_classes_for_red_shift"] and holm_shift.get("reject"):
        reasons.append(
            {
                "rule": "c",
                "level": RED,
                "text": (
                    "the class mean shift reaches %.2f pooled standard deviations with a bootstrap "
                    "interval that excludes zero in %d position classes (%s) and the test survives "
                    "the family correction"
                    % (
                        THRESHOLDS["shift_red"],
                        len(shift_red_classes),
                        ", ".join(sorted(record["class"] for record in shift_red_classes)),
                    )
                ),
            }
        )
        verdict = _worse(verdict, RED)
    elif shift_yellow_classes and holm_shift.get("reject"):
        reasons.append(
            {
                "rule": "shift",
                "level": YELLOW,
                "text": (
                    "the class mean shift reaches %.2f pooled standard deviations with a bootstrap "
                    "interval that excludes zero in %d position class (%s)"
                    % (
                        THRESHOLDS["shift_yellow"],
                        len(shift_yellow_classes),
                        ", ".join(sorted(record["class"] for record in shift_yellow_classes)),
                    )
                ),
            }
        )
        verdict = _worse(verdict, YELLOW)
    elif shift_red_classes:
        reasons.append(
            {
                "rule": "shift",
                "level": GREEN,
                "text": (
                    "the class mean shift reaches %.2f pooled standard deviations in %d position "
                    "class (%s) but the test does not survive the family correction"
                    % (
                        THRESHOLDS["shift_red"],
                        len(shift_red_classes),
                        ", ".join(sorted(record["class"] for record in shift_red_classes)),
                    )
                ),
            }
        )
    elif shift_yellow_classes:
        reasons.append(
            {
                "rule": "shift",
                "level": GREEN,
                "text": (
                    "the class mean shift reaches %.2f pooled standard deviations in %d position "
                    "class (%s) but the test does not survive the family correction"
                    % (
                        THRESHOLDS["shift_yellow"],
                        len(shift_yellow_classes),
                        ", ".join(sorted(record["class"] for record in shift_yellow_classes)),
                    )
                ),
            }
        )

    # the log variance ratio rule.
    variance_classes = result.get("variance_classes") or []
    holm_variance = (result.get("holm") or {}).get("log_vr") or {}
    variance_hits = []
    for record in variance_classes:
        if not record.get("eligible"):
            continue
        estimate = record.get("estimate")
        if estimate is None:
            continue
        interval = record.get("ci")
        excludes_zero = bool(interval and interval[0] is not None and interval[1] is not None
                             and (interval[0] > 0 or interval[1] < 0))
        if not excludes_zero:
            continue
        if abs(estimate) >= THRESHOLDS["variance_ratio_yellow"]:
            variance_hits.append(record)
    if variance_hits and holm_variance.get("reject"):
        reasons.append(
            {
                "rule": "variance",
                "level": YELLOW,
                "text": (
                    "the log variance ratio reaches %.2f with a bootstrap interval that excludes "
                    "zero in %d position class (%s) and the test survives the family correction"
                    % (
                        THRESHOLDS["variance_ratio_yellow"],
                        len(variance_hits),
                        ", ".join(sorted(record["class"] for record in variance_hits)),
                    )
                ),
            }
        )
        verdict = _worse(verdict, YELLOW)
    elif variance_hits:
        reasons.append(
            {
                "rule": "variance",
                "level": GREEN,
                "text": (
                    "the log variance ratio reaches %.2f with a bootstrap interval that excludes "
                    "zero in %d position class (%s) but the test does not survive the family "
                    "correction"
                    % (
                        THRESHOLDS["variance_ratio_yellow"],
                        len(variance_hits),
                        ", ".join(sorted(record["class"] for record in variance_hits)),
                    )
                ),
            }
        )
    # the rank separation rule.
    rank_classes = result.get("rank_classes") or []
    holm_rank = (result.get("holm") or {}).get("rank") or {}
    rank_hits = []
    for record in rank_classes:
        if not record.get("eligible"):
            continue
        estimate = record.get("estimate")
        if estimate is None:
            continue
        if record.get("p_value") is None:
            continue
        if abs(estimate) >= THRESHOLDS["rank_separation_yellow"]:
            rank_hits.append(record)
    if rank_hits and holm_rank.get("reject"):
        reasons.append(
            {
                "rule": "rank",
                "level": YELLOW,
                "text": (
                    "the rank separation of two years reaches %.2f in absolute value with a "
                    "test that survives the family correction in %d position class (%s)"
                    % (
                        THRESHOLDS["rank_separation_yellow"],
                        len(rank_hits),
                        ", ".join(sorted(record["class"] for record in rank_hits)),
                    )
                ),
            }
        )
        verdict = _worse(verdict, YELLOW)
    elif rank_hits:
        reasons.append(
            {
                "rule": "rank",
                "level": GREEN,
                "text": (
                    "the rank separation of two years reaches %.2f in absolute value in %d "
                    "position class (%s) but the test does not survive the family correction"
                    % (
                        THRESHOLDS["rank_separation_yellow"],
                        len(rank_hits),
                        ", ".join(sorted(record["class"] for record in rank_hits)),
                    )
                ),
            }
        )

    # the single attempt rule.
    single_attempt_share = result.get("single_attempt_share") or {}
    for year in sorted(single_attempt_share):
        share = single_attempt_share[year]
        if share is None:
            continue
        if share > THRESHOLDS["single_attempt_yellow_share"]:
            reasons.append(
                {
                    "rule": "attempts",
                    "level": YELLOW,
                    "text": (
                        "%.0f%% of the athletes of %s contributed a single attempt, above the %.0f%% "
                        "limit"
                        % (
                            100 * share,
                            year,
                            100 * THRESHOLDS["single_attempt_yellow_share"],
                        )
                    ),
                }
            )
            verdict = _worse(verdict, YELLOW)

    return verdict, reasons
