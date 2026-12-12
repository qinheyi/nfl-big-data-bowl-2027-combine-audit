# The oracle and shortcut cases of the Layer A verdict rules

Audit of the section 5.2 rules of `nfl/plan/analysis_plan.md` against the frozen
code of `nfl/src/layer_a/verdicts.py`.

> **Two states.** The table below was written against the **frozen** engine
> (`1d3b573`, the commit `1d3b573`): **45 of the 50 cases passed and 5
> failed**, and the 5 failures were the defects the audit found. After the
> rev. 4 fixes (**D1, D2, D3, D4, D5, D7**; **D6** is a disclosure and is not
> fixed) **all 50 pass**. The rows that changed are marked; see
> `nfl/CHANGELOG.md` for the fixes and the verdict comparison.

* the freeze this audit examined: commit `1d3b573`, the commit `1d3b573`,
  freeze `2026-12-12T00:40:38Z`, the file count of that freeze, verified with (the current freeze is the one named in `plan/FREEZE.md`; the hash below is the one this audit ran against)
  `python3 src/11_freeze_hash.py --root . --check` → `OK: the file count of that freeze match`
* the harness: `nfl/audits/verdict_cases.py` (cases), `nfl/audits/realcase.py`
  (the real data file sets), `nfl/audits/verdict_audit.md` (the report)
* run it with `python3 nfl/audits/verdict_cases.py`; `--unit`, `--integration`
  and `--list` narrow it down

**Every case is `{inputs, expected, tolerance, failure_message}`.** The case
registry is `CASES` and `INTEGRATION_CASES` in `verdict_cases.py`; the table
below is that registry, written out.

## The two levels

| level | what it measures | the data it runs on |
| --- | --- | --- |
| `unit` | the rule itself: does it fire, at which level, with which reason | `verdicts.evaluate_drill()` and the statistics of `stats`, driven directly |
| `integration` | the wiring: does the rule still fire on the way out of the pipeline | the frozen `run_layer_a.py` over a Combine file set built on the **real** files of `nfl/data/raw/` |

### What the integration data is, and what is synthetic in it

Mocking the data layer is not allowed, so the integration file sets are built
from the real files:

* the athlete identities, the draft years and the position classes come from
  the **real** `players.csv` and `combine_results.csv`, copied verbatim, so the
  denominators of the coverage rule are the real ones;
* the drill names are **real** drill names of the delivered file
  (`GAUNTLET_DRILL`, `FORTY_YARD_DASH`, …);
* the attempt durations are the **real measured durations** of the real attempts
  of the real athletes, read out of the real `combine_tracking.csv`.

What is synthetic: the **frame rows**. The code under audit needs one row per
10 Hz frame, so a real duration is re-emitted as a run of frames that starts at
a synthetic timestamp and has the real duration. The `exchangeable` base
re-assigns the real measured durations of the 2023 cohort of a class to the
2024 and 2025 cohorts of the same class, in `nfl_id` order, so that the three
years are exchangeable **by construction** — that re-assignment is a synthetic
pairing and is written into the `PROVENANCE.json` of every built file.

**Every file this audit builds is a synthetic sample and is used only to
exercise the decision logic. No statistic reported anywhere is computed on one
of them except the case outcomes stated here.**

## The base states

`exchangeable` — the oracle base. Every year of a class carries the same
multiset of athlete metrics, so the class mean shift is exactly `0.0`, the log
variance ratio exactly `0.0` and the rank separation exactly `0.0`. Measured on
the real pipeline:

```
INT-ORACLE-EXCHANGEABLE  GAUNTLET_DRILL: GREEN [none] shift=0.0 rank=0.0 p95=False cp=False
                          FORTY_YARD_DASH: GREEN [none] shift=0.0 rank=0.0 p95=False cp=False
```

The modifiers applied on top of it:

| modifier | what it does |
| --- | --- |
| `shift:40%` | every duration of the year is multiplied by 1.40 |
| `truncate:50%` | every duration of the year is multiplied by 0.50 |
| `addsd:0.35` | every duration of the year is moved by 0.35 pooled standard deviations of the class, so the class mean shift is known by construction |
| `drop:40%` | only the first 40% of the athletes of the year take part |
| `longtail` | one athlete of the year takes one very long attempt, so the upper tail is long rather than cut; the athlete metric does not move (it is the median of three attempts) |

---

# RED 1 — coverage in a year below 50% of the median of the other two years

`verdicts.py` lines 156–173, reason `rule = "a"`, level RED.
Threshold: `THRESHOLDS["coverage_red_ratio"] = 0.50`
(`plan/thresholds.json` → `constants.coverage_red_ratio`).

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `RED1-ORACLE` | oracle | coverage 1.000 / 1.000 / 1.000 | `GREEN`, rule `a` not fired | exact | the coverage of every year is equal, so rule a must not fire | **PASS** |
| `RED1-SHORTCUT` | shortcut | coverage 1.000 / **0.400** / 1.000 | `RED`, rule `a` at RED | exact | a year whose coverage is 40% of the median of the other two years must be RED | **PASS** |
| `RED1-BOUNDARY-050` | oracle (boundary) | coverage 1.000 / **0.500** / 1.000 | `YELLOW`, rule `a` **not** at RED | exact | a coverage of exactly 50% of the median is not below 50%, so rule a must not be RED | **PASS** |
| `RED1-BOUNDARY-0499` | shortcut (boundary) | coverage 1.000 / **0.4999** / 1.000 | `RED`, rule `a` at RED | exact | a coverage just below 50% of the median must be RED | **PASS** |

The comparison is `<` in the code (`verdicts.py:156`), so exactly 50% is not RED.
The 40%-of-the-median case the task names is `RED1-SHORTCUT`.

# RED 2a — the upper tail of the duration distribution of a year is cut

`verdicts.py` lines 206–214, reason `rule = "b"`, level RED.
Threshold: `THRESHOLDS["censoring_p95_ratio"] = 0.75`, applied by
`stats.p95_censoring_flag`.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `RED2A-ORACLE` | oracle | p95 10.000 vs the other two at 10.000, 10.000 | flag `False` | exact | a year whose p95 matches the other two years must not be flagged | **PASS** |
| `RED2A-SHORTCUT` | shortcut | p95 7.000 vs 10.000, 10.000 (limit 7.500) | flag `True` | exact | a p95 below 75% of the median of the other two years must be flagged | **PASS** |
| `RED2A-BOUNDARY` | oracle (boundary) | p95 **7.500** vs 10.000, 10.000 | flag `False` | exact | a p95 exactly at 75% of the median of the other two years must not be flagged | **PASS** |

# RED 2b — a hard ceiling in the duration distribution (change-point scan)

`verdicts.py` lines 215–223, reason `rule = "b"`, level RED.
Thresholds: `THRESHOLDS["changepoint_gap_ratio"] = 0.15`,
`THRESHOLDS["changepoint_min_mass"] = 0.05`, applied by `stats.changepoint_scan`.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `RED2B-SHORTCUT` | shortcut | 80 attempts: a body 1.0…10.0 and 40 attempts at 12.0 | flag `True` | exact | a distribution with a hard ceiling and enough attempts above it must be flagged | **PASS** (gap_ratio 0.1818, mass_above 0.5000) |
| `RED2B-ORACLE-TAIL` | oracle | 41 attempts: a body 1.0…10.0 and **one** attempt at 100.0 | flag `False` | exact | a distribution with a long tail but fewer than 5% of the attempts above the gap must NOT be flagged: a long tail is not a ceiling | **PASS** (gap_ratio 0.9091, mass_above 0.0244) |
| `RED2B-TAIL-MASS` | shortcut | 100 attempts: a body 1.0…10.0 and 10 attempts at 100.0 | flag `True` | exact | a long tail that carries 5% of the attempts IS flagged, because the pre-registered rule (D11) reads the largest gap and the mass above it | **PASS** (gap_ratio 0.9091, mass_above 0.1000) |
| `RED2B-ORACLE-BOTTOM-GAP` | oracle | the shape of the real `SHORT_SHUTTLE` 2023 cell: one attempt at 3.00 s and a continuous body 4.40…6.80 s | flag `False` | exact | a distribution whose largest gap is at the BOTTOM has no ceiling and must NOT be flagged | **FAIL** on the frozen engine (gap_ratio 0.3721, mass_above **0.9846**) → **PASS** after **D1** (the scan reads the upper tail only) |
| `RED2B-ORACLE-SMALL-CELL` | oracle | the three attempts of the real `FOUR_BAG_SHUFFLE_DRILL` 2023 cell: 11.2, 12.3, 12.7, with `n_athletes = 3` and the floor `min_athletes = 10` | flag `None` (not evaluated) | exact | a cell of three attempts cannot establish a ceiling | **FAIL** on the frozen engine (gap_ratio 0.7333, mass_above 0.6667) → **PASS** after **D3** (the scan is not evaluated below `min_class_size`) |

### The truncation / long-tail discrimination, end to end

The two modifiers are the same body of real durations with different upper
tails, and they are told apart by the pipeline:

| integration case | kind | inputs | expected | failure message | result |
| --- | --- | --- | --- | --- | --- |
| `INT-ORACLE-LONG-TAIL` | oracle | `GAUNTLET_DRILL`, 2024 = `exchangeable+longtail` | `GREEN`, rule `b` not fired | a long tail is not a cut: the truncation rule must not fire on a distribution whose upper tail is long rather than cut | **PASS** — `GREEN [none]`, p95 `False`, cp `False` |
| `INT-SHORTCUT-TRUNCATION` | shortcut | `GAUNTLET_DRILL`, 2024 = `exchangeable+truncate:50%` | `RED`, rule `b` fired | a year whose durations are cut in half must be RED on the truncation rule | **PASS** — `RED [b, c, variance, rank]`, p95 `True` on 2024 |

The long tail is **not** confused with the cut: the long tail leaves the p95
where it was and the ceiling scan sees a gap with only 2.4% of the mass above
it, while the cut halves the p95 and trips the p95 branch.

# RED 3 — the class mean shift

`verdicts.py` lines 253–270, reason `rule = "c"`, level RED.
Thresholds: `THRESHOLDS["shift_red"] = 0.30`,
`THRESHOLDS["min_classes_for_red_shift"] = 2`, and the interval must exclude
zero. The family correction must reject.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `RED3-SHORTCUT` | shortcut | DB 0.35 ci (0.20, 0.50); WR 0.32 ci (0.18, 0.46); Holm rejects | `RED`, rule `c` at RED | exact | a shift of 0.30 pooled SD with an interval that excludes zero, in two position classes, must be RED | **PASS** |
| `RED3-ORACLE-ONECLASS` | oracle | DB 0.35 only | `YELLOW` | exact | a shift of 0.30 pooled SD in one position class only is not RED: the rule needs two classes | **PASS** |
| `RED3-ORACLE-CI` | oracle | DB 0.35 and WR 0.32, both intervals crossing zero | `GREEN` | exact | a shift of 0.30 pooled SD whose interval crosses zero is not RED | **PASS** |
| `RED3-BOUNDARY-030` | oracle (boundary) | DB **0.30** ci (0.20, 0.40) | `YELLOW` (reaches the limit, one class) | exact | a shift of exactly 0.30 pooled SD reaches the red limit (the comparison is `>=`) but in one class it is YELLOW, not RED | **PASS** |
| `RED3-ORACLE-INELIGIBLE` | oracle | two classes at 0.90 and 0.80, both `eligible = False` | `GREEN` | exact | a class with fewer than 10 athletes in one of the two years is reported but excluded from the pass/fail rules (D9) | **PASS** |

End to end:

| integration case | kind | inputs | expected | failure message | result |
| --- | --- | --- | --- | --- | --- |
| `INT-SHORTCUT-SHIFT-RED` | shortcut | `FORTY_YARD_DASH`, 2025 = `exchangeable+addsd:0.60` | `RED`, rule `c` fired | a class mean shift of 0.60 pooled SD that holds in two position classes must be RED on rule c | **PASS** — `RED [c, rank]`, shift 0.597432 |

# RED 4 — the drill is one of the two the host names as not repetition consistent

`verdicts.py` lines 113–125, reason `rule = "d"`, level RED, unconditional.
Source: `verdicts.HOST_NAMED_DRILLS`, the two drills of `plan/drills.lock.json`
with `host_named_not_repetition_consistent = true`.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `RED4-SHORTCUT-BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION` | shortcut | that drill, every number clean | `RED`, rule `d` | exact | the drill is RED whatever the numbers say | **PASS** |
| `RED4-SHORTCUT-PASS_RUSH_DROP` | shortcut | that drill, every number clean | `RED`, rule `d` | exact | the drill is RED whatever the numbers say | **PASS** |
| `RED4-ORACLE` | oracle | `FORTY_YARD_DASH`, every number clean | `GREEN`, rule `d` not fired | exact | a drill the host does not name must not be RED on rule d | **PASS** |

Both drill names are present in the real `combine_tracking.csv`, so the rule
does reach the data.

# YELLOW 1 — the class mean shift

`verdicts.py` lines 271–287, reason `rule = "shift"`, level YELLOW.
Threshold: `THRESHOLDS["shift_yellow"] = 0.15`.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `YEL1-SHORTCUT` | shortcut | DB 0.20 ci (0.10, 0.30), Holm rejects | `YELLOW`, rule `shift` | exact | a shift of 0.15 pooled SD with an interval that excludes zero must be YELLOW | **PASS** |
| `YEL1-BOUNDARY-015` | shortcut (boundary) | DB **0.15** ci (0.05, 0.25) | `YELLOW`, rule `shift` | exact | a shift of exactly 0.15 pooled SD reaches the yellow limit (the comparison is `>=`) and must be YELLOW | **PASS** |
| `YEL1-ORACLE-014` | oracle | DB 0.14 ci (0.05, 0.25) | `GREEN` | exact | a shift of 0.14 pooled SD is below the yellow limit and must not fire | **PASS** |
| `YEL1-ORACLE-CI` | oracle | DB 0.20 ci (−0.05, 0.45) | `GREEN` | exact | a shift of 0.20 whose interval crosses zero must not fire | **PASS** |

# YELLOW 2 — the log variance ratio

`verdicts.py` lines 322–338, reason `rule = "variance"`, level YELLOW.
Threshold: `THRESHOLDS["variance_ratio_yellow"] = 0.20`.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `YEL2-SHORTCUT` | shortcut | DB log VR 0.25 ci (0.10, 0.40), Holm rejects | `YELLOW`, rule `variance` | exact | a log variance ratio of 0.20 with an interval that excludes zero must be YELLOW | **PASS** |
| `YEL2-BOUNDARY-020` | shortcut (boundary) | DB log VR **0.20** ci (0.05, 0.35) | `YELLOW`, rule `variance` | exact | a log variance ratio of exactly 0.20 reaches the limit (`>=`) and must be YELLOW | **PASS** |
| `YEL2-ORACLE` | oracle | DB log VR 0.19 ci (0.05, 0.35) | `GREEN` | exact | a log variance ratio of 0.19 must not fire | **PASS** |

# YELLOW 3 — the rank separation

`verdicts.py` lines 354–370, reason `rule = "rank"`, level YELLOW.
Threshold: `THRESHOLDS["rank_separation_yellow"] = 0.10`, **and** the
Holm-corrected p value must reject.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `YEL3-SHORTCUT` | shortcut | DB r 0.40, p 0.0001, Holm rejects | `YELLOW`, rule `rank` | exact | a rank separation of 0.10 whose test survives the family correction must be YELLOW | **PASS** |
| `YEL3-BOUNDARY-010` | shortcut (boundary) | DB r **0.10**, p 0.0001, Holm rejects | `YELLOW`, rule `rank` | exact | a rank separation of exactly 0.10 reaches the limit (`>=`) and must be YELLOW | **PASS** |
| `YEL3-ORACLE-SMALL` | oracle | DB r 0.0999, p 0.0001, Holm rejects | `GREEN` | exact | a rank separation below 0.10 must not fire, however small its p value | **PASS** |
| `YEL3-ORACLE-NOHOLM` | oracle | DB r 0.40, p 0.04, Holm does not reject | `GREEN` | exact | a rank separation of 0.40 whose test does not survive the family correction must not fire | **PASS** |
| `YEL3-ORACLE-NOP` | oracle | DB r 0.40, no p value | `GREEN` | exact | a rank separation without a p value cannot be tested and must not fire | **PASS** |
| `YEL3-ORACLE-SAMEDIST` | oracle | two cohorts holding the same ten values | `r = 0.0` | 1e-9 | two cohorts that hold the same values must have a rank separation of exactly zero and a p value of one | **PASS** (r 0.000000, p 1.000000) |
| `YEL3-SHORTCUT-SEPARATED` | shortcut | two cohorts that do not overlap at all | `r = 1.0` | 1e-9 | two cohorts that do not overlap at all must have a rank separation of one | **PASS** (r 1.000000, p 0.000660) |

End to end, on the real pipeline:

| integration case | kind | inputs | expected | failure message | result |
| --- | --- | --- | --- | --- | --- |
| `INT-SHORTCUT-RANK` | shortcut | `FORTY_YARD_DASH`, 2025 = `exchangeable+addsd:0.50` | `YELLOW`, rule `rank` fired, `0.30 ≤ r ≤ 0.50` | two clearly separated cohorts with a rank separation of about 0.40 must be YELLOW on the rank rule | **PASS** — `YELLOW [rank]`, r = 0.395408, p = 0.011129, Holm rejects |

### What the rank rule actually needs

The effect size 0.10 is **not** the binding constraint; the significance test
is. Measured on real cohorts:

| cohort size per year | rank separation | p value | Holm rejects | the rule fires |
| --- | --- | --- | --- | --- |
| 11 | 0.4050 | 0.114625 | no | no |
| 17 | 0.3702 | 0.067882 | no | no |
| 20 | 0.4000 | 0.030866 | yes (family of 1) | yes |
| 65 | 0.395408 | 0.011129 | yes | yes |

So `r ≈ 0.40` gives YELLOW only when the class is big enough for the
Mann–Whitney test to reject; at 11–17 athletes per year the same separation
stays GREEN. The plan's own calibration (§5.2) puts the bar at "roughly a
0.18 standard deviation separation", but the rule cannot fire below roughly
0.74 pooled SD. See the audit report, finding **D6**.

# YELLOW 4 — coverage in that year below 80% of the median of the other two years

`verdicts.py` lines 174–191, reason `rule = "a"`, level YELLOW.
Threshold: `THRESHOLDS["coverage_yellow_ratio"] = 0.80`.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `YEL4-SHORTCUT` | shortcut | coverage 1.000 / **0.790** / 1.000 | `YELLOW`, rule `a` at YELLOW | exact | a coverage of 79% of the median of the other two years must be YELLOW | **PASS** |
| `YEL4-BOUNDARY-080` | oracle (boundary) | coverage 1.000 / **0.800** / 1.000 | `GREEN`, rule `a` not fired | exact | a coverage of exactly 80% of the median is not below 80%, so rule a must not fire: this is the 80% boundary | **PASS** |
| `YEL4-BOUNDARY-0799` | shortcut (boundary) | coverage 1.000 / **0.7999** / 1.000 | `YELLOW`, rule `a` at YELLOW | exact | a coverage just below 80% of the median must be YELLOW | **PASS** |

End to end:

| integration case | kind | inputs | expected | failure message | result |
| --- | --- | --- | --- | --- | --- |
| `INT-SHORTCUT-COVERAGE` | shortcut | `GAUNTLET_DRILL`, 2024 = `exchangeable+drop:40%` | `RED`, rule `a` fired | a year with 40% of the participants of the other years must be RED on the coverage rule | **PASS** — `RED [a, b, shift, variance, rank]`, coverage 2024 = 0.20212 |

The other rules fire as well in that case, because dropping 40% of the
athletes also changes the shape of the duration distribution of the cell. The
case asserts that rule `a` fires, which is what it is for.

# YELLOW 5 — more than 40% of that year's athletes contribute a single attempt

`verdicts.py` lines 374–394, reason `rule = "attempts"`, level YELLOW.
Threshold: `THRESHOLDS["single_attempt_yellow_share"] = 0.40`.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `YEL5-SHORTCUT` | shortcut | single attempt share 0.410 in 2024 | `YELLOW`, rule `attempts` | exact | a single attempt share of 41% must be YELLOW | **PASS** |
| `YEL5-BOUNDARY-040` | oracle (boundary) | single attempt share **0.400** in 2024 | `GREEN`, rule `attempts` not fired | exact | a single attempt share of exactly 40% is not more than 40%, so rule `attempts` must not fire | **PASS** |

# YELLOW 6 — the drill has no official written protocol

`verdicts.py`: **no branch exists.** The rule is in §5.2 of the plan and in
§4.1 of the plan ("that difference is one of the yellow conditions in §5.2"),
and the data it needs is in `plan/drills.lock.json`
(`official_written_protocol`: `known` for 4 drills, `not_documented` for 52).
It is **not** in `plan/thresholds.json`'s YELLOW list either.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `YEL6-ORACLE-KNOWN` | oracle | `FORTY_YARD_DASH` (protocol `known`), every number clean | `GREEN`, no protocol rule | exact | a drill whose protocol the host wrote out must not fire the protocol rule | **PASS** |
| `YEL6-SHORTCUT-UNKNOWN` | shortcut | `GAUNTLET_DRILL` (protocol `not_documented`), every number clean | `YELLOW`, reason `protocol` | exact | a drill whose protocol the host did NOT write out must be YELLOW: its window rule is ours, not theirs (plan 4.1 and 5.2) | **FAIL** on the frozen engine — `GREEN`, the reasons carry only `a` and `b` (both GREEN) → **PASS** after **D2** |
| `INT-SHORTCUT-PROTOCOL` | shortcut | `GAUNTLET_DRILL`, `exchangeable` in all three years | `YELLOW`, rule `protocol` fired | exact | GAUNTLET_DRILL has no official written protocol, so the plan grades it YELLOW even when every number is comparable | **FAIL** on the frozen engine — `GREEN [none]`, shift 0.0, rank 0.0 → **PASS** after **D2** |

# the precedence of the levels

`verdicts._worse`, `SEVERITY = {GREEN: 0, YELLOW: 1, RED: 2}`.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `PREC-RED-OVER-YELLOW` | oracle | a red coverage and a yellow single attempt share | `RED` | exact | a red in any year makes the drill red, whatever else fires | **PASS** |

# the family of the family correction

`run_layer_a.py` lines 1357–1369 build **three** families of one metric each;
`plan/thresholds.json` says `"family": "drill_x_metric"` and the comment there
says *"the family of drill by metric tests"*.

| case | kind | inputs | expected | tolerance | failure message | result |
| --- | --- | --- | --- | --- | --- | --- |
| `FAMILY-CHECK` (integration) | oracle | the real family of a real data derived run, decided both ways | the decisions of the output are the decisions of the single drill × metric family | exact | the plan corrects over the drill × metric family; the frozen code corrected over three families of one metric each | **FAIL** on the frozen engine → **PASS** after **D4**: the output carries the decisions of the single family of drill × metric |

The five that differ, all in the direction "the code rejects, the plan's family
would not":

| metric | drill | p | the code's threshold | the plan's threshold |
| --- | --- | --- | --- | --- |
| shift | `HOOK_ROUTE_RIGHT` | 0.001774 | 0.00294118 | 0.000833333 |
| rank | `PASS_RUSH_DROP` | 0.000876 | 0.00416667 | 0.00078125 |
| rank | `HOOK_ROUTE_RIGHT` | 0.001426 | 0.00454545 | 0.000793651 |
| rank | `GO_ROUTE_RIGHT` | 0.001610 | 0.00500000 | 0.000806452 |
| rank | `BACK_PEDAL_AND_REACT` | 0.003153 | 0.00555556 | 0.000862069 |

# the oracle of the whole engine

| case | kind | inputs | expected | failure message | result |
| --- | --- | --- | --- | --- | --- |
| `INT-ORACLE-EXCHANGEABLE` | oracle | `GAUNTLET_DRILL` and `FORTY_YARD_DASH`, `exchangeable` in all three years | both `GREEN`, no rule fired, shift 0.0, log VR 0.0, rank 0.0 | three exchangeable years must be GREEN with a zero shift, a zero log variance ratio and a zero rank separation | **PASS** |

This is the case that shows the engine **can** return GREEN, and that GREEN
means something: it is produced by the same code path, on the same data
layer, with the same thresholds, and it is reached only when the three years
really are exchangeable.

---

## The result of the run

```
50 cases executed, 5 failed        <- the frozen engine (1d3b573)
50 cases executed, 0 failed        <- rev. 4
```

| case | why it failed on the frozen engine | severity | fixed by |
| --- | --- | --- | --- |
| `RED2B-ORACLE-BOTTOM-GAP` | the ceiling scan flags a gap at the bottom of the distribution | HIGH | **D1** |
| `RED2B-ORACLE-SMALL-CELL` | the ceiling scan has no floor on the number of attempts | MEDIUM | **D3** |
| `YEL6-SHORTCUT-UNKNOWN` | the protocol rule of §5.2 is not implemented | HIGH | **D2** |
| `INT-SHORTCUT-PROTOCOL` | the same, end to end | HIGH | **D2** |
| `FAMILY-CHECK` | the family of the correction is not the one the plan names | MEDIUM | **D4** |

The 45 cases that passed on the frozen engine are the ones it gets right:
every threshold boundary, both directions of every rule, the exclusion of the
small classes, the precedence, and the truncation-versus-long-tail
discrimination. They still pass after the fixes.

**The two states of the integration cases.** Three of the integration
expectations changed with the fixes, and the table above marks them:

| case | before the fixes | after the fixes | why |
| --- | --- | --- | --- |
| `INT-ORACLE-EXCHANGEABLE` | both drills GREEN | `GAUNTLET_DRILL` YELLOW on the protocol rule, `FORTY_YARD_DASH` GREEN | **D2**: the host published no protocol for the first drill |
| `INT-ORACLE-LONG-TAIL` | GREEN | YELLOW on the protocol rule, `b` still not fired | **D2**; the truncation rule still does not fire on a long tail |
| `INT-SHORTCUT-RANK` | YELLOW on the rank rule | RED, with the rank rule among the rules | **D5**: a rank separation of 0.40 is about 0.74 pooled SD, which also crosses the class mean shift bar of 0.30 in two classes, so the red rule of §5.2 applies; the rank rule itself still fires |
