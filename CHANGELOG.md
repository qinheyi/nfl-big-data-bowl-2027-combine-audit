# CHANGELOG

Every entry is one of two kinds:

- **Allowed** — a change that does not touch a statistic, a threshold, a window rule or an
  exclusion rule. §7.2 of the analysis plan requires these to be logged here and reported
  in the writeup appendix.
- **Violation** — a change that does one of those things. §7.1 of the analysis plan says a
  violation invalidates the freeze and must be disclosed.

Each entry carries a UTC timestamp, the commit it lands in, and what it touched.

---

## Before the freeze

### 2026-12-10 — the real data arrived, and it contradicted two of our own numbers

The competition archive was downloaded on 2026-12-10, after the competition terms were
accepted in the browser. The archive is `nfl-big-data-bowl-2027.zip`, 512,718,566 bytes,
and unpacks to the nine official CSVs.

Before the first freeze, two statements in our own documents were checked against the
delivered files and **found wrong**. Both are fixed in the plan and in the code, and both
are recorded here because §7.2 item 3 says a stale number in a document is exactly the
kind of thing this log exists for.

| what was written | what the file says | kind |
| --- | --- | --- |
| "6,310 is the official row count of `combine_tracking.csv`" | 6,310 is the official **attempt** count. The file holds **463,189** 10 Hz tracking-sample rows. | correction to a published figure's meaning |
| "431,094 PLAYER frames and 32,095 BALL frames are our measurement of the game-tracking files" | those two numbers are the frames of the **Combine** tracking file. The three game-tracking files hold 3,665,443 + 7,827,944 + 11,160,903 rows and have no `entity_type` column at all. | correction of a mis-attribution |

Neither correction changed a threshold, a statistic, a window rule or an exclusion rule.
They were made **before** any Layer A statistic was computed, and before the first freeze.

**What the delivered files confirmed.** `players.csv`, `combine_results.csv` and
`player_career_successes.csv` each hold 510 rows; `games.csv` holds 1,002. Counting the
distinct `(event_id, nfl_id, drill_name, attempt)` groups of `combine_tracking.csv` gives
**exactly 6,310**, the published attempt count, with the published 14 columns. The Data
Explorer's published total of 158 columns equals the sum of our nine column counts
(10 + 18 + 14 + 12 × 3 + 7 + 64 + 9).

**One published figure the delivered file does not meet.** The Data page catalog says
`player_play.csv` holds $N = 316{,}338$ player-play records. The file we received holds
**314,197**. We report the delivered file's count everywhere, because that is the file a
judge downloads too.

### 2026-12-10 — the plan's rank criterion was rewritten, because the data makes it undefined

The real data settled a question the plan had assumed an answer to. **The three draft
cohorts are completely disjoint**: 160 athletes drafted in 2023, 177 in 2024, 173 in 2025,
and no athlete appears in two draft years. A paired cross-year correlation of an
athlete-level metric is therefore **not defined** — there is no athlete with a metric in
both years of a pair.

The plan's §4.3 and §4.9 D9 specified a within-position-class Spearman ρ between two
years, and §5.2's YELLOW rule read `rank_rho_min < 0.80`. That criterion cannot be
computed on this data, and a threshold of 0.80 on a paired correlation has no meaning
for two disjoint cohorts.

**What changed, before the freeze and before any Layer A statistic was computed:**

| | before | after |
| --- | --- | --- |
| statistic | paired within-class Spearman ρ | **rank-biserial correlation** between the two cohorts, `2U/(n₁·n₂) − 1`, with a Mann–Whitney normal-approximation p value and continuity correction |
| column | `rank_rho_min` | **`rank_separation_r`** |
| YELLOW rule | `rank_rho_min < 0.80` | **`|rank_separation_r| ≥ 0.10` and the Holm-corrected p value rejects** |

**Why 0.10.** For two equally sized normal cohorts whose means differ by δ standard
deviations, the rank-biserial correlation is `2Φ(δ/√2) − 1`. Inverting gives
**δ = 0.15 SD → r ≈ 0.085** and **δ = 0.30 SD → r ≈ 0.168**, so the bar of 0.10 sits at
roughly a **0.18 standard deviation** separation — deliberately between the 0.15 and 0.30
standard deviation bars of the two other rules. The rule still requires the significance
test, so a large separation in a small cell does not fire on effect size alone.

The old statistic is kept as a secondary scale in the appendix and is clearly labelled as
such. **No hypothesis was added, removed or softened, and no threshold was relaxed to
make something pass** — the criterion was replaced because it was undefined, not because
it was inconvenient.

### 2026-12-10 — D14's "fewer than two position classes" was wrong and would have silenced the analysis

D14 said a year pair with fewer than **2** position classes is reported as `n/a`. That
confused two different things: the requirement of two classes belongs to the **RED rule
(c)**, where the class-mean shift must persist in at least two position classes, and to
nowhere else. The `drill_type` column has only nine values — three timed drills and six
position-specific skill-drill families — so most drills have exactly **one** position
class in a year pair, and D14 as written would have turned every invariance statistic of
every skill drill into `n/a`.

**Changed before the freeze:** D14 now reads "a year pair with **no** position class with
data". The "at least two classes" requirement stays where it belongs, in the RED rule
(c). This is a §7.2 item 1 change — it removes an accidental veto, and it was made
against a data fact (the nine `drill_type` values), not against any result.

### 2026-12-10 — the coverage denominator's wording was ambiguous; the implementation is now pinned

D8 said the denominator is "a property of the drill, not of the year" and also said
"athletes of that draft year", which pull in different directions. The implementation
follows the second reading and the first is now written unambiguously: `P(d)`, the set
of position classes among the drill's participants in any year, is a property of the
drill; the numerator and the denominator both count **that year's** athletes. No
statistic or threshold changed.

### 2026-12-10 — code defects found by the real data and fixed before the freeze

All of these are §7.2 item 1, bug fixes that change no statistic and no threshold. The
stand-in data never exercised them, because the stand-in used a made-up column layout.

| where | defect | fix |
| --- | --- | --- |
| `read_combine_attempts()` | the attempt duration was computed as `end - start` on two ISO-8601 **strings** | the timestamps are parsed to seconds before the span is taken |
| `read_combine_attempts()` | the attempt key was `(nfl_id, attempt)`, which merges the same drill number across different drills and events | the key is now `(nfl_id, event_id, drill_name, attempt)`, which reproduces the published 6,310 |
| `resolve_column()` | the bare candidate `name` matched `drill_name` by partial match, so the alias check treated 56 drill names as player names | a partial match now needs a candidate of at least five characters and a match on a token boundary |
| `STOPWATCH_CANDIDATES` | the official column names `forty`, `three_cone` and `short_shuttle` were not in the candidate list, so no stopwatch column was found at all | the three official names were added. `bench_reps` (a count), `vertical` and `broad_jump` (inches) and `ten_yd_split` (the 10-yard split) were deliberately **not** added, because they are not the clock time of a drill |
| `OFFICIAL_REFERENCE` | the Combine tracking frames were published as a game-tracking figure, and `game_tracking.csv` was expected as one file | the frame counts were moved to `combine_tracking.csv`, and the three per-season game-tracking files were named |
| `EXPECTED_FILES` | `game_tracking.csv` was expected as a single file | the requirement is now a prefix, so both the three official per-season files and the stand-in's single combined file satisfy it |
| `02b_reconcile_row_counts.py` | the stale-count hunt looked for columns named `player_id`, `attempt_number` and `datetime`, which do not exist in the official file | it now looks for the real columns and reports the attempt count under four different groupings |
| `05_check_entity_aliases.py` | the game-tracking files were read in full to look for a name column they do not have | the scan stops at the header when there is nothing to collect, which removes a twenty-two-million-row read from every run |
| `03_check_stopwatch.py` | a `None` duration would have been compared against a number | the attempt is skipped when its duration could not be computed |
| `check_leakage.py` | the Combine window was hardcoded to **February only**, so every frame of every class was reported as a time leak — 363,151 false high-severity findings across the three classes | the window is now the **published Combine week** for each class, with its source: 2023 Feb 27 – Mar 6, 2024 Feb 29 – Mar 3, 2025 Feb 27 – Mar 2 (NFL.com, nfl.com/combine/event-info, and the 2023 schedule published by the Chiefs and Field Gulls). **The delivered frames fall exactly inside those windows** — 2023: Mar 2–5, 2024: Feb 29–Mar 3, 2025: Feb 27–Mar 2. The check had a defect, not the data. |
| `05_check_entity_aliases.py` | the candidate `home_team` matched the column `pre_snap_home_team_win_probability` by substring, so 314,197 win-probability floats were treated as team names and compared pairwise — 10^11 operations, and the check never finished | team columns are now resolved by a **trailing token match** (`team`, `team_abbr`, `home_team_abbr`, `possession_team`), and a column with more than 200 distinct values is reported and skipped as a team list. The check now finishes in seconds instead of half an hour |
| `05_check_entity_aliases.py` | the candidate `name` matched `drill_name`, so the alias check compared 56 drill names as if they were player names | a partial match now needs a candidate of at least five characters and a match on a token boundary |
| `05_check_entity_aliases.py` | the official name column is `display_name`, which was not in the candidate list, so the alias check ran against **no names at all** | `display_name` was added to the candidate list. With it, the check found that **two athletes share a name**: `anthony johnson` (ids 56107, 56629) and `leonard taylor` (ids 56363, 57434) — and one of the two Leonards is among the 13 prospects who never took the field. That is the concrete case for joining on `nfl_id` and never on the name |

### 2026-12-11 — three new forum threads, one of them the host's, and what they changed

A daily sweep of the competition discussion list found three threads we had not read.
All three are now read verbatim in `competitions/nfl-new-threads-verbatim-2026-12-11.md`.

**1. The host says the released file is a selection (discussion 762970).**
Tom Bliss, verbatim: `Attempts with poor/unusable tracking data are not included in the
data.` → **the 6,310 attempts are the attempts that survived the release, not the
attempts that were run.** This changes how Layer A's coverage number has to be read: a
year with lower coverage may be a year with more attempts dropped for tracking quality
rather than a year with a different measurement protocol, and the released files cannot
separate the two. The plan now says so in §3 and §4.2, and §5.2 gains a **reporting
requirement** — a coverage flag has to be published next to the alternative explanation.

**The thresholds did not move.** The 50% and 80% coverage thresholds were fixed on
2026-12-05, before any of this data existed, and §7.1 item 8 forbids changing a verdict
threshold after verdicts are computed. Changing them now, after the coverage table has
been produced, is exactly the thing this log exists to prevent. The flag is unchanged;
what is added is the sentence that has to accompany it.

**2. A participant measured the `dis` column, and we measured it too (discussion 764565).**
papajams reports that `dis` is in metres in `combine_tracking.csv` while `x`/`y` are in
yards, and that the game-tracking file uses yards for both. **The host did not reply to
that thread — zero comments — so it is a third-party measurement and not an official
statement, and it is cited that way everywhere.**

`src/12_check_units.py` now tests the same claim against the delivered file, and it is
in the pipeline. Two results, and they are not the same result:

- **`dis` is not the raw per-frame coordinate step.** Reading the frames of a
  forty-yard dash directly: `dis` climbs and then plateaus at about 0.035 per frame
  while the coordinate step keeps growing past 0.5. A quantity that stops growing while
  the athlete keeps accelerating is neither a per-frame nor a cumulative distance in the
  athlete's frame. It is a smoothed displacement.
- **On the straight-line drill the metres reading is reproduced.** For the forty-yard
  dash, where the path rebuilt from `x`/`y` equals the net displacement, the median
  `sum(dis) / path(x,y)` over 793 attempts is **0.9114** against **0.9144** for
  metres-to-yards — our own measurement reproduces the third-party claim by 0.003.

**Where the test stops.** For the direction-changing drills the same ratio is far below
both candidates (0.34 to 0.64), and that is **not** evidence about units: the path
rebuilt from `x`/`y` is inflated by tracking noise on every short step, and those drills
have many short steps. **The unit of `dis` in the curved drills is not settled, and the
plan does not claim it is.** Layer A is unaffected either way — its metric is a duration,
and a duration has no unit to mix up — but any path-length feature built from `dis` must
be checked against the same file's `x`/`y` before it is compared with a displacement
taken from `x`/`y`. The companion observation is checked too: `dir` at near-zero speed is
noise, with the largest per-frame heading change at **180 degrees** (1,800 degrees per
second at 10 Hz) while the athlete moves slower than 1 yd/s, so any angular feature
needs a stated speed floor.

**3. A new neighbour appeared two days ago (discussion 766074).** WOOSUNG YOON's
"Beyond The Ball" publishes the **Athletic Transfer Index**: how far a rookie's actual
off-ball impact beats their Combine projection, within-position z-score, with a
seven-athlete leaderboard. This is the closest published neighbour to our Layer A′, and
it was posted after our boundary analysis was compiled. The plan now has **§9.8e**,
which names it, sets out the difference object by object — composite index and
leaderboard against a descriptive association with an interval; a projection against no
model, no score and no prediction — and states what we must not do: not describe A′-2
as novel in this field of comparison, not reuse their name, formula or index, not
publish a per-athlete table of the same kind, and not ignore the post.

### 2026-12-11 — the freeze set grew by one script

`src/12_check_units.py` joins the pipeline and the frozen set. The frozen set is now 28
files. Its manifest hash is recomputed and the new value is the one the freeze commit
will cite.



After the window fix the audit reports **one** high-severity finding, and it is the finding
the check exists to make: `player_career_successes.csv` holds five outcome columns, and
every one of them is forbidden as an input to a model that predicts performance from
Combine measurements — they are the label, not a predictor. Layer A′ uses that file as the
outcome side only, which is what the plan says, so the check confirms the design rather
than contradicting it. The remaining findings are medium or low: college names spelled
several ways, which is a data-flavour observation and not a leak.

### 2026-12-10 — the plan gained three sections before the first freeze

- **§3.1** the real data, measured: every file, every count, what the published figures
  say, and where the catalog and the file disagree.
- **§4.9** the operational definitions of Layer A, D1 to D14, in code terms.
- **§15.2** the competition terms we accepted, and the obligations they create: the prize
  structure, the writeup's public CC BY 4.0 licensing, the identity verification, the
  W-8BEN, the payment clock, the eligibility clause, the external-data condition, the
  reasonableness standard, and the scope of the open-source obligation.

These were **added** before the freeze. Nothing was removed or reworded in a way that
softens a hypothesis: §2 and §5.2 are unchanged.

### 2026-12-10 — Step 0, the shuffled and anonymised dry run

Run before the freeze, on a copy in which every athlete id is replaced with a random one,
every name with a synthetic one, every college with a synthetic one, and the draft-year
and game-id labels permuted consistently across files. **No result of that run was read,
interpreted or recorded.** Its purpose is to prove the code runs end to end and produces
every artifact, so that the first run on real identities happens after the freeze is
public.

The copy was checked against the source before it was used: every file has **the same
number of rows**, the same **6,310** drill attempts, the same **510** athletes and the
same **17** fine positions as the delivered data. All seven check scripts exited **0**
against the copy.

### 2026-12-10 — what the published repository contains, and what it does not

The competition data is CC BY-NC 4.0 and is **not** in this repository: `data/` is
git-ignored, and the rules forbid redistributing it. What is published is:

- the code, the plan, the locked parameters, the environment, the tests and the hash
  manifest — none of which is derived from the competition data;
- eight **reports** of aggregates: field profiles, row-count reconciliation against the
  published figures, the stopwatch alignment, drill coverage, the alias check, the data
  dictionary, and the leakage audit.

**One thing to know about the reports.** `reports/entity_aliases.md` contains about
**twenty rows** that pair a player name with an `nfl_id` — the near-collision pairs and
the two name collisions. That is a narrow diagnostic slice out of 510 athletes, and it is
the evidence for the check's own conclusion: join on `nfl_id`, never on the name. It is
published because it is a finding about the data rather than a reusable layer. The
player-level derived table (`data/derived/canonical_entities.csv`, one row per athlete)
is **not** published, and stays on this machine. If the review of this submission decides
that even those twenty rows should not be public, they are removed in one edit and the
manifest is re-hashed — the change would be logged here.

---

## After the freeze

### 2026-12-12 — the second freeze of Layer A, and why there is one

The N1 freeze stands as the record of the plan as it was first fixed: commit
`1d3b573`, manifest `5f795cfa27b9de44bf03e9555f6865861f712c1fb34023f717a805940ef4d7e1`,
timestamp `2026-12-12T00:40:38Z`. It is not rewritten and not amended. What follows
happened after it, and is recorded here rather than folded into it.

**Why there is a second freeze at all.** The audit below found six defects in the verdict
engine. Four of them changed how a rule reads the statistics, so fixing them changes
verdicts — and **the code we publish has to be the code that produced the numbers we
publish**. A repository whose manifest no longer matches its own files cannot be
published as a freeze, and a repository whose code produces different verdicts than the
writeup reports cannot be published at all. So the corrected engine is frozen again, with
its own timestamp, its own manifest hash and its own commit, and the writeup cites every
one of them in the order they happened.

**What the second freeze does and does not change.** It changes no threshold: all twelve
threshold values were checked one by one against the N1 manifest and are identical. It
changes no plan text: `plan/analysis_plan.md`, `plan/thresholds.json` and
`plan/drills.lock.json` were not edited. It changes **no statistic either** — the two runs
were compared cell by cell across the 140 drill-year cells, and **4,536 statistic values
were identical, 0 differ**. What changed is the decision layer, and only the decision
layer.


### 2026-12-12 — a deviation: the frozen Layer A estimator was run on real identities before the freeze was public

**What happened.** While auditing the frozen Layer A verdict engine, the
frozen estimator was run on the real `nfl_id` values of `data/raw/`. The run
returned **RED 51 / YELLOW 5 / GREEN 0** over the 56 drills.

**Why it is a deviation.** Section 10 of the plan, Step 4: *"only now, run on
real identities. The first run against real `nfl_id` values happens **after**
Step 3 is public (commit published, notebook version saved)."* The frozen set
was not public when that run happened.

**Why the pre-registration is not broken.** The thresholds and the rule text
were fixed and committed at `2026-12-12T00:40:38Z`, in commit `1d3b573`, under
manifest hash `5f795cfa27b9de44bf03e9555f6865861f712c1fb34023f717a805940ef4d7e1`.
**Not one threshold was moved after the verdicts were seen.** The fix below
changes how the frozen rules are *applied*, and changes no number of
`plan/thresholds.json`: `shift_red 0.30`, `shift_yellow 0.15`,
`variance_ratio_yellow 0.20`, `rank_separation_yellow 0.10`,
`coverage_red_ratio 0.50`, `coverage_yellow_ratio 0.80`,
`single_attempt_yellow_share 0.40`, `min_class_size 10`,
`min_classes_for_red_shift 2`, `censoring_p95_ratio 0.75`,
`changepoint_gap_ratio 0.15` and `changepoint_min_mass 0.05` are all exactly
what they were at the freeze.

**Disclosure.** This deviation is reported in the writeup's Limitations
section.

### 2026-12-12 — rev. 4: six defects of the verdict engine, found by an audit of the frozen engine

The frozen engine was audited rule by rule against the frozen plan: every
section 5.2 condition was given an oracle case (a state in which the rule must
**not** fire) and a shortcut case (a state in which it **must** fire), and the
cases were run against the frozen code. Six defects were found; five are
fixed here and one is a disclosure that is **not** a defect and is **not**
fixed.

The fix → plan clause table:

| # | defect | what changed | the clause of the frozen plan it implements | does it change a verdict |
| --- | --- | --- | --- | --- |
| **D1** | the change-point scan took the largest gap of the **whole** distribution, so a gap under the body (one short attempt separated from the rest) was reported as "the duration distribution of X has a hard ceiling" | `src/layer_a/stats.py`, `changepoint_scan`: only the gaps of the **upper tail** are candidates (at least half of the cell at or below the gap); the thresholds `0.15` and `0.05` are untouched | §5.2 RED: *"the attempt-duration distribution for that drill in that year is **truncated at the upper end** ... or a hard ceiling in the duration distribution"* | **yes** — 12 drills lose the truncation rule |
| **D2** | the yellow condition *"the drill has no official written protocol"* was in the plan and **not in the code** | `src/layer_a/verdicts.py`: the rule, reading `plan/drills.lock.json` (`official_written_protocol`); `src/layer_a/run_layer_a.py` unchanged for it | §5.2 YELLOW, sixth condition; §4.1: *"whether a drill has an official written protocol is itself a graded property ... and that difference is one of the yellow conditions in §5.2"* | **yes** — 52 drills gain the rule; none of them changes level unless another rule stops firing |
| **D3** | the change-point scan had **no floor** on the number of athletes, so a cell of three attempts could red a drill | `src/layer_a/stats.py`, `changepoint_scan`: a cell below `min_class_size` is not evaluated (`flag = None`); `src/layer_a/run_layer_a.py` passes the athlete count and the floor | §4.3's minimum cell rule (*"excluded from the pass/fail rules"*) and D14's floor of two athletes on any reported statistic; the threshold `min_class_size = 10` is unchanged | **yes** — 3 drills lose the truncation rule: `FOUR_BAG_SHUFFLE_DRILL`, `SHUFFLE_SPRINT_AND_COD_DRILL`, `WAVE_DRILL` |
| **D4** | the Holm-Bonferroni family was **three families of one metric each** (45 tests each) instead of the one family of drill × metric (135 tests) that `plan/thresholds.json` names | `src/layer_a/run_layer_a.py`, `family_decisions`: one family over drill × metric, the three metrics corrected together | D10 and `plan/thresholds.json` → `multiplicity.family = "drill_x_metric"`, `family_size = "drill x {class_mean_shift, log_variance_ratio, rank_separation}"` | **yes** — the pooled family rejects 71 of its tests where the three families rejected 76 |
| **D5** | the test that entered the family was the p value of the class with the **largest effect whatever its interval**, so a class whose interval crossed zero could veto the classes that carried the rule — the opposite of *"the shift persists in at least two position classes"* | `src/layer_a/run_layer_a.py`, `qualifying_record` / `rule_shift` / `rule_variance` / `rule_rank`: the test comes from the class with the largest effect **among the classes that satisfy the metric's own conditions**, and the year pair the rules count the classes in is the pair that carries that class | §5.2 RED: *"|class_mean_shift_sd| ≥ 0.30 **and** the 95% bootstrap CI excludes 0 **and** the shift persists in at least two position classes"* | **yes** — it removes the veto, and it drops 30 drill × metric pairs that carry no class with an interval excluding zero out of the family (the family is 105 tests, not 135) |
| **D7** | an effect that crossed its threshold and whose interval excluded zero, but that the family correction did not reject, produced **no reason at all**, so "checked and inconclusive" and "not checked" looked the same in the report | `src/layer_a/verdicts.py`: the shift, variance and rank branches now report a green reason in that case | §5.1: the comparability table reports the statistic of every rule | **no** — only reasons are added, no verdict moves |

**D6 is not fixed, on purpose.** The rank bar `|rank_separation_r| ≥ 0.10` is
a **threshold**, and it was fixed at the freeze. Changing it after the verdicts
were seen is section 7.1 item 8. It stays at 0.10. What is disclosed instead:
the rank rule is **dominated by its own significance test**, so its effective
floor is far above 0.10 on the cohorts of this layer. Measured on real
cohorts of the file:

| athletes per year | rank separation | p value | the rule fires |
| --- | --- | --- | --- |
| 11 | 0.4050 | 0.114625 | no |
| 17 | 0.3702 | 0.067882 | no |
| 20 | 0.4000 | 0.030866 | yes |
| 65 | 0.395408 | 0.011129 | yes |

A rank separation of 0.40 is a separation of about 0.74 pooled standard
deviations, which has already crossed the class mean shift bars of 0.15 and
0.30 long before it reaches 0.10; so in practice the rank rule does not carry
evidence that the shift rule has not already carried. The writeup says so.

**The audit itself** lives in `nfl/audits/`: the case table
(`verdict_cases.md`), the report (`verdict_audit.md`), the harness
(`verdict_cases.py`, `realcase.py`) and the run comparison (`compare_runs.py`).
The cases are 50: **45 passed and 5 failed against the frozen engine**, and
**all 50 pass against the fixed engine**.

### 2026-12-12 — rev. 4: the verdict comparison, drill by drill

The frozen pipeline was run on the real data before the fixes and after them,
with the same seed and the same 2,000 resamples.

| | RED | YELLOW | GREEN |
| --- | --- | --- | --- |
| before the fixes (frozen engine) | 51 | 5 | 0 |
| after the fixes (rev. 4) | **41** | **15** | **0** |

**Ten drills changed, all of them from RED to YELLOW, and none in the other
direction:**

| drill | before | after | rules before → after |
| --- | --- | --- | --- |
| `BOX_DRILL` | RED | YELLOW | b, rank, attempts → protocol, rank, attempts |
| `FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE` | RED | YELLOW | b, shift, rank, attempts → protocol, shift, rank, attempts |
| `FOUR_BAG_AGILITY_DRILL` | RED | YELLOW | b, shift, rank, attempts → protocol, shift, rank, attempts |
| `FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION` | RED | YELLOW | b, shift, rank, attempts → protocol, shift, rank, attempts |
| `OL_PULL_DRILL_LONG_PULL_RIGHT` | RED | YELLOW | a, b, shift, rank, attempts → protocol, a, shift, rank, attempts |
| `RUN_AND_CLUB_DRILL` | RED | YELLOW | b, shift, rank, attempts → protocol, shift, rank, attempts |
| `SHORT_SHUTTLE` | RED | YELLOW | b, shift, variance, attempts → shift, variance, attempts |
| `SLOT_SAIL_ROUTE_RIGHT` | RED | YELLOW | b, shift, rank, attempts → protocol, shift, rank, attempts |
| `SLOT_STRIKE_ROUTE_LEFT` | RED | YELLOW | b, shift, rank, attempts → protocol, shift, rank, attempts |
| `THREE_CONE_DRILL` | RED | YELLOW | b, attempts → attempts |

Eight of the ten are drills the host published no protocol for, so they carry
the yellow protocol rule after the fix; `SHORT_SHUTTLE` and `THREE_CONE_DRILL`
are two of the four drills the host did document, and they are yellow on their
own numbers.

**The rule level changes over the 56 drills:**

| rule | drills it lost | drills it gained |
| --- | --- | --- |
| `b` (truncation) | 15 | 0 |
| `rank` (rank separation) | 2 | 0 |
| `shift` (class mean shift) | 1 | 0 |
| `protocol` (no official protocol) | 0 | 52 |

The two lost rank rules and the lost shift rule are the price of **D4**: the
single drill × metric family is stricter than the three per-metric families, so
`BACK_PEDAL_AND_REACT` (rank p = 0.003153), `GO_ROUTE_RIGHT` (rank
p = 0.001610) and `HOOK_ROUTE_RIGHT` (shift p = 0.001774) are no longer
rejected. The truncation rule lost 15 drills: on 12 of them the gap the scan used to
find was under the body of the distribution, not a ceiling (**D1**), and on 3
of them the cell held fewer than ten athletes (**D3**).

**No statistic moved.** The two runs were compared cell by cell: of the
**4,536** statistical values of the 140 drill-year cells — the counts, the
coverage, the duration distribution, the three invariance statistics, their
intervals and their p values, the detection limits — **0 differ**. Only the
decision layer changed.

### 2026-12-12 — rev. 4: the test suite

`tests/test_layer_a.py` grew from 60 to 72 cases: 5 cases for the ceiling
scan (the upper tail only, a ceiling still found, a long tail still not
flagged, the floor, and the floor met), 4 cases for the family and for the
class that carries a rule, 1 case for the green reasons of a non-rejected
effect, and 4 cases for the protocol rule. All 72 pass.

### 2026-12-14 — the licence file the plan promised, and the writeup framing

**Allowed.** Two changes, neither of which touches a statistic, a threshold, a
window rule or an exclusion rule, so §7.2 applies and this entry is the record.

**1 — `LICENSE` (MIT) added at the repository root.** The plan's §10 Step 1
describes the published repository as "a public Git repository (MIT-licensed
code)" and the README has said "MIT for the code in this repository" since
before the freeze, but the file itself was never written — the claim had no
artefact behind it. It matters beyond tidiness: the competition rules make the
licence an obligation, not a courtesy. Rules §2.5 a requires a winner to
license the submission and the source code that generated it under "an Open
Source Initiative-approved license … that in no event limits commercial use",
and §3.6 b deems publicly shared Competition Code licensed under an OSI
approved license. An unlicensed repository satisfies neither. The text is the
OSI MIT text as published by SPDX (`MIT.txt`, `license-list-data`), with the
copyright line set to the Kaggle display name the writeup will carry. **The
file sits outside the hashed set** — `plan/manifest.json` freezes
`CHANGELOG.md`, `README.md`, `audits/`, `plan/…`, `src/` and `tests/`, and the
repository root is not in it — so the manifest hash and the freeze check are
unaffected. Verified after the commit:
`python3 src/11_freeze_hash.py --root . --check` → `OK: 35 files match`.

**2 — the freeze commit message and `plan/FREEZE.md` no longer assert something
that is not true.** Both said, in the same words, *"No statistic of this layer
was computed on real athlete identities before it."* For the first freeze
(`1d3b573`, 2026-12-12T00:40:38Z) that was true. For the three freezes that
followed it — `c6cdfca` (15:58:16Z), `64ff80b` (16:29:48Z) and `e16dbff`
(16:36:23Z) — it was not: the engine audit ran the frozen estimator on real
athlete identities before those timestamps, and this file records that
deviation two sections above. So the commit message of a freeze and the
change log inside the same frozen set contradicted each other, in permanent
history that a reviewer can read. **The history is not rewritten** — rewriting
it would destroy the very verifiability the freeze exists to provide, and it
is not ours to rewrite. The sentence is removed from the template instead, and
both templates now point at the record: the deviation is named, dated and
located, and the writeup reports it in Limitations. This is §7.2 item 8 (re-
issuing the frozen plan with prose corrections; a new hash is posted and both
are kept) and §7.2 item 1 (a defect in the message, not in any computation):
no statistic, threshold, decision rule, window rule, seed or hypothesis
changed, and the verdict engine was not touched.

**3 — `writeup/framing.md` gained a section.** It records two facts that the
writeup now has to carry, both read verbatim from the competition discussion
on 2026-12-14: that the host has **not** said whether Gate 1 additionally
requires a play-level outcome (separation / pressure / EPA) while our
pre-declared outcome metric is in-game movement, and that the organizers have
stated they are "primarily focused on submissions that predominantly use the
data provided as the core of their submission". The framing document is not in
the hashed set either, and it contains no number that a verdict depends on.

**Not changed:** no file in `plan/`, `src/` (other than the two message
templates inside `13_freeze.py`, which compute no statistic), `tests/` or
`audits/`; no hypothesis, statistic, threshold, decision rule, drill list,
attempt-window rule or seed.


### 2026-12-20 — rev. 4, amended a second time: the Layer A′ drill set, before any game-side file was read

**Allowed — §7.2 item 8 (re-issuing the frozen plan; a new hash is posted and both
are kept), with the analysis-specification change recorded here in full.**

**What changed.** §2.4 item 4 and §5.7 now state that A′-2's drill set is
**every drill in `plan/drills.lock.json`** (all 56, per draft year), in addition
to the original "green drills only" rule, which is retained and whose set is
reported as the empty set it is. The pre-declared objects of Layer A′ — outcome
metric, cohort, A′-1 drill rule, A′-2 drill sets, bootstrap parameters — moved
into their own hashed file, `plan/aprime_sets.json`, so that the code reads them
from one place and a reader can see what was fixed in advance.

**Why, stated plainly because it is the kind of thing that should not be
buried.** The Layer A run came back with **41 red, 15 yellow and 0 green**
drills, so the pre-declared A′-2 rule — which runs on green drills — had nothing
to run on, and A′-2 is the part that satisfies Gate 1. The extension was
therefore decided *after* seeing the Layer A verdicts. Two things make it
defensible rather than a post-hoc fit, and both are recorded rather than
asserted: **it was decided before a single game-side file was read** (no
game-side number existed, so no drill could have been chosen on its outcome),
and **it enlarges the reported set from nothing to everything** — a set that
covers all 56 drills leaves nothing to select on, and makes the result harder
to look good rather than easier. On a drill Layer A flagged, the measurement
itself moved between drafts, so the association on that drill is not
interpretable as a link between measurement and game performance; that is the
finding, and it is reported rather than hidden.

**What did not change.** No hypothesis, statistic, threshold, decision rule,
outcome metric, cohort or seed changed. The outcome stays regular-season
in-game top speed (95th percentile, regular-season plays only), as pre-declared
and as the host allowed in discussion 760644. The A′-1 rule is untouched: the
flagged drill is the one whose `drill_type` sorts first in the frozen
`drills.lock.json` order, which resolves to `FORTY_YARD_DASH`.

**Also corrected, because it was wrong in our own writeup draft.** The claim
that four drills have an organiser-published measurement protocol is not
accurate: the organiser wrote out attempt boundaries for **three** — the
forty-yard dash (thread 751371: `The dash starts at approximately x=10 and ends
at approximately x=50`), the back-pedal and transition 45 degree reaction
(thread 757318) and the pass-rush drill (thread 748656). The three-cone drill
and the short shuttle have no organiser protocol; they use our own
pre-registered window rule. The extended set does not rest on that claim — it
is the whole locked list — but the writeup draft said it and has been fixed.

**Timing.** This entry, the plan amendment and `plan/aprime_sets.json` are all
inside the rev. 4 freeze, which is taken after the Layer A′ implementation is
in place and **before** the first run on real athlete identities. The freeze
that carries them is the one the writeup cites.

### 2026-12-20 — Layer A′ is implemented, and the three interpretation choices it needed are declared

**Allowed — §7.2 items 1 and 3: an added layer plus its descriptive outputs.
No hypothesis, statistic, threshold, decision rule, outcome metric or seed
changed.**

**What was added.** `src/layer_a_prime.py` (the outcome side, A′-1 and A′-2, and
a CLI that refuses the repository's data folder without `--confirm-freeze`,
per plan §10 step 4), `tests/test_layer_a_prime.py` (42 tests), and a module
isolation check in `src/check_leakage.py` for §8.3.1 rule 1 — the only module
allowed to open `game_tracking_*.csv` and `player_play.csv` is now asserted,
not assumed. **109 tests are green.**

**The verdict layer is not reimplemented.** A′ calls Layer A's own
`analyse_drill`, `family_decisions` and `evaluate_drill`; a parity test checks
that the verdicts A′ computes are the verdicts Layer A writes out. The
duplication is the 27 lines that assemble the verdict input, and it exists
because A′ must not edit `src/layer_a/`.

**Three choices the plan names but does not define. They are now written into
`plan/aprime_sets.json` — the pre-declared file that is inside the hash set —
so they are fixed in advance rather than buried in code:**

1. **A′-1's "Combine-derived ranking"** — the mean of the athlete's
   within-class, within-year standardised drill metrics, over the athletes who
   took every drill of their position class in that year, so the two rankings
   share one sample.
2. **Which seasons the outcome pools** — the primary reading is the athlete's
   **own** season (`rookie`), the cohort-aligned one; `--outcome-variant all`
   pools every regular season in the files and enters the writeup only as a
   labelled sensitivity. "Regular-season plays only" is the plan's wording;
   which seasons are pooled was not stated, and it is stated now.
3. **The detection floor** — the (1 − α/2) quantile of |ρ| under the
   within-class permutation null at the realised n. The plan says the floor is
   "computed from the observed null distribution" without fixing the null.

**Two facts about the delivered files that the code now records instead of
assuming.** The game tracking files carry **no `entity_type` column** (their
headers are `game_id, play_id, nfl_id, time, x, y, s, a, dis, o, dir, event`),
so the PLAYER filter is a no-op — no ball is tracked in the game files — and
the report says so. And the game files and `player_play.csv` carry **no season
marker**, so "regular season" comes from `games.csv` (`season_type == REG`,
joined on `game_id`).

**What was not done, by design.** No real game-side file was read and no
Layer A′ number exists yet; the first run on real athlete identities happens
after the rev.4 freeze is public, on 12/21–12/22.

### 2026-12-20 — the eight writeup artifacts now render, and two of them cannot be computed as pre-declared

**Allowed — §7.2 items 1 and 3: code and descriptive outputs. No statistic,
threshold, decision rule, hypothesis or outcome metric changed.**

**What was added.** `src/figures/` — a deterministic renderer that produces the
eight artifacts the plan §6 pre-declares (two Markdown tables, six SVG figures)
from the **machine-readable** Layer A output (`layer_a_cells.csv`); no Markdown
table is parsed and no verdict is re-derived. The figures are hand-written SVG
(standard library only — this machine has no matplotlib, and the frozen code uses
no third-party library), carry the sample size and the year on their face, and
write the verdict out in words next to any colour. `tests/test_figures.py`
checks that all eight are produced, that every SVG parses as XML and names its
drills, that two runs are byte-identical, that the figures' verdicts equal the
frozen Layer A verdicts, and that no third-party module is imported.
**125 tests are green.**

**A fourth interpretation choice, declared like the other three.** A′-1's
baseline: the pre-declared wording is "the unaffected green drills only", and
the green set is empty on the delivered data, so that ranking cannot be built;
the baseline is therefore every drill of the frozen list except the flagged one,
with the two rankings built on the same athletes. It is now written into
`plan/aprime_sets.json`.

**Two of the eight artifacts are not computable as pre-declared, and the
renderer says so instead of faking them.** Artifact 6 is the H2 consequence test
— the plan pre-registers the estimator `metric ~ year + position class +
other-green-drill-metrics` with a year × flag interaction, and with **no green
drill there is no control group and no green-drill covariate**, so the model is
not fitted. Artifact 7 is the green-drill information/cost ranking, for the same
reason. Both render as an empty-state panel that states the reason. **This is a
consequence of the Layer A result, not a defect in the renderer:** the layer's
own finding is that the flag reaches every drill of the battery, and the
writeup says so.

**One dependency stated rather than hidden.** The repository has no Layer B
module, so `src/figures/layer_b.py` is a local implementation of plan §5.6
(information value) and §5.5 (year-fold LODO stability); the figure labels the
estimator it used, and the file is the one place to change if the project wants
a different Layer B.

**One inconsistency fixed.** The writeup framing listed a different set of
artifacts from plan §6. The plan wins: §6 is the pre-declared list, and the
framing now matches it.
### 2026-12-20 — the rev. 4 freeze is taken, and Layer A′ is inside it

**What was frozen.** The rev. 4 freeze was taken at **2026-12-20T12:01:52Z**
(UTC, from the machine clock). The frozen set is the plan, the locked
parameters, the drill list, the pre-declared objects of Layer A′, the code, the
tests, the environment note and this change log; the manifest hash and the file
count are in `plan/FREEZE.md` and in the commit message of the freeze commit.

**Layer A′ is inside the freeze.** `src/layer_a_prime.py`,
`tests/test_layer_a_prime.py`, `plan/aprime_sets.json` and `src/figures/` are
all inside the hashed set, and so are the two entries of `plan/manifest.json`
that record them. This is deliberate: the A′-1 and A′-2 rules are part of the
analysis, so the code that implements them and the file that declares them have
to be in the hash, not beside it.

**Two timestamps in the plan were written with the actual freeze instant.** The
commitment block and §10 Step 4 both carried the *planned* value
`2026-12-20T12:00:00Z`; they now carry `2026-12-20T12:01:52Z`, the instant the
freeze was taken. Nothing else in the plan was touched for this: no hypothesis,
statistic, threshold, decision rule, outcome metric, cohort, drill list or
seed changed, and no result entered the plan. The §9.9 reserved clause keeps
its own date-level statement, which is still true — the freeze is dated
2026-12-20 and still falls after both earlier public pre-registrations.

**No real-identity computation has been run.** The freeze precedes the
real-identity run, which is scheduled for 12/21–12/22 and is permitted only
after this commit is public. The estimator refuses the repository's data folder
without `--confirm-freeze`, and no Layer A′ number exists yet.

**The competition data is still not in the repository.** `data/` (5.3 GB) and the
stand-in fixtures are git-ignored, the derived per-athlete audit runs under
`audits/` are ignored by name, and the freeze hashes code and documents only.
The data is CC BY-NC 4.0 and is never redistributed; every published number is
rebuilt from the official CSVs by the code in this set.
