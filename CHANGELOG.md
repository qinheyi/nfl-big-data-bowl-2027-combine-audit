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

*(empty — the first freeze has not been made yet)*
