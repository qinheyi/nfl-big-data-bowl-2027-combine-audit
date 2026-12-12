# NFL Big Data Bowl 2027 — Cut 1 Pre-registration Analysis Plan (rev. 4)

> **Project code:** Cut 1 — *Combine Measurement Invariance Audit (Layer A) + Minimum Game-Side Linkage (Layer A′) + Green-Drill Information/Cost Ranking (Layer B)*
> **Author:** Eason (single entrant, Open Track) · **Plan version:** rev. 4 · **Date:** 2026-12-05
> **Rev. 4 amended 2026-12-05 (still pre-freeze — the first freeze is 2026-12-12, so nothing has been hashed):** §9.1 is upgraded from brief-transcription to **verbatim** (each of the eight clauses quoted from thread 756623, with his freeze timestamp, the Addendum v0.4 items added, and the one wording the brief had dropped — `(screens excluded)` — restored); §9.8 becomes Onyebu's **three** pre-registrations with the 759436(b) separation from Layer A′ spelled out; §9.7 and §9.10 rest on the output object; **§9.8b adds Paul Tallon**; §8.2's attribution is corrected (5.5 s is ptkguedes's own censoring window, 5.9 / 11.5 / 10.0 s are the questioner's own measurements, **the host gave no duration figure**), §3 and §4.1 carry the host's verbatim phase definitions, §4.3 adds body-size and sub-position controls absorbed from Onyebu, §13 gains an attribution-discipline row, and §10's disclosure moves from a discussion topic to **git commit + writeup** (Kaggle Staff 759621: forum posts have no effect on judging). **No hypothesis, threshold, decision rule or figure changed**; the Layer A verdict rule is unchanged, and the 12/20 artefact is still labelled *rev. 4*.
> **Rev. 4 upgrades the rubric from transcribed to official verbatim** (the Kaggle Evaluation page is a client-rendered SPA; rendered reading gives the exact wording): the four weighted components (Football 30 / Data Science 30 / Writeup 20 / Data Visualization 20, each 0–10), the two gate criteria, and the hard clause *"Any Writeup that doesn't use the player tracking data will not be scored."* Also adds §2.6 (gate compliance self-check + tracking-usage evidence list), re-specifies Layer A′ around the host's own answer that **in-game movement is a valid outcome metric** (discussion 760644), and states the gate-failure consequence as our reading rather than official wording. Source of the rubric: `competitions/nfl-bdb-2027-rubric.md`.
> **Rev. 3 adds:** §8.3 leakage self-check (with the void-and-disclose rule) · §10.1 public boundary in three phases (public now / withheld before judging / public after judging, plus the answer to "why only the plan?") · the 5.5 s vs 5.9 s role table in §8.2 · §9.10 the "new category" argument from the champions' pattern.
> **Supersedes:** rev. 1 of the same day. Per Eason's 2026-12-05 ruling, the original Cut-1 definition (*attempt-to-attempt reliability + split-half reliability + reliability ceiling + LODO + increment over the stopwatch*) is **withdrawn**: it overlaps items (c) and (d) of radozaprazny's public SHA-256 pre-registration, and "a different angle" is not a defence when the plan is diffable.
> **Target public freeze:** 2026-12-12 12:00 UTC (Layer A) → 2026-12-20 12:00 UTC (rev. 4 final)
> **Submission deadline:** 2027-01-06 23:59 UTC (= 2027-01-07 07:59 CST) · **Judging:** 2027-01-07 → 2027-01-25 · **Results:** ~2027-01-26
> **Deliverables (official):** Writeup (≤2,000 words, **<10 tables/figures**) + one **public** Kaggle Notebook + track selection. **The appendix does not count toward either limit** — official, thread 746425: `Yes — the limits apply to the writeup only (not including any sort of appendix in the writeup itself)`. No prediction file, no leaderboard.
> **Source-level tags used throughout:** **[V]** = this page/post was opened and read **verbatim** — by me, or by the verification pass whose full text is `competitions/nfl-host-verbatim.md` (every [V] claim names its section there, so a reader can check it without trusting me); **[B]** = transcribed from the team brief of 2026-12-04/05 and **not** re-read verbatim.

---

## 0. Revision history — what changed in rev. 2, and how rev. 3–4 relate to it

| # | Point | Rev. 1 | Rev. 2 |
|---|---|---|---|
| 1 | **Layer B's baseline** | Target was "the other green drills' measurements"; the stopwatch battery was only a reference column. | Per the ruling, the **official stopwatch battery is the baseline to beat** (forty / ten_yd_split / three_cone / short_shuttle / vertical / broad / weight). The *dependent* variable stays on the **measurement side** (§5.6), and we add an explicit exclusion so this cannot be read as item (d). |
| 2 | **Game-side link (Gate 1)** | Game data was excluded entirely from the project. | Added **Layer A′**, a single pre-declared, *descriptive* game-side linkage, so the writeup explicitly links Combine tracking to regular-season game performance without touching reserved quantities (§2.3, §4.5, §5.7). |
| 3 | **Freeze ordering** | Freeze protocol existed; the ordering constraint was not stated. | Added the hard ordering: **shuffled/anonymised dry run → publish plan + hashes → only then run on real identities** (§10). |

Everything else in rev. 1 (hypotheses, thresholds, decision rules, figure list, violation rules, traps, publication scheme, schedule) is retained.

**Version discipline.** Rev. 2 is the revision that changed the *analysis* (table above): Layer B's baseline, the addition of Layer A′, and the freeze ordering. Rev. 3 and rev. 4 changed **no Layer A statistic, threshold or decision rule**; they added the leakage self-check (§8.3), the public-boundary schedule (§10.1), the 5.5 s / 5.9 s role table (§8.2), the "new category" argument (§9.10), the gate compliance self-check (§2.6), and the official verbatim rubric / gate / submission-requirement wording (§2.6, §6, §14). Rev. 4 did re-specify **Layer A′** — A′-1 and A′-2, with the outcome fixed to regular-season in-game top speed (host 760644) and a reporting floor for a non-significant result. **No public freeze has happened yet** — the first is 2026-12-12T12:00:00Z — so everything above is a pre-freeze revision, disclosed in this table and in the header, and nothing of ours has been published for hash. From rev. 4 onward, the 12/20 artefact is labelled *rev. 4*. Rev. 4 was amended once on 2026-12-05 (evidence grading in §9.1, boundary corrections in §9.7 and §9.10, the addition of §9.8b) — again a pre-freeze change, again with no hypothesis, statistic, threshold, decision rule or milestone touched.

---

## 1. Research questions (public)

**RQ-A (primary, Layer A).** For each `drill_type` in the Combine tracking data, is the *measurement* comparable across the 2023, 2024 and 2025 drafts — i.e. did the Combine record the same physical quantity under the same capture protocol in all three years, or did coverage, the recorded attempt window, or the within-position distribution drift systematically?

**RQ-A′ (secondary, Layer A′ — minimum game-side linkage).** When Layer A flags a drill as non-comparable across years, what does that cost operationally? Specifically: how many athletes' Combine-derived rankings would invert if the flagged drill were used as if it were comparable, and what do those athletes' regular-season outcomes look like? *Descriptive counts and distributions only — no effect estimate, no model, no significance test.* This exists to satisfy the organizer's requirement that the writeup method explicitly link Combine tracking to regular-season game performance, and it is deliberately scoped so that it cannot be mistaken for a Combine→game effect estimate.

**RQ-B (secondary, Layer B, conditional on RQ-A).** Among drills that pass RQ-A ("green"), if a club could add only three tracking-derived measurements to a scouting process, which three carry the most information that the official stopwatch battery does not already carry — and what does each cost to acquire (coverage per athlete, attempts per athlete, reporting effort)?

**The task, in the organizers' words (official):** *"Uncover non-obvious linkages between Combine sensor tracking and regular-season NFL game performance"* — https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview/evaluation

**Explicitly out of scope (declared in advance, so no reviewer can say we hid it):**
- Any **predictive model** of Combine traits for NFL game performance — we fit no model, report no out-of-sample R², and publish no scouting score. Exactly one **descriptive association** is computed, because Gate 1 requires an explicit linkage (§2.6); it is pre-declared, bounded to one statistic, and reported with its uncertainty **whether or not it is significant** (§2.4, null rule).
- Any **translation coefficient** between Combine and game tracking.
- Any **reliability ceiling**, attempt-to-attempt reliability, or split-half reliability estimate.
- Any **increment** of tracking-derived kinematics over the official stopwatch values.
- Any NGS outcome, EPA, separation, pressure or sacks analysis.
- Any growth model from rookie year to second season; any draft-market response.

---

## 2. Falsifiable hypotheses, with explicit nulls

Notation: drill *d*, year *y* ∈ {2023, 2024, 2025}, position class *p*.

### 2.1 H1 — Cross-year measurement invariance (primary)
- **H1-null.** For every drill *d* and every year pair, all of the following are statistically indistinguishable across years: (i) athlete coverage per drill; (ii) attempt-level recorded duration; (iii) within-position class mean and class SD of each standardized drill metric; (iv) within-position rank correlation between year pairs. *If H1-null holds for every drill, the Combine tracking battery is measurement-comparable across the three drafts at the resolution we test, and this project reports a null whose artifact is a standardised protocol plus the minimum sample sizes other teams' downstream questions need.*
- **H1-alt.** At least one drill shows a systematic, statistically supported cross-year shift in (i)–(iv).
- **Falsification.** A drill is flagged only when the pre-registered rule in §5.2 fires. An eyeballed difference is not a finding.

### 2.2 H2 — Comparability verdicts have consequences
- **H2-null.** Flagging a drill as non-comparable does not change anything downstream: the drill's cross-year coefficient is materially the same as green drills'.
- **H2-alt.** A drill flagged non-comparable shows a materially smaller cross-year coefficient than green drills (pre-registered: |Δ| ≥ 0.10 SD-equivalent, 95% CI excluding 0).
- **Purpose.** This converts "a data-quality note" into "a finding with a cost" — the direct answer to the organizer's framing that a well-executed null finding is worth as much as a breakthrough.

### 2.3 H3 — The green-drill ranking is decision-stable
- **H3-null.** The information ranking of green drills is not stable under leave-one-draft-year-out (LODO) re-estimation (Spearman ρ between the full-sample ranking and each LODO ranking < 0.6).
- **H3-alt.** The ranking is stable (ρ ≥ 0.6 in every LODO fold).
- **If H3-null holds.** We do **not** publish a recommended three-drill shortlist. We publish the instability as the result, plus the sample size a stable ranking would need.

### 2.4 H4 — Layer A′ (minimum game-side linkage)
- **H4-null.** No drill is flagged red/yellow, **or** the flagged drill produces zero rank inversions between the "unaffected drills only" and "flagged drill included" rankings — i.e. the comparability problem costs nothing operationally.
- **H4-alt.** At least one flagged drill inverts the Combine-derived ranking of ≥ 1 athlete, and those athletes' pre-declared regular-season outcome distribution is reported alongside.
- **The host has already blessed the outcome metric we need.** Competition Host Tom Bliss, discussion 760644:
> `Yes -- that would qualify as a performance outcome.` (in-game top speed)
> `Using in game movement such as speed or acceleration is fine to use as an outcome metric.`

**A′-1 (primary, measurement side).** The operational cost of a comparability flag: for the flagged drill, count the athletes whose Combine-derived ranking inverts depending on whether the flagged drill is included, and report the distribution of their regular-season in-game movement alongside the rank change. Descriptive counts only — no model, no coefficient.

**A′-2 (mandatory, gate satisfaction).** For every drill Layer A judged **green**: the within-position-class **Spearman ρ** between (i) the drill's athlete-level measurement and (ii) the athlete's **regular-season in-game top speed**, with a bootstrap CI and the athlete count. **No model, no out-of-sample R², no scouting score, no claim of prediction.**

**What A′-2 does not use, stated here so it cannot be misread elsewhere.** The public dataset named in §8.3.4 is used **only** to cross-check our cohort definition and the robustness of our join — **its outcome columns are not an outcome source for A′-2**. The outcome stays the competition's own **regular-season in-game top speed**, so every number we report rests on the official data and on nothing else. That discipline is the reason §8.3.4 says the analysis introduces no external data at all: one public dataset that checks our cohort and our join is not the same thing as letting a third party's counting rules into an estimate.

**Pre-declared objects (fixed at freeze, so this is never a post-hoc choice):**
  1. **Outcome metric:** athlete-level regular-season in-game **top speed** — the 95th percentile of the in-game speed series, regular-season plays only. Source: `game_tracking_2023.csv` / `game_tracking_2024.csv` / `game_tracking_2025.csv` (the official per-year files), speed column `s`. Permitted by the host's answer above. If that column is unavailable in the frozen data, the fallback is fixed in advance as: in-game **mean acceleration magnitude** (blessed by the same answer).
     **Regular season is the primary link; preseason and postseason are supporting and sensitivity only.** The host allows them — thread 746425: `You are welcome to use preseason or postseason outcomes as part of your submission.` — but Gate 1's own text requires the writeup to link `regular-season NFL game performance`, so the **primary** association is regular-season and any PRE/POST result enters as a **secondary, clearly labelled** analysis that cannot displace the primary. **We do not claim the host requires regular season to be primary:** the only statement that resembles it is PatrickMockridge's own conservative choice, which is his decision, not an official rule (§9.5).
  2. **Drill for A′-1:** if any drill is red or yellow, take the one whose `drill_type` sorts first in the frozen `drills.lock.json` order; if none, A′-1 reports H4-null and only A′-2 runs.
  3. **Computation:** as described in A′-1 and A′-2, per drill and per draft year.

**The null rule — how Gate 1 is satisfied even when nothing is significant.** A non-significant result does **not** excuse us from the linkage: **A′-2 is computed and reported whatever it shows.** If no association is detectable, the writeup says exactly that — *"at n = 497 athletes with on-field plays (of 510; the 13 who never made it to the field are excluded from the linkage and named in §3), and far fewer per position class, no association was detectable at the resolvable scale"* — together with the effect size, its interval, and the smallest effect we could have detected. The host has **not** answered whether an explicitly-linked but non-significant result satisfies Gate 1; that unanswered question is disclosed in Limitations, and the question has been put to the host on 760644.

**What Layer A′ never does:** it fits no model, reports no out-of-sample R², produces no scouting score; it uses game-side kinematics **only as the outcome side**, never as a predictor; it computes no translation coefficient, no reliability ceiling, and no increment over the stopwatch.

### 2.5 The "what would make this a null" statement
Every hypothesis is reported with its effect size, a 95% bootstrap CI and the pre-registered detection floor (§5.3). **If no drill fires the §5.2 rule, the writeup's headline is a null** — *"the Combine tracking battery is comparable across 2023–2025 at the resolution we test, with these documented exceptions"* — and the artifact becomes the standardised protocol, the coverage table, and the sample sizes other teams' downstream questions need.

### 2.6 Gate compliance self-check (official wording)

**The official Evaluation table, verbatim** (https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview/evaluation):

| Requirement | Passing Standard | Status |
|---|---|---|
| 1. Combine-to-NFL Linkage | `Writeup explicitly links Combine sensor tracking data to regular-season NFL game performance.` | `[PASS/FAIL]` |
| 2. Writeup Completeness | `Features readable markdown, embedded visuals, and an attached Public Kaggle Notebook.` | `[PASS/FAIL]` |

And stated separately in the Evaluation and Submission Requirements sections:
> `Any Writeup that doesn't use the player tracking data will not be scored.` / `Any writeup that does not use the player tracking data will not be scored.`

**Gate 1 has three elements; each is satisfied by a named artifact:**

| Element of Gate 1 | How this plan satisfies it | Where a judge sees it |
|---|---|---|
| *Combine sensor tracking data* | Every drill metric in Layer A comes **only** from `combine_tracking.csv` — **the official single file; the draft year comes from its own `draft_year` column, never from a filename** — and the writeup carries a **tracking-usage evidence list** (§2.6.1) with file, drill, metric, n_attempts, n_athletes, years and the notebook cell for every published number | Writeup table 1 (comparability verdict table) + the public notebook cell that recomputes it |
| *regular-season NFL game performance* | Layer A′ A′-2 uses as the outcome the athlete's **regular-season in-game movement** (top speed), regular season only — a metric the host has explicitly blessed (§2.4) | Writeup figure 6 / the Layer A′ table |
| *explicit link* | A sentence-level link in the writeup method section: which Combine drill measurement is linked to which regular-season outcome metric, over how many athletes, with the effect size and its interval | Writeup method section + Limitations |

**§2.6.1 The tracking-usage evidence list (mandatory).** The writeup must contain a table with one row per published drill metric: `file | drill_type | derived metric | n_attempts | n_athletes | years covered | notebook cell`. A reviewer can then verify from it that the player tracking data is load-bearing rather than decorative. **If a published number does not trace to a row in that list, it does not go into the writeup.** This table is the direct answer to *"Any Writeup that doesn't use the player tracking data will not be scored."*

**Gate 2** is satisfied by construction: readable markdown, embedded visuals (the eight artifacts in §6) and an attached **Public Kaggle Notebook**, published before the deadline — a requirement in every recent edition of this competition.

**On the consequence of failing a gate — our reading, not the organizers' words.** The official text marks each gate `[PASS/FAIL]` and **does not state that failing a gate is automatic disqualification**. The strongest support we can cite is the general hackathon rule that a submission not meeting the Requirements may be voided or the entrant disqualified, and the rule that a non-compliant winning submission may be disqualified or required to remediate within one week. We therefore **operate as if both gates must pass** — we do not bet that a failed gate is survivable.

---

## 3. Data and sample definitions

**The released tracking file is a selection, and the host says so.** Tom Bliss, discussion 762970 (2026-12-05, verbatim): `Attempts with poor/unusable tracking data are not included in the data.` → **the 6,310 attempts are the attempts that survived the release, not the attempts that were run.** That has a direct consequence for everything in Layer A: **a year in which a drill has lower coverage may be a year in which more attempts were dropped for poor tracking, rather than a year in which the measurement protocol changed.** The two are not separable from the released files alone, and the writeup must say so rather than pick the flattering reading. §4.2 states how coverage is read in the light of this; the verdict thresholds are unchanged, because they were fixed on 2026-12-05, before any of this data existed.

**Used (Layer A / Layer A′):** `combine_tracking.csv` — **the official single file** (attempt level, 10 Hz; the draft year is read from its own `draft_year` column, never inferred from a filename; there is **no** per-year Combine file and **no** separate "merged view" file — the three files split by year are the *game*-tracking ones), `combine_results.csv` (**reference only** — see §8.1), `players.csv` (position, draft year), `player_career_successes.csv` (**Layer A′ only**, regular season only — the eight indicator names are now confirmed verbatim from the official Data page: `career_offensive_snaps`, `career_defensive_snaps`, `career_special_teams_snaps`, `career_games_active`, `career_games_started`, `ap_all_pro_1st_team`, `ap_all_pro_2nd_team`, `pro_bowl_original_ballot`; the host confirms `The successes are regular season only.`, thread 752544).
**Column counts, stated once so nobody mixes them up.** The **official** `combine_tracking.csv` has **14 columns**. The figure that circulates as "24 columns" describes an **extracted feature table**, not the official file — nailong's run log reads `event features: 6310 attempts x 24 columns`. Our pipeline runs on the official 14-column file plus an extracted feature table whose width is **fixed and stated at freeze**; any workload or runtime estimate is made on the feature table, and the official file is quoted at 14.

**Data-layout discipline — the one rule that applies to every filename and every count in this plan.** The **official Data page is the documentation; the real zip is the fact**, and the two merge only when we have the data in hand. Until then:
- **Every file name, row count and column count in this plan is quoted from the official Data page and is marked as such**; before the 12/12 freeze, each one is re-checked against the real zip, and the plan is corrected if it differs — in a change-log entry, not silently.
- **The draft year is read from the data, never from a path**: `combine_tracking.csv`'s own `draft_year` column, cross-checked against `players.csv`'s `nfl_id → draft_year`.
- **Each number carries its owner, and we never merge them into one:** **6,310** is the official **attempt** count of `combine_tracking.csv` (Data page) — **not** its row count; **6,301** is Teneti's own featurised-attempt count (his own figure, in his own post); **463,189 sample rows, of which 431,094 PLAYER and 32,095 BALL** are our own measurement of the **Combine tracking** file (the official page publishes no frame counts); **6,310 × 24** is nailong's *extracted* feature table, not the official file. Same for `6,310` in §9.4, where it appears as the official attempt count against Teneti's `6,301`.
  - **Corrected 2026-12-10:** an earlier draft of this line said the 431,094 / 32,095 frames were a measurement of the *game*-tracking files. They are not — they are the frames of the **Combine** tracking file, whose `entity_type` column is the only place the two kinds appear. The game-tracking files carry an `event` column and no `entity_type`, and their row counts (3,665,443 / 7,827,944 / 11,160,903) are sample rows of a different file. The mis-attribution was ours and is fixed here.
- **We do not publish a number we have not read ourselves.** If a figure comes from another participant's post or notebook, it is attributed to them and marked as their figure; if it comes from the Data page, it is marked as the Data page and re-checked against the zip; if we measured it, it says so.

### 3.1 The real data, downloaded and checked on 2026-12-10

**The zip is on our machine.** `kaggle competitions download -c nfl-big-data-bowl-2027` was run after Eason accepted the competition terms in the browser; the archive is `nfl-big-data-bowl-2027.zip`, 512,718,566 bytes, and it unpacks to the nine files below. Every figure in this subsection is **our own measurement of the delivered files**, produced by `nfl/src/02_profile.py` and `nfl/src/02b_reconcile_row_counts.py`, and every one of them is checked against a published figure where the Data page publishes one.

| file | rows we measured | published figure | match |
| --- | --- | --- | --- |
| `players.csv` | 510 (510 distinct `nfl_id`) | 510 rookie prospects | yes |
| `combine_results.csv` | 510 (510 distinct `nfl_id`) | 510 rookie prospects | yes |
| `player_career_successes.csv` | 510 (510 distinct `nfl_id`) | 510 rookie prospects | yes |
| `games.csv` | 1,002 (1,002 distinct `game_id`) | 1,002 games | yes |
| `combine_tracking.csv` | **463,189** sample rows | **6,310 attempts**, 14 columns | see below |
| `game_tracking_2023.csv` | 3,665,443 sample rows, 12 columns | 335.46 MB | size yes |
| `game_tracking_2024.csv` | 7,827,944 sample rows, 12 columns | 717.95 MB | size yes |
| `game_tracking_2025.csv` | 11,160,903 sample rows, 12 columns | 1.02 GB | size yes |
| `player_play.csv` | **314,197** rows, 64 columns | **$N=316,338$** records | **no — 2,141 fewer** |

- **What "6,310" actually is, settled by counting.** The tracking file holds one row per 10 Hz tracking sample, so its row count is not the published figure. The published figure is the count of **drill attempts**, and an attempt is a distinct `(event_id, nfl_id, drill_name, attempt)` group. Counting it that way gives **exactly 6,310**, and the published 14 columns match. The neighbouring groupings are: `(nfl_id, drill_name, attempt)` → **6,301**, `(nfl_id, drill_name)` → **4,986**, `nfl_id` → 510, and `event_id` on its own → **6,310**, which is the same number as the attempts, so a single `event_id` already identifies one attempt. **Corrected 2026-12-13:** this line previously said 2,483 for `(nfl_id, drill_name)`. That number was the distinct `event_id` count of the **first 200,000 rows** — a figure the profiling report prints for a sample — copied into the wrong place. Recomputed over the whole file, `(nfl_id, drill_name)` is 4,986; the row-count reconciliation report has said 4,986 all along. The error was in this line only, and it was caught by the evidence audit after the freeze, not by the counting that produced the number. **The official 6,310 and Teneti's 6,301 differ by nine attempts**, and the difference is real: nine `(nfl_id, drill_name, attempt)` triples occur at two different `event_id`s. Every attempt key in our pipeline therefore carries `event_id`, or it will silently collapse those nine.
- **The Data Explorer's column total reconciles exactly.** The Data page shows "158 columns" for the dataset. Our counts — 10 + 18 + 14 + (12 × 3) + 7 + 64 + 9 = **158**. All nine file sizes match the published sizes to the byte.
- **`entity_type` splits the Combine tracking file into PLAYER and BALL rows: 431,094 + 32,095 = 463,189.** The game-tracking files have no `entity_type`; they carry an `event` column instead.
- **The catalogue and the delivered file disagree on `player_play.csv`.** The Data page catalog says $N=316,338$ player-play records; the file we received has **314,197**. It covers **497 of the 510 players** and **1,001 of the 1,002 games**. We report the delivered file's count and never the catalogue's, because a judge who downloads the competition gets the same 314,197 rows we did.
- **The three draft cohorts are completely disjoint.** No athlete appears in two draft years: 160 athletes were drafted in 2023, 177 in 2024 and 173 in 2025, and the three sets do not intersect at all. This is a structural fact of the data, not a modelling choice, and it has one consequence that reached all the way into the statistics: **a paired cross-year correlation of an athlete-level metric is not defined**, because no athlete has a metric in two years. The plan's rank criterion was therefore rewritten before the freeze (§4.3, §4.9 D9, §5.2): a paired Spearman ρ became a rank-biserial correlation between the two disjoint cohorts. The same fact explains the shape of the analysis: `drill_type` has only nine values — three timed drills and six position-specific skill-drill families — so most drills have **one** position class, and a rule that required two classes per year pair would have silenced most of the data.
- **The 13 athletes with no on-field record are now named from the data** (Layer A′ denominator, §3 cohort): Leonard Taylor (TE, 2023), Ikenna Enechukwu (OLB, 2023), Lideatrick Griffin (WR, 2024), Trajan Jeffcoat (DE, 2024), Caleb Ransaw (FS, 2025), David Walker (OLB, 2025), Zah Frazier (CB, 2025), Gavin Bartholomew (TE, 2025), Robert Longerbeam (CB, 2025), John Williams (G, 2025), Jake Briningstool (TE, 2025), Jalin Conyers (TE, 2025), Malik Verdon (ILB, 2025). These are the same 13 the host described in thread 747108, now enumerated from the delivered file rather than counted.
- **Independent agreement with a third-party measurement.** A questioner on the forum measured the same delivered file and reported 463,189 rows, 6,310 attempts, 551 attempts containing BALL frames (only in `SKILL_DRILLS_WR` and `SKILL_DRILLS_TE`), 54 players with any ball tracking, 314,197 `player_play` rows, 497 of 510 players, 1,001 of 1,002 games, and 1,383 rows where `lined_up_position` is the literal string `"NA"`. **Every one of our own measurements above matches theirs.** That is a cross-check by two independent reads of the same artefact, and it is the reason we now treat the 6,310 / 463,189 pair as settled rather than as a reading to be re-litigated.
- **Two strings that a naive parser eats, both confirmed in the delivered file:** `lined_up_position` uses the literal string `"NA"` for not-applicable in **1,383 rows** of `player_play.csv`, and the tracking file's BALL rows carry the *player's* `nfl_id` (per the Data page: `For ball, it represents the nfl_id for player in given event_id`), so a ball frame is not separable by `nfl_id` alone.
- **One methodological consequence, stated here so it is not discovered late:** the 551 attempts that contain BALL frames have a duration that spans player frames *and* ball frames. The three timed drills we compare against the official stopwatch (**forty**, **three_cone**, **short_shuttle**) contain no BALL frames at all, so the stopwatch comparison in §8 is unaffected; any duration computed on the route and skill drills of the other 53 drill names has to declare whether it is a player-span or a combined-span.

**Declared but not used in the primary analysis:** `game_tracking_2023.csv` / `game_tracking_2024.csv` / `game_tracking_2025.csv` (**the official per-year files — these three, not any Combine file, are split by year**), `player_play.csv`, `games.csv` — **except as the outcome side of Layer A′** (§2.4), where the in-game top speed series is read from the game-tracking files and used only as an outcome, never as a predictor. *They are excluded because RQ-A is a measurement question; pulling game-tracking kinematics in would place this project inside the reserved territory of §4.7 and of **radozaprazny's own** pre-registration items (a) and (e).*
**Unit of analysis:** attempt → athlete (per drill per year) → position class (per drill per year). No statistic is computed across drills with different definitions.

**Cohort — two denominators, both named, and the reason for the difference.** The competition data holds **510** prospects across the three drafts. **Layer A uses all 510**: it audits whether the *measurement protocol* was the same across drafts, so every athlete's measurements count and no game-side data is involved. **Layer A′ uses the 497 who have on-field plays**, because the other 13 have no game-side outcome to link to. The host states why, thread 747108 (verbatim):

> `With respect to players without an in-game record, the 13 players who do not have in-game record did not ever make it to the field. You could use this information to as part of your analysis (i.e. perhaps their combine performance led to them never receiving the opportunity) or focus on those who do have on field plays`

→ **Both cohort choices are officially legitimate**, and the host explicitly allows using the information either way. We take one per layer and **say which in the writeup**, because "which population is this measured over?" is the first question a judge asks. **The 13 are named, not silently dropped:** they are excluded from the Layer A′ linkage because they never took the field, and they remain **fully inside Layer A's measurement audit** — their combine measurements are in the comparability verdicts like everyone else's. The host's parenthetical (that their combine performance may have led to never receiving the opportunity) is **a selection question we do not answer**: Layer A′ estimates no link and predicts no outcome, and the selection question sits outside our estimand (§1).
**Position classes are declared, not assumed — and FBs are grouped by their Combine position.** The host, thread 750096: `FBs will typically attend the combine as an RB or TE. There is no specific matching as it depends on the specific player.` → **we group every athlete by `combine_results.csv`'s `combine_position`, and never by `players.csv`'s `nfl_position`** (the two disagree for FBs, and for others the mapping is not guaranteed either). Each cell therefore reports the class rule it used, and the grouping rule is part of the frozen `drills.lock.json`, so a reader can reproduce it.
**Drill list.** Fixed at freeze from the distinct `drill_type` values present in the data after the §4.1 window rule; written to `plan/drills.lock.json` and hashed.

**Governing definitions (host answers; thread numbers as locators):**
- **751371** **[V: body read verbatim 2026-12-05 — `nfl-host-verbatim.md` §1]** — tracking frames cover a drill start-to-finish; the Combine coordinate system is the same as the game tracking system; **the official stopwatch value cannot be matched to a specific attempt** (the stopwatch is the athlete's best attempt); Combine drill coordinates sometimes fall outside x∈[0,120], y∈[0,53.33]; the forty-yard drill runs roughly x=10→x=50 with no official timestamps.
- **752669** **[V: body read verbatim 2026-12-05 — `nfl-host-verbatim.md` §2]** — the two coordinate systems coincide; route drills have no exact geometric definition but may be assumed consistent across years; the sensor may be assumed unchanged.
- **757318** **[V: body read verbatim 2026-12-05 — `nfl-host-verbatim.md` §3]** — the host's reply gives the drill's formal definition, verbatim: start = `the participant's X-coordinate passes X = 30 and their speed (s) exceeds 0.8`; back-pedal = `the first 20 yards of the drill, with a maximum value of X = 50`; left speed turn = `the first 1.5 seconds after the participant's Y-coordinate exceeds 24.5`; right 45° break = `the first 1.5 seconds after the participant's Y-coordinate dips below 29.5`; and the host's own sentence: `While most drills are consistent across attempts, back pedal and transition 45 reaction is uniquely different by attempt.` **The host never gave a duration figure for any year and never stated why the 2024 records are shorter.** The median durations quoted in that thread (2023 11.5 s / 2024 5.9 s / 2025 10.0 s, n=239) are **the questioner's own measurements (Billault, a participant), not the host's** — see §8.2.
- **761103** **[V: body read verbatim 2026-12-05 — `nfl-host-verbatim.md` §4]** — `a` is a magnitude and is never negative; signed acceleration must be derived from x/y differencing; `a` is device-measured, not computed from speed differences.
- **752544** **[V: body read verbatim 2026-12-05 — `nfl-host-verbatim.md` §5]** — `game_tracking` contains only draftees with Combine tracking who were selected in the 2023–25 drafts (<22 players per play); `separation_at_pass_forward` is computed over all defenders before filtering; `career_successes` is regular season only. **Combine BALL data:** the host's words are `The ball data included is due to data availability.` — the host did **not** say "2025 only"; that reading is the questioner's observation plus a fact about the data, and we do not repeat it as an official statement.

**Locator discipline — CLOSED on 2026-12-05.** The thread bodies are client-rendered and cannot be read with `curl` (a 5.9 KB shell), so they were read from the rendered page and recorded verbatim in `competitions/nfl-host-verbatim.md` (now 1,080 lines, 18 threads). Thread *numbers* and titles were verified directly (756623: *"Pre-registration hash (SHA-256): Indy to Sunday, same kinematic quantity measured on Combine and game tracking"*; 757318: *"Clarification requested: 2024 Combine DB drill tracking duration and movement-phase alignment"*). **The wording in §3, §4.1, §8.2 and §8.2b is now quoted, not transcribed**, and every quote names the thread it came from. Nothing in this plan is quoted from memory any more.

**Sample sizes.** Per drill×year cell: n_attempts, n_athletes, n_positions, and **coverage** = athletes with ≥1 valid attempt / athletes in `players.csv` for that draft year.
**Exclusions.** An attempt is dropped (and counted) if it has < 5 usable frames after the §4.1 window rule, violates the host's phase definition for its drill, or has non-finite coordinates. Every drop is logged with a reason; the log is published in the appendix.

---

## 4. Methods

### 4.1 Attempt-window alignment (per host 757318, applied per drill)
Each drill gets a start rule, an end rule and a phase definition. The back-pedal & transition drill uses the host's definition verbatim. Drills without an official definition get a **pre-registered, publicly stated window rule** (motion threshold + heading-stability rule) applied identically to all three years, and the rule is part of the hashed plan. **Windows are never tuned per year.**

**The host writes these protocols out for only a limited number of drills, and says so.** Thread 751165 (Alvaro Mendizabal, asking for the OL pass-rush-drop protocol; Tom Bliss answering): `Unfortunately not -- this sort of information is written out for a limited number of drills.` → **whether a drill has an official written protocol is itself a graded property**, not our housekeeping: a drill the host documented has a shared geometric definition, a drill the host did not document rests on **our** window rule, and that difference is one of the yellow conditions in §5.2. This is an official sentence supporting our grading, not our own authority claim.

**The host's definition, verbatim (thread 757318, read 2026-12-05 — `nfl-host-verbatim.md` §3).** The host's reply also carries the sentence that backs Layer A's premise:

> `While most drills are consistent across attempts, back pedal and transition 45 reaction is uniquely different by attempt.`
>
> `The start of the drill is identified when the participant's X-coordinate passes X = 30 and their speed (s) exceeds 0.8.`
>
> `The back pedal section of the drill is defined as the first 20 yards of the drill, with a maximum value of X = 50.`
>
> `For the left speed turn attempt, the player's turn section of the drill is determined as the first 1.5 seconds after the participant's Y-coordinate exceeds 24.5.`
>
> `For the right 45 degree break attempt, the player's break section is determined as the first 1.5 seconds after the participant's Y-coordinate dips below 29.5.`

**What this gives us, and what it does not.** It gives us **phase boundaries**, and the official statement that *this one drill* differs attempt to attempt — which is stronger backing for Layer A's audit than any assertion of ours. It gives us **no duration figure for any year**: the host did not say how long the 2024 records were, and did not say why they are shorter (§8.2). Every duration number we use is therefore labelled by its author.

### 4.2 Coverage and duration profile ("is it even there")
Per drill×year: coverage ratio, attempt count, athlete count, duration distribution (median, IQR, p05/p95), share of athletes with a single attempt. This layer catches the 2024 back-pedal truncation (§8.2).

**How coverage has to be read, now that the release is known to be a selection.** The host states that attempts with poor or unusable tracking data are not included (§3). So **coverage measures the share of *released* attempts, not the share of attempts that were run.** A drill whose coverage falls in one year has at least two candidate explanations, and the released files cannot separate them: (i) the measurement protocol for that drill changed in that year, or (ii) more of that drill's attempts were dropped for tracking quality in that year. **We report the number and we state both readings; we do not pick the one that flatters the result.** The consequence for the verdict rules is stated in §5.2 and it is deliberately a restriction, not a relaxation: a coverage-based flag now has to survive the alternative explanation before it is reported as a protocol difference, and the writeup carries the alternative explanation next to the number.

### 4.3 Within-position invariance tests ("is it the same quantity")
- **Class-mean shift:** per position class, year-vs-year difference in class mean, in pooled-SD units.
- **Class-SD ratio:** variance ratio per position class (Brown–Forsythe / Levene), log-scaled.
- **Rank separation:** within-position rank-biserial correlation between year pairs on the athlete-level metric, with a normal-approximation p value. **This is not a paired rank correlation, and it cannot be.** The three draft cohorts are disjoint — no athlete was measured in two drafts (§3.1) — so there is no athlete with a metric in both years of a pair, and a paired Spearman ρ between two cohorts is undefined. The rank-biserial correlation is the non-parametric replacement: pool the two cohorts inside the position class, rank them together, and measure how far the second cohort sits from the first in that pooled ranking. Zero means the two cohorts are exchangeable in rank.
- **Minimum cells:** a position class with n < 10 athletes in either year is reported but excluded from the pass/fail rule.
- **Controlled replication (secondary, pre-declared).** The same four statistics are re-run **with body size and sub-position controlled** — weight and height entered as covariates, sub-position (e.g. OT/OL, S/C, DB/CB) treated as its own stratum wherever the cell allows it. **These controls are already frozen by someone else as standard practice, not our invention:** Onyebu's pre-registrations **759436(a)** and **759441(a)** register body-size and sub-position controls, with decision thresholds fixed in advance. We absorb the method, cite it by thread number, and **credit him in the writeup** (§9.1.5) — a writeup that silently used another's registered method would be the kind of borrowing this project criticises in others. The reason is defensive and explicit: without a size control, a cross-year shift could be nothing but a change in the bodies being measured, which would make our red/yellow verdicts an artefact of body composition rather than of the measurement protocol. **The primary verdict remains the uncontrolled test** (§5.2); the controlled test is a **secondary** condition whose agreement with the primary is reported. If the drift disappears under control, that is a finding we publish, not a null we hide.
- **Why adopting their controls is not a collision.** We adopt the controls **to isolate the measurement protocol, not to predict anything**: the registered object in Onyebu 759436(a) is a Combine-to-game *link* estimated under size control; our object is a cross-draft *measurement verdict*. Adopting a control is not taking over the quantity that control was designed for, and our controls are applied to invariance diagnostics — coverage, recorded window, distribution drift — never to a link estimate. The controls are cited to him; the quantity is ours.

### 4.4 Bootstrap CIs and hierarchical shrinkage
Non-parametric, **stratified by position class**, 2,000 resamples, percentile intervals, seed fixed in the plan file; for variance ratios and Spearman ρ the resample is **clustered by athlete**, so multiple attempts of one athlete do not inflate precision. Cell-level estimates are reported raw **and** partial-pooled (empirical Bayes) toward the position-class mean, with the pooling weight from the between-cell variance; where between-cell variance collapses to zero, the cell is reported as "complete pooling" and flagged. With three drafts and small per-cell n, raw cell estimates otherwise look like findings when they are noise.

### 4.5 Layer A′ — minimum game-side linkage (H4)
Two pre-declared pieces, computed exactly as §2.4 specifies. **A′-1** — the measurement-side rank-inversion cost of a flagged drill. **A′-2** — the within-position-class Spearman association between each green drill's athlete-level measurement and the athlete's **regular-season in-game top speed**, with bootstrap intervals, reported whatever the outcome. A′-2 exists to satisfy Gate 1's explicit-linkage requirement and is a **descriptive association**, never a model: no prediction, no out-of-sample R², no scouting score. It uses game tracking **only** as the outcome side, opened in one module (`layer_a_prime.py`), and it computes no translation coefficient, no reliability ceiling, and no stopwatch increment. When nothing is significant, A′-2 is still reported, with the effect size, its interval, and the smallest detectable effect.

### 4.6 Leave-one-draft-year-out (LODO)
Used **only** for H3 (is the green-drill ranking stable without one year?) and H2 (is a flagged drill's cross-year coefficient actually suppressed?). **LODO is never used to claim out-of-sample predictive performance of Combine traits.**

### 4.7 RESERVED — quantities this plan will not estimate
> **RESERVED (not estimated in this project):** attempt-to-attempt reliability; split-half reliability; reliability ceiling; the increment of Combine-tracking kinematics over the official stopwatch values; the Combine-to-game translation coefficient; the number of snaps required for Combine-grade reliability; draft-market response. These are reserved to the pre-registrations of radozaprazny (frozen 2026-11-06T21:57:33Z and 2026-11-08T07:40:03Z, SHA-256 public) and Chidera Onyebu (frozen 2026-11-15T16:27:42Z, SHA-256 public).

Rationale: these are precisely the quantities those freezes claim; estimating them — even with a different estimator — produces a diffable overlap on a public hash. A reviewer's first move is to diff plans, and a plan that avoids the reserved quantities is easier to certify as distinct than one that argues about them.

### 4.8 Our reliability analogue (what we use *instead* of the reserved estimators)
Cross-year comparability needs a notion of measurement stability that is **not** attempt-to-attempt reliability. We use:
- **Athlete-level aggregation stability:** the spread of a player's per-attempt median, reported as a *descriptive* quantity (a fraction of the between-athlete spread), explicitly labelled descriptive, not a reliability coefficient.
- **Rank-year agreement (§4.3)** and **coverage (§4.2)** as the invariance evidence.
- **H2's consequence test** as behavioural evidence that a flag matters.
This is a different construct (cross-year comparability) from the reserved one (within-measurement reliability), and it is the one the question needs.

### 4.9 Layer A operational definitions — the exact wording the code must implement

Everything above states what is measured; this states **how it is measured, in code terms**. These definitions were written **before any Layer A result was computed** (the real data arrived 2026-12-10; the exploratory checks that precede them are §10 phase ① diagnostics, and this subsection was written after those diagnostics but **before** the Layer A estimator ran on real identities). They are hashed with the rest of the plan.

**D1 — Cell.** A cell is one `(drill_name, draft_year)` pair. `drill_name` is the file's own `drill_name` column, unmodified. `draft_year` is the file's own `draft_year` column, never inferred from a path.

**D2 — Attempt.** An attempt is a distinct `(event_id, nfl_id, drill_name, attempt)` group of rows. This is the definition that reproduces the published 6,310 (§3.1). **The attempt key carries `event_id`; without it, nine attempts collapse and the count silently becomes 6,301.**

> **Why the key carries `event_id` — and a limit on what we claim about it.** A participant asked on the forum (discussion 762970, Kaushik Srinivasan, 2026-12-30) whether every tracked attempt is in the release, and observed two things: most position drills hold one `event_id` per prospect while a few (the gauntlet, for example) usually hold two; and that the `attempt` index restarts at 1 within each drill in the 2023 and 2024 rows but counts up through the prospect's whole position workout in the 2025 rows. **That is the participant's observation [B]; the host answered only the selection question and did not confirm the numbering.** Our own measurement agrees with the first half of it in exactly the way D2 needs: dropping `event_id` from the key merges nine `(nfl_id, drill_name, attempt)` triples, which is what a second `event_id` for the same prospect would produce. We therefore carry `event_id`, and we do **not** claim that the `attempt` index has a single consistent meaning across the three drafts — the Layer A statistics are computed within a drill and a year, so an index that is scoped differently per year does not mix across years, and the writeup says so.

**D3 — Attempt duration.** For an attempt, the duration is `max(time) − min(time)` over its rows, with `time` parsed from the ISO-8601 string. It is a **span of the attempt's frames**, not the clock time of the drill as a whole.

**D4 — Ball frames.** A row whose `entity_type` is `BALL` belongs to the attempt of the player whose `nfl_id` it carries (per the Data page: `For ball, it represents the nfl_id for player in given event_id`). **551 attempts contain BALL frames.** Those attempts' durations are therefore a **combined player-and-ball span**. The code computes each attempt's duration **twice** — once over all its rows, once over its `PLAYER` rows only — and reports both, so that a reader can see the difference instead of having to trust a choice. The **three timed drills (forty, three_cone, short_shuttle) contain no BALL frames**, so for those two durations are identical and the stopwatch comparison in §8.1 is unaffected.

**D5 — Athlete-level metric.** For an athlete `a`, a drill `d` and a year `y`: `m(a, d, y) = median` of the athlete's attempt durations in that cell, where the duration used is the **player-only** duration (D4). With one attempt, `m` is that attempt's duration. `m` is the unit that crosses from attempt to athlete to position class; **every statistic in D6–D9 is computed on `m`**, never on raw attempt durations, except `duration_median`/`duration_iqr`, which are computed on attempt durations and labelled as such.

**D6 — Counts per cell.** `n_attempts` = attempts in the cell. `n_athletes` = athletes with ≥1 attempt in the cell. `attempts_per_athlete` = `n_attempts / n_athletes`. `n_positions` = number of position classes with ≥1 athlete in the cell.

**D7 — Position class.** The position class is the `combine_position` of `combine_results.csv` — the group the prospect was grouped with at the Combine (five values in the delivered file: DB, DL, OL, TE, WR). `players.csv` carries `nfl_position` with 17 finer values; **that is a different variable and is not the stratum.** Sub-position (§4.3's controlled replication) is derived from `nfl_position` and is only used in the secondary controlled test.

**D8 — Coverage.** `coverage(d, y) = |{athletes with ≥1 attempt of drill d in year y}| / |{athletes eligible for drill d in year y}|`, where **eligible** = athletes of **that draft year** whose `combine_position` belongs to `P(d)`, and `P(d)` = the set of position classes among the participants of drill `d` in **any** year. `P(d)` is a property of the drill and does not change with the year; the numerator and the denominator both count that year's athletes. The three years' coverage values are therefore comparable to each other, which is what §5.2's 50% and 80% rules require.

**D9 — The three invariance statistics.** For a position class `p` and a year pair `(y1, y2)`, over the athlete-level metric `m`:
- **class_mean_shift_sd** = `(mean(m | p, y2) − mean(m | p, y1)) / pooled_SD`, where `pooled_SD = sqrt((var(m | p, y1) + var(m | p, y2)) / 2)`. The table column is the **maximum |shift| across position classes**; the verdict rules additionally count **how many** classes exceed a threshold.
- **variance_ratio_log** = `log(var(m | p, y2) / var(m | p, y1))`. The table column is the **maximum |log VR| across position classes**.
- **rank_separation_r** = the **maximum |value|** of the within-position-class **rank-biserial correlation** between the two cohorts, over the classes and year pairs present. Inside a class and a year pair, the two cohorts' `m` values are pooled, ranked together (ties take the average rank), and `rank_separation_r = 2U / (n1·n2) − 1`, where `U` is the Mann–Whitney count of the second cohort's athletes that outrank the first cohort's. It runs from −1 to +1, and zero means the two cohorts are exchangeable in rank. Its p value is the Mann–Whitney normal approximation with a continuity correction. **A paired rank correlation is not used and could not be:** the three draft cohorts are disjoint (§3.1), so no athlete has a metric in both years of a pair. A class with fewer than 2 athletes in either year contributes no value and is excluded.
- Year pairs are the three unordered pairs of 2023, 2024 and 2025. Every statistic is reported for **each** pair; the table column carries the worst case across pairs (the largest |shift|, the largest |log VR|, the largest |rank separation|).
- **Minimum cell rule (§4.3):** a position class with fewer than **10 athletes in either year** of the pair is reported but excluded from the pass/fail rules. The exclusion is printed on the face of the table.

**D10 — Intervals.** All intervals are **2,000-resample percentile bootstrap**, **stratified by position class** and **clustered by athlete** (one athlete's attempts move together, so a single athlete cannot inflate precision). The seed is fixed in `plan/thresholds.json` and recorded here at freeze. **Holm–Bonferroni** is applied across the drill×metric family to the **three** inferential rules — the class-mean shift, the log variance ratio and the rank separation — and **not** to the coverage and truncation rules, which are data-integrity checks (§5.2). The family has three members because the rank criterion needs a significance test of its own: a paired correlation would have carried a threshold on its own scale, but a rank-biserial correlation between two **disjoint** cohorts has to be read against a p value, so it joins the family the other two are in.

**D11 — Truncation.** For drill `d` and year `y`, truncation is checked by (a) that year's **p95** attempt duration against the other two years' p95 — truncation when `p95(y) < 0.75 × median(p95 of the other two years)` — and (b) a **change-point scan** over the duration distribution for a hard ceiling: the largest gap between consecutive ordered durations, expressed as a fraction of the range, flagged when it exceeds 0.15 of the range and the point above it holds ≥ 5% of the cell's attempts.

**D12 — Detection floor.** Before the freeze, the **minimum detectable shift** for the class-mean test at 80% power is computed from the observed per-cell variances and the observed `n` per cell, and reported. If the floor exceeds 0.30 SD for most cells, the writeup says the rules are "not powered to detect shifts smaller than X" — the disclosure Teneti's published "detection power ≈ 0.21 SD" models.

**D13 — What is never computed.** No translation coefficient, no reliability ceiling, no stopwatch increment, no attempt-to-attempt or split-half reliability, no draft-market response (§4.7). The Layer A estimator has **no code path** that produces them, and the test suite asserts their absence.

**D14 — Null handling.** A cell with fewer than 2 athletes, a year pair with **no** position class with data, or a statistic whose sample is empty is reported as `n/a` with the reason. **No cell is silently dropped, and no statistic is imputed.**

> **Corrected before the freeze, 2026-12-10.** This originally said a year pair with fewer than **2** position classes was `n/a`. That was wrong, and it was wrong in a way that would have silenced most of the analysis: the skill drills are position-specific, so their year pairs contain **one** position class, and the original wording would have turned every invariance statistic of every skill drill into `n/a`. The requirement of two classes belongs to the **RED rule (c)** — the class-mean shift has to persist in at least two position classes to be red — and to nowhere else. A pair with one class is computed normally.

---

## 5. Pre-registered statistics and decision rules

### 5.1 The comparability table (core artifact)
One row per drill×year cell, one verdict per drill: `n_attempts`, `n_athletes`, `n_positions`, `coverage`, `duration_median`, `duration_iqr`, `class_mean_shift_sd`, `variance_ratio_log`, `rank_separation_r`, `attempts_per_athlete`, `verdict`. **Two tables, not one:** a per-cell table with one row per (drill, draft_year) holding the counts, the coverage and the duration distribution, and a per-drill table holding the three invariance statistics and the verdict.

**The cohort is printed on the face of the table and in the writeup, never left implicit.** Layer A's cells are over **all 510 prospects** (it measures the measurement, not the outcome); Layer A′'s linkage is over the **497 with on-field plays**; the **13 who never made it to the field** are excluded from the linkage only, and the reason is the host's own (747108, §3). `n_athletes` in each cell therefore counts the cohort of that layer, and the writeup states both denominators in the methods paragraph.

### 5.2 Verdict rules (fixed at freeze)
- **RED** if any of: coverage in a year < 50% of the median coverage across the other two years; **or** the attempt-duration distribution for that drill in that year is **truncated at the upper end** — operationalised as that year's p95 duration < 0.75 × the other years' p95, or a hard ceiling in the duration distribution (verified by a change-point scan); **or** |class_mean_shift_sd| ≥ 0.30 **and** the 95% bootstrap CI excludes 0 **and** the shift persists in at least two position classes; **or** the drill is one of the two the host names as **not repetition-consistent** — `back pedal and transition 45 reaction` (757318: `uniquely different by attempt`) and `pass rush drop` (751165: `The pass rush drop drill is done two times, one from right and one from left. This difference between repetitions is unique (almost every other drill's repetitions are the same).`) — because a same-named repetition is not necessarily the same task (§8.2b).
- **YELLOW** if any of: |class_mean_shift_sd| ≥ 0.15 with CI excluding 0; |log(variance ratio)| ≥ 0.20 with CI excluding 0; **|rank_separation_r| ≥ 0.10 with the Holm-corrected p value rejecting**; coverage in that year < 80% of the median of the other two years; more than 40% of that year's athletes contribute a single attempt; **or the drill has no official written protocol** (the host documents only a limited number of drills — 751165), so its window rule is ours rather than theirs.
  - **Why 0.10, and not a number picked out of the air.** For two equally sized normal cohorts whose means differ by δ standard deviations, the rank-biserial correlation is `2Φ(δ/√2) − 1`. Inverting: **δ = 0.15 SD gives r ≈ 0.085**, and **δ = 0.30 SD gives r ≈ 0.168**. The bar of 0.10 therefore sits at roughly a **0.18 standard deviation** separation — deliberately between the 0.15 and 0.30 standard deviation bars of the two other rules, so that the three inferential rules are on one scale rather than three unrelated ones. The rule still needs the significance test, so a large separation in a small cell does not fire on effect size alone.
- **GREEN** otherwise. More severe verdict wins (red > yellow > green); red in any year ⇒ red overall; yellow in any year ⇒ yellow overall.
- **Multiple comparisons:** the **three** inferential rules (class-mean shift, log variance ratio, rank separation) are evaluated with **Holm–Bonferroni across the drill×metric family**. The coverage and truncation rules are **not** multiplicity-corrected because they are data-integrity checks, not inferential tests — stated as such.
- **A reporting requirement on the coverage flag, not a new threshold.** The host states that attempts with poor or unusable tracking data are not in the release (§3), so a coverage difference has two candidate readings: a protocol change, or more attempts dropped for tracking quality. **The threshold stays at 50% and 80% exactly as they were fixed on 2026-12-05** — they are not moved now that the data has been seen, which is the one thing §7.1 item 8 forbids. What is added is that **a coverage-based flag must be reported next to the alternative explanation**, and the writeup says which reading the evidence supports. The flag itself is unchanged.

### 5.3 Detection floor
Before the freeze, compute by simulation from the observed per-cell variances the **minimum detectable shift** for the class-mean test at 80% power with observed n per cell. If the floor exceeds 0.30 SD for most cells, the writeup says so and the rules are reported as "not powered to detect shifts smaller than X". *(Teneti's published "detection power ≈ 0.21 SD" is the right model for this disclosure.)*

### 5.4 H2 rule
Cross-year model per drill: `metric ~ year + position class + other-green-drill-metrics`, with an interaction between year and the drill's non-comparability flag. A flagged drill has a "suppressed cross-year coefficient" if the interaction's 95% CI excludes 0 and |Δ| ≥ 0.10 SD.

### 5.5 H3 rule
LODO folds: hold out one year, re-estimate the green-drill information values on the remaining two years, re-rank; Spearman ρ(full-sample ranking, LODO ranking) per fold. Stable iff every fold ≥ 0.6.

### 5.6 Layer B — information value and cost (conditional)
- **Baseline to beat:** the **official stopwatch battery** (`forty`, `ten_yd_split`, `three_cone`, `short_shuttle`, `vertical`, `broad`, `weight`, …) — the measurements a club already has for free. It enters as the **reference predictor set and as a labelled reference column**.
- **Dependent variable (measurement side, never game performance):** the athlete-level **measurement profile** built from the green tracking drills. The statistic is the **leave-one-drill-out (LODO) marginal contribution**: drop drill *d* from the green set and measure how much cross-validated R² of the profile reconstruction falls — i.e. how much *unique* information *d* carries that the others and the stopwatch baseline do not.
- **Explicit exclusion that keeps this off item (d):** we never compute, for the forty-yard dash, how much tracking adds beyond the official stopwatch value; and we never estimate an increment of tracking kinematics over the stopwatch. We only ask which drill is *redundant* with the rest of the battery — a redundancy question, not an increment-over-the-stopwatch question.
- **Cost (three parts, reported separately, never merged into one number):** (i) coverage per athlete; (ii) attempts per athlete (capture-burden proxy); (iii) **reporting-effort proxy** = the number of distinct derived metrics we had to define for that drill — a transparent proxy for "how hard is this to explain to a scout".
- **Output:** a ranked table with information value (bootstrap CI), the three cost columns, and the LODO stability flag per row.
- **Feature-set exclusion:** `top speed`, `1-second burst`, `peak braking` are excluded by name (the three quantities radozaprazny's pre-registration names).

### 5.7 Layer A′ rules (H4)
- **A′-1:** drill = first flagged drill in the frozen drill order; statistic = count and list of rank inversions between the "unaffected green drills only" and "flagged drill included" rankings; reported with the outcome-metric distribution of the inverted athletes. **No p-value, no coefficient, no effect size.**
- **A′-2:** for each green drill and each draft year, the within-position-class Spearman ρ between the drill's athlete-level measurement and the athlete's regular-season in-game top speed (95th percentile, regular-season plays only), with a 2,000-resample stratified bootstrap CI and the athlete count. **Reported whatever the outcome.**
- **Reporting floor:** whenever A′-2 is reported, the writeup must also state the **minimum detectable effect** at the realised n (computed from the observed null distribution), so that "not significant" is never reported without "we could not have detected smaller than X".**

---

## 6. Pre-registered figure and table list

### 6.1 What goes in the writeup body, and what goes in its appendix

**Official, verbatim, thread 746425 (2026-10-07):** `Yes — the limits apply to the writeup only (not including any sort of appendix in the writeup itself)` → **the appendix is outside the 2,000-word limit and outside the <10 tables/figures count.** That lets us put the method where a judge can check it without spending the body budget on it.

| Writeup **body** (counts toward ≤2,000 words and <10 tables/figures) | Writeup **appendix** (does not count) |
|---|---|
| The problem in three sentences; the estimand and the two hypotheses; the **cohort denominators** (510 for Layer A, 497 for Layer A′, and the 13 who never made it to the field); the **verdict table** (one row per drill) and the **protocol checklist** — the three things a judge acts on | Method details and every per-cell table; the exclusion log; the drill lock file and the window rules; **host verbatim quotes** (threads 757318, 751165, 750096, 746425, 759621); the 13-row claim-versus-evidence table (§17); the leakage self-check output; the cross-machine reproduction difference list; the detection-floor simulations; the full CHANGELOG |
| 8 artifacts (2 tables + 6 figures) | unlimited tables and code listings |

**What this changes for us:** the body stays short enough to be read in one sitting, and the appendix carries everything needed to re-check us. We do **not** use the appendix to smuggle extra results — the body states every conclusion the appendix supports.

**Official Submission Requirements, verbatim** (https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview/evaluation): `Submissions should contain no more than 2,000 words and fewer than 10 tables or figures. Submissions over these limits may be subject to penalty.` and `most code should be placed in an Appendix or linked notebook` — which is exactly the shape our §11 release scheme produces (code and rebuild steps live in the repository; the writeup stays under the limits).

| # | Artifact | Type | Purpose |
|---|---|---|---|
| 1 | Comparability verdict table (drill × year) | Table | The core deliverable |
| 2 | Coverage heatmap (drill × year) | Figure | "Is it even there" |
| 3 | Attempt-duration distributions by drill×year | Figure | Truncation evidence (2024 back-pedal) |
| 4 | Class-mean shift forest plot (SD units) | Figure | Invariance evidence |
| 5 | Cross-year rank-agreement matrix | Figure | Where quantities agree |
| 6 | H2 consequence test (flagged vs green) | Figure | Proves the flags matter |
| 7 | Green-drill information/cost ranking (with LODO stability) | Figure | The decision artifact |
| 8 | Standardised protocol checklist | Table | The actionable output |

**8 artifacts committed (2 tables + 6 figures).** Slot 9 is reserved for one case study. The appendix (exempt from the count) carries per-cell tables, the exclusion log, the detection-floor simulations, the Layer A′ illustration, and the full host-quote appendix.

---

## 7. What counts as a violation, and what does not

### 7.1 Violations (invalidate the freeze; must be disclosed)
*Leakage is treated as a violation of the highest order — see §8.3.3.*
1. Changing a primary statistic, a §5.2 threshold, or the drill list after the freeze.
2. Adding, removing or re-wording a hypothesis after the freeze — including softening H1-null after seeing results.
3. Reporting a drill as "flagged" on grounds other than the §5.2 rule.
4. Changing the §4.1 attempt-window rules for one year only.
5. Replacing a null with a positive finding by re-scoping: dropping a drill because it complicates the story, or re-running a drill with a different window after seeing its verdict.
6. Introducing any quantity in §4.7 RESERVED, or any game-performance outcome, into the primary analysis.
7. Excluding an outlier attempt or an athlete without a pre-registered rule.
8. Changing the verdict thresholds after verdicts are computed, or downgrading a red/yellow verdict to green without a pre-registered rule.
9. **Running the analysis on real athlete identities before the plan and hashes are public** (see §10).
10. Substituting a different drill or outcome metric in Layer A′ than the one pre-declared at freeze.

### 7.2 Allowed (must be logged in `CHANGELOG.md` and reported in the writeup appendix)
1. **Bug fixes** that change no statistic, threshold, window or exclusion rule.
2. **Engineering changes** (vectorisation, parallelism, caching) leaving results identical to a stated tolerance.
3. **Additional descriptive outputs** in the appendix not referenced by any hypothesis.
4. **Detection-floor / power analysis** (declared in §5.3).
5. **Dependency or environment updates** with a documented version bump and identical verdicts on re-run.
6. **Numerical precision / platform differences** handled by the §11 reproduction protocol.
7. **Additional external public data used strictly descriptively**, never inside a hypothesis.
8. **Re-issuing the frozen plan with prose corrections** — a new hash is posted and both are kept.

### 7.3 Disclosure discipline
Every change is recorded with timestamp, file, diff, reason and a violation flag. A violation is stated in Limitations, and the affected hypothesis is reported as "not testable under the frozen plan" — **not** re-run and reported as if pre-registered.

---

## 8. Known measurement traps, and the leakage self-check

### 8.1 The official stopwatch cannot be aligned to an attempt
**The trap (751371 [V/B]):** the official stopwatch value is the athlete's *best* attempt, so it cannot be matched to a specific tracking attempt.

**Primary rule.** The primary analysis **never uses `combine_results.csv` stopwatch values as attempt-level truth**. Athlete-level quantities always come from tracking aggregation (median over a player's valid attempts), with attempt count and single-attempt share reported next to every number. The official value appears only as a *labelled reference column* — including in Layer B, where it is the **baseline to beat**, never an input to an increment.

**Worst-case alignment (if a stopwatch comparison is unavoidable).** Report bounds, not a point match: the tracking-derived best attempt is an **upper bound on the official performance window**, the per-athlete median a **lower bound on typical performance**; the interval is labelled "worst-case alignment". We never assert "this attempt produced this stopwatch time".

**Executable check (in the frozen pipeline).** For every drill with an official counterpart, compute the mismatch rate between the athlete's official value and the athlete's tracking-derived median and best; publish it as a **coverage-of-comparability** statistic and use it to decide which drills may appear in the reference table at all.

### 8.2 The 2024 back-pedal drill is short (participant-reported medians: ~5.9 s vs 11.5 s in 2023 and 10.0 s in 2025)
**The trap (757318 [V]):** the host gives the formal start/end definition and says *this* drill differs attempt to attempt; the **short 2024 recordings** are the **questioner's own measurement**, reported in the same thread. Comparing 2024 against the other years without a coverage check produces wrong conclusions.

**Two numbers that must never be mixed.** This is the single most likely place for our own writeup to say something wrong, so the plan fixes the roles of each number in advance:

| Number | What it is | Source | Where it may be used |
|---|---|---|---|
| **5.5 s** | A **third-party censoring window**, self-defined by ptkguedes: *"Breaks are searched for only in the first 5.5 s of each attempt, because 2024 backpedal attempts are cut at about 6 s (amendment A3). Attempts with no break by then are censored at 5.5 s…"* | ptkguedes README, line 167 **[V]** — **a third party's threshold, not an official figure** | Only when describing **another author's** censoring rule, always labelled as his. **Never as the host's definition, and never as a description of how long the 2024 recordings were.** |
| **5.9 s / 11.5 s / 10.0 s** | The **observed median recording durations**, reported by the **questioner in the 757318 main post** (2023: 11.5 s, n=69; 2024: 5.9 s, n=97; 2025: 10.0 s, n=73; 239 attempts after excluding two documented unusual 2024 attempts) | **Billault, a participant, self-measured** — the host neither confirmed these numbers nor explained 2024 **[V: thread 757318]** | As **descriptive evidence** of the 2024 truncation, always labelled *participant-reported medians*, and re-measured by our own `coverage_check.py` before use, alongside p05/p95 and the hard-ceiling scan |
| **Host 757318 (the official content)** | The drill's **phase boundaries** (start / back-pedal / left turn / right break — §4.1 verbatim) and the sentence `back pedal and transition 45 reaction is uniquely different by attempt` | host post 757318 **[V]** | Whenever we describe the drill's phases, or the official statement that this drill differs attempt to attempt. **The host gave no duration figure for any year.** |
| **p95 ratio + change-point ceiling** | **Our own pre-registered verdict thresholds** (§5.2) | this plan | The only numbers the red/yellow decision is allowed to use |

**Rule (binding).** When we describe the 2024 truncation we quote the **observed distribution** (median 5.9 s as reported by the questioner, plus p05/p95 and the change-point scan from our own script) and never the 5.5 s window. The 5.5 s figure appears only when we cite **ptkguedes's own censoring rule**, labelled as a third-party threshold in every instance. **All three numbers are re-measured by the implementation side's script before they appear in the writeup; the numbers in this plan are placeholders until that script has run.**

**Our check (pre-registered, `scripts/coverage_check.py`).**
1. For every attempt of the drill in every year, apply the host's definition to compute the back-pedal segment (first 20 yards, max X 50) and the two turn segments.
2. Emit per year: coverage ratio, attempt count, athlete count, duration median/IQR/p05/p95, share of attempts hitting the segment ceiling, and a change-point scan of the duration distribution for a hard ceiling.
3. Apply the §5.2 rules verbatim — the truncation rule is the one that fires here.

**Degradation ladder (applied in this order; the rung used is stated per drill):**
- **Rung 1 (preferred):** drop the offending year for that drill; analyse the remaining two years; report "two-year comparable, third year not usable".
- **Rung 2:** keep three years but make the drill **year-local** — cross-year models using it add a year×drill interaction with partial pooling, and the drill is marked "not comparable across years".
- **Rung 3 (last resort):** use only the official stopwatch-based measurement for that drill (where it exists) and drop the tracking-derived version, noting the tracking series was unusable.

**Attribution discipline.** Three claims, three authors, and we name each one: **(i)** the observation that the 2024 recordings are much shorter is **Billault's**, measured and posted by him in 757318 — **not** the host's; **(ii)** what the host gave is the **phase definition** and the sentence that this drill is *uniquely different by attempt* (757318, §4.1) — **he gave no duration figure and no explanation**; **(iii)** the 5.5-second censoring window is **ptkguedes's own threshold**, written into his README and his RULES_CHECKLIST **[V]**. None of the three is our discovery. Our contribution is (a) generalising the check into a systematic per-drill×per-year audit with pre-declared verdicts, and (b) the consequence test (H2) showing which flagged drills actually lose their cross-year meaning. The writeup says this in the first paragraph of the method section, with the three attributions spelled out.

### 8.2b The second red object: the pass-rush-drop drill repeats left and right, and the two sides are not separable

**Official, verbatim, thread 751165 (Tom Bliss answering Alvaro Mendizabal):**

> `The pass rush drop drill is done two times, one from right and one from left. This difference between repetitions is unique (almost every other drill's repetitions are the same).`
>
> `There is no attempt event_id or attempt convention for right vs left. The only way to determine is the side/direction of the drill.`

**Why this is a red object, not a footnote.** Two facts follow. (i) A **same-named repetition is not necessarily the same task** — the host calls this drill the *unique* exception among the battery, exactly like the back-pedal drill (757318, `uniquely different by attempt`). So pooling its two repetitions into one population would average two different tasks. (ii) **The side is not a field**: there is no `attempt event_id` and no convention that tells us which repetition is which, so the only route is the athlete's **direction of movement** inside the attempt — which we derive from the tracking data itself, with a stated rule and a count of attempts whose side we could not determine. That rule and that count are pre-declared here.

**Our handling (pre-declared).** (a) The drill is **red overall** (§5.2). (b) We do **not** pool: every attempt is labelled left or right from its own trajectory, using a pre-registered geometric rule stated in `plan/drill_side_rules.json`; attempts whose side cannot be determined are **excluded and counted** (never pooled). (c) Every statistic for this drill is reported **per side** and never across the pooled set. (d) If the side rule cannot be decided at freeze time, the drill stays red and no statistic for it is reported beyond the exclusion count.

### 8.4 The `dis` column is a smoothed displacement, and its unit is not declared

**The trap.** The competition data page lists `dis` among the tracking columns and does not say what unit it is. A participant measured it (discussion 764565, papajams, 2026-12-03) and reported that `dis` is in **metres** in `combine_tracking.csv` while `x` and `y` are in **yards**, while in `game_tracking.csv` `dis` is in **yards** like its own `x`/`y`. **The host did not reply to that thread (zero comments), so this is a third-party measurement, not an official statement.**

**What we measured ourselves, and where the two agree and where they do not.** `src/12_check_units.py` tests the same claim against the delivered file. Two results:

- **`dis` is not the raw per-frame coordinate step.** Reading the frames of a forty-yard dash directly: while the athlete is still accelerating, `dis` climbs and then **plateaus at about 0.035 per frame while the coordinate step keeps growing past 0.5**. A quantity that stops growing while the athlete keeps accelerating is neither a per-frame nor a cumulative distance in the athlete's frame. It is a smoothed displacement.
- **On the straight-line drill, the metres reading is reproduced.** For the forty-yard dash, where the path rebuilt from `x`/`y` equals the net displacement and nothing inflates it, the median of `sum(dis) / path(x,y)` over 793 attempts is **0.9114**, against **0.9144** for metres-to-yards and 1.0000 for same-unit. **Our own measurement reproduces the third-party claim by 0.003.**

**Where we stop, and why.** For the direction-changing drills the same ratio is far below both candidates (0.34 to 0.64). That is **not** evidence about units: the path rebuilt from `x`/`y` is inflated by tracking noise on every short step, and those drills have many short steps and many direction changes. **So the unit of `dis` in the curved drills is not settled by this test, and the plan does not claim it is.** The host did not confirm the unit either way.

**What this changes in the analysis.** Nothing in Layer A: the metric is a **duration**, taken from the `time` column, and a duration has no unit to mix up. The three timed drills compare against official stopwatch values, which are seconds. **What it changes is what we are allowed to build.** Any path-length feature taken from `dis` in this file has to be checked against the same file's `x`/`y` before it is compared with a displacement taken from `x`/`y`; mixing the two puts a path efficiency above 1.0, which is physically impossible. The same participant's companion observation is checked too: `dir` at near-zero speed is noise — our measurement puts the largest per-frame heading change at **180 degrees**, i.e. 1,800 degrees per second at 10 Hz, with the athlete moving slower than 1 yd/s — so any angular feature needs a speed floor, and the floor has to be stated.

**Why this is in the plan and not in the appendix.** It is exactly the kind of defect this project exists to find: a column whose unit is undeclared and whose meaning differs between two files that share its name. The writeup reports it with the same discipline as every other number: what we measured, whose claim we tested, and where the claim does not reach.

### 8.3 Leakage self-check (with the void-and-disclose rule)

**Why this section exists.** At the 2026 Prediction edition the competition voided **all** historical submissions and reset the leaderboard after a structural leak in the test data, and the organisational response was to void, not to patch silently. A leak therefore does not cost us points; it costs us the whole submission. This section is pre-registered so that the self-check happens **before** the freeze, not after a reviewer spots it.

**8.3.1 Time leakage — the most likely one here.** The three Combine drafts and the corresponding NFL seasons are **not on the same timeline**: each Combine happens before that cohort's draft, and each cohort's season happens after it. Any statistic that lets information from a season flow into a Combine-side feature, or lets a later cohort's outcome inform an earlier cohort's measurement quality, is a time leak.
- *Rule 1 — feature-side isolation.* Every Combine-side feature is computed **only** from `combine_tracking_*` and `combine_results.csv`. The three files that carry game or career information (`game_tracking_*`, `player_play.csv`, `player_career_successes.csv`) may be opened in **exactly one module**, `layer_a_prime.py`, and by no other module. *Executable check:* a unit test asserts that no module other than `layer_a_prime.py` imports or opens those three files, and that the import fails loudly if someone adds one. **The host's answer on 760644 ("Using in game movement such as speed or acceleration is fine to use as an outcome metric") is why `game_tracking_*` is opened at all — strictly as the outcome side of A′-2, never as a predictor, and never to compute a translation coefficient, a reliability ceiling, or an increment over the stopwatch.**
- *Rule 2 — timestamp ceiling.* Every Combine-side feature row carries the athlete's draft date, and the pipeline asserts that no Combine-side feature is derived from any observation dated **after** that athlete's draft date. *Executable check:* the assertion runs in CI; a violation aborts the build.
- *Rule 3 — cross-cohort isolation.* When reasoning about measurement comparability across 2023 / 2024 / 2025, no cohort's season or career outcome may be used to explain another cohort's measurement drift. Layer A′ (§2.4) is the only place where a game-side quantity appears; it uses exactly one pre-declared outcome metric (regular-season in-game top speed, blessed by the host on 760644), it is descriptive, and it is never used to predict one cohort from another.

**8.3.2 Cross-cohort identifier leakage.** `player id` and `college` are not guaranteed to be unique across the three drafts (the same college trains draftees every year; display names can repeat).
- *Rule 4 — stable internal key.* All merged tables use a **generated internal athlete key** (draft year + a per-cohort sequence), never `display_name` and never `college_name` as a key.
- *Rule 5 — collision detection.* Before merging, a collision scan reports any (display_name, college_name) pair that appears in more than one cohort; colliding rows are listed in the appendix and are excluded from any cross-cohort statistic that could be contaminated.
- *Rule 6 — grouping in every split.* Every resample, fold and cross-validation split in this project is **grouped by athlete**, so no athlete's attempts can appear on both sides of a split. This applies to the Layer B leave-one-drill-out cross-validation and to every bootstrap.

**8.3.3 The disposition rule, pre-registered.** If any self-check fails:
1. **Stop.** The affected result is not used, not reported, and not carried into the writeup.
2. **Void the affected conclusion.** Any hypothesis whose computation touched the leaked path is reported as *"void — leakage detected"*, not re-run and presented as if pre-registered.
3. **Disclose publicly.** We publish a leakage notice **in the writeup and in the repository** (and, if we ever need a public thread, in the discussion area as a pointer only) stating: when it was found, by which check, which files and which cohorts were affected, which conclusions are void, and what we changed. The notice is referenced from the writeup's Limitations section. **We do not silently repair, and we do not hide the notice behind a forum post nobody is required to read** (Kaggle Staff 759621).
4. **Never silently repair.** A fix applied after the freeze without a disclosure is itself a violation under §7.1.

**8.3.4 What the analysis deliberately does not use, and the one appendix cross-check.** **The analysis itself uses only the competition's own CSVs** — no external prospect, roster, contract, injury or media data, so no off-dataset information can enter a reported estimate. **The appendix uses one public dataset for two independent checks and nothing else**: a public Kaggle dataset, *BDB 2027 Public Enrichment: IDs, Snaps, Outcomes* (author Dariush Afshar, **CC BY-SA 4.0**, and explicitly containing **no** competition data), whose About page reads `Public, redistributable NFL data … keyed on the same nfl_id the competition uses. It adds what the competition files do not have: a crosswalk from nfl_id to every major public player id, and season-by-season outcomes … for the full 2023, 2024 and 2025 rookie classes, drafted and undrafted`. **(i) Cohort-definition check:** because it covers all three classes including the undrafted, it can independently corroborate the host's statement that the 13 prospects with no in-game records never made it to the field (§3). **(ii) ID-join robustness check:** its `nfl_id` → public-player-id crosswalk lets us verify that our own join drops nobody. **Its season outcomes — snap share, a games-started proxy, roster availability, injury-report weeks, box-score production — enter no reported estimate of ours**: they are a check on our cohort and on our join, never an input to a number we publish.

**The counting rules behind those two checks have been audited rule by rule, and the audit is the record we cite:** `competitions/nfl-public-enrichment-audit-2026-12-05.md` (summarised for the team in `nfl-bdb-2027-brief.md` §4.1). **The gate we run it through: a counting rule may be used in a check only if the audit judged it defensible under questioning.** A rule the audit judged problematic is used for **no check at all** — currently that means the `roster availability` and `injury-report weeks` columns are excluded outright, because inferring availability from absence on an injury report is a **reverse inference we could not defend if a reviewer asked**: not appearing on an injury report is not the same as being available to play. The audit also covers the publisher's identity and interest (a competing participant's table would put even a check on the wrong side of the boundary), the games-started proxy's exact definition, the snap-share denominator, and coverage and UDFA completeness across the three classes; where its answer is conditional, the check stays conditional or is dropped. **We would rather run one check fewer than carry an inference we cannot answer.** Where a rule the audit cleared differs from ours, we quote the dataset's rule, not ours.

---

## 9. Boundary arguments against the occupied directions

Each row states the competitor's own publicly checkable wording, where our work touches it, and where it does not — **except §9.1 (a)–(h), which is transcribed from the team brief rather than re-read verbatim, and is therefore marked pending a verbatim re-check before the 12/12 freeze.**

### 9.1 radozaprazny — the eight frozen items, item by item

**Their pre-registration** is a public SHA-256 freeze in thread **756623** (<https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/756623>, author `radozaprazny`, posted 2026-11-06T22:22:28Z; **plan frozen 2026-11-06T21:57:33Z UTC**, **Addendum v0.4 frozen 2026-11-08T07:40:03Z UTC**), titled *"Pre-registration hash (SHA-256): Indy to Sunday, same kinematic quantity measured on Combine and game tracking"*, described as *"Posting the SHA-256 hashes of our pre-registered analysis plan so that the freeze can be checked from outside our own files once the plan and code are released."* **[V: title, description and body read verbatim on 2026-12-05 — `competitions/nfl-host-verbatim.md` §0.1 and §6.]** Their freeze statement, verbatim:

> `Plan frozen 2026-11-06T21:57:33Z UTC, before any Combine-to-game, Combine-to-outcome, game-to-outcome or Combine-to-market correlation was computed on real player identities (the pipeline was exercised only on identity-shuffled data).`

**What the eight items are, in his words — his whole sentence, verbatim.** His registration is **one sentence with eight clauses**. We quote the sentence exactly as he posted it (thread 756623, main post; the same text is in `competitions/nfl-host-verbatim.md` §6), and then split it into eight rows:

> `What is pre-registered (no numbers): the same three kinematic quantities (top speed, 1-second burst, peak braking) computed with one code path from the 40-yard-dash Combine tracking and from regular-season game tracking of the same player; per position group the translation coefficient, its reliability ceiling from attempt-to-attempt and split-half reliabilities, the increment over the official stopwatch numbers with an out-of-time test on the 2025 class, the link from game kinematics to NGS outcomes (screens excluded), a development model from rookie to second season, how many snaps are needed to match the Combine's reliability, and whether the draft market (Grinding the Mocks expected draft position) moved on the same quantities.`

**Each row below is a literal cut from that one sentence** — no row re-words, re-punctuates or re-segments him. (A programmatic check confirms all eight row quotes are exact substrings of the sentence above.) The last column records what changed against the brief's earlier transcription, so the diff is auditable.

| # | Their registered item — **verbatim** (thread 756623; plan frozen 2026-11-06T21:57:33Z UTC) | Does our Layer A / Layer A′ / Layer B touch it? | What we changed / how we stay clear | Evidence, and the diff against the brief |
|---|---|---|---|---|
| (a) | `the same three kinematic quantities (top speed, 1-second burst, peak braking) computed with one code path from the 40-yard-dash Combine tracking and from regular-season game tracking of the same player` | **No.** We never read game tracking in the primary analysis; Layer A′ uses no game-side kinematics as a predictor | `game_tracking_*` is declared and excluded (§3); our feature set excludes the three named quantities (§5.6) | **[V] verbatim.** Diff: the original says `computed with one code path from the 40-yard-dash Combine tracking` — the forty-yard drill, named as such. |
| (b) | `per position group the translation coefficient` | **No.** We estimate no coefficient between scenes | Not in the plan at all; reserved clause §4.7 | **[V] verbatim.** Diff: none in substance; the original scopes it to `per position group`. |
| (c) | `its reliability ceiling from attempt-to-attempt and split-half reliabilities` | **No.** Rev. 1 did use these tools; rev. 2 withdraws them | §4.7 reserved clause; §4.8 substitutes a cross-year construct explicitly labelled descriptive, not a reliability coefficient | **[V] verbatim.** Diff: none in substance. |
| (d) | `the increment over the official stopwatch numbers with an out-of-time test on the 2025 class` | **No.** Layer B uses the stopwatch battery as the baseline to beat but computes **redundancy**, never an increment; we never compute a 40-yard increment and never do an out-of-time check on the 40 | §5.6 explicit exclusion; §4.7 | **[V] verbatim.** Diff: the original binds the out-of-time test to `the 2025 class`; we quote that bound rather than a generic one. |
| (e) | `the link from game kinematics to NGS outcomes (screens excluded)` | **No.** Layer A′ never uses game-side kinematics; no game outcome is regressed on a Combine metric | §2.4, §5.7: counts and distributions only | **[V] verbatim.** Diff: **the brief's transcription dropped the original's qualifier `(screens excluded)`** — now restored. |
| (f) | `a development model from rookie to second season` | **No.** We fit no growth model | Out of scope list §1 | **[V] verbatim.** Diff: none in substance. |
| (g) | `how many snaps are needed to match the Combine's reliability` | **No.** We estimate no reliability and use no snap counts | Out of scope list §1 | **[V] verbatim.** Diff: none in substance. |
| (h) | `whether the draft market (Grinding the Mocks expected draft position) moved on the same quantities` | **No.** We touch no market or pick data | Out of scope list §1 | **[V] verbatim.** Diff: the original says `moved on the same quantities` — the market is tested against *our* quantities, not against a different signal. |

**Addendum v0.4 — two further registered items, which we also do not do** (same thread; `Frozen 2026-11-08T07:40:03Z UTC`):

| # | Their registered item — **verbatim** | Does our plan touch it? | What we changed / how we stay clear | Evidence |
|---|---|---|---|---|
| (v0.4-B) | `a weekly in-season movement monitor built from game tracking: the out-of-time calibration of its false-flag rate, whether within-season changes exist beyond game-to-game noise, a rookie-wall test against second- and third-year players of the same seasons, and whether a burst-drop flag for defensive linemen precedes fewer pressures over the next three games.` | **No.** We build no in-season monitor, calibrate no false-flag rate, test no rookie wall, and model no burst→pressure chain | The burst→pressure chain is PatrickMockridge's (§9.5); we touch no game tracking at all (§3) | **[V] verbatim** |
| (v0.4-C) | `whether preseason movement predicts which rookies earn regular-season snaps beyond draft slot and preseason usage, compared with the same quantity measured at the Combine.` | **No.** We model no preseason→snap link and compare nothing at the Combine level | Out of scope list §1 | **[V] verbatim** |

**Why this table is now the strongest evidence in the plan — and what it still cannot prove.** Every clause above is his own published word, read verbatim on 2026-12-05, with his freeze timestamp and hash manifest alongside. **What it proves is what he *registered*, not what he *did*:** his frozen files are not public yet — his own words are `The files will be released byte for byte with the writeup and the public notebook` — so we can show that a quantity was reserved, not what became of it. That asymmetry is the honest form of the argument: **we can prove reservation, not results**, and we do not claim otherwise.

**Two disciplines that follow.** (i) No row of this table may be paraphrased into a quotation anywhere else in the plan or the writeup — it is already verbatim, and the only way to keep it that way is to quote it or not cite it. (ii) Because both freezes are public and hashed, the check is external: a reviewer can diff his post against our reserved clause and see that we stayed out of the lane.

**The structural difference:** their object is *one kinematic quantity measured in two scenes*; ours is *whether the measurement protocol was the same across three years*. Different dependent construct, different data slice, different output object (a per-drill verdict + protocol, not a transfer coefficient).

### 9.1.5 Chidera Onyebu — **three** pre-registrations, not one (all frozen 2026-11-15, at different minutes)

> **Why this sits inside §9.1 rather than later:** the collision argument is only as strong as the evidence underneath it, and Onyebu is the one entry whose registered object presses directly on our Layer A′. He is therefore treated with radozaprazny, not with the descriptive entries.
**Their pre-registrations** are three public SHA-256 freezes by the same author, each with its own timestamp and manifest, so a citation must carry the **thread number**, not just his name **[V: bodies read verbatim 2026-12-05 — `nfl-host-verbatim.md` §0.2.2]**:

| Thread | Frozen | What is registered, verbatim |
|---|---|---|
| **759432** | `2026-11-15T16:27:42Z` | `the split-half reliability of player-level movement traits from regular-season game tracking, by position group, with decision thresholds fixed in advance.` |
| **759436** | `2026-11-15T16:51:27Z` | `(a) whether previously estimated Combine-to-game movement links hold up under body-size and sub-position controls, and (b) one drill-specific Combine-to-game movement link for a single position group. Decision thresholds are fixed in advance.` |
| **759441** | `2026-11-15T17:17:17Z` | `(a) the split-half reliability of in-game movement traits after body size and sub-position are removed, by position group, and (b) the reliability of the same traits measured from a small number of games. Decision thresholds are fixed in advance, and the plan states the result I expect.` |

**Overlap:** all three deal with the same licence constraint (derived tables cannot be redistributed and must be rebuilt from the raw CSVs) and publish a cross-machine reproduction difference list — and **759436(a) is directly adjacent to our Layer A**: it registers body-size and sub-position controls as the standard for Combine-to-game links.
**Non-overlap.** (i) Their subject is **in-game** kinematic traits and their statistic is a **reliability**; ours is **Combine** measurement comparability across **draft years**, and we estimate no reliability coefficient (§4.7, §4.8). (ii) **759436(b) is the closest neighbour to Layer A′** and needs the sharpest separation: their registered object is *one drill-specific Combine-to-game movement link for a single position group* — i.e. an **estimate of a link**; ours is **a comparability verdict** on whether the same drill measured the same quantity in three different drafts, over **all drills and all position classes**, with no model fitted and no link estimated (§2.4). A verdict about measurement and an estimate of association are different objects even when the same drill appears in both. (iii) We **absorb** their method rather than compete with it: body-size and sub-position controls are added to our Layer A invariance tests as a pre-declared secondary condition (§4.3), and we cite 759436(a)/759441(a) for it. Our reserved clause names him explicitly.


**The manifest hashes, verbatim** (`nfl-host-verbatim.md` §0.2.2): `759432` → `notes/prereg3-MANIFEST.txt: 29590d1e7486d66011130e96a12ceb56dd6d26442faba056c4cfe436fcab657f`; `759436` → `notes/prereg4-MANIFEST.txt: 47668cce3c188a8a5b0337a78e3f4f159fd118f793e49f5aeb6d44bca946ed42`; `759441` → `notes/prereg5-MANIFEST.txt: 489df83742e4b6c7f0050b89e0388fe4eef4dd130ecadeabb178522af822c269`.

**759436(b) against our Layer A′ — the sharpest separation in the whole map.** His registered object is *one drill-specific Combine-to-game movement link for a single position group* — an **estimate of a link**. Ours is a **verdict on measurement comparability**: whether the same drill measured the same quantity in three different drafts, over **all drills and all position classes**, with no model fitted and no link estimated (§2.4). A verdict about measurement and an estimate of association are different objects even when the same drill appears in both, and we do not fit a link to anything.

**759436(a) and 759441(a) are why Layer A now carries body-size and sub-position controls (§4.3).** Both are already **frozen by him as standard practice** — the controls are his registered quantities, not our invention — so we absorb them, cite them by thread number, and credit them in the writeup. Adopting a control is not taking over the quantity it was designed for: his object is a link under size control, ours is a cross-draft measurement verdict.
### 9.2 pablodiegoo — Frenet–Serret curvature / Speed Tax + Heckman
Their artifact is a public dataset, *"NFL Big Data Bowl 2027: Kinematic Valuation Atlas"*, with analysis-ready tables (their description: 510 rows × 19 columns, four tables) **[V for the dataset description — read verbatim 2026-12-05, `nfl-host-verbatim.md` §0.2.6; the "510 rows × 19 columns" figure itself is **not** stated in the official description and remains unverified]**. **No method overlap:** we compute no curvature, no speed tax, and no Heckman-style selection correction, because our outcome is not a per-athlete valuation. Their unit is a valuation per athlete; ours is a verdict per drill×year. **Caveat we will state:** their dataset's stated scope exceeds the official 510 / 2023–25 frame (per the brief), so we will not use it; our inputs are the competition CSVs only.

### 9.3 zikuanqi — WR route running → separation
**Their words (verified from their repository README [V]):** pipeline modules `fe_combine.py`, `link_separation.py`, `extra_analyses.py`, `career_validation.py`, `viz.py`; public notebook *"combine-route-running-predicts-nfl-separation"*; writeup **1,444 words, 7 figures, 1 table**, Open Track; `extra_analyses.py` is described as covering *"(stopwatch, late picks, case studies)"*.
**Overlap (two narrow ones we both touch):** (i) their stopwatch analyses — which is why in §5.6 the stopwatch battery enters only as the **baseline to beat** and the leave-one-out target is the measurement profile, never the stopwatch value; (ii) both of us touch Combine drill mechanics — but their object is *route-running kinematics predicting separation*, ours is *whether the drill was measured the same way each year*.
**The stopwatch comparison, in his own words** (verified from the repository README and `extra_analyses.py` [V], <https://github.com/zikuanqi/nfl-big-data-bowl-2027>): the supplementary analysis is labelled `A. forty vs movement features for predicting route-level separation (beyond the stopwatch)`, and the README states `Movement-only R² **0.188** vs 40-yard-dash-only **0.136**; forty + movement = 0.190 (movement subsumes the forty)`. **So the stopwatch comparison is not an open question — it is done, with a conclusion, and we must not claim otherwise.**
**A number that looked like a conflict, and is not.** Two sample sizes appear in his material: `n = 494` and `n = 447`. They are **different samples, both correct** — `n = 494` is the player × route sample of the linkage model itself (`Weighted ridge regression at the player × route level (n = 494)`), while `n = 447` is the subset of those rows that has a recorded 40-yard dash (`n = 447 with forty recorded`), used only for the forty-vs-movement comparison. Our own text must therefore say **which sample it quotes**.
**Non-overlap:** they predict an in-game outcome (separation) for WRs; we produce a comparability verdict and a protocol across **all drills and all positions**, with no in-game outcome in the primary analysis — and we do not restate the stopwatch comparison as our finding.

### 9.4 Dilip Teneti — acceleration-curve shape beyond the forty
Their artifact is a public discussion post, *"My entry — what the acceleration curve doesn't add beyond the 40-yard dash"*, with **his own count of 6,301 featurised attempts** (the official row count of `combine_tracking.csv` is **6,310** — Data page, re-checked against the real zip before the freeze — 6,301 is the number of attempts *he* featurised, not the file's row count), 510 draftees, 4 pre-declared hypotheses and an honest null (detection power ≈ 0.21 SD) **[V: body read verbatim 2026-12-05 — `nfl-host-verbatim.md` §0.2.4; it is a results post, not a pre-registration, so we cite only what he did, never what he froze]**.
**Overlap:** both of us work at attempt level — we over the file's 6,310 attempts, he over the 6,301 he featurised — and both may report nulls. Their null is about *predictive information in the acceleration curve*; ours is about *measurement comparability across years*.
**Non-overlap:** they use the acceleration curve as a *predictor* of game outcomes; we never use acceleration shape as a predictor and never use game outcomes in the primary analysis.
**Borrowed practice (credited):** reporting the detection floor explicitly (≈0.21 SD) is the right model; we adopt it in §5.3.

### 9.5 PatrickMockridge — interior DL burst → pressure / sacks, and the allocation gap
**Their words (verified from their repository README [V]):** the repository is titled *"NFL Big Data Bowl 2027: the allocation gap — Combine signal, role allocation, and cap efficiency"*; the pipeline includes `interior_burst` and `role_allocation` discovery modules and a salary panel built from public contract data (OverTheCap, nflverse, an Apache-2.0 contract snapshot), with the host's confirmation cited as discussion 751037.
**Overlap:** both of us use Combine burst/acceleration features and both of us address a scouting audience.
**Non-overlap:** their outcome is *pressure and sacks* (game outcomes) plus a *dollar-valued allocation gap*; ours is a *comparability verdict table and a standardisation protocol* — no game outcome, no salary/cap modelling, no role-allocation or market work.
**Borrowed practice (credited):** their licence-and-data section is the template for our §11 publishing scheme.

### 9.6 ptkguedes — DB back-pedal break speed retention → EPA
**Their words (verified from their repository README [V], "Method notes that affect the numbers"):** *"Breaks are searched for only in the first 5.5 s of each attempt, because 2024 backpedal attempts are cut at about 6 s (amendment A3). Attempts with no break by then are censored at 5.5 s, and the two DB break-time tests use a within-class Spearman correlation (amendment A6)."* Their repo also states *"It is not one of the six pre-registered tests"* for their exploratory CB work.
**Overlap — the most dangerous one, handled explicitly:** he has already **operationalised a censoring rule for the 2024 truncation** with a 5.5 s window, and his six pre-registered tests sit on TE/DB drill families. Our Layer A touches the same drill and the same year.
**Non-overlap and our explicit non-claim:** we do **not** claim the truncation as a discovery — **the observation that the 2024 recordings are much shorter is the questioner's** (Billault, in the 757318 main post, §8.2), **his A3 already operationalises it**, and the host gave only the drill's phase definition (§4.1); we do **not** compute break-time tests, speed retention, EPA, or any within-class Spearman on DB drills. Our contribution is the **generalisation**: a per-drill×per-year comparability audit across the whole battery, plus the consequence test (H2) showing which flags actually cost a drill its cross-year meaning.
**Amendment-numbering discipline:** his "A1–A6" are his own analysis definitions, not official numbering. We neither cite nor reuse them; our only official locators are the host thread numbers in §3, and we state this so no reviewer mistakes our protocol for a re-label of his.

### 9.7 nailong (Kaggle `vkmxoa`) — *What the Combine Actually Measures* (per-drill measurement diagnostics)
**Their artifact [V for the title, the author and the date — I opened the page on 2026-12-05 and read them from the page itself; the notebook body is client-rendered and was not read]:** a public Kaggle notebook, author handle **`vkmxoa`**, title *What the Combine Actually Measures*, published **2026-10-22**, using the NFL Big Data Bowl 2027 data — `https://www.kaggle.com/code/vkmxoa/what-the-combine-actually-measures` (log: `.../log`). Its directory contains **a reliability map, an instrument check (hand timing vs tracking off the line) and a market check**, with 8 pre-declared tests and Bonferroni α = 0.0063, CPU-only (Accelerator: None, 610.5 s), reporting "speed result survives correction: **False**", an OL first-step-speed relation (weight vs start speed r = −0.71, p = 7.2e-13, n = 77) and a forty-yard raw r = +0.70 → partial +0.34 (p = 0.008) **[B for the test contents and the numbers: transcribed from the brief; only the title, the author and the date are [V]]**.
**Overlap:** both of us produce per-drill measurement diagnostics over the Combine battery, and a **reliability map is the closest published neighbour to Layer A** — this is the entry that could have collided.
**Non-overlap, stated on the output object rather than on what he did not do.** His outputs are **coefficient and diagnostic tables**; ours is a **verdict**: green / yellow / red per drill × draft year, plus a standardised protocol a scouting lead can act on. Concretely: (i) we estimate **no reliability coefficient** — that quantity is reserved to radozaprazny (c) and Onyebu (§4.7) — and Layer A is an **invariance audit** (coverage, recorded window, distribution drift, pre-declared nulls, detection floor), not a reliability estimate; (ii) we compute **no hand-timing-versus-tracking comparison** (his instrument check) and **no increment over the stopwatch**; (iii) our scope is all drills × all three drafts, and the headline artefact — a comparability verdict — does not exist in his notebook as far as we have read it.
**How firm is this argument?** Their 8 pre-specified tests are known to us only by name and conclusion line (`8 pre-specified tests, Bonferroni alpha = 0.0063`; `speed result survives correction: False`); the item-by-item content is **not yet retrieved**. So this boundary argument is **provisional**, and it is deliberately not written as "he did not do X" — that kind of claim is exactly what a later revision of his notebook could overturn, whereas a claim about the shape of *our* output cannot be overturned by him adding another table.

### 9.8 Chidera Onyebu — his three pre-registrations, the manifest hashes, and the 759436(b) separation are set out in **§9.1.5**; the reserved clause (§9.9) names him explicitly.

### 9.8b Paul Tallon (Loyola University Maryland) — *Wide Receivers – NFL Big Data Bowl 2027: An Application of Machine Learning*
**Their artifact [V for the author, the affiliation and the date — I opened the published document on 2026-12-05 and read them from its own header; the body is a large rendered document I did not read end to end]:** a Quarto document published **2026-11-10**, author **Paul Tallon**, Department of Information Systems, Sellinger School of Business and Management, Loyola University Maryland — `https://rstudio-pubs-static.s3.amazonaws.com/1475177_26e5051a28344d5181daa5fa956c8ac7.html`. It publishes the 510-player position distribution (WR 106, CB 60, G 51, OT 50, DT 47, TE 42, DE 36, OL 30, SS 28, FS 25, C 20, DB 5, NT 5, ILB 2, FB 1, MLB 1, RB 1) **[B: the counts are the brief's summary of the document]** and applies machine learning to wide receivers **[B]**.
**Overlap:** both of us use position classes as a layer of the Combine analysis, and both of us may report counts by position.
**Non-overlap:** his subject is a **receiver-focused modelling application plus a descriptive position table**; ours is a **cross-draft comparability verdict** on the whole battery, in which position classes are a stratification for invariance tests, not the object of study. **We do not publish the 510-player position distribution as a contribution** (§13).
**Why he is in this plan at all:** the collision argument is only as good as the map of occupied ground, and this entry was in the brief's list of published 2027 work (§4.1) without a section here. It is listed now rather than left out; a missing name is as damaging to the argument as a wrong one.

### 9.8c Flashloon Arbitrage26 — Physics-Informed Combine Metrics & Multi-Factor Scoring
**Their artifact [the quoted text below was read in the browser by Eason on 2026-12-05 and handed to me; the thread body is client-rendered and I could not re-read it verbatim in this session, so it is quoted on that basis and not marked [V] — the same author's other posts in this competition are in `nfl-host-verbatim.md` §12]:** a public solution-overview post, thread **747836** (<https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747836>), author `Flashloon Arbitrage26`, title *"[Solution Overview] Physics-Informed Combine Metrics & Multi-Factor Scoring Framework"*. Their pipeline, quoted: `Physics-Informed Feature Engineering: Created domain-specific mechanical performance indicators:` — `power_to_weight_ratio: combine_weight / forty`, `burst_index: vertical * broad_jump`, `agility_score: three_cone + short_shuttle` — and `Mathematical Optimization Engine: Applied a weighted multi-factor scoring model (40% Power, 35% Burst, 25% Agility) with min-max feature normalization to generate an overall predicted_performance_score.`

**Overlap:** both of us publish a Combine-metric-based analysis that a reader may put next to ours, and both of us start from the Combine numbers. This is the entry most likely to be compared with ours, because the surface — "Combine metrics" — reads the same.

**Non-overlap, on the output object.** Their output is a **score per athlete**: one composite `predicted_performance_score` that ranks prospects, built from three hand-built composite features over the official Combine measurements. Ours is a **verdict per drill × draft year** — green / yellow / red on whether the measurement itself is comparable across drafts — plus a standardised protocol. **We produce no per-athlete score and no ranking of athletes**; where we rank anything (Layer B), we rank **drills** by their measurement value. The two outputs are not two versions of one thing: one ranks prospects, the other says which measurements may be compared at all. On inputs we differ too — our features are **tracking-derived**, and `combine_results.csv` is reference-only in the primary analysis (§3, §8.1).

**Where this entry came from, so the two places do not conflict.** In our own playbook this post appears only as the **structural example** for a "Key Findings" opening — it is not an entry we had been tracking as a competitor. It is listed here so that the map of published 2027 work is complete, and because a reader may reasonably put the two side by side.

### 9.8d fireaideveloper — *Beyond the Stopwatch: Does Curl-Drill Movement Travel to Rookie Separation?*
**Their artifact [read verbatim in the browser by Eason on 2026-12-05 and handed to me; I could not re-read the notebook body in this session, so it is quoted on that basis]:** a public Kaggle notebook, <https://www.kaggle.com/code/fireaideveloper/beyond-the-stopwatch-curl-to-nfl>, author `fireaideveloper**, page title *"Beyond the Stopwatch Curl to NFL"*, first markdown heading *"Beyond the Stopwatch: Does Curl-Drill Movement Travel to Rookie Separation?"*; published under **Apache 2.0**, **Runtime 1m 42s**, Version 15 of 15, 262 views, posted 22 days before we read it. Its table of contents, verbatim: `1. Data provenance, keys, sampling and feature definitions` · `2. Five research directions screened on development players` · `3. Context adjustment, player-separated development and frozen cohort validation` · `4. Audit raw game tracking and link a real route example` · `5. Sensitivity, distribution shift and repeatability` · `6. Figures and English Writeup`; and three sub-headings that matter to us, verbatim: `Data: audit before athletic interpretation` · `Validation: a player, not a frame, is the independent unit` · `Results: improvement in fit is not evidence of transfer`. **The occupied direction is therefore: CURL-drill movement → rookie separation** — and, just as importantly, **the audit-type way of working is occupied too** (§9.10).

**Overlap:** both of us work from Combine drill movement, and the curl drill is one of the drills our Layer A audits.

**Non-overlap, on the output object.** Their output is a **link from curl-drill movement to rookie separation** — a per-athlete association with a game outcome. Ours is a **verdict per drill × draft year** on whether the measurement itself is comparable across drafts, plus a standardised protocol. Concretely: **we estimate no separation link for any drill, the curl drill included** (§13); our Layer A′ touches a game-side variable only as the *outcome side* of a descriptive, model-free association with **in-game top speed** (§2.4) — never with separation, and never as a prediction. A drill-level comparability verdict and a drill-to-separation link are different objects, and we do not produce the second.

**What he already did that we must not claim as ours.** The audit discipline itself: audit the data before interpreting it, treat the **player, not the frame**, as the independent unit, adjust for context, and check distribution shift and repeatability. We absorb that discipline into our own pipeline and credit it; what we still publish is a **verdict**, not an audit-and-interpret.

**Why this entry is on the record even though it costs us a drill family.** A reader comparing our writeup with their notebook will see "Combine movement" in both, and the honest thing is to have the separation on the record before they ask. **We do not claim the curl drill is free of others' work**, and **we do not claim that nobody has audited the Combine** — only that what we publish about it is a verdict per drill × draft year and a budget ordering, which is a different object.

### 9.8e WOOSUNG YOON — "Beyond The Ball: The Athletic Transfer Index (ATI)" (2026-12-09)

**What they published, in their own words.** `Once rookies take the field, the Athletic Transfer Index (ATI) measures how far their actual off-ball impact beats their Combine projection (within-position z-score). Because off-ball separation sticks across seasons (r = +0.64), early ATI spots breakout talent before box scores catch up.` Their post carries a table of seven athletes with an ATI value, a draft position and a one-line takeaway, and invites readers to join the team.

**Why we have to name it.** This is the closest published neighbour to our **Layer A′**: a within-position comparison of a Combine-derived quantity against a game-side movement quantity. We found it on 2026-12-11, two days after it was posted, and it is not in the list of occupied directions we had compiled through 2026-12-08. **A neighbour appearing after our boundary analysis does not make our object theirs and does not make ours theirs** — but pretending it does not exist would be the kind of omission a reviewer with a spreadsheet would catch.

**What is different, stated precisely.**

| | WOOSUNG YOON's ATI | our Layer A′ |
| --- | --- | --- |
| object | a **composite index** that scores every prospect and ranks them | a **descriptive association** per green drill, reported whatever it shows |
| construction | Combine projection minus actual off-ball impact, within-position z-score, combined into one number | Spearman ρ between one drill's athlete-level measurement and the athlete's regular-season in-game top speed, inside a position class |
| output | a **leaderboard** of athletes, with takeaways | an association with an interval, a count and the smallest effect we could have detected |
| model | a projection and a composite | **no model, no prediction, no out-of-sample R², no scouting score** (§2.4) |
| selection | every prospect | only the drills Layer A judged green, and only the 497 with an on-field record |
| quantities | a Combine-to-game index | **no translation coefficient and no reliability ceiling** — the reserved quantities (§4.7) |

**The honest overlap.** Both of us put a Combine-derived quantity next to a game-side movement quantity, inside a position class, and both of us report the association. That is a real overlap of **question**, not of **object**: they build a per-prospect index for scouting use, we report whether a drill's measurement and a game-side movement move together inside a position class, because Gate 1 asks for an explicit linkage and not for a score. **We do not rank prospects, we do not publish a leaderboard, and we do not claim a projection.** Their claim `off-ball separation sticks across seasons (r = +0.64)` is **their** figure, from **their** data and **their** metric; we do not restate it as ours and we do not test it.

**What we must not do.** We must not (i) describe our A′-2 as novel in the field of Combine-to-game movement comparisons — it is not, and their post is dated two days before ours would appear; (ii) reuse their index, their name, or their formula; (iii) publish a per-athlete table of the same kind, which is the part of their design we deliberately do not copy; or (iv) ignore the post. The writeup credits it as a concurrent approach and states the difference.

### 9.9 The reserved clause we publish verbatim
> We do not estimate the Combine-to-Sunday translation coefficient, the attempt-to-attempt or split-half reliability ceiling of game-tracking traits, the increment over the official stopwatch values for the 40-yard-dash kinematic quantities, or the draft-market response. These are reserved to the pre-registrations of radozaprazny (frozen 2026-11-06T21:57:33Z, SHA-256 public) and Onyebu (frozen 2026-11-15T16:27:42Z, SHA-256 public). Our freeze is dated after both (2026-12-12T12:00:00Z for Layer A, 2026-12-20T12:00:00Z for the full plan), and we claim no ownership over any of those quantities.

*Additional sentence, published with Layer B enabled:* if Layer B is run, its feature set **excludes** `top speed`, `1-second burst` and `peak braking` by name, and uses only drills Layer A judged green.

### 9.10 Why the drill-level ranking is a *new category*, not a renamed metric

**The pattern from the champions.** In three editions, two winners created something that did not exist before, rather than renaming an existing count:
- **2024 — *Uncovering Missed Tackle Opportunities*** (Matthew Chang, Katherine Dai, Daniel Jiang, Harvey Cheng): defined a class of defensive error that had no metric — a tackle opportunity (prob > 0.75 sustained > 0.5 s) that the defender failed to convert.
- **2026 — *Ghostbusters*** (Lucca Ferraz, Rice University; the 2026 Analytics edition's total pool was $50,000): modelled the distribution of **ghost defenders** — the defender positions that would exist if the receiver were not covered — i.e. it made an unobservable counterfactual measurable. **Officially confirmed twice:** the Kaggle official winners page (`.../nfl-big-data-bowl-2026-analytics/hackathon-winners`) and the NFL Football Operations page (`https://operations.nfl.com/gameday/analytics/big-data-bowl/`): *"Lucca Ferraz, a Rice University student, was named the 2026 Big Data Bowl winner. His submission, Ghostbusters: Back off man, I'm a Data Scientist!, evaluated defender movement while the ball is in the air through hypothetical distributions of ghost defenders."* Official writeup: `.../nfl-big-data-bowl-2026-analytics/writeups/ghostbusters-back-off-man-im-a-data-scientist`
- **2025 — *Exposing Coverage Tells*** (Smit Bajaj, Vishakh Sandwar): a model plus an interactive football-field front end a coach can use.

**Where Cut 1 sits.** Layer B's output — *"across the whole Combine battery, which drills are comparable across drafts, and if you may only measure three, which three"* — belongs to that pattern for one reason, and only that reason:
> **Nobody has published a drill-level comparability and information-value ranking for the Combine.** The published entries we checked fall into **three** kinds, and all three have to be named — one of them is close to us, and pretending otherwise would be the easiest way for a reviewer to catch us out:
>
> (i) **predictive** — does Combine predict this outcome (zikuanqi, Teneti, Mockridge, ptkguedes, radozaprazny, Onyebu, pablodiegoo, Flashloon Arbitrage26);
>
> (ii) **descriptive** — what does each drill measure (nailong, Paul Tallon);
>
> (iii) **audit-type** — audit the data before interpreting it at all (**fireaideveloper**: `Data: audit before athletic interpretation`, `Validation: a player, not a frame, is the independent unit`, plus context adjustment, distribution shift, a frozen cohort and repeatability).
>
> **fireaideveloper is the closest neighbour in this map, and we do not claim the ground is empty.** What is published there is an audit that produces an interpretation; what we publish is a **verdict** — green / yellow / red per drill × draft year — plus a **measurement-budget priority table**. An audit and a verdict are different objects: a verdict answers *which measurements may be compared across drafts at all*, and it carries a decision and a protocol with it. No published entry we checked (§9.1–§9.8d) produces that, and it is what a scouting lead actually needs.
>
> **The claim is deliberately narrow.** It is not "our method is more advanced", and it is not "nobody has looked at drills". It is about the *kind of object* we publish — a **decision** (green / yellow / red per drill × draft year, plus a protocol) rather than a **measurement** (a coefficient, a correlation, a reliability map, a cut-detection rate). That kind of claim survives someone else publishing one more table; a claim about who "did not do X" does not.

**What we must not say.** We do **not** claim our method is more advanced, our statistics more elegant, or our null more valuable than another entry's — and we do **not** claim that nobody has audited the Combine before, because someone has (§9.8d). The claim is narrow and checkable: *the **verdict artefact** — a per-drill × per-draft-year comparability verdict plus a measurement-budget ordering — is a category that did not exist before, and here is the first instance of it.*

---

## 10. How the pre-registration will be executed (public freeze protocol)

**What a pre-registration is, and what it is not.** Kaggle Staff (Addison Howard, pinned post 759621) state verbatim: `To be clear: these posts aren't needed, and judges won't consider them. … Forum posts have no effect on judging.` — **the competition does not require a pre-registration, and judges do not consider one.** So nothing in this plan may argue "we pre-registered, therefore we are more credible": that argument would be refuted by the organizer's own staff, in public. What the freeze buys us is **self-discipline** — it locks the hypotheses, thresholds and drill list before we see a result, it is the authority for every `CHANGELOG.md` entry, and it is what makes "we did not choose the analysis after seeing the answer" checkable by anyone. **The evidence the judges actually read is the commit hash and the date**, cited in the writeup (`Commit to a git repository and cite the commit hash and date in your writeup.`), so the writeup will state **which commit corresponds to which version of the analysis** (N1 = Layer A, N2 = all three layers). The reserved clause and the "we will not do" list still get written and still have value — as **internal discipline, not as a scoring credential**.

**Model:** the public SHA-256 pre-registration already used in this competition by radozaprazny (two freezes: 2026-11-06T21:57:33Z, 2026-11-08T07:40:03Z **[V: body read verbatim 2026-12-05 — `nfl-host-verbatim.md` §6]**) and Chidera Onyebu (**three** freezes: 2026-11-15T16:27:42Z, 16:51:27Z, 17:17:17Z — §9.8). Same discipline, our own timestamps.

**Step 0 — shuffled dry run (before anything public).** Run the whole pipeline on a **shuffled and anonymised copy**: `nfl_id` replaced by random ids, athlete names removed, draft-year labels permuted. Goal is only to prove the code runs end-to-end and produces all artifacts. **No result is read, interpreted or written down.** The dry run happens before any publication and before any real-identity run.

**Step 1 — freeze the artefacts.** A public Git repository (MIT-licensed code) containing `plan/analysis_plan.md` (this document), `plan/drills.lock.json`, `plan/hypotheses.json` (incl. the pre-declared Layer A′ drill and outcome metric), `plan/thresholds.json`, `src/`, `tests/`, `requirements.lock.txt` (pinned versions), `environment.md` (OS, Python version, CPU).

**Step 2 — hash.** `sha256sum` over every file in the frozen set sorted by path, plus a single manifest hash over that sorted list. Both are posted.

**Step 3 — publish where the judges will actually read it: the repository and the writeup.** Kaggle Staff (Addison Howard, pinned post 759621, *"No need to post pre-registration hashes in the forum"*) states verbatim: `To be clear: these posts aren't needed, and judges won't consider them. … Forum posts have no effect on judging.`, `Commit to a git repository and cite the commit hash and date in your writeup.`, `Save a version of a private Kaggle notebook or dataset. Every version is timestamped, and you can make it public when you submit.` — and asks that no new hash topics be created and that agents not post on our behalf. **So we do not open a discussion topic for our hashes.** Instead the plan text, the file list with hashes, the manifest hash, the freeze timestamp in UTC, the reserved clause verbatim and the commitment block go into the **public repository and the writeup itself**, plus a **timestamped private Kaggle notebook/dataset version** made public at submission. A reader can check the freeze without trusting us: commit hash + date + per-file hashes.

**Step 4 — only now, run on real identities.** The first run against real `nfl_id` values happens **after** Step 3 is public (commit published, notebook version saved). Its output is frozen again (rev. 4 final, 2026-12-20T12:00:00Z) with a second hash set and a second commit; both are kept, and **both commit hashes and both dates are cited in the writeup**.

**Step 5 — release.** After the submission deadline, release the repository with final code, the frozen plan, both hash manifests and the appendix, so a judge can verify that the code which produced the numbers is the code that was frozen.

**Commitment block (posted verbatim):**
> We commit that (1) the analysis reported in our writeup is produced by the code frozen at 2026-12-20T12:00:00Z and identified by manifest hash `<SHA256-MANIFEST>` in commit `<COMMIT-HASH>` dated 2026-12-20; (2) every hypothesis, statistic, threshold, drill list, attempt-window rule, and pre-declared Layer A′ drill and outcome metric in this plan is fixed at that freeze; (3) any deviation is logged in `CHANGELOG.md` and reported in our writeup's Limitations section; (4) we release the full repository, both hash manifests and the frozen plan after the submission deadline so that a judge can verify the freeze; (5) we publish no dataset derived from the competition data, because the competition data is CC BY-NC 4.0 — the code rebuilds every derived table from the original CSVs; (6) we do not claim ownership of, or estimate, any quantity reserved to earlier public pre-registrations (see §9); (7) the pipeline was exercised on a shuffled, anonymised copy before any run on real athlete identities, and no result was read or interpreted before the plan and hashes in the commit cited above were public; (8) the leakage self-checks of §8.3 (feature-side file isolation, draft-date timestamp ceiling, cross-cohort identifier collision scan, athlete-grouped splits) were run and green before this freeze, and their output is published with that commit; (9) if any leakage check fails, the affected results are void and we publish a leakage notice in the writeup and the repository rather than repairing it silently. **This commitment block is quoted in our writeup, and the commit it names is the check.**

**Cross-machine reproduction difference list.** `docs/REPRODUCTION.md`, one row per reported number or figure: `# | Quantity | Value on machine A (spec) | Value on machine B (spec) | Absolute / relative difference | Tolerance applied | Did any verdict change? | Explanation (float ordering / RNG / library version / thread count)`. Any difference above tolerance is reported as a **failed reproduction** and either fixed or disclosed; any difference that flips a green/yellow/red verdict is disclosed prominently, because it means the verdict is not robust. Every stochastic step uses an explicit seed recorded in the plan file, so bootstrap intervals reproduce exactly given the same library versions.

### 10.1 Public boundary — what is public, when

**The precedent that sets this rule.** At the 2026 Prediction edition a participant published a high-scoring notebook (0.542) without the weights; the leaderboard was flooded with that same score and the author apologised publicly. The standing official line is: **publish your plan and your negative results; do not publish a reproducible high-scoring solution.** This competition has no leaderboard and no prediction file, so the copy risk is lower — but the discipline is kept anyway, and it is part of what we tell the reviewers.

**The vehicle has changed; the rule has not.** The same things are public, but they are published **in the repository and the writeup**, not in a discussion topic — because Kaggle Staff state that forum posts have no effect on judging (Step 3). Nothing is withheld because of where it lives; what is withheld is the reproducible high-scoring solution.

| Phase | Public | Not public |
|---|---|---|
| **① Now — at the pre-registration** | **Purpose: self-discipline, not a judging credential** (official line: forum posts have no effect on judging; the judging-period evidence is the commit hash and date cited in the writeup). The analysis plan (this document), the file list with **SHA-256** hashes, the manifest hash, the freeze timestamps, the reserved clause verbatim, and the "we will not do" list. Also, once produced: the **negative/diagnostic conclusions** — the green/yellow/red comparability verdicts, the coverage table, the detection-floor analysis, the reproduction difference list. These are *findings about the measurement*, not a submission-winning recipe. | Anything that lets a third party reproduce a strong result: the full feature engineering with its hyper-parameters, the final submitted notebook, and any pipeline whose output could be re-submitted. |
| **② Before the judging period ends** | The same set as ①, plus the writeup's text, tables and figures as attached to the submission — **including our own statistics, which the organizers explicitly permit and encourage** (764828: `Publishing your statistics created through the competition as a part of your Writeup is permitted and encouraged.`). | **The final submitted notebook** (it must be public *before the deadline* — that is a competition requirement, so we publish it as required but we do not additionally publish the training/derivation code behind it) and the complete feature-engineering and hyper-parameter specification. **Our aggregate tables are public; the player-level derived-record layer is not, by default** — and attaching it to the notebook is a decision we may take before the freeze (§11). |
| **③ After the judging period ends / results are published** | The **full code**, the `reproduce.sh` rebuild steps, the frozen plan and both hash manifests, the appendix tables, the **derived feature tables we may attach to the notebook (official: `All attached Kaggle content becomes public at the competition deadline, so judges can review it.`)** and the complete derivation of every published number. | **The raw competition CSVs** — never redistributed (Rules §2.4(b), CC BY-NC 4.0). Everything we publish is derived from them; the originals stay put. |

**The answer to the reviewer question "why do you publish only the plan and not the solution?"** — and **this paragraph must survive into the writeup, not stay in the plan**: the writeup states the same logic in the same form, because it is the argument, not the conclusion, that persuades a reviewer.
> Because in this competition the scoring instrument is the writeup and the notebook, not a submission file — and the 2026 Prediction edition showed what happens when a reproducible high-scoring artefact is published before judging: the leaderboard filled with one number and the author apologised. So we publish the things that make our *method* checkable — the plan, the commit hash, the definitions, the verdicts and, after judging, the code and the rebuild steps — and what we hold back is **the reproducible high-scoring pipeline**, not our statistics: the organizers explicitly permit and encourage publishing the statistics we compute from the competition data (764828). The reproducibility risk here is not "someone copies our score"; it is "someone copies our solution and we cannot tell". **Committing and citing the hash before we run it solves exactly that**: the commit hash and date cited in the writeup prove the analysis was not chosen after seeing the result. And because Kaggle Staff state that forum posts have no effect on judging, that freeze is published where it is actually read — in the repository and the writeup — not in a discussion topic.

**And the one honest caveat we publish with it.** This rule costs us something: a reviewer who wants to check our feature engineering cannot, until after judging. We think that trade is correct — and we state it in the writeup rather than hoping nobody asks.

---

## 11. Publishing: what may be public, and what may not

**This question is now closed — and it closes in our favour.** Kaggle Staff (Addison Howard, thread 764828, answered 2026-12-05, verbatim):

> `It's permitted, but at the end of the competition any Kaggle datasets attached to your notebook will also become public.`
>
> `All attached Kaggle content becomes public at the competition deadline, so judges can review it.`
>
> `You are welcome and encouraged to perform your own feature engineering from the official competition dataset.`
>
> **`Publishing your statistics created through the competition as a part of your Writeup is permitted and encouraged.`**

**What that changes — and what it does not. Three tiers, stated separately because they are separate decisions.**

| Tier | What it is | Where it stands now |
|---|---|---|
| **① Aggregate statistics** (the verdict table, coverage and duration distributions, the detection floor, the reported correlation) | our own numbers computed from the competition data | **Published in the writeup.** `Publishing your statistics created through the competition as a part of your Writeup is permitted and encouraged.` — this is what the organizers ask for, and we do it. |
| **② Player-level derived records** (a derived feature dataset) | the intermediate tables a reviewer would need to re-run our pipeline | **Our default is not to publish them.** The competitors we checked (Onyebu, Mockridge, zikuanqi) all take the conservative route, and the licence wording on the NFL side still leaves room to read it that way; publishing them is a choice, not a requirement. |
| **③ Attaching a private derived dataset to the public notebook** | the officially permitted route into tier ② | **Officially allowed, and kept as an option we have not taken.** `It's permitted, but at the end of the competition any Kaggle datasets attached to your notebook will also become public.` → such an attachment would go public at the deadline so judges could review it. **We default to not attaching one; if we want to flip this, the decision is made before the 12/12 freeze and recorded in the plan's change log — it is not something we decide after seeing the numbers.** |

**The line that does not move.** Rules §2.4(b) still forbids transmitting, duplicating or publishing the Competition Data to anyone outside the competition, and the licence is still CC BY-NC 4.0. **The raw frames never leave; everything we publish is derived from them.**

**A correction to our own earlier position.** Our previous revision of this plan held the conservative line ("writeup carries only what can be recomputed from the raw CSVs; the notebook embeds no derived records") **while the question was open**. It was the right posture then, and it is now overtaken by the ruling: tier ① is no longer a question — we publish our statistics, because the organizers encourage it. **Tier ② we still hold closed by default, but now as a choice rather than as a constraint**, and tier ③ is an option we could open before the freeze. The change is logged here rather than made silently.

**The constraint that remains.** Competition data is CC BY-NC 4.0 (NFL/Kaggle); the **raw data** may not be redistributed. **Our aggregate statistics are publishable and encouraged** — that is what the ruling says. **Our derived-record layer is a decision, not a rule**, and the decision is: not published by default, attachable to the notebook only if we decide to before the freeze. **The competitors' practice — and why we no longer have to copy it.** Every public competitor we checked publishes code and rebuilds derived tables from the raw CSVs: zikuanqi's README states *"Competition data: © NFL / Kaggle, CC BY-NC 4.0"* with the 2.2 GB *"not committed"* **[V]**; PatrickMockridge's README states *"Code is MIT… Competition data is CC BY-NC 4.0, is not committed, and is not redistributed… Raw source pages are not redistributed; only derived aggregates are used."* **[V]**; Onyebu's pre-registration post publicly states that derived tables cannot be redistributed and must be rebuilt from the original CSVs, with a cross-machine reproduction difference list **[V: body read verbatim 2026-12-05 — `nfl-host-verbatim.md` §0.2.2, where his own words are quoted: `It does not hold for the five input tables. They are derived from the competition data, which I can't redistribute under its licence, so the published code rebuilds them from the raw CSVs instead.`]**). **Their caution was a choice made before the ruling, and it remains a legitimate choice** — we publish our aggregate statistics, we keep the raw data out, and we decide the derived-record layer ourselves before the freeze rather than by default.

**Notebook licence, one thing we cannot choose.** Kaggle Staff (Addison Howard, thread 761464, verbatim): `Notebooks published publicly on Kaggle are released under Apache 2.0 by default and the license cannot be changed.` → our public notebook ships under Apache-2.0 whichever way we file it, and its **dependencies must be permissive** (we use no GPL component, because a copyleft dependency would conflict with the non-restrictive terms the rules ask for).

**Release contents**
```
/  README.md              # what we did, how to reproduce, licences
   LICENSE                # MIT for our code
   DATA_LICENSE.md        # competition data: CC BY-NC 4.0, not redistributed, not committed
   plan/                  # frozen plan, hypotheses (incl. Layer A′ pre-declarations), thresholds, drills.lock.json
   src/                   # pipeline: ingest → windows → invariance → verdicts → ranking → A′ linkage
   scripts/               # fetch_data.sh, coverage_check.py, reproduce.sh, hash_freeze.sh, shuffle_dryrun.sh
   tests/                 # unit tests for window rules and exclusion logic
   notebooks/             # the PUBLIC Kaggle notebook (analysis + figures)
   docs/                  # REPRODUCTION.md, appendix tables, host-quote appendix
```
`.gitignore` excludes `data/`, `features/`, `outputs/`. **No raw CSV is committed, and no derived table is committed either** — tier ① (aggregate statistics) travels inside the writeup and the appendix tables, tier ② (player-level derived records) is not published by default, and tier ③ (a private derived dataset attached to the public notebook) is an option we may open before the freeze, in which case it becomes public at the competition deadline (764828) and still never contains the raw frames.

**How a judge reproduces it (4 commands)**
```bash
git clone <repo> && cd <repo>
kaggle competitions download -c nfl-big-data-bowl-2027 -p data/raw && unzip -q data/raw/*.zip -d data/raw
bash scripts/reproduce.sh          # ingest → windows → invariance → verdicts → ranking → A′ linkage → figures
sha256sum -c plan/FREEZE.sha256    # verify the code is the frozen code
```
`scripts/reproduce.sh` emits a machine-readable `results/summary.json` with every pre-registered statistic; the writeup appendix quotes those numbers, so a judge can diff them directly.

**Handling cross-machine numeric differences**
1. Pin the environment: `requirements.lock.txt` (exact versions), `environment.md` (Python version, OS, BLAS threads).
2. Pin every seed in `plan/hypotheses.json`; the bootstrap is seeded and reproducible given the same library versions.
3. Declare tolerances per statistic class up front: medians 1e-9, correlation coefficients 1e-6, bootstrap interval endpoints 1e-6, verdicts (categorical) exact.
4. Anything outside tolerance → reported as a failed reproduction, not silently accepted. A verdict that flips on another machine is disclosed in Limitations and treated as "not robust".
5. State the source of every difference observed (float summation order in `groupby`, pandas/numpy version, BLAS thread count, hash-map iteration order affecting rank tie-breaks).

---

## 12. Schedule, 2026-12-05 → 2027-01-06 (32 days)

**Load reality (updated 2026-12-10):** the ICPC registration window **closed and was missed**, so that contest is dropped — the NFL work no longer has to be squeezed around it. The freeze dates are therefore no longer competing with anything, but they are still front-loaded: **12-12 is the Layer A freeze.** The other load reality is that the **real data only became available on 12-10** (the competition terms had to be accepted in the browser before the download would run), which moves the whole "prepare" stage later than this table originally assumed; the rows below are the corrected ones.

| Date | Stage | Work | Output |
|---|---|---|---|
| 12/05–12/09 | Prepare | Kaggle account + legacy API key; host-quote pass; field dictionary; plan drafted | `plan/` drafts; `nfl-host-verbatim.md` grown to 18 threads |
| 12/06 | Prepare | Host-quote pass: re-open 751371 / 752669 / 757318 / 761103 / 752544 **and quote verbatim** | `plan/host_quotes.md` |
| 12/07 | Prepare | Coverage and truncation tooling; the shuffled dry run; the §8.3 leakage self-checks | leakage self-check green |
| **12/10** | **The data arrives** | Competition terms accepted in the browser → the archive downloads → **the real file contradicts two of our own numbers** → the real-schema defects are found and fixed → the plan gains §3.1, §4.9 and §15.2 | 2.3 GB on disk; §3.1; `CHANGELOG.md` entries |
| 12/11 | Freeze prep | Layer A estimator implemented against the frozen definitions; Step 0 shuffled dry run; the frozen set assembled and hashed; **three unread forum threads found and acted on, one of them the host's own answer that the release is a selection** | the frozen set (28 files), manifest hash, three new threads read verbatim |
| **12/11–12/12** | **Ask the host** | Post the two-question thread: Gate 1 with a null result, and how the attempt selection was made | `competitions/nfl-host-question-draft.md`, posted before the freeze |
| **12/12** | **Freeze A** | Hash every file of the frozen set, compute the manifest hash, commit | **N1: 12/12 12:00 UTC — freeze (Layer A) + per-file hashes + a dated git commit (no forum topic, per Kaggle Staff 759621)** |
| 12/13–12/19 | Plan + pipeline | Complete §4.4–§4.6 (bootstrap, shrinkage, LODO), §4.5 (Layer A′); put the reserved clause and §13 into the code comments | rev. 4 candidate |
| **12/20** | **Freeze B** | Bug fixes only (no statistic changes); re-hash; commit rev. 4 final + the commitment block, to be quoted in the writeup | **N2: 12/20 12:00 UTC — freeze rev. 4 + second hash set + second commit** |
| 12/21–12/22 | First real run | Run §4–§5 on **real identities** (permitted only after the freeze is public); produce verdict table + 8 artifacts | `outputs/` (not committed) |
| 12/23–12/26 | Analysis | H1/H2/H3/H4 verdicts; detection-floor simulation; Layer A′ illustration; second machine reproduction | `docs/REPRODUCTION.md` v1 |
| 12/27–12/30 | Writing | Writeup draft (≤2,000 words, 8 artifacts) | `writeup.md` |
| 12/31–01/02 | Writing | Appendix (per-cell tables, exclusion log, host quotes, reproduction table); protocol checklist; Limitations | `writeup.md` candidate |
| **01/03** | **N3** | Final writeup + public notebook; pre-flight self-check of §7.1 | **N3: 01/03 — submittable package** |
| 01/04–01/05 | Submit | Kaggle submission page: attach the public notebook, select the track, paste the writeup, screenshots | Submitted (2 days early) |
| 01/06 | Buffer | Last self-check; formatting only, no statistic changes | Final |
| 01/07–01/25 | Judging | Monitor the discussion for new official clarifications; if the host adds one, record it in the appendix as a "judging-period supplement" and state whether it changes any conclusion | — |

**Three latest-possible milestones**
1. **N1 — 2026-12-12 12:00 UTC: freeze of Layer A + hashes + a dated commit.** The value of a pre-registration comes from being *early*; and the ICPC window means this must happen inside 12-08 → 12-12, in fragmented time.
2. **N2 — 2026-12-20 12:00 UTC: freeze of rev. 4 (all three layers) + second hash set + second commit.** The final freeze must precede the real-identity run; run + write + reproduce need ~10 days, so there is no room to push this later.
3. **N3 — 2027-01-03: submittable package (writeup + public notebook + §7.1 pre-flight).** The official deadline is 01-06 23:59 UTC and the notebook must be public before it; three days of buffer means a mistake can still be fixed. **Plan B (if the 12-20 freeze fails):** submit Layer A alone (comparability audit + protocol) and drop Layer B; Layer A alone still satisfies "method + explicit linkage + actionability" and depends on no reserved quantity.

---

## 13. "What we will not do" — the forbidden list (published with the pre-registration)

> **We will not do the following, and we name the owners so that a reviewer can check we stayed out of their lane.**

| We will not | Because it belongs to | Owner / freeze |
|---|---|---|
| Estimate a Combine-to-Sunday **translation coefficient** for any kinematic quantity | radozaprazny (a)(b) | frozen 2026-11-06T21:57:33Z, SHA-256 public |
| Estimate **attempt-to-attempt** or **split-half reliability**, or any **reliability ceiling**, for game-tracking traits | radozaprazny (c); Onyebu | 2026-11-06 / 2026-11-15 freezes |
| Compute the **increment of Combine-tracking kinematics over the official stopwatch** values (in particular for the forty-yard dash) | radozaprazny (d) | 2026-11-06T21:57:33Z |
| Relate **game-side kinematics** to NGS or any game outcome as a predictive model | radozaprazny (e) | 2026-11-06T21:57:33Z |
| Fit a **rookie → second-season growth** model | radozaprazny (f) | 2026-11-06T21:57:33Z |
| Estimate how many **snaps** are needed to reach Combine-grade reliability | radozaprazny (g) | 2026-11-06T21:57:33Z |
| Test whether the **draft market** follows Combine signals | radozaprazny (h) | 2026-11-06T21:57:33Z |
| Compute **Frenet–Serret curvature / Speed Tax**, or apply **Heckman**-style selection correction | pablodiegoo | public dataset "Kinematic Valuation Atlas" |
| Model **WR route-running kinematics → separation** | zikuanqi | public notebook `combine-route-running-predicts-nfl-separation` |
| Claim any finding about the **information in the acceleration curve beyond the forty** | Dilip Teneti | public discussion 760108 |
| Model **interior DL burst → pressure / sacks**, or the **role-allocation / cap-efficiency** gap | PatrickMockridge | public repo + Kaggle notebook |
| Model **DB back-pedal break speed retention → EPA**, or censoring at 5.5 s as a contribution | ptkguedes | public repo (his amendment A3) |
| Publish **per-drill descriptive correlation tables** or a **reliability map** as our contribution | nailong (Kaggle `vkmxoa`) | public notebook "What the Combine Actually Measures", 2026-10-22 |
| Model **CURL-drill movement → rookie separation** | fireaideveloper | public notebook "Beyond the Stopwatch: Does Curl-Drill Movement Travel to Rookie Separation?", `https://www.kaggle.com/code/fireaideveloper/beyond-the-stopwatch-curl-to-nfl` |
| Publish the **510-player position distribution table** as our contribution | Paul Tallon | public Quarto document, 2026-11-10 |
| **Attribute any duration figure, threshold or definition to its true author** — in particular: never write 5.5 s as an official figure (it is ptkguedes's own censoring window), never write 5.9 / 11.5 / 10.0 s as the host's (they are the questioner's own measurements), never write that Combine BALL data "exists only for 2025" as an official statement (the host said only `due to data availability`) | attribution discipline (this plan, §8.2) | §8.2; the official record shows the host gave only the drill's phase definition and `uniquely different by attempt` |
| Use **previous-edition BDB data** as the core of the analysis, or as the primary evidence for any claim | official 759641 (Addison Howard): `you can use previous BDB data to augment 2027 BDB work … however the judges are primarily focused on submissions that predominantly use the data provided as the core of their submission` | Our inputs are the 2027 competition CSVs only; earlier editions appear as background, never as a data source |
| Redistribute the **raw competition data** in any form (raw frames in a CSV, a parquet, a notebook output) | Rules §2.4(b) + CC BY-NC 4.0 | `You agree not to transmit, duplicate, publish, redistribute or otherwise provide or make available the Competition Data to any party not participating in the Competition.` — **this is the one thing that stays forbidden** (764828) |
| Publish **player-level derived records** (a derived feature dataset) | our own default, not an official prohibition | **Default: not published.** Attaching a private derived dataset to the public notebook is an officially permitted route (`It's permitted, but at the end of the competition any Kaggle datasets attached to your notebook will also become public.`, 764828) — **we keep that as a pre-freeze option, not a commitment, and we do not attach one by default.** Aggregate statistics in the writeup are a separate matter and are published. |
| Publish a **reproducible high-scoring pipeline** before the deadline | the 2026 Prediction precedent | plan + hashes are public; results are not |

---

## 14. Review-preference mapping (brief §4.3) and the shape constraint

**The official rubric, verbatim** (https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview/evaluation):
> `All Writeups are evaluated on the following four components, where 0 is the lowest and 10 is the highest.`
> `Judges will consist of analytics staffers working for the 32 NFL teams or player tracking vendors that work with NFL teams. Scores will be summarized using a weighted average based on the percentages above.`
> `Tom Bliss — Data Scientist, National Football League`

| Component | Weight | The official questions, and how our plan answers them |
|---|---|---|
| **Football Score** | **30%** | *"Would NFL teams (or the league office) be able to use these results on a week-to-week basis?"* · *"Does the analysis account for variables that make football data complex?"* · *"Are the ideas unique?"* → our deliverable is a **protocol and a decision table** ("which drills may be compared across drafts, which must not be, and if you may only measure three, which three"). Week-to-week usable = the standardised protocol; football complexity = per-position classes, coverage, truncation, one-take depth; uniqueness = §9.10. |
| **Data Science Score** | **30%** | *"Is the work correct?"* · *"Are claims backed up by data?"* · *"Are the statistical models appropriate given the data?"* · *"Are the analytical applications innovative?"* → the frozen plan, the hashes, the host-verbatim quotes and the detection floor answer the first two; the third is why **we fit no model at all** (§1); the fourth is the Layer A′ measurement-redundancy ranking. |
| **Writeup Score** | **20%** | *"Is the Writeup well-written?"* · *"Is the Writeup easy to follow?"* · *"Is the motivation (metric, player evaluation, etc) clearly defined?"* → one-line motivation: *the measurement may be less stable than the signal everyone is analysing*. |
| **Data Visualization Score** | **20%** | *"Are the charts and tables provided accessible?"* · *"Are the charts and tables accurate?"* · *"Are the charts and tables innovative?"* → the eight artifacts of §6, each traceable to a frozen cell, with the tracking-usage evidence list (§2.6.1) as the accuracy backbone. |

**Football Score (30%) is a shape constraint, not a score to chase.** Our deliverable is a **protocol and a decision table** — "which drills may be compared across drafts, which must not be, and if you may only measure three, which three" — not a table of p-values. Every statistic in §5 exists to produce a green/yellow/red verdict; none is a headline result on its own.

**Scale, for calibration (official sidebar):** 15,007 Entrants, 1,031 Participants, 989 Teams, 989 Submissions — the four counters of the official Overview sidebar as read on 2026-12-10, archived verbatim in `competitions/nfl-official-pages-verbatim-2026-12-10.md` lines 253–261. They are live counters that grow with registration, so any citation states the date it was read, and they are four separate figures rather than one quoted line; `Does not award Points or Medals`. Registration is wide; the field that actually writes a writeup is ~900 submissions. And note what changed this year: **the 2026 Analytics edition had no pass/fail gate table at all — the two gates are new in 2027.** We therefore treat both gates as hard, and we treat the *explicit linkage* (Gate 1) as a deliverable to be designed, not as a formality to be asserted.

How the five directly relevant, verified reviewer preferences are met:
1. **Write Limitations proactively** → §5.3 detection floor (a "we cannot detect shifts smaller than X" statement), §3 locator discipline, §8 attribution discipline, and a Limitations section listing every rule we applied and every quantity we refused to estimate.
2. **Actionability is scored separately** → the artifact is a **standardised protocol checklist** for a scouting lead (what may be compared, what may not, what to record next season) plus a **"measure only three" priority table** with cost columns.
3. **Start from a counterintuitive, challengeable hypothesis** → the opening hypothesis is the inverse of the field's habit: *the stability of the measurement may matter more than the strength of the signal* — and it is stated so that a null is a publishable result, not a failure.
4. **The metric must be a category that did not exist before** → **drill × drill × year comparability classification (green / yellow / red), together with a measurement-budget priority table**, does not appear in any published entry we checked; it is a protocol, not a renamed correlation. **Note what we do not claim:** *auditing the data before interpreting it* has been done — fireaideveloper's notebook does exactly that — so the claim is about the **verdict artefact and the budget ordering**, not about the audit itself.
5. **Deliverables a coach can use** → the protocol checklist and the priority table are usable without our code.

---

## 15. Not found / to be confirmed (no guessing)

1. **The four weights and the two gate criteria — RESOLVED, now official verbatim** (§2.6, §14); the earlier "aggregator transcription" caveat is gone. **Two things remain open and are handled as open, not as facts.** (i) *The consequence of failing a gate*: the official text marks each gate `[PASS/FAIL]` and **does not state that failing one is automatic disqualification** — the strongest support is the general rule that submissions not meeting the Requirements may be voided or the entrant disqualified, and that a non-compliant winning submission may be disqualified or required to remediate within one week. We label that as our reading and plan as if both gates must pass. (ii) *Whether an explicitly-linked but statistically non-significant result satisfies Gate 1*: **unanswered by the host** — asked on discussion 760644, where only the two outcome-metric answers were posted. Our null rule (§2.4) is to complete the linkage and report its uncertainty either way, and to disclose the unanswered question in Limitations.
2. **Verbatim host answers to the host threads — CLOSED on 2026-12-05.** The five original threads plus radozaprazny's 756623, the competitor entries, and the later batches — including the three that change this plan (746425 on the appendix, 751165 on the drill protocols, 764828 on publishing derived statistics) — were read from the rendered pages and recorded verbatim in `competitions/nfl-host-verbatim.md` (now §1–§7h, twenty-odd threads). **§3, §4.1, §8.2, §8.2b, §9, §11 and §15.1 now quote instead of transcribe.** Two sentences in this plan still rest on a **transcription** rather than a quote, and both are marked where they appear: nailong's eight pre-specified tests and their item-by-item content (his notebook body does not render), and Paul Tallon's position counts (only his document header was read).
3. **The official Writeup template's required section list** (beyond ≤2,000 words, <10 tables/figures, public notebook, track selection) — not found.
4. **The full field list of the official `combine_tracking.csv`** — **the official file has 14 columns**; the "24 columns" that circulates describes an *extracted feature table* (nailong's log: `event features: 6310 attempts x 24 columns`). Beyond the published feature names we have not found the complete official field list, so a field dictionary must be built locally; the width of our own extracted feature table is stated at freeze. **All of these figures are quoted from the official Data page and are re-checked against the real zip before the freeze** (§3, data-layout discipline).
5. **Why the 2024 back-pedal records are shorter** — host did not say (post 757318).
6. **Whether a pre-registration counts towards the score — CLOSED, and the answer is no.** Kaggle Staff (Addison Howard, pinned post 759621): `To be clear: these posts aren't needed, and judges won't consider them. … Forum posts have no effect on judging.` → **we must not argue "we pre-registered, therefore we are more credible"** — the organizer's own staff say the opposite in public. The freeze is our **self-discipline** and our CHANGELOG's authority; the evidence a judge reads is the **commit hash and date cited in the writeup** (§10, §10.1, §15.1).
7. **The 2027 submission form fields** — require login.
8. **The eight `player_career_successes.csv` metric names — CLOSED on 2026-12-05.** The names are confirmed verbatim from the official Data page (<https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data>): `career_offensive_snaps`, `career_defensive_snaps`, `career_special_teams_snaps`, `career_games_active`, `career_games_started`, `ap_all_pro_1st_team`, `ap_all_pro_2nd_team`, `pro_bowl_original_ballot` (plus the key `nfl_id`); the host confirms the season scope, thread 752544: `The successes are regular season only.` → the Layer A′ outcome is therefore a **regular-season** quantity by definition, and no sort-order fallback is needed.
9. **Whether an AI assistant may privately process the raw competition data — partly answered, and the remainder is a decision for us, not for the host.** Paul Mooney (Kaggle Staff, thread 747086, verbatim): `A private cloud workspace and an AI coding assistant are both fine. External tools and models, LLMs included, are allowed under General Rules §2.6, as long as they're reasonably accessible and low cost.` → tools are fine; **what that thread did not answer** is the data-custody half (supplier retention, model training, who inside the vendor can see it). **Open operational decision for Eason:** whether raw frames ever leave our machine in an assistant call. The rule that does not bend is Rules §2.4(b) — the Competition Data is not transmitted to anyone outside the competition — so the conservative reading is that the raw CSVs stay on our machine and only code, schemas and aggregate counts go into a tool.

### 15.1 Three official answers that shape the submission (not the analysis)

1. **The prize tiers are not one prize** (thread 746425, Tom Bliss): `The initial submissions are graded and awarded before combine travel planning, so someone who does not travel could still win a prize.` and `The Indianapolis presentation cannot be given remotely and any winning participant who does not come to Indianapolis would be ineligible for the grand prize.` → **track and finalist prizes (up to $10,000 each) are independent of travel; the Grand Prize ($10,000) requires being in Indianapolis.** For an independent developer who may not travel, we plan for the $10,000 finalist tier and treat the Grand Prize as on-site only. *This is our own expectation model, not a claim we put in the writeup.*
2. **The appendix is outside the limits** (thread 746425): `Yes — the limits apply to the writeup only (not including any sort of appendix in the writeup itself)` → §6.1, and it changes what the body has to carry.
3. **The core must be the 2027 data** (thread 759641, Tom Bliss and Addison Howard): `While any public/external data is allowed, your submission should focus on the data from the 2027 Big Data Bowl.` / `you can use previous BDB data to augment 2027 BDB work … however the judges are primarily focused on submissions that predominantly use the data provided as the core of their submission` → §13.

### 15.2 The competition rules we accepted on 2026-12-10 — what they oblige us to do

Eason accepted the competition terms in the Kaggle browser on 2026-12-10 so that the data could be downloaded. The full dialog was captured verbatim into `competitions/nfl-join-dialog-verbatim-2026-12-10.md` (**[V]**, 238 lines, read from the rendered page). These are the clauses that change what we must do, not a summary of the whole agreement.

- **The prize structure, verbatim.** `TOTAL PRIZES AVAILABLE: $100,000` — **Open Track ($45,000)**: `Finalists (3): $10,000 each`, `Runners-Up (3): $5,000 each`; **University Track ($45,000)**: the same two lines; **Grand Prize ($10,000)**: `Combine Presentation Winner (1): $10,000`. And: `Each of the finalists from the Open and University tracks will receive an invitation to present at the 2027 NFL Scouting Combine, where one team will win an additional $10,000 Grand Prize. Submissions should not be made directly to the Grand Prize track, as it represents an additional award available only to invited Finalists.` → **the Open Track's six prizes are 3 × $10,000 and 3 × $5,000; the Grand Prize is not a track you can enter.** §15.1 item 1 is now backed by the rules themselves and not only by the forum thread.
- **The writeup becomes public and CC BY 4.0, attributed to our display name.** `When the hackathon closes, your writeup will be licensed under CC BY 4.0, and be publicly available on Kaggle, attributed to your current Kaggle display name. If you need to update that attribution later, reach out to support@kaggle.com.` → **the writeup is a public document under an open licence, and it will carry the Kaggle display name `qinheyieason`.** This settles where the pre-registration disclosure lives: **§10's commit hash and freeze date go in the writeup body** (which the rules make public) and the repository holds the CHANGELOG. It also means the writeup cannot carry anything we would not want read in public, and it cannot be withdrawn after the close.
- **Identity verification is required to submit, and it is a personal act.** The competition page carries `This competition requires identity verification` / `To submit to this competition, you'll need to verify your identity.` → **the Persona verification must be completed by Eason personally**; no agent can do it, and it is on the critical path for 01/06. Until it is done the account can read the data and the forum, but the submission itself is blocked.
- **A foreign winner files a W-8BEN, and the payment clock starts from the paperwork, not from the submission.** `Sign and return all Prize acceptance documents as may be required by Competition Sponsor or Kaggle, including without limitation: (a) eligibility certifications; (b) licenses, releases and other agreements required under the Rules; and (c) U.S. tax forms (such as IRS Form W-9 if U.S. resident, IRS Form W-8BEN if foreign resident, or future equivalents).` and `Potential winners must return all required Prize acceptance documents within two (2) weeks following notification of such required documents, or such potential winner will be deemed to have forfeited the prize and another potential winner will be selected. Prize(s) will be awarded within approximately thirty (30) days after receipt by Competition Sponsor or Kaggle of the required Prize acceptance documents.` → **no date is written into any of our materials.** We state the *rule* (acceptance documents within two weeks of notification; payment approximately thirty days after their receipt) and never a projected date.
- **The prize may not be awardable in our country, and the host may substitute.** `Competitions are open to residents of the United States and worldwide, except that if you are a resident of Crimea, so-called Donetsk People's Republic (DNR) or Luhansk People's Republic (LNR), Cuba, Iran, North Korea, or are subject to U.S. export controls or sanctions, you may not enter the Competition.` and `The Competition Host reserves the right to forego or award alternative Prizes where needed to comply with local laws. If a winner is located in a country where prizes cannot be awarded, then they are not eligible to receive a prize.` → **this is a live risk for a China-based entrant and it is Eason's own eligibility to confirm, not ours.** It is recorded here so that the decision to enter was taken with the clause read, not after a win.
- **External data is allowed under a stated condition, so our self-restriction is a choice and is labelled as one.** `You may use data other than the Competition Data ("External Data") to develop and test your Submissions. However, you will ensure the External Data is either publicly available and equally accessible to use by all Participants of the Competition for purposes of the competition at no cost to the other Participants, or satisfies the Reasonableness criteria as outlined in Section 2.6.b below.` → the public enrichment dataset audited in `competitions/nfl-public-enrichment-audit-2026-12-05.md` satisfies the first branch (public, free, equally accessible). **§8.3.4 therefore keeps the derived dataset out of the reported estimates as our own discipline, and the plan must say so rather than implying the rules forbid it.** Our appendix disclosure of that dataset's author also stays, because the author is a participant in this competition and works the same question.
- **LLM cost is judged against a reasonableness standard.** `The Host will assess the excessive cost concern by applying a "Reasonableness" standard (the "Reasonableness Standard"). The Reasonableness Standard will be determined and applied by the Host in light of things like cost thresholds and accessibility.` and `a small subscription charge to use additional elements of a large language model such as Gemini Advanced are acceptable if meeting the Reasonableness Standard of Sec. 8.2. Purchasing a license to use a proprietary dataset that exceeds the cost of a prize in the competition would not be considered reasonable.` → **the NFL pipeline uses no paid model and no paid data at all** (standard-library Python over the official CSVs), so the question does not arise for this submission. The LLM and external-tool question in §15 item 9 is about the Cognizant submission, and the same standard applies there.
- **The winner obligations are scoped to winners, and the licence obligation is not.** `Open Source: You hereby license and will license your winning Submission and the source code used to generate the Submission under an Open Source Initiative-approved license` → the OSI obligation attaches to a **winning** submission, not to every entry. Our repository is public anyway, so nothing changes for us, but the writeup must not misdescribe the obligation as applying to all participants.
- **The data licence is non-commercial, and the rules name the forums as a permitted place to use it.** `DATA ACCESS AND USE: CC BY-NC 4.0`, `You may access and use the Competition Data for non-commercial purposes only, including for participating in the Competition and on Kaggle.com forums, and for academic research and education.` → **posting derived aggregate statistics on the Kaggle forum is inside the licence.** That is the one channel where the pre-registration disclosure could have been published before the writeup opens; §10 still prefers the writeup, because §9's own finding is that forum posts have no effect on judging.

---

## 16. One-page quick reference

- **Today 12/05:** Kaggle account + token → `scripts/fetch_data.sh` → field dictionary → **log in and screenshot Evaluation + Submission Instructions** (closes the rubric gap).
- **12/06:** re-open the five host threads, quote them verbatim.
- **12/07:** `scripts/coverage_check.py` + `scripts/shuffle_dryrun.sh` (shuffled, anonymised, results not read).
- **12/08–12/12 (ICPC window, 1.5–2 h/day):** Layer A plan + thresholds + drill list + `hypotheses.json` → **freeze A on 12/12**.
- **12/13–12/20:** bootstrap / shrinkage / LODO / Layer A′ → **freeze rev. 4 on 12/20**, then the first real-identity run.
- **Three rules that must never be broken:** ① touch none of the §13 forbidden list; ② official wording comes only from the host thread numbers, never from a third party's self-numbered "A1–A6"; ③ redistribute no raw competition data and publish no reproducible high-scoring pipeline — the raw frames never leave; aggregate statistics are public by design (764828); the player-level derived-record layer is off unless we decide to attach it before the freeze.

---

## 17. Appendix — our claims ↔ the other entries' own words (13 rows)

> **What this appendix is.** A judge who wants to check that we stayed out of other people's lane should not
> have to trust our summary of their work: every row below pairs **one of our claims** with **the other
> entry's own published words**, a **proof-strength boundary**, and **what we changed**. It is the appendix
> form of §9, and it is the first thing we would hand a reviewer who asks "how do you know this was not
> already done?"
>
> Source: `competitions/nfl-host-verbatim.md` §0.3, read verbatim on 2026-12-05. **Every quoted clause is the
> other party's own published text; every link is the canonical thread or repository URL.** Where the
> original text was not readable to us, the row says so instead of paraphrasing.

## 0.3 「我们的主张 ↔ 对方原文证据」对照表（可直接进 writeup 附录）

| # | 我们的主张（Layer A / A′ / B） | 对方原文（逐字 + 链接） | 证明力边界 | 我们改了什么 |
|---|---|---|---|---|
| 1 | 我们不做「同一运动量在两个场景」的平移系数 | radozaprazny 756623：`per position group the translation coefficient`（[原文](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/756623)） | 证明他**登记**了该量，不证明他做完了 | §9.1(b) 逐字引用；Addendum v0.4 的冻结时刻一并引出。 |
| 2 | 我们不做比赛内 attempt/split-half 信度与可靠性上限 | radozaprazny 756623：`its reliability ceiling from attempt-to-attempt and split-half reliabilities`；**Onyebu 759432**：`the split-half reliability of player-level movement traits from regular-season game tracking, by position group`；**Onyebu 759441**：`the split-half reliability of in-game movement traits after body size and sub-position are removed` | 同上 | **双重占位**：rado 与 Onyebu 各占一半，两处都写明。 |
| 3 | 我们不做「四十码量相对官方秒表的增量」 | radozaprazny 756623：`the increment over the official stopwatch numbers with an out-of-time test on the 2025 class`；**zikuanqi** `extra_analyses.py`：`A. forty vs movement features for predicting route-level separation (beyond the stopwatch)`；**nailong** 目录：`4b. Instrument check: hand timing vs tracking off the line` | zikuanqi 的 A 项是**做完了并有结论**（`movement subsumes the forty`） | §9.1(d) 逐字引用，并加 zikuanqi 与 nailong 两处；**Layer B 的表述已收紧**——我们不再声称「没人做过」。 |
| 4 | 我们不做比赛侧运动量→NGS 结果的关联 | radozaprazny 756623：`the link from game kinematics to NGS outcomes (screens excluded)`；**PatrickMockridge PREREGISTRATION.md H4**：`add out-of-time predictive value for \`C\` beyond draft capital + public Combine metrics` | H4 是**已冻结的假设**，有逐字 | §9.1(e) 逐字引用；§9.5 补引 Mockridge 的 H4 与 P3「incremental gate」。 |
| 5 | 我们不做新秀→第二季成长模型 | radozaprazny 756623：`a development model from rookie to second season`；**zikuanqi** `career_validation.py`：`does the Combine movement signature add predictive value for career success beyond draft capital + traditional combine numbers?` | zikuanqi 是 WR 范围 | §9.1(f) 逐字引用，并加 zikuanqi 一行。 |
| 6 | 我们不做「需要多少 snap/game 才够」 | radozaprazny 756623：`how many snaps are needed to match the Combine's reliability`；Onyebu 759441：`(b) the reliability of the same traits measured from a small number of games` | — | §9.1(g) 逐字引用，并加 Onyebu 759441。 |
| 7 | 我们不碰选秀市场/顺位 | radozaprazny 756623：`whether the draft market (Grinding the Mocks expected draft position) moved on the same quantities`；**pablodiegoo** 数据集描述：`prices those continuous sensor traits against NFL Draft pick order (log1p(draft_overall_pick)) and corrects for regular-season snap selection bias (n = 114 ...)`；**nailong** 目录：`5. Market check` | pablodiegoo 是**公开数据集**（非预注册） | §9.1(h) 逐字引用，并补 pablodiegoo 与 nailong 两处；**我们不碰任何顺位或合同数据**。 |
| 8 | 我们不做逐 drill 的 Combine→比赛内表现关联（Layer A′ 只做可比性审计） | **Onyebu 759436**：`(b) one drill-specific Combine-to-game movement link for a single position group` | 他已冻结该量 | **最重的一条**：§9.1 与 writeup 的「我们与 Onyebu 的差别」按对象写——**我们估计的是跨年测量可比性，不是表现关联；覆盖全部 drill × 全部位置，不是单一 drill、单一位置组**。 |
| 9 | 我们的 2024 截断不是发现 | **提问者 Billault 在 757318 主帖自报**（2023 11.5 s / 2024 5.9 s / 2025 10.0 s，n=239）＋ ptkguedes `README.md` 第 167 行 ＋ `RULES_CHECKLIST.md` 第 221 行；**host 只给相位定义**（§3、§4.1） | 官方只给相位定义，从未给时长口径 | 归因纪律不变：**5.5 秒标明是第三方自编**（§8.2）；截断观测标明是提问者自报 |
| 10 | 我们的加速曲线/加速量不作预测因子 | Teneti 760108：`tested four pre-declared hypotheses — playing time, success rate, availability, and explosive-play rate` + `nothing detectable` + `powered to find effects of about 0.21 SD or larger` | 结果帖，**无预注册哈希** | §9.4 逐字引用；**我们只引他做了什么，不引他冻结了什么**（他的帖不是预注册帖）；检测力下限的做法按他抄，来源已注明。 |
| 11 | 我们不做曲率/Speed Tax/Heckman | pablodiegoo 数据集副标题：`10 Hz Combine Frenet-Serret curvature, Speed Tax & Heckman draft alpha (n=510)` + 描述里的 `Frenet-Serret planar curvature (κ(t))`、`centripetal acceleration (a_c = v^2 κ)` | 公开数据集，非预注册 | §9.2 逐字引用；「510 rows × 19 columns」**未核实**，已如实标注。 |
| 12 | 我们的 Layer A 输出是分类表，不是描述统计 | nailong 目录含 `3. Reliability map`／`4b. Instrument check`／`5. Market check` | 公开 notebook | **§9.7 已改写**：非重叠论证基于**输出对象**（绿灯/黄灯/红灯可比性判定 + 标准化协议），不基于「他没做什么」。 |
| 13 | 我们的预注册公开方式 | Kaggle Staff 759621：`these posts aren't needed, and judges won't consider them` / `Forum posts have no effect on judging` / `Commit to a git repository and cite the commit hash and date in your writeup` | 官方工作人员 | **披露方式已改**：不发论坛哈希帖，改 git commit + writeup 自述；不让任何代理代发帖。 |

**How to read the proof-strength column.** Three different things are being proved across these rows, and the
column keeps them apart on purpose: **what someone registered** (a quantity was claimed before the result was
known), **what someone published** (a result exists), and **what someone did** (the code and outputs behind a
result). We can prove the first two from public pages. The third is often not public yet — radozaprazny's
frozen files are released only with his writeup — and where it is not, we say so rather than implying it.
