"""Comparability statistics for Layer A (definitions D9-D12).

Every statistic in this module is computed on the athlete level metric
``m(a, d, y)`` — the median of the athlete's attempt durations inside one
``(drill_name, draft_year)`` cell — with two documented exceptions: the duration
median and the duration inter quartile range are computed on attempt durations
and are labelled as such wherever they are reported.

Only the Python standard library is used.
"""

import math
import random
from statistics import NormalDist

# --- fixed run parameters -----------------------------------------------------

#: Seed of the resampling. Written into the report so that a run can be repeated.
DEFAULT_SEED = 20261210

#: Number of resamples of every interval (D10).
N_BOOTSTRAP = 2000

#: Two sided level of every interval.
ALPHA = 0.05

#: Percentile bounds of a two sided 95% interval.
CI_LOW_FRACTION = 0.025
CI_HIGH_FRACTION = 0.975

#: Power used for the detection limit (D12).
DETECTION_POWER = 0.80

#: A year pair has to hold at least this many position classes with usable
#: members before it carries the invariance statistics of a drill (D14). One
#: class is enough: a pair without any usable class is reported as n/a with the
#: reason and its per class values are still printed.
MIN_POSITION_CLASSES_PER_PAIR = 1

#: The tolerance of a comparison of two durations, in seconds. The timestamps of
#: the file are seconds of the epoch, so a duration carries about half a
#: microsecond of rounding. A comparison that is closer than that is a tie.
FLOAT_TOLERANCE = 1e-6


# --- elementary statistics ----------------------------------------------------


def mean(values):
    """Arithmetic mean, or None for an empty list."""
    if not values:
        return None
    return sum(values) / float(len(values))


def sample_variance(values):
    """Sample variance with n - 1 in the denominator, or None when n < 2."""
    if len(values) < 2:
        return None
    average = mean(values)
    return sum((value - average) ** 2 for value in values) / float(len(values) - 1)


def percentile(values, fraction):
    """Percentile of a list, linear interpolation between the two neighbours."""
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = fraction * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    weight = position - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def interquartile_range(values):
    """Inter quartile range of a list."""
    if not values:
        return None
    return percentile(values, 0.75) - percentile(values, 0.25)


def average_ranks(values):
    """Ranks of a list, ties sharing the average of the ranks they span."""
    order = sorted(range(len(values)), key=lambda index: values[index])
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and values[order[end + 1]] == values[order[start]]:
            end += 1
        average = (start + end + 2) / 2.0
        for position in range(start, end + 1):
            ranks[order[position]] = average
        start = end + 1
    return ranks


def pearson(left, right):
    """Pearson correlation of two equal length lists, or None when undefined."""
    if len(left) != len(right) or len(left) < 2:
        return None
    left_mean = mean(left)
    right_mean = mean(right)
    numerator = sum((a - left_mean) * (b - right_mean) for a, b in zip(left, right))
    left_scale = math.sqrt(sum((a - left_mean) ** 2 for a in left))
    right_scale = math.sqrt(sum((b - right_mean) ** 2 for b in right))
    if left_scale == 0 or right_scale == 0:
        return None
    return numerator / (left_scale * right_scale)


def spearman(left, right):
    """Spearman rank correlation of two equal length lists."""
    if len(left) != len(right) or len(left) < 2:
        return None
    return pearson(average_ranks(left), average_ranks(right))


def mann_whitney_u(values_y1, values_y2):
    """The Mann-Whitney U of two groups, counted on the pooled ranks.

    ``U`` is the number of pairs in which an athlete of the second year beats an
    athlete of the first year. Ties count as half a pair, which is what the
    average ranks of the pooled sample give. The ranks of the pooled sample are
    the ones of the metric of both years together, so the statistic does not
    depend on the order of the two groups.
    """
    n1 = len(values_y1)
    n2 = len(values_y2)
    if n1 == 0 or n2 == 0:
        return None
    pooled = list(values_y1) + list(values_y2)
    ranks = average_ranks(pooled)
    rank_sum_second = sum(ranks[n1:])
    return rank_sum_second - n2 * (n2 + 1) / 2.0


def rank_separation_r(values_y1, values_y2):
    """Rank-biserial correlation of the athlete metric between two years.

    ``r = 2U / (n1 * n2) - 1`` with the Mann-Whitney U of :func:`mann_whitney_u`.
    The value lies in [-1, 1]; 0 means the two years are indistinguishable in the
    rank order of the class, 1 means every athlete of the second year beats
    every athlete of the first.

    Returns None when either year holds fewer than two athletes.
    """
    n1 = len(values_y1)
    n2 = len(values_y2)
    if n1 < 2 or n2 < 2:
        return None
    u = mann_whitney_u(values_y1, values_y2)
    if u is None:
        return None
    return 2.0 * u / (n1 * n2) - 1.0


def mann_whitney_p_value(values_y1, values_y2, u=None):
    """Normal approximation of the Mann-Whitney U test, with continuity correction.

    The variance carries the correction of the tied ranks of the pooled sample.
    Returns None when either year holds fewer than two athletes.
    """
    n1 = len(values_y1)
    n2 = len(values_y2)
    if n1 < 2 or n2 < 2:
        return None
    if u is None:
        u = mann_whitney_u(values_y1, values_y2)
    if u is None:
        return None
    total = n1 + n2
    counts = {}
    for value in list(values_y1) + list(values_y2):
        counts[value] = counts.get(value, 0) + 1
    tie_term = sum(count ** 3 - count for count in counts.values())
    variance = n1 * n2 * (total + 1) / 12.0 - (
        n1 * n2 * tie_term / (12.0 * total * (total - 1))
    )
    if variance <= 0:
        return None
    centre = n1 * n2 / 2.0
    z = (abs(u - centre) - 0.5) / math.sqrt(variance)
    if z < 0:
        z = 0.0
    return 2.0 * (1.0 - NormalDist().cdf(z))


def rank_correlation_across_years(values_y1, values_y2):
    """Auxiliary scale: the correlation of the pooled ranks with the year label.

    This is the auxiliary reading of the separation between two years, kept for
    the appendix of the report. The statistic of the rules is
    :func:`rank_separation_r`, which reaches 1 and -1 under a perfect
    separation; this one cannot exceed
    ``sqrt(3 * n1 * n2 / (N * N - 1))``, which stays below 0.9 for the class
    sizes of this layer, so it cannot carry a threshold of its own.

    Returns None when either year holds fewer than two athletes.
    """
    if len(values_y1) < 2 or len(values_y2) < 2:
        return None
    pooled = list(values_y1) + list(values_y2)
    labels = [0.0] * len(values_y1) + [1.0] * len(values_y2)
    return pearson(average_ranks(pooled), labels)


def pooled_sd(values_y1, values_y2):
    """Pooled standard deviation used by the class mean shift (D9)."""
    var_y1 = sample_variance(values_y1)
    var_y2 = sample_variance(values_y2)
    if var_y1 is None or var_y2 is None:
        return None
    return math.sqrt((var_y1 + var_y2) / 2.0)


def class_mean_shift(values_y1, values_y2):
    """Class mean shift in pooled standard deviation units (D9).

    ``(mean(m | p, y2) - mean(m | p, y1)) / pooled_SD`` with
    ``pooled_SD = sqrt((var(m | p, y1) + var(m | p, y2)) / 2)``.
    """
    average_y1 = mean(values_y1)
    average_y2 = mean(values_y2)
    scale = pooled_sd(values_y1, values_y2)
    if average_y1 is None or average_y2 is None or not scale:
        return None
    return (average_y2 - average_y1) / scale


def log_variance_ratio(values_y1, values_y2):
    """Logarithm of the variance ratio between two years of one class (D9)."""
    var_y1 = sample_variance(values_y1)
    var_y2 = sample_variance(values_y2)
    if var_y1 is None or var_y2 is None or var_y1 <= 0 or var_y2 <= 0:
        return None
    return math.log(var_y2 / var_y1)


# --- resampling ----------------------------------------------------------------


def resample(population, rng):
    """Draw a bootstrap sample with replacement, keeping the order stable."""
    size = len(population)
    if size == 0:
        return []
    return [population[rng.randrange(size)] for _ in range(size)]


def summarize_bootstrap(point, replicates, alpha=ALPHA):
    """Summarise a bootstrap distribution.

    The interval is the percentile interval of the resamples (D10). The p value
    is the two sided normal approximation built from the bootstrap standard
    error: an empirical p value from 2,000 resamples cannot resolve the
    Bonferroni threshold of a family of more than fifty tests, so the
    approximation is used for the family correction and the percentile interval
    is reported next to it.
    """
    usable = [value for value in replicates if value is not None]
    result = {
        "estimate": point,
        "n_replicates": len(usable),
        "ci_low": None,
        "ci_high": None,
        "bootstrap_se": None,
        "p_value": None,
    }
    if len(usable) < 2:
        return result
    result["ci_low"] = percentile(usable, alpha / 2.0)
    result["ci_high"] = percentile(usable, 1.0 - alpha / 2.0)
    variance = sample_variance(usable)
    if variance is not None:
        standard_error = math.sqrt(variance)
        result["bootstrap_se"] = standard_error
        if point is not None and standard_error > 0:
            z = point / standard_error
            result["p_value"] = 2.0 * (1.0 - NormalDist().cdf(abs(z)))
        elif point is not None:
            result["p_value"] = 0.0
    return result


def bootstrap_classes(class_records, n_boot=N_BOOTSTRAP, seed=DEFAULT_SEED, alpha=ALPHA):
    """Resample every position class of one drill and year pair (D10).

    ``class_records`` is a list of dictionaries with the keys ``name``, ``y1`` and
    ``y2``; ``y1`` and ``y2`` hold the athlete records of that position class in
    the two years. Every class is resampled inside itself, so a class never
    borrows athletes from another class, and an athlete is drawn with all of its
    attempts, so a single athlete cannot inflate the precision.

    Returns a dictionary keyed by class name with the resampled distributions of
    the three statistics.
    """
    replicates = {}
    for record in class_records:
        replicates[record["name"]] = {"shift": [], "log_vr": [], "rank": []}
    for record in class_records:
        # every position class is resampled inside itself, with its own stream
        # of the seed, so one class never influences another one.
        class_rng = random.Random("%s|%s" % (seed, record["name"]))
        for _ in range(n_boot):
            sample_y1 = [item["m"] for item in resample(record["y1"], class_rng)]
            sample_y2 = [item["m"] for item in resample(record["y2"], class_rng)]
            replicates[record["name"]]["shift"].append(class_mean_shift(sample_y1, sample_y2))
            replicates[record["name"]]["log_vr"].append(log_variance_ratio(sample_y1, sample_y2))
            replicates[record["name"]]["rank"].append(rank_separation_r(sample_y1, sample_y2))
    return replicates


# --- family correction --------------------------------------------------------


def holm_bonferroni(p_values, alpha=ALPHA):
    """Holm-Bonferroni step down correction over a family of tests (D10).

    ``p_values`` maps a test name to its p value; a test whose p value is None
    is not part of the family and is never rejected. Returns a dictionary with
    the p value, the threshold the test was compared against and the decision.
    """
    family = [(name, value) for name, value in p_values.items() if value is not None]
    family.sort(key=lambda item: item[1])
    size = len(family)
    decisions = {}
    still_rejecting = True
    for index, (name, value) in enumerate(family):
        threshold = alpha / float(size - index)
        reject = bool(still_rejecting and value <= threshold)
        if not reject:
            still_rejecting = False
        decisions[name] = {"p_value": value, "threshold": threshold, "reject": reject}
    for name, value in p_values.items():
        if value is None:
            decisions[name] = {"p_value": None, "threshold": None, "reject": False}
    return decisions


# --- detection limit and censoring -------------------------------------------


def min_detectable_shift(n_y1, n_y2, standard_deviation, alpha=ALPHA, power=DETECTION_POWER):
    """Smallest mean difference the class mean test can detect (D12).

    The limit uses the measured variance and the measured sample sizes of the
    two years of one position class. Returns None when the class cannot support
    the comparison.
    """
    if n_y1 < 2 or n_y2 < 2 or not standard_deviation or standard_deviation <= 0:
        return None
    z_alpha = NormalDist().inv_cdf(1.0 - alpha / 2.0)
    z_power = NormalDist().inv_cdf(power)
    return (z_alpha + z_power) * standard_deviation * math.sqrt(
        1.0 / float(n_y1) + 1.0 / float(n_y2)
    )


def p95_censoring_flag(p95_value, other_p95_values, tolerance=FLOAT_TOLERANCE):
    """Upper tail censoring of one year against the other two years (D11 a).

    The year is flagged when its 95th percentile is below 75% of the median of
    the other years' 95th percentiles. The comparison carries the tolerance of
    the timestamps, so a value that ties with the limit is not flagged. Returns
    (flag, reason).
    """
    if p95_value is None:
        return None, "no 95th percentile for this year"
    if len(other_p95_values) < 2:
        return None, "fewer than two comparison years available"
    threshold = 0.75 * percentile(other_p95_values, 0.5)
    if p95_value < threshold - tolerance:
        return True, "p95 below 75% of the median of the other years' p95"
    return False, "p95 at or above 75% of the median of the other years' p95"


def changepoint_scan(values, n_athletes=None, min_athletes=None,
                     gap_ratio_limit=0.15, mass_limit=0.05):
    """Look for a hard ceiling in the upper tail of a duration distribution (D11 b).

    The rule of section 5.2 is about a distribution that is **truncated at the
    upper end**: a hard ceiling is a gap at the *top* of the distribution, and
    the attempts that sit above the gap are the ones that piled up against the
    ceiling.  The scan therefore reads the gaps of the **upper tail** only: a
    gap counts as a candidate when at least half of the cell is at or below
    it, so the isolated short attempt that sits under the body of the
    distribution cannot be read as a ceiling.

    The largest candidate gap is measured as a share of the range of the
    distribution.  The cell is flagged when that share is above the limit and
    at least the required share of the attempts still sits above the gap.

    A cell that holds fewer than `min_athletes` athletes carries no reported
    statistic of the layer (D14) and cannot establish a ceiling: the flag is
    then ``None`` (not evaluated) rather than ``False``.

    Returns a dictionary.
    """
    if min_athletes is not None and n_athletes is not None and n_athletes < min_athletes:
        return {
            "gap": None,
            "range": None,
            "gap_ratio": None,
            "mass_above": None,
            "flag": None,
            "reason": "the cell holds fewer than %d athletes" % min_athletes,
        }
    if len(values) < 2:
        return {
            "gap": None,
            "range": None,
            "gap_ratio": None,
            "mass_above": None,
            "flag": None,
            "reason": "fewer than two attempts",
        }
    ordered = sorted(values)
    spread = ordered[-1] - ordered[0]
    if spread <= 0:
        return {
            "gap": 0.0,
            "range": 0.0,
            "gap_ratio": 0.0,
            "mass_above": 1.0,
            "flag": False,
            "reason": "zero range, no gap to scan",
        }
    size = len(ordered)
    gap = 0.0
    lower = ordered[0]
    for index in range(size - 1):
        # only the gaps of the upper tail are candidates: at least half of the
        # cell has to be at or below the gap for the gap to be a ceiling
        if (index + 1) * 2 < size:
            continue
        candidate = ordered[index + 1] - ordered[index]
        if candidate > gap:
            gap = candidate
            lower = ordered[index]
    mass_above = sum(1 for value in ordered if value > lower) / float(size)
    ratio = gap / spread
    flag = bool(ratio > gap_ratio_limit and mass_above >= mass_limit)
    if flag:
        reason = "largest gap of the upper tail above the limit with enough attempts above it"
    elif ratio > gap_ratio_limit:
        reason = "largest gap of the upper tail above the limit but too few attempts above it"
    else:
        reason = "no gap of the upper tail above the limit"
    return {
        "gap": gap,
        "range": spread,
        "gap_ratio": ratio,
        "mass_above": mass_above,
        "flag": flag,
        "reason": reason,
    }
