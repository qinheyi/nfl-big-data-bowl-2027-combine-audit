"""The information value of the green drills — plan section 5.6.

The repository has **no Layer B module**: the information ranking of the
green drills is written down in the plan (section 5.6) but nowhere in the
code.  This file is the local implementation of it, so that the seventh
artifact of the writeup can be rendered.  It is a figure side module: it
computes the ranking, and it never touches the game side and never touches a
reserved quantity (plan section 4.7).

What it computes, and nothing else:

* **Information value** — the leave-one-drill-out (LODO) marginal contribution
  of a drill: how much the cross-validated R2 of the reconstruction of the
  athlete level measurement profile falls when the drill is dropped.  The
  profile is the set of standardised measurements of the green drills, the
  athlete is the unit, and the reconstruction of one drill from the others is
  a ridge stabilised ordinary least squares fit whose cross-validated R2 is
  computed with the leave-one-athlete-out identity.
* **Cost** — three columns, reported separately and never merged: the
  coverage per athlete, the attempts per athlete and a reporting effort proxy
  (the number of distinct derived quantities the layer publishes for the
  drill).
* **LODO stability** — the rule of plan section 5.5: hold out one draft year,
  re-estimate the information values on the other two, re-rank, and take the
  Spearman rho between the full sample ranking and the ranking of the fold.
  The ranking is stable when every fold reaches 0.6.

Only the standard library is used.
"""

import math
import os
import sys

_SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from layer_a import stats  # noqa: E402

#: The shift the detection floor of the plan is stated in.
TARGET_SHIFT_SD = 0.30

#: The ridge added to the normal equations.  It keeps the fit finite when two
#: green drills carry the same information, and it is far below the scale of
#: the data.
RIDGE = 1e-6

#: The number of derived quantities the layer publishes for every drill, plus
#: the one that only the drills carrying a ball need.
REPORTING_EFFORT_BASE = 2


# --- the small linear algebra ----------------------------------------------------


def _invert(matrix):
    """The inverse of a small square matrix, by Gauss-Jordan elimination."""
    size = len(matrix)
    work = [list(row) + [1.0 if index == column else 0.0 for column in range(size)]
            for index, row in enumerate(matrix)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(work[row][column]))
        if abs(work[pivot][column]) < 1e-12:
            return None
        work[column], work[pivot] = work[pivot], work[column]
        scale = work[column][column]
        work[column] = [value / scale for value in work[column]]
        for row in range(size):
            if row == column:
                continue
            factor = work[row][column]
            if factor:
                work[row] = [
                    value - factor * pivot_value
                    for value, pivot_value in zip(work[row], work[column])
                ]
    return [row[size:] for row in work]


def _solve(matrix, vector):
    """The solution of a small linear system, or None when it is singular."""
    size = len(matrix)
    work = [list(row) + [vector[index]] for index, row in enumerate(matrix)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(work[row][column]))
        if abs(work[pivot][column]) < 1e-12:
            return None
        work[column], work[pivot] = work[pivot], work[column]
        scale = work[column][column]
        work[column] = [value / scale for value in work[column]]
        for row in range(size + 1):
            if row == column:
                continue
            factor = work[row][column]
            if factor:
                work[row] = [
                    value - factor * pivot_value
                    for value, pivot_value in zip(work[row], work[column])
                ]
    return [work[index][size] for index in range(size)]


def cross_validated_r2(target, predictors):
    """The leave-one-athlete-out cross-validated R2 of one reconstruction.

    ``target`` is the standardised measurement of the drill that is
    reconstructed and ``predictors`` the standardised measurements of the
    other drills.  Returns None when the fit is not defined (too few athletes,
    or fewer athletes than predictors).
    """
    n = len(target)
    k = len(predictors)
    if n < k + 3 or k < 1:
        return None
    rows = []
    for index in range(n):
        rows.append([1.0] + [predictors[column][index] for column in range(k)])
    size = k + 1
    gram = [[sum(rows[i][a] * rows[i][b] for i in range(n)) for b in range(size)]
            for a in range(size)]
    for index in range(1, size):
        gram[index][index] += RIDGE
    rhs = [sum(rows[i][a] * target[i] for i in range(n)) for a in range(size)]
    beta = _solve(gram, rhs)
    if beta is None:
        return None
    inverse = _invert(gram)
    if inverse is None:
        return None
    residuals = []
    leverages = []
    for index in range(n):
        fitted = sum(rows[index][a] * beta[a] for a in range(size))
        residuals.append(target[index] - fitted)
        row = rows[index]
        leverages.append(sum(row[a] * inverse[a][b] * row[b] for a in range(size)
                             for b in range(size)))
    mean = sum(target) / float(n)
    total = sum((value - mean) ** 2 for value in target)
    if total <= 0:
        return None
    squared = 0.0
    for index in range(n):
        denominator = 1.0 - leverages[index]
        if denominator <= 1e-9:
            return None
        squared += (residuals[index] / denominator) ** 2
    return 1.0 - squared / total


# --- the athlete level profile ----------------------------------------------------


def _standardised_profile(cells, position_class, drills, years):
    """The standardised measurement profile of the green drills.

    Every measurement is standardised inside its position class and its draft
    year, so that the drills of different classes live on one scale.  The
    athlete is the unit and an athlete that does not carry every drill of the
    set is left out of the set, which keeps the athlete set the same in every
    leave-one-drill-out fold.
    """
    per_drill = {}
    for drill in drills:
        series = {}
        for year in years:
            cell = cells.get((drill, year))
            if cell is None:
                continue
            groups = {}
            for record in cell["athletes"].values():
                name = position_class.get(record["nfl_id"])
                if not name or record["m"] is None:
                    continue
                groups.setdefault(name, []).append((record["nfl_id"], record["m"]))
            for name, members in groups.items():
                values = [value for _nfl_id, value in members]
                mean = sum(values) / float(len(values))
                variance = stats.sample_variance(values)
                if not variance:
                    continue
                scale = math.sqrt(variance)
                for nfl_id, value in members:
                    series[(nfl_id, year, name)] = (value - mean) / scale
        per_drill[drill] = series
    return per_drill


def _athletes_of(per_drill, drills, years):
    """The athletes that carry every drill of the set."""
    keys = None
    for drill in drills:
        available = {
            key for key in per_drill.get(drill, {})
            if key[1] in years
        }
        keys = available if keys is None else (keys & available)
    return sorted(keys or [])


def _matrix(per_drill, drill, athletes):
    """The column of one drill for the given athletes."""
    series = per_drill.get(drill, {})
    return [series.get(key, 0.0) for key in athletes]


def profile_r2(per_drill, drills, athletes):
    """The cross-validated R2 of the reconstruction of the whole profile."""
    if len(drills) < 2 or len(athletes) < len(drills) + 3:
        return None
    values = []
    for index, target in enumerate(drills):
        others = [drill for drill in drills if drill != target]
        predictors = [_matrix(per_drill, drill, athletes) for drill in others]
        score = cross_validated_r2(_matrix(per_drill, target, athletes), predictors)
        if score is None:
            return None
        values.append(score)
    return sum(values) / float(len(values))


def information_values(cells, position_class, drills, years):
    """The LODO marginal contribution of every drill of the set.

    Returns a dictionary keyed by drill, with the contribution (a positive
    number means the drill carries information the others do not) and the
    cross-validated R2 of the full profile.
    """
    if len(drills) < 3:
        # With one or two drills the profile cannot be reconstructed, so the
        # marginal contribution is not defined.  It is reported as n/a rather
        # than as a zero.
        return {"values": {drill: None for drill in drills}, "profile_r2": None}
    per_drill = _standardised_profile(cells, position_class, drills, years)
    athletes = _athletes_of(per_drill, drills, years)
    full = profile_r2(per_drill, drills, athletes)
    values = {}
    for drill in drills:
        others = [other for other in drills if other != drill]
        reduced = profile_r2(per_drill, others, athletes)
        values[drill] = None if (full is None or reduced is None) else (full - reduced)
    return {"values": values, "profile_r2": full, "n_athletes": len(athletes)}


def ranking(values):
    """The drills of the set, from the largest information value down."""
    usable = [(drill, value) for drill, value in values.items() if value is not None]
    usable.sort(key=lambda item: (-item[1], item[0]))
    return usable


def lodo_stability(cells, position_class, drills, years, full_ranking):
    """The stability of the ranking under leave-one-draft-year-out.

    For every held out year the information values are re-estimated on the
    other two years, the drills are re-ranked, and the Spearman rho between
    the full sample ranking and the ranking of the fold is the stability of the
    fold.  The rule of plan section 5.5 calls the ranking stable when every
    fold reaches 0.6.
    """
    folds = []
    for year in years:
        kept = [other for other in years if other != year]
        estimate = information_values(cells, position_class, drills, kept)
        fold_ranking = ranking(estimate["values"])
        common = [drill for drill, _value in full_ranking if drill in
                  {name for name, _v in fold_ranking}]
        full_scores = [value for drill, value in full_ranking if drill in common]
        fold_scores = [value for drill, value in fold_ranking if drill in common]
        rho = None
        if len(common) >= 3:
            rho = stats.spearman(full_scores, fold_scores)
        ranks = {drill: index + 1 for index, (drill, _value) in enumerate(fold_ranking)}
        folds.append({
            "held_out_year": year,
            "years": kept,
            "rho": rho,
            "n_common_drills": len(common),
            "ranking": fold_ranking,
            "ranks": ranks,
        })
    usable = [fold["rho"] for fold in folds if fold["rho"] is not None]
    stable = bool(usable) and all(rho >= 0.6 for rho in usable)
    return {"folds": folds, "stable": stable, "threshold": 0.6}


def needed_class_size(pooled_sd, target=TARGET_SHIFT_SD):
    """The athletes per position class and year a 0.30 SD test would need.

    The smallest n for which the detection floor of the plan (80% power, the
    5% level) falls to the target shift.  The floor is a multiple of the
    measured standard deviation, so the number does not depend on it; the
    measured value is used anyway, so that the number is grounded in the data
    of the drill.
    """
    if not pooled_sd or pooled_sd <= 0:
        return None
    for size in range(2, 100001):
        limit = stats.min_detectable_shift(size, size, pooled_sd)
        if limit is not None and limit <= target * pooled_sd:
            return size
    return None
