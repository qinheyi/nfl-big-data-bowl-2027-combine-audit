# The audit of the Layer A verdict engine

Audit of the section 5.2 rules of `nfl/plan/analysis_plan.md` against the
frozen code of `nfl/src/layer_a/verdicts.py`, `nfl/src/layer_a/stats.py` and
`nfl/src/layer_a/run_layer_a.py`.

> **This report has two states.** The audit below was written against the
> **frozen** engine (`1d3b573`, the commit `1d3b573`). Six defects were
> found; **five are now fixed** in rev. 4 and the sixth is a disclosure that is
> not a defect and is not fixed. Section 6 records what was fixed, what it
> changed, and the verdict comparison before and after. The audit itself, the
> case table and the harness are unchanged.

* the freeze this audit examined: commit `1d3b573`, the commit `1d3b573`,
  freeze `2026-12-12T00:40:38Z`, the file count of that freeze, re-verified for this audit with (the current freeze is the one named in `plan/FREEZE.md`; the hash below is the one this audit ran against)
  `python3 src/11_freeze_hash.py --root . --check` → `OK: the file count of that freeze match`
* the frozen test suite: `python3 -m unittest discover -s tests` → **60 tests, OK**
* nothing under `nfl/src/`, `nfl/tests/` or `nfl/plan/` was modified **during
  the audit**; this audit wrote only into `nfl/audits/`. The rev. 4 fixes that
  followed the audit are logged in `nfl/CHANGELOG.md`
* the case table: `nfl/audits/verdict_cases.md`; the harness:
  `nfl/audits/verdict_cases.py`, `nfl/audits/realcase.py`
* the real run this audit read: `nfl/audits/_realrun/` (the frozen pipeline on
  `nfl/data/raw/`, `--confirm-freeze --seed 20261210 --n-bootstrap 2000`;
  6,310 attempts, matching the published attempt count)

---

## 1. The rule table

Ten conditions in §5.2: four RED and six YELLOW. They land on **eleven**
branches, because the truncation condition has two (the p95 comparison and the
change-point scan). Nine of the ten conditions are implemented; one is not.

| id | §5.2 condition | level | branch in `verdicts.py` | threshold and its source | tests in `tests/test_layer_a.py` | oracle | shortcut |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **RED-1** | coverage in a year < 50% of the median of the other two years | RED | `verdicts.py:156-173`, `rule = "a"` | `coverage_red_ratio = 0.50` (`thresholds.json` → `constants`) | 2 — `VerdictTest.test_a_low_coverage_is_red`; `MissingValueTest.test_a_cell_of_one_athlete_is_reported_and_not_dropped` | `RED1-ORACLE` | `RED1-SHORTCUT`, `RED1-BOUNDARY-0499` |
| **RED-2a** | that year's p95 < 0.75 × the other years' p95 | RED | `verdicts.py:206-214`, `rule = "b"` | `censoring_p95_ratio = 0.75`, applied by `stats.p95_censoring_flag` | 4 — `VerdictTest.test_a_censored_year_is_red` (the flag is set by hand) + 3 in `CensoringTest` | `RED2A-ORACLE` | `RED2A-SHORTCUT` |
| **RED-2b** | a hard ceiling, verified by a change-point scan | RED | `verdicts.py:215-223`, `rule = "b"` | `changepoint_gap_ratio = 0.15`, `changepoint_min_mass = 0.05`, applied by `stats.changepoint_scan` | **0 at the verdict level** — 3 in `CensoringTest` test the helper only, and no test ever sets `changepoint_flag` and looks at the verdict | `RED2B-ORACLE-TAIL` ✔, `RED2B-ORACLE-BOTTOM-GAP` ✘ **fails** | `RED2B-SHORTCUT` |
| **RED-3** | \|class_mean_shift_sd\| ≥ 0.30 **and** the CI excludes 0 **and** the shift persists in ≥ 2 position classes | RED | `verdicts.py:253-270`, `rule = "c"` | `shift_red = 0.30`, `min_classes_for_red_shift = 2` | 2 — `VerdictTest.test_a_large_shift_in_two_classes_is_red`; `MixedPositionClassTest.test_a_year_pair_with_two_position_classes_carries_the_statistics` | `RED3-ORACLE-ONECLASS`, `RED3-ORACLE-CI`, `RED3-ORACLE-INELIGIBLE` | `RED3-SHORTCUT` |
| **RED-4** | the drill is one of the two the host names as not repetition consistent | RED | `verdicts.py:113-125`, `rule = "d"` | `verdicts.HOST_NAMED_DRILLS` (the two drills of `plan/drills.lock.json` with `host_named_not_repetition_consistent`) | 2 — `VerdictTest.test_a_host_named_drill_is_red_whatever_the_numbers_say`; `RunTest.test_the_host_named_drill_is_red_in_the_output` | `RED4-ORACLE` | `RED4-SHORTCUT-…` ×2 |
| **YEL-1** | \|class_mean_shift_sd\| ≥ 0.15 with the CI excluding 0 | YELLOW | `verdicts.py:271-287`, `rule = "shift"` | `shift_yellow = 0.15` | 1 — `VerdictTest.test_a_large_shift_in_one_class_only_is_yellow` | `YEL1-ORACLE-014`, `YEL1-ORACLE-CI` | `YEL1-SHORTCUT`, `YEL1-BOUNDARY-015` |
| **YEL-2** | \|log(variance ratio)\| ≥ 0.20 with the CI excluding 0 | YELLOW | `verdicts.py:322-338`, `rule = "variance"` | `variance_ratio_yellow = 0.20` | 1 — `VerdictTest.test_a_large_variance_ratio_is_yellow` | `YEL2-ORACLE` | `YEL2-SHORTCUT`, `YEL2-BOUNDARY-020` |
| **YEL-3** | \|rank_separation_r\| ≥ 0.10 with the Holm-corrected p rejecting | YELLOW | `verdicts.py:354-370`, `rule = "rank"` | `rank_separation_yellow = 0.10` | 3 — `VerdictTest.test_a_rank_separation_is_yellow` and its two negatives | `YEL3-ORACLE-SMALL`, `YEL3-ORACLE-NOHOLM`, `YEL3-ORACLE-NOP`, `YEL3-ORACLE-SAMEDIST` | `YEL3-SHORTCUT`, `YEL3-BOUNDARY-010`, `YEL3-SHORTCUT-SEPARATED` |
| **YEL-4** | coverage in that year < 80% of the median of the other two years | YELLOW | `verdicts.py:174-191`, `rule = "a"` | `coverage_yellow_ratio = 0.80` | 1 — `VerdictTest.test_a_coverage_close_to_the_others_is_yellow` | `YEL4-BOUNDARY-080` | `YEL4-SHORTCUT`, `YEL4-BOUNDARY-0799` |
| **YEL-5** | more than 40% of that year's athletes contribute a single attempt | YELLOW | `verdicts.py:374-394`, `rule = "attempts"` | `single_attempt_yellow_share = 0.40` | 1 — `VerdictTest.test_many_single_attempt_athletes_are_yellow` | `YEL5-BOUNDARY-040` | `YEL5-SHORTCUT` |
| **YEL-6** | **the drill has no official written protocol** | YELLOW | **no branch exists** | the data is in `plan/drills.lock.json` (`official_written_protocol`); the condition is **not** in `thresholds.json`'s YELLOW list either | **0** | `YEL6-ORACLE-KNOWN` ✔ | `YEL6-SHORTCUT-UNKNOWN` ✘ **fails**, `INT-SHORTCUT-PROTOCOL` ✘ **fails** |
| — | precedence: red > yellow > green | — | `verdicts._worse`, `SEVERITY` | — | 1 — `VerdictTest.test_red_wins_over_yellow` | — | `PREC-RED-OVER-YELLOW` |
| — | the family of the family correction | — | `run_layer_a.py:1357-1369` | `thresholds.json` → `multiplicity.family = "drill_x_metric"` | 1 — `BootstrapTest.test_holm_bonferroni_sorts_the_family_and_stops_at_the_first_failure` (the helper, not the wiring) | — | `HOLM-FAMILY` ✘ **fails** |

### The coverage in one line

**Ten conditions in §5.2; nine are implemented on eleven branches; eight of the
ten are driven by at least one test of the frozen suite through the engine
(`RED-2b` only at the helper level, `YEL-6` not at all); after this audit
every one of the ten has an oracle and a shortcut, and two of the ten
shortcuts fail against the frozen code.**

---

## 2. The result of the case run

```
50 cases executed, 5 failed
```

* 43 unit cases, 7 integration cases
* 45 pass, 5 fail
* the 5 failures are the 5 defects below; every threshold boundary, both
  directions of every rule, the small-class exclusion, the precedence and the
  truncation-versus-long-tail discrimination pass

The frozen suite itself is green (60/60), so none of the five defects is
caught by the tests that exist.

---

## 3. The defects

Each defect is a reproducible failing case plus a fix suggestion. **No change
was made to `nfl/src/`, `nfl/tests/` or `nfl/plan/`** — the decision on the
name and the date of the rev. 4 fix is the main session's.

### D1 — the "hard ceiling" branch flags a gap at the **bottom** of the distribution — HIGH

**What happens.** `stats.changepoint_scan` takes the **largest gap anywhere**
in the ordered durations and flags it when that gap is more than 15% of the
range and at least 5% of the attempts sit above it. A gap near the **top** is
a ceiling. A gap near the **bottom** — one unusually fast attempt separated
from the body — has *almost all* the attempts above it, so it also satisfies
"at least 5% of the attempts sit above it", and the scan calls it a ceiling.
The engine then writes the sentence "the duration distribution of 2023 has a
hard ceiling" into the report.

**Reproduction (unit, `verdict_cases.py` → `RED2B-ORACLE-BOTTOM-GAP`).**

```python
stats.changepoint_scan([3.0] + [round(4.4 + 0.0375 * i, 4) for i in range(64)])
# -> gap_ratio 0.3721, mass_above 0.9846, flag True
```

That is the shape of the **real** `SHORT_SHUTTLE` 2023 cell, read out of the
real file: 65 attempts, the shortest at 3.00 s, a continuous body from 4.40 s
to 6.80 s, the largest gap 3.00 → 4.40 s, and 98.5% of the attempts above the
gap. The real run reports, verbatim:

> the duration distribution of 2023 has a hard ceiling: largest gap above the
> limit with enough attempts above it

**How much of the result it drives.** In the real run the change-point branch
flags **59 of 140 drill-year cells** and fires rule `b` on **42 of the 56
drills** — it is the single largest driver of RED verdicts. Of the 59 flagged
cells, **27 have the gap in the lower half** (mass_above ≥ 0.5) and 21 have
mass_above ≥ 0.90. For **16 drills** this bottom-half gap is the *only* rule
`b` ground. The intended detector of truncation, the p95 comparison, fired on
only **7 cells**.

**Fix suggestion.** Require the gap to be a ceiling, i.e. the gap must sit in
the upper part of the range, or equivalently require the mass *below* the gap
to dominate. The smallest change that keeps the spirit of D11: flag only when
the gap lies **above the median** of the cell (the ceiling has most of the
attempts below it). This changes a rule, so it needs an explicit §7.1 item 8
decision from the main session, not a quiet bug fix. A second, smaller
suggestion in the same place: the reason text should say *where* the gap is,
so a reader can see that the flagged gap is at the bottom.

### D2 — the protocol rule of §5.2 is not implemented — HIGH

**What happens.** §5.2 lists six YELLOW conditions; the sixth is "the drill has
no official written protocol (the host documents only a limited number of
drills — 751165), so its window rule is ours rather than theirs". §4.1 of the
same plan says it again: "that difference is one of the yellow conditions in
§5.2". The data is already in the frozen drill file —
`plan/drills.lock.json` carries `official_written_protocol` for every drill
(`known` for 4, `not_documented` for 52). But `plan/thresholds.json` lists
only **five** YELLOW conditions, and `verdicts.py` has **no branch** for it.
`grep -rni "protocol" nfl/src/` finds only the unrelated hits in
`check_leakage.py` and `10_shuffle_dry_run.py`.

**Reproduction.**

```bash
python3 nfl/audits/verdict_cases.py --unit    # YEL6-SHORTCUT-UNKNOWN fails
python3 nfl/audits/verdict_cases.py           # INT-SHORTCUT-PROTOCOL fails
```

`GAUNTLET_DRILL` has no official written protocol and every one of its numbers
is comparable (shift 0.0, log VR 0.0, rank 0.0, coverage equal in the three
years), and the frozen engine grades it **GREEN**. The plan grades it
**YELLOW**.

**How much of the result it drives.** **52 of the 56 drills** have no official
written protocol. Under the plan, none of them can be GREEN. On this data the
verdict distribution does not change (51 RED / 5 YELLOW / 0 GREEN) because
those 52 drills already fire something else — but every one of the 51 RED
drills is missing a YELLOW ground it should carry, and the 4 drills whose
protocol *is* documented are all RED anyway. The report therefore cannot make
the claim the plan asks it to make.

**Fix suggestion.** Add the rule to `verdicts.py` reading
`plan/drills.lock.json` (the file is frozen and already carries the field),
add it to the YELLOW list of `thresholds.json`, and add a test. This adds a
rule that the plan already contains, so it is a §7.2 allowed change
("bug fixes that change no statistic, threshold, window or exclusion rule" —
a missing rule restored is not a changed rule), but it does change 52 verdicts
and must be logged in `CHANGELOG.md`.

### D3 — the change-point scan has no floor on the number of attempts — MEDIUM

**What happens.** The plan puts a floor of 10 athletes on the inferential
rules (`min_class_size`) and a floor of 2 on any reported statistic, but the
truncation scan has neither. A cell of **three** attempts can RED a whole
drill.

**Reproduction.** The real `FOUR_BAG_SHUFFLE_DRILL` 2023 cell holds three
attempts (11.2 s, 12.3 s, 12.70 s). The scan finds a gap of 73.3% of the
range with 66.7% of the attempts above it and flags it; the drill is RED with
the rule `b`. `RED2B-ORACLE-SMALL-CELL` is the failing case. Two more real
cells are flagged with fewer than 10 attempts: `SHUFFLE_SPRINT_AND_COD_DRILL`
and `WAVE_DRILL`.

**Fix suggestion.** Apply the same floor as the rest of the layer — the scan
should not report a ceiling for a cell that does not carry a statistic (2
attempts is the floor the plan uses elsewhere, 10 the floor of the inferential
rules). This is a bug fix in the sense of §7.2 only if the floor is read as
the existing `min_athletes_for_any_reported_statistic = 2`; using 10 would
change the rule and need the §7.1 decision.

### D4 — the family of the Holm correction is not the one the plan names — MEDIUM

**What happens.** §4.9 D10 of the plan, `plan/thresholds.json`
(`multiplicity.family = "drill_x_metric"`) and the comment in the code itself
("the family of drill by metric tests") all name **one** family over
drill × metric. The code builds **three** families of one metric each
(`run_layer_a.py:1357-1369`), so every test is compared against
α / 45 instead of α / 135. The tests are the same 135; the partition is not.

**Reproduction.** `HOLM-FAMILY` decides the real family both ways: **5 of the
135 decisions differ**, and all five differ in the same direction — the code
rejects what the plan's family would not:

| metric | drill | p | the code's threshold | the plan's threshold |
| --- | --- | --- | --- | --- |
| shift | `HOOK_ROUTE_RIGHT` | 0.001774 | 0.00294118 | 0.000833333 |
| rank | `PASS_RUSH_DROP` | 0.000876 | 0.00416667 | 0.00078125 |
| rank | `HOOK_ROUTE_RIGHT` | 0.001426 | 0.00454545 | 0.000793651 |
| rank | `GO_ROUTE_RIGHT` | 0.001610 | 0.00500000 | 0.000806452 |
| rank | `BACK_PEDAL_AND_REACT` | 0.003153 | 0.00555556 | 0.000862069 |

**Direction of the error.** The code is the **less** strict of the two: it
rejects more. A null found under the code is therefore still a null under the
plan's family, so this defect does not put the null at risk. It is a plan
divergence that has to be disclosed, and it makes the engine fire slightly
more than the pre-registered rule says.

**Fix suggestion.** Pool the three metrics into one family of the 135
non-null p values, as `thresholds.json` says. This changes the decisions of 5
tests and is a §7.1 item 8 decision, not a quiet fix.

### D5 — the drill-level family decision is taken from one class only — MEDIUM

**What happens.** `worst_shift` picks the class with the **largest** |effect|
in the drill, and only that class's p value enters the Holm family. If that
class happens to be the noisiest one, the drill is not flagged even when
other classes show a significant shift.

**Reproduction.** The integration case `FORTY_YARD_DASH` with
`addsd:0.50` produces, verbatim from the real run:

> the class mean shift reaches 0.30 pooled standard deviations in 2 position
> class (DB, WR) but the test does not survive the family correction

DB and WR both clear the red limit with intervals away from zero; the
drill-level decision comes from DL, whose interval is (−0.045, 1.020) and whose
p value is 0.063, just over the 0.05 threshold of a family of one.

**Fix suggestion.** Enter the **smallest** p value of the drill's classes in
the family, or enter one test per class. Both change what the rule means and
need the §7.1 decision. As it stands, the rule is not "the shift persists in
two classes", it is "the shift persists in two classes *and* the noisiest
class of the drill is significant".

### D6 — the three inferential rules are not three independent scales — MEDIUM

**What happens.** The plan's rationale for the rank bar (0.10, "roughly a 0.18
standard deviation separation") is that the three inferential rules sit on one
scale. They do not. The rank rule also requires a **Holm-rejected p value**,
and that requirement dominates the effect size entirely. Measured on real
cohorts:

| athletes per year | rank separation | p value | the rule fires |
| --- | --- | --- | --- |
| 11 | 0.4050 | 0.114625 | no |
| 17 | 0.3702 | 0.067882 | no |
| 20 | 0.4000 | 0.030866 | yes |
| 65 | 0.395408 | 0.011129 | yes |

A rank separation of 0.40 — which by the plan's own formula is a separation of
about **0.74 pooled SD** — only produces a YELLOW when the class is big enough
for the Mann–Whitney test to reject. Below that size the same separation is
invisible. And a separation of 0.74 SD has already tripped the shift rule
(0.15 and 0.30) long before it reaches the rank bar, so in practice the rank
rule adds nothing the shift rule has not already said. In the real run the
rank rule fires on **37 of 56 drills** and the shift rule on 27, but every
rank hit is accompanied by a shift hit.

**Fix suggestion.** None is needed for correctness — the code matches §5.2
literally. The writeup should not describe the three rules as three
independent scales, and it should report the effective floor of the rank rule
(a Mann–Whitney test on cohorts of 11–20 athletes cannot resolve r = 0.4).
If the intent was an independent third scale, the pre-registered bar would
have to change.

### D7 — the engine is silent about an effect that the correction rejected — LOW

**What happens.** When an effect crosses its threshold and its interval
excludes zero, but the family correction does not reject, the engine reports
nothing at all for that metric. The verdict is GREEN and the reasons list
mentions only coverage and censoring. A reader cannot tell whether the drill
was checked and found inconclusive, or never checked.

Measured on the frozen code:

| input | verdict | reasons mentioning the metric |
| --- | --- | --- |
| log variance ratio 0.35, interval (0.10, 0.60), Holm does not reject | GREEN | none |
| rank separation 0.25, p 0.01, Holm does not reject | GREEN | none |
| class mean shift 0.20, interval (0.10, 0.30), Holm does not reject | GREEN | none |
| class mean shift 0.35, interval (0.10, 0.60), Holm does not reject | GREEN | one, at level GREEN |

The last row is the only one the code bothers to report, and it does so only
for the ≥ 0.30 case; the yellow shift case is silent.

**Fix suggestion.** Emit a GREEN reason for every class that crosses its
effect threshold, the way the ≥ 0.30 shift case already does. This changes no
verdict and no threshold; it is a §7.2 allowed change.

---

## 4. What the engine does to the real data

> This section describes the **frozen** engine. The rev. 4 engine's numbers are
> in section 6: **RED 41 / YELLOW 15 / GREEN 0**.

The frozen pipeline, run on the real `nfl/data/raw/` with the frozen seed and
2,000 resamples (`nfl/audits/_realrun/`):

```
attempts: 6310            (the published attempt count)
cells: 140
computing the comparability statistics of 56 drills
verdicts: red 51, yellow 5, green 0
```

**No drill is GREEN.** The five YELLOW drills are `OVER_SHOULDER_ADJUST`,
`PASS_RUSH_DRILL`, `RUN_THE_HOOP_DRILL`, `TERYL_AUSTIN_DRILL_2` and `W_DRILL`;
the other 51 are RED.

Which rule fires, per drill:

| rule | drills it fires on |
| --- | --- |
| `attempts` (YEL-5) | 50 |
| `b` (truncation) | 42 |
| `rank` (YEL-3) | 37 |
| `shift` (YEL-1) | 27 |
| `a` (coverage) | 24 |
| `variance` (YEL-2) | 10 |
| `c` (RED-3) | 2 |
| `d` (host named) | 2 |

The `attempts` rule is not noise: the single-attempt share is above 0.40 in
**122 of the 140 cells**, and exactly 1.00 in 55 of them — in this file most
drills are recorded once per athlete, so there is no within-athlete
replication to speak of. That is a real property of the measurement and the
rule reports it correctly.

The counterfactuals, computed from the real run's own output:

| engine | RED | YELLOW | GREEN |
| --- | --- | --- | --- |
| as frozen | 51 | 5 | 0 |
| with D2 fixed (the protocol rule) | 51 | 5 | 0 |
| with D1 fixed (a bottom gap is not a ceiling) | 39 | 17 | 0 |
| with D1 and D2 fixed | 39 | 17 | 0 |

**No fix produces a single GREEN drill.** The reason is D2: 52 of the 56
drills have no official written protocol, so under the plan as written none of
them may be GREEN; and the four drills that do have one are all RED on their
own numbers.

---

## 5. The judgment

**Can the current verdict engine support a null report? No — and not because
of a bug in the engine.**

Three separate reasons, and it matters that they are separate:

1. **The engine is capable of GREEN, and GREEN is meaningful.** The oracle
   `INT-ORACLE-EXCHANGEABLE` puts three exchangeable years through the frozen
   pipeline on real athlete identities and real durations and comes back GREEN
   with a shift of exactly 0.0, a log variance ratio of exactly 0.0 and a rank
   separation of exactly 0.0, with no rule fired. The machinery works, and a
   GREEN verdict is not an artefact of the engine being unable to speak.

2. **On this data the engine says nothing is comparable, and that verdict is
   mostly an artefact of D1.** 42 of 56 drills are RED on the truncation rule;
   for 16 of them the *only* rule-`b` ground is a gap at the *bottom* of the
   duration distribution — one fast attempt separated from the body — reported
   to the reader as "has a hard ceiling". Fixing D1 moves 12 drills out of
   RED, but none into GREEN: the `attempts` rule fires on 50 of 56 drills
   because the file records most drills once per athlete. A "null" report
   cannot be produced by this data and these rules; what can be produced is
   "every drill carries at least one caveat", and that is not the same claim.

3. **The null as stated would be false anyway.** The engine is missing a
   pre-registered YELLOW condition (D2). Under the plan as frozen, 52 of the
   56 drills — every drill whose window rule is ours rather than the host's —
   cannot be graded GREEN. So a report that said "the three drafts are
   comparable" would be asserting something the frozen plan itself forbids for
   93% of the drill list.

**What the report can therefore say.** It can say: the engine was audited
against the plan, 45 of 50 oracle/shortcut cases pass, the five failures are
named and reproducible, and on the real data the engine returns RED 51 /
YELLOW 5 / GREEN 0. The honest null-shaped claim is not "the drills are
comparable" but "the three drafts are not comparable **for the purposes of
cross-year ranking**, and the reasons are enumerable". A report that wants
GREEN drills has to change the drill list or the rules, and both are frozen.

**What is missing for a null report to be defensible.** In order:

1. D1 must be decided and fixed, or the 16 bottom-gap REDs must be explained
   in the writeup as what they are. Leaving them in place while writing a
   null is not available: there is no null to write.
2. D2 must be implemented (or explicitly dropped from the plan with a logged
   §7.1 decision). Right now the engine grades drills the plan grades YELLOW.
3. The report must state the effective floor of the rank rule (D6) and the
   detection floor of the shift rule, or "GREEN" will be read as "no
   difference" where it means "no difference this design could see".
4. D4 and D5 need a disclosure either way, because they change which tests
   reject.

**On the fixes themselves.** D1, D3, D4 and D5 all change what a rule means,
so under the plan's own §7.1 they are not §7.2 bug fixes and cannot be landed
as rev. 4 "bug fixes" without a logged violation. D2 restores a rule the
plan already contains, and D7 changes no verdict at all — those two are
clean. My recommendation to the main session: land D2 and D7 as rev. 4, take
D1 to the main session as an explicit decision (it is the difference between
12 RED drills being real and being artefacts), and disclose D4, D5 and D6 in
the writeup's limitations rather than silently changing them.

---

## Appendix — how to reproduce everything in this report

```bash
cd nfl

# the frozen set is what it was
python3 src/11_freeze_hash.py --root . --check
python3 -m unittest discover -s tests        # 60 tests, OK

# the real run this audit read (about 2 minutes)
python3 src/layer_a/run_layer_a.py --data-dir data/raw --out-dir audits/_realrun \
    --confirm-freeze --seed 20261210 --n-bootstrap 2000

# the cases: 50, of which 5 fail
python3 audits/verdict_cases.py              # unit and integration
python3 audits/verdict_cases.py --unit       # the rules driven directly
python3 audits/verdict_cases.py --list       # the table, no run
```

`nfl/audits/realcase.py` builds the integration file sets. It writes only
under the temporary folder it is given, and every file it writes carries a
`PROVENANCE.json` that says what is real and what is synthetic. The
competition data is CC BY-NC 4.0; nothing this audit produced is published.

---

## 6. What rev. 4 changed

The audit was accepted, and the main session ruled on each defect. **Five are
fixed, one is not.** The full table, the deviation that the first run on real
identities was a departure from section 10 Step 4, and the verdict comparison
are in `nfl/CHANGELOG.md` under *After the freeze*.

| # | ruling | what changed | changes a verdict? |
| --- | --- | --- | --- |
| **D1** | fix — the rule says *truncated at the upper end* | `stats.changepoint_scan` reads the gaps of the **upper tail** only | yes — 15 drills lose the truncation rule |
| **D2** | fix — the rule is in the frozen plan and was missing from the code | `verdicts.py` implements it, reading `plan/drills.lock.json` | yes — 52 drills gain it |
| **D3** | fix — the scan had no floor, the plan sets one everywhere else | the scan is not evaluated below `min_class_size` | yes — 3 small cells stop carrying the rule |
| **D4** | fix — `thresholds.json` names one drill × metric family | `run_layer_a.family_decisions` builds one family of 105 tests | yes — the family rejects 71 where the three per-metric families rejected 76 |
| **D5** | fix — the plan says the shift persists in **at least two position classes** | the test that enters the family comes from the class that **carries** the rule, not from the class with the largest effect whatever its interval | yes — it removes the veto, and 30 drill × metric pairs that carry no class leave the family |
| **D6** | **not fixed, on purpose** — `|rank_separation_r| ≥ 0.10` is a frozen threshold, and moving it after the verdicts were seen is section 7.1 item 8 | nothing | no — disclosed in the writeup instead |
| **D7** | fix — the plan reports the statistic of every rule | the shift, variance and rank branches report a green reason when the correction rejected the effect | no — only reasons are added |

**The thresholds are untouched.** `plan/thresholds.json` and
`plan/analysis_plan.md` were not edited at all: `shift_red 0.30`,
`shift_yellow 0.15`, `variance_ratio_yellow 0.20`,
`rank_separation_yellow 0.10`, `coverage_red_ratio 0.50`,
`coverage_yellow_ratio 0.80`, `single_attempt_yellow_share 0.40`,
`min_class_size 10`, `min_classes_for_red_shift 2`,
`censoring_p95_ratio 0.75`, `changepoint_gap_ratio 0.15` and
`changepoint_min_mass 0.05` are all exactly what the freeze fixed.

### The verdict comparison

| | RED | YELLOW | GREEN |
| --- | --- | --- | --- |
| the frozen engine | 51 | 5 | 0 |
| rev. 4 | **41** | **15** | **0** |

Ten drills changed, **all of them from RED to YELLOW**: `BOX_DRILL`,
`FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE`, `FOUR_BAG_AGILITY_DRILL`,
`FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION`,
`OL_PULL_DRILL_LONG_PULL_RIGHT`, `RUN_AND_CLUB_DRILL`, `SHORT_SHUTTLE`,
`SLOT_SAIL_ROUTE_RIGHT`, `SLOT_STRIKE_ROUTE_LEFT`, `THREE_CONE_DRILL`.

**No statistic moved.** The two runs were compared cell by cell: of the
**4,536** statistical values of the 140 drill-year cells, **0 differ**. Only
the decision layer changed.

### The cases

| | the frozen engine | rev. 4 |
| --- | --- | --- |
| the 50 oracle and shortcut cases | 45 pass, **5 fail** | **50 pass, 0 fail** |
| the frozen test suite | 60 tests | **72 tests** (12 added) |

### The judgment, after the fixes

**The null is still not available, and the reason has not changed.** The
engine returns **0 GREEN** drills on the real data, before and after the
fixes, and no combination of the fixes produces one either:

| engine | RED | YELLOW | GREEN |
| --- | --- | --- | --- |
| the frozen engine | 51 | 5 | 0 |
| rev. 4 | 41 | 15 | 0 |

The reason is the rule that was missing, not the rule that was wrong. Under
the frozen plan, **52 of the 56 drills** have no official written protocol,
so none of them may be GREEN; and the four drills that do have one —
`BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION`, `FORTY_YARD_DASH`,
`SHORT_SHUTTLE`, `THREE_CONE_DRILL` — are all RED or YELLOW on their own
numbers.

So the report that the plan's own rules allow is not "the three drafts are
comparable" but **"the three drafts are not comparable for the purpose of
cross-year ranking, and the reasons are enumerable"**: 41 drills red, 15
yellow, none green, and for every drill the reason is on the face of the
table. The fixes made that statement *true* — before them, a third of the red
verdicts rested on a gap under the body of a distribution that was reported
to the reader as "has a hard ceiling".
