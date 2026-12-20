# Layer A - cross year comparability of the Combine drill attempts

This layer decides, for every drill of the Combine tracking file, whether the attempts of the three draft years may be compared with each other. It reports what was measured and the verdict that follows; it does not convert the measurements into anything else.

## 1. What was run

* Code: `nfl/scripts/layer_a/`, run with `python3 nfl/scripts/layer_a/run_layer_a.py`.
* The run on the repository data folder needs the flag `--confirm-freeze`, because the analysis is pre-registered and the statistics of this layer are run only after the public freeze. `--smoke` parses the schema and counts only, writes no file and computes no statistic.
* Data: the official Combine CSVs in the data folder, listed in section 2.
* Seed of the resampling: **20261210**. Number of resamples of every interval: **2000**. Interval level: **5%** percentile bootstrap.
* Run at: 2026-12-21 01:45:42.
* Every number in this report is measured by this script from the official files unless a line says otherwise. The two host statements in section 12 are quoted from the competition discussion threads they name.

## 2. Data read

| file | role | rows | unit |
| --- | --- | --- | --- |
| combine_tracking.csv | tracking frames of the drill attempts | 463189 | rows |
| combine_results.csv | position class of every athlete | 510 | rows |
| players.csv | draft class and fine position of every athlete | 510 | rows |

The tracking file holds **463,189** rows, which is our own measurement of the file and not an official figure. The official figure published on the competition data page is **6,310** drill attempts, one attempt being a distinct (event_id, nfl_id, drill_name, attempt) group; the attempt count measured here is **6,310**. The attempt key needs the event id: without it the same file yields **6,301** groups, and the two counts differ whenever one attempt appears under more than one event.

* Athletes in the tracking file: **510**. Athletes in `players.csv`: **510**. Athletes in `combine_results.csv`: **510**. Athletes without a position class: **0**.
* Position classes: **5** (DB, DL, OL, TE, WR). The finer `nfl_position` of `players.csv` is not used for stratification.
* Distinct drill names: **56**. Cells `(drill_name, draft_year)`: **140**. Attempts that carry a ball frame: **551**.

## 3. Definitions, units and what each number means

* **Cell** - one `(drill_name, draft_year)` pair. A drill of the tables is one row; the numbers of a drill row are the totals of its cells unless the column says otherwise.
* **Attempt** - one distinct `(event_id, nfl_id, drill_name, attempt)` group of rows. The event id belongs to the key: the same athlete, drill and attempt number occurs under more than one event.
* **Attempt duration** - `max(time) - min(time)` of the attempt, in **seconds**. The timestamps are parsed into numbers before the subtraction, so an attempt that crosses midnight keeps its true length. The unit is the span of the tracking frames of one attempt at the 10 Hz sampling rate of the file. It is not the clock time of a whole drill and it is not the published duration of a drill.
* **Two durations per attempt** - the combined span keeps every row of the attempt, the player only span keeps the rows of the athlete and drops the rows of the ball the athlete carries. Both are reported. The three timed drills (`FORTY_YARD_DASH`, `THREE_CONE_DRILL`, `SHORT_SHUTTLE`) carry no ball frame, so the two spans are equal there.
* **Athlete metric `m(a, d, y)`** - the median of the athlete's player only attempt durations inside one cell. With a single attempt the metric is that attempt's duration. Every comparability statistic below is computed on this metric, never on the raw attempt durations. The duration median and the duration inter quartile range are the two exceptions: they are computed on attempt durations and are labelled as such.
* **Counts** - `n_attempts` is the number of attempts of the cell, `n_athletes` the number of athletes with at least one attempt in it, `attempts_per_athlete` their ratio and `n_positions` the number of position classes that hold at least one athlete of the cell.
* **Position class** - `combine_position` of `combine_results.csv`: DB, DL, OL, TE, WR.
* **Coverage** - the athletes of the year who did the drill over the athletes of the same draft year whose position class is one of the classes the drill draws on. The set of eligible position classes `P(d)` is a property of the drill and is built from its participants in any year, so it does not change with the year; the denominator counts the athletes of **that year** inside that set. The denominator therefore does not follow the participation of the year, and the three years of a drill are built on the same eligible population. A year in which the drill does not appear has a coverage of zero over the eligible athletes of that year; a year without eligible athletes has a coverage of n/a.
* **Class mean shift** - `(mean(m | p, y2) - mean(m | p, y1)) / pooled SD`, with the pooled SD the square root of the mean of the two sample variances of the class. The unit is pooled standard deviations of the athlete metric.
* **Log variance ratio** - `log(var(m | p, y2) / var(m | p, y1))` of the athlete metric inside a position class. The unit is the natural logarithm of a ratio, so 0.20 is a factor of about 1.22 on the variance.
* **Rank separation `rank_separation_r`** - the rank-biserial correlation of the athlete metric between two years inside one position class: the metric of both years is pooled and ranked, and `r = 2U / (n1 * n2) - 1` with `U` the Mann-Whitney count of the pairs in which an athlete of the second year beats an athlete of the first year, ties counted as half a pair. The value lies in [-1, 1]; 0 means the two years are indistinguishable in the rank order of the class. The three draft classes do not overlap, so no athlete is measured twice and no individual level pairing between two years exists; the statistic therefore compares the rank order of the two cohorts rather than the same athletes. The p value is the normal approximation of the Mann-Whitney test with continuity correction and the correction of the tied ranks. Section 13 gives the auxiliary scale that sits beside it and the derivation of the threshold.
* **Year pairs** - the three unordered pairs of the draft years 2023, 2024 and 2025. Every statistic is reported for each pair; the columns of the drill table hold the worst value over the pairs.
* **Year pairs without a position class** - a year pair carries the invariance statistics of a drill as soon as one position class has usable members in it. A pair with no usable class is reported as n/a with the reason and is listed in section 10. The skill drills are grouped by position, so a year pair usually holds a single position class: **51** of the **56** drills of this run have only single class pairs, and **11** have a pair without any usable class at all.
* **Small cells** - a position class with fewer than 10 athletes in one of the two years is reported but kept out of the pass and fail rules. The excluded classes and the reason are listed in section 10 and marked in the tables of sections 4 and 5.
* **Intervals** - every interval is the percentile interval of **2000** resamples. The resampling is stratified by position class and the athlete is the unit that is drawn, so all the attempts of one athlete move together and one athlete cannot inflate the precision.
* **Family correction** - the Holm-Bonferroni step down correction is applied to the family of drill by metric tests of the three inferential statistics, the class mean shift, the log variance ratio and the rank separation. The coverage rules and the censoring rules are data integrity checks and are not corrected.
* **Detection limit** - the smallest class mean difference the test can detect with 80% power at the 5% level, from the measured variance and the measured sample sizes of the two years of the class.
* **Censoring** - a year is cut at the top when its 95th percentile of the attempt durations is below 75% of the median of the 95th percentiles of the other two years, or when the largest gap between neighbouring sorted durations takes more than 15% of the range of the distribution and at least 5% of the attempts still sit above that gap. A comparison of two durations carries a tolerance of 1e-06 seconds, the resolution of the timestamps of the file, so a value that ties with a limit is not flagged.
* **Empty cells** - a statistic that cannot be computed is written as n/a with the reason. No cell is dropped and nothing is imputed.

## 4. Cell table, one row per drill and year

One row per `(drill_name, draft_year)` cell. `coverage` is the share of the eligible athletes of that year who did the drill, `coverage_eligible` the number of those athletes. `duration_median` and `duration_iqr` are attempt durations in **seconds** on the player only basis. `censored` is the censoring check of the cell. The last column names the position classes of the cell that the minimum cell rule keeps out of the rules.

| drill_name | draft_year | n_attempts | n_athletes | n_positions | coverage | coverage_eligible | duration_median (s) | duration_iqr (s) | attempts_per_athlete | censored | classes kept out of the rules |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023 | 35 | 35 | 1 | 1.000 | 35 | 7.00 | 0.65 | 1.00 | yes | none |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2024 | 51 | 50 | 1 | 1.000 | 50 | 6.20 | 1.20 | 1.02 | no | none |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2025 | 38 | 37 | 1 | 1.000 | 37 | 6.50 | 0.47 | 1.03 | no | none |
| BACK_PEDAL_AND_REACT | 2023 | 26 | 24 | 1 | 0.649 | 37 | 10.85 | 0.68 | 1.08 | no | none |
| BACK_PEDAL_AND_REACT | 2024 | 18 | 17 | 1 | 0.459 | 37 | 10.55 | 0.57 | 1.06 | yes | none |
| BACK_PEDAL_AND_REACT | 2025 | 18 | 18 | 1 | 0.409 | 44 | 9.95 | 0.88 | 1.00 | yes | none |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023 | 69 | 35 | 1 | 1.000 | 35 | 11.50 | 1.20 | 1.97 | no | none |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2024 | 99 | 50 | 1 | 1.000 | 50 | 5.90 | 0.50 | 1.98 | yes | none |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2025 | 73 | 37 | 1 | 1.000 | 37 | 10.00 | 1.00 | 1.97 | no | none |
| BLOCK_EXPLOSION | 2023 | 10 | 9 | 1 | 0.750 | 12 | 7.25 | 2.12 | 1.11 | no | TE (9 athletes) |
| BLOCK_EXPLOSION | 2024 | 13 | 13 | 1 | 1.000 | 13 | 5.80 | 2.30 | 1.00 | yes | none |
| BLOCK_EXPLOSION | 2025 | 17 | 17 | 1 | 1.000 | 17 | 4.60 | 0.80 | 1.00 | yes | none |
| BODY_CONTROL_DRILL | 2023 | 34 | 33 | 1 | 0.892 | 37 | 5.10 | 0.38 | 1.03 | yes | none |
| BODY_CONTROL_DRILL | 2024 | 36 | 36 | 1 | 0.973 | 37 | 6.25 | 0.93 | 1.00 | no | none |
| BODY_CONTROL_DRILL | 2025 | 43 | 42 | 1 | 0.955 | 44 | 5.50 | 0.45 | 1.02 | no | none |
| BOX_DRILL | 2023 | 36 | 35 | 1 | 1.000 | 35 | 7.10 | 0.40 | 1.03 | no | none |
| BOX_DRILL | 2024 | 51 | 50 | 1 | 1.000 | 50 | 7.50 | 0.65 | 1.02 | no | none |
| BOX_DRILL | 2025 | 38 | 37 | 1 | 1.000 | 37 | 7.55 | 0.40 | 1.03 | no | none |
| CIRCUS_ROUTE_LEFT | 2023 | 0 | 0 | 0 | 0.000 | 39 | n/a | n/a | n/a | n/a | none |
| CIRCUS_ROUTE_LEFT | 2024 | 0 | 0 | 0 | 0.000 | 31 | n/a | n/a | n/a | n/a | none |
| CIRCUS_ROUTE_LEFT | 2025 | 43 | 37 | 1 | 1.000 | 37 | 5.50 | 0.70 | 1.16 | no | none |
| COMEBACK_ROUTE_RIGHT | 2023 | 37 | 36 | 1 | 0.923 | 39 | 5.20 | 0.40 | 1.03 | yes | none |
| COMEBACK_ROUTE_RIGHT | 2024 | 33 | 28 | 1 | 0.903 | 31 | 5.00 | 0.40 | 1.18 | yes | none |
| COMEBACK_ROUTE_RIGHT | 2025 | 40 | 34 | 1 | 0.919 | 37 | 6.90 | 0.85 | 1.18 | yes | none |
| CORNER_ROUTE | 2023 | 1 | 1 | 1 | 0.083 | 12 | 6.50 | 0.00 | 1.00 | no | TE (1 athletes) |
| CORNER_ROUTE | 2024 | 26 | 13 | 1 | 1.000 | 13 | 7.30 | 0.50 | 2.00 | yes | none |
| CORNER_ROUTE | 2025 | 34 | 16 | 1 | 0.941 | 17 | 6.35 | 0.60 | 2.12 | no | none |
| CURL_ROUTE_RIGHT | 2023 | 43 | 37 | 1 | 0.949 | 39 | 5.30 | 0.75 | 1.16 | no | none |
| CURL_ROUTE_RIGHT | 2024 | 31 | 30 | 1 | 0.968 | 31 | 6.10 | 0.40 | 1.03 | no | none |
| CURL_ROUTE_RIGHT | 2025 | 36 | 36 | 1 | 0.973 | 37 | 5.30 | 0.43 | 1.00 | yes | none |
| DAGGER_ROUTE_LEFT | 2023 | 43 | 39 | 1 | 1.000 | 39 | 6.40 | 0.45 | 1.10 | no | none |
| DAGGER_ROUTE_LEFT | 2024 | 32 | 31 | 1 | 1.000 | 31 | 6.20 | 0.40 | 1.03 | no | none |
| DAGGER_ROUTE_LEFT | 2025 | 40 | 37 | 1 | 1.000 | 37 | 6.20 | 0.52 | 1.08 | yes | none |
| END_ZONE_FADE_RIGHT | 2023 | 0 | 0 | 0 | 0.000 | 12 | n/a | n/a | n/a | n/a | none |
| END_ZONE_FADE_RIGHT | 2024 | 16 | 13 | 1 | 1.000 | 13 | 3.95 | 0.33 | 1.23 | yes | none |
| END_ZONE_FADE_RIGHT | 2025 | 19 | 15 | 1 | 0.882 | 17 | 4.20 | 0.60 | 1.27 | no | none |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023 | 36 | 36 | 1 | 0.973 | 37 | 15.75 | 1.47 | 1.00 | no | none |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2024 | 46 | 46 | 1 | 1.000 | 46 | 16.00 | 2.25 | 1.00 | no | none |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2025 | 38 | 38 | 1 | 1.000 | 38 | 12.10 | 1.82 | 1.00 | no | none |
| FLAT_ROUTE_LEFT | 2023 | 12 | 12 | 1 | 1.000 | 12 | 5.00 | 0.23 | 1.00 | yes | none |
| FLAT_ROUTE_LEFT | 2024 | 13 | 13 | 1 | 1.000 | 13 | 5.60 | 0.70 | 1.00 | yes | none |
| FLAT_ROUTE_LEFT | 2025 | 17 | 17 | 1 | 1.000 | 17 | 4.80 | 0.30 | 1.00 | no | none |
| FORTY_YARD_DASH | 2023 | 262 | 138 | 5 | 0.863 | 160 | 5.00 | 0.47 | 1.90 | no | TE (9 athletes) |
| FORTY_YARD_DASH | 2024 | 269 | 147 | 5 | 0.831 | 177 | 5.00 | 0.40 | 1.83 | no | none |
| FORTY_YARD_DASH | 2025 | 262 | 133 | 5 | 0.769 | 173 | 5.10 | 0.40 | 1.97 | no | none |
| FOUR_BAG_AGILITY_DRILL | 2023 | 33 | 33 | 1 | 0.892 | 37 | 10.80 | 0.80 | 1.00 | no | none |
| FOUR_BAG_AGILITY_DRILL | 2024 | 35 | 35 | 1 | 0.946 | 37 | 11.00 | 1.75 | 1.00 | no | none |
| FOUR_BAG_AGILITY_DRILL | 2025 | 44 | 44 | 1 | 1.000 | 44 | 9.30 | 0.65 | 1.00 | no | none |
| FOUR_BAG_SHUFFLE_DRILL | 2023 | 3 | 3 | 1 | 0.081 | 37 | 12.30 | 0.75 | 1.00 | n/a | DL (3 athletes) |
| FOUR_BAG_SHUFFLE_DRILL | 2024 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| FOUR_BAG_SHUFFLE_DRILL | 2025 | 0 | 0 | 0 | 0.000 | 44 | n/a | n/a | n/a | n/a | none |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023 | 32 | 32 | 1 | 0.865 | 37 | 11.65 | 1.15 | 1.00 | no | none |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2024 | 36 | 36 | 1 | 0.973 | 37 | 13.10 | 1.10 | 1.00 | no | none |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2025 | 44 | 44 | 1 | 1.000 | 44 | 9.60 | 0.82 | 1.00 | no | none |
| GAUNTLET_DRILL | 2023 | 129 | 85 | 3 | 0.988 | 86 | 8.70 | 0.60 | 1.52 | no | none |
| GAUNTLET_DRILL | 2024 | 135 | 92 | 3 | 0.979 | 94 | 9.30 | 1.20 | 1.47 | no | none |
| GAUNTLET_DRILL | 2025 | 140 | 90 | 3 | 0.989 | 91 | 9.55 | 1.60 | 1.56 | no | none |
| GO_ROUTE_RIGHT | 2023 | 41 | 35 | 1 | 0.897 | 39 | 7.20 | 0.50 | 1.17 | no | none |
| GO_ROUTE_RIGHT | 2024 | 30 | 29 | 1 | 0.935 | 31 | 6.90 | 0.38 | 1.03 | no | none |
| GO_ROUTE_RIGHT | 2025 | 34 | 34 | 1 | 0.919 | 37 | 7.10 | 0.48 | 1.00 | yes | none |
| HOOK_ROUTE_RIGHT | 2023 | 14 | 11 | 1 | 0.917 | 12 | 5.95 | 0.70 | 1.27 | no | none |
| HOOK_ROUTE_RIGHT | 2024 | 13 | 13 | 1 | 1.000 | 13 | 6.60 | 0.60 | 1.00 | yes | none |
| HOOK_ROUTE_RIGHT | 2025 | 18 | 17 | 1 | 1.000 | 17 | 6.30 | 0.35 | 1.06 | yes | none |
| IN_ROUTE_LEFT | 2023 | 11 | 10 | 1 | 0.833 | 12 | 6.10 | 0.40 | 1.10 | yes | none |
| IN_ROUTE_LEFT | 2024 | 14 | 13 | 1 | 1.000 | 13 | 6.65 | 0.30 | 1.08 | yes | none |
| IN_ROUTE_LEFT | 2025 | 18 | 17 | 1 | 1.000 | 17 | 6.00 | 0.30 | 1.06 | no | none |
| LINE | 2023 | 50 | 33 | 1 | 0.943 | 35 | 7.00 | 0.20 | 1.52 | no | none |
| LINE | 2024 | 0 | 0 | 0 | 0.000 | 50 | n/a | n/a | n/a | n/a | none |
| LINE | 2025 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| LINE_DRILL | 2023 | 0 | 0 | 0 | 0.000 | 35 | n/a | n/a | n/a | n/a | none |
| LINE_DRILL | 2024 | 95 | 48 | 1 | 0.960 | 50 | 6.90 | 1.60 | 1.98 | no | none |
| LINE_DRILL | 2025 | 72 | 37 | 1 | 1.000 | 37 | 6.60 | 1.62 | 1.95 | no | none |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023 | 37 | 37 | 1 | 1.000 | 37 | 4.60 | 0.40 | 1.00 | no | none |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2024 | 23 | 23 | 1 | 0.500 | 46 | 3.80 | 0.40 | 1.00 | no | none |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2025 | 38 | 38 | 1 | 1.000 | 38 | 4.20 | 0.20 | 1.00 | yes | none |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023 | 35 | 35 | 1 | 0.946 | 37 | 3.90 | 0.60 | 1.00 | no | none |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2024 | 46 | 46 | 1 | 1.000 | 46 | 3.30 | 0.60 | 1.00 | yes | none |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2025 | 38 | 38 | 1 | 1.000 | 38 | 3.85 | 0.30 | 1.00 | no | none |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023 | 32 | 32 | 1 | 0.865 | 37 | 5.30 | 0.42 | 1.00 | no | none |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2024 | 23 | 23 | 1 | 0.500 | 46 | 4.90 | 0.45 | 1.00 | no | none |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2025 | 38 | 38 | 1 | 1.000 | 38 | 4.70 | 0.30 | 1.00 | no | none |
| OVER_SHOULDER_ADJUST | 2023 | 38 | 37 | 1 | 0.725 | 51 | 6.10 | 0.65 | 1.03 | no | none |
| OVER_SHOULDER_ADJUST | 2024 | 43 | 42 | 2 | 0.955 | 44 | 6.40 | 0.45 | 1.02 | no | none |
| OVER_SHOULDER_ADJUST | 2025 | 54 | 51 | 2 | 0.944 | 54 | 6.50 | 0.80 | 1.06 | no | none |
| OVER_THE_SHOULDER_ADJUST | 2023 | 12 | 12 | 1 | 1.000 | 12 | 6.15 | 0.55 | 1.00 | yes | none |
| OVER_THE_SHOULDER_ADJUST | 2024 | 0 | 0 | 0 | 0.000 | 13 | n/a | n/a | n/a | n/a | none |
| OVER_THE_SHOULDER_ADJUST | 2025 | 0 | 0 | 0 | 0.000 | 17 | n/a | n/a | n/a | n/a | none |
| PASS_PRO-MIRROR_DRILL | 2023 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| PASS_PRO-MIRROR_DRILL | 2024 | 46 | 46 | 1 | 1.000 | 46 | 8.60 | 1.20 | 1.00 | no | none |
| PASS_PRO-MIRROR_DRILL | 2025 | 38 | 38 | 1 | 1.000 | 38 | 7.95 | 0.83 | 1.00 | no | none |
| PASS_PRO_MIRROR_DRILL | 2023 | 37 | 37 | 1 | 1.000 | 37 | 8.80 | 1.60 | 1.00 | no | none |
| PASS_PRO_MIRROR_DRILL | 2024 | 0 | 0 | 0 | 0.000 | 46 | n/a | n/a | n/a | n/a | none |
| PASS_PRO_MIRROR_DRILL | 2025 | 0 | 0 | 0 | 0.000 | 38 | n/a | n/a | n/a | n/a | none |
| PASS_RUSH_DRILL | 2023 | 69 | 37 | 1 | 1.000 | 37 | 4.10 | 0.30 | 1.86 | no | none |
| PASS_RUSH_DRILL | 2024 | 67 | 37 | 1 | 1.000 | 37 | 4.40 | 0.30 | 1.81 | no | none |
| PASS_RUSH_DRILL | 2025 | 89 | 44 | 1 | 1.000 | 44 | 4.60 | 0.50 | 2.02 | no | none |
| PASS_RUSH_DROP | 2023 | 72 | 36 | 1 | 0.973 | 37 | 4.50 | 0.40 | 2.00 | no | none |
| PASS_RUSH_DROP | 2024 | 91 | 46 | 1 | 1.000 | 46 | 4.30 | 0.30 | 1.98 | no | none |
| PASS_RUSH_DROP | 2025 | 76 | 38 | 1 | 1.000 | 38 | 4.20 | 0.40 | 2.00 | no | none |
| POST_CORNER_ROUTE_LEFT | 2023 | 41 | 39 | 1 | 1.000 | 39 | 5.20 | 0.40 | 1.05 | no | none |
| POST_CORNER_ROUTE_LEFT | 2024 | 39 | 31 | 1 | 1.000 | 31 | 5.20 | 0.60 | 1.26 | no | none |
| POST_CORNER_ROUTE_LEFT | 2025 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| POST_CORNER_ROUTE_RIGHT | 2023 | 38 | 36 | 1 | 0.923 | 39 | 6.40 | 0.40 | 1.06 | yes | none |
| POST_CORNER_ROUTE_RIGHT | 2024 | 33 | 29 | 1 | 0.935 | 31 | 7.60 | 0.80 | 1.14 | no | none |
| POST_CORNER_ROUTE_RIGHT | 2025 | 40 | 31 | 1 | 0.838 | 37 | 7.00 | 0.52 | 1.29 | no | none |
| RED_ZONE_FADE_RIGHT | 2023 | 43 | 36 | 1 | 0.923 | 39 | 4.40 | 0.55 | 1.19 | no | none |
| RED_ZONE_FADE_RIGHT | 2024 | 36 | 29 | 1 | 0.935 | 31 | 4.35 | 0.62 | 1.24 | yes | none |
| RED_ZONE_FADE_RIGHT | 2025 | 33 | 33 | 1 | 0.892 | 37 | 4.10 | 0.40 | 1.00 | yes | none |
| RUN_AND_CLUB_DRILL | 2023 | 33 | 33 | 1 | 0.892 | 37 | 6.70 | 0.50 | 1.00 | no | none |
| RUN_AND_CLUB_DRILL | 2024 | 36 | 36 | 1 | 0.973 | 37 | 6.75 | 0.55 | 1.00 | no | none |
| RUN_AND_CLUB_DRILL | 2025 | 44 | 43 | 1 | 0.977 | 44 | 7.50 | 0.60 | 1.02 | no | none |
| RUN_THE_HOOP_DRILL | 2023 | 32 | 32 | 1 | 0.865 | 37 | 7.40 | 0.43 | 1.00 | no | none |
| RUN_THE_HOOP_DRILL | 2024 | 40 | 35 | 1 | 0.946 | 37 | 7.35 | 0.43 | 1.14 | no | none |
| RUN_THE_HOOP_DRILL | 2025 | 47 | 42 | 1 | 0.955 | 44 | 7.60 | 0.70 | 1.12 | no | none |
| SCREEN_DRILL | 2023 | 35 | 35 | 1 | 0.946 | 37 | 7.10 | 0.70 | 1.00 | no | none |
| SCREEN_DRILL | 2024 | 47 | 46 | 1 | 1.000 | 46 | 6.60 | 1.25 | 1.02 | no | none |
| SCREEN_DRILL | 2025 | 38 | 38 | 1 | 1.000 | 38 | 6.30 | 0.68 | 1.00 | yes | none |
| SHORT_SHUTTLE | 2023 | 65 | 46 | 5 | 0.287 | 160 | 4.90 | 0.40 | 1.41 | no | DB (9 athletes), DL (8 athletes), TE (4 athletes) |
| SHORT_SHUTTLE | 2024 | 84 | 61 | 5 | 0.345 | 177 | 5.20 | 0.45 | 1.38 | no | DB (9 athletes), TE (7 athletes), WR (8 athletes) |
| SHORT_SHUTTLE | 2025 | 74 | 63 | 5 | 0.364 | 173 | 5.00 | 0.60 | 1.17 | no | WR (9 athletes) |
| SHORT_ZONE_BREAKS | 2023 | 62 | 23 | 1 | 0.622 | 37 | 8.10 | 2.08 | 2.70 | no | none |
| SHORT_ZONE_BREAKS | 2024 | 57 | 17 | 1 | 0.459 | 37 | 6.00 | 2.50 | 3.35 | no | none |
| SHORT_ZONE_BREAKS | 2025 | 0 | 0 | 0 | 0.000 | 44 | n/a | n/a | n/a | n/a | none |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2023 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2024 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2025 | 20 | 20 | 1 | 0.455 | 44 | 11.40 | 1.93 | 1.00 | yes | none |
| SHORT_ZONE_BREAK_FORWARD | 2023 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| SHORT_ZONE_BREAK_FORWARD | 2024 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| SHORT_ZONE_BREAK_FORWARD | 2025 | 20 | 20 | 1 | 0.455 | 44 | 5.75 | 1.15 | 1.00 | yes | none |
| SHORT_ZONE_BREAK_INSIDE | 2023 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| SHORT_ZONE_BREAK_INSIDE | 2024 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| SHORT_ZONE_BREAK_INSIDE | 2025 | 18 | 18 | 1 | 0.409 | 44 | 7.80 | 1.57 | 1.00 | yes | none |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2023 | 4 | 4 | 1 | 0.108 | 37 | 9.60 | 0.55 | 1.00 | n/a | DL (4 athletes) |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2024 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2025 | 0 | 0 | 0 | 0.000 | 44 | n/a | n/a | n/a | n/a | none |
| SLANT_ROUTE_LEFT | 2023 | 39 | 39 | 1 | 1.000 | 39 | 4.50 | 0.30 | 1.00 | no | none |
| SLANT_ROUTE_LEFT | 2024 | 34 | 31 | 1 | 1.000 | 31 | 4.20 | 0.20 | 1.10 | no | none |
| SLANT_ROUTE_LEFT | 2025 | 37 | 37 | 1 | 1.000 | 37 | 2.70 | 0.20 | 1.00 | yes | none |
| SLOT_SAIL_ROUTE_RIGHT | 2023 | 38 | 33 | 1 | 0.846 | 39 | 7.30 | 0.40 | 1.15 | no | none |
| SLOT_SAIL_ROUTE_RIGHT | 2024 | 33 | 30 | 1 | 0.968 | 31 | 6.50 | 0.70 | 1.10 | no | none |
| SLOT_SAIL_ROUTE_RIGHT | 2025 | 35 | 35 | 1 | 0.946 | 37 | 6.70 | 0.60 | 1.00 | no | none |
| SLOT_STRIKE_ROUTE_LEFT | 2023 | 37 | 37 | 1 | 0.949 | 39 | 6.20 | 0.40 | 1.00 | no | none |
| SLOT_STRIKE_ROUTE_LEFT | 2024 | 28 | 28 | 1 | 0.903 | 31 | 5.90 | 0.40 | 1.00 | no | none |
| SLOT_STRIKE_ROUTE_LEFT | 2025 | 37 | 36 | 1 | 0.973 | 37 | 6.10 | 0.30 | 1.03 | no | none |
| SPEED_OUT_LEFT | 2023 | 0 | 0 | 0 | 0.000 | 39 | n/a | n/a | n/a | n/a | none |
| SPEED_OUT_LEFT | 2024 | 37 | 31 | 1 | 1.000 | 31 | 4.40 | 0.40 | 1.19 | no | none |
| SPEED_OUT_LEFT | 2025 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| SPEED_OUT_ROUTE_LEFT | 2023 | 46 | 39 | 1 | 1.000 | 39 | 3.90 | 0.30 | 1.18 | no | none |
| SPEED_OUT_ROUTE_LEFT | 2024 | 0 | 0 | 0 | 0.000 | 31 | n/a | n/a | n/a | n/a | none |
| SPEED_OUT_ROUTE_LEFT | 2025 | 41 | 37 | 1 | 1.000 | 37 | 4.60 | 0.60 | 1.11 | yes | none |
| TERYL_AUSTIN_DRILL_1 | 2023 | 18 | 17 | 1 | 0.486 | 35 | 8.10 | 0.57 | 1.06 | yes | none |
| TERYL_AUSTIN_DRILL_1 | 2024 | 47 | 47 | 1 | 0.940 | 50 | 6.80 | 0.65 | 1.00 | no | none |
| TERYL_AUSTIN_DRILL_1 | 2025 | 38 | 37 | 1 | 1.000 | 37 | 7.60 | 0.65 | 1.03 | no | none |
| TERYL_AUSTIN_DRILL_2 | 2023 | 34 | 33 | 1 | 0.943 | 35 | 8.00 | 0.60 | 1.03 | no | none |
| TERYL_AUSTIN_DRILL_2 | 2024 | 47 | 46 | 1 | 0.920 | 50 | 8.60 | 0.60 | 1.02 | no | none |
| TERYL_AUSTIN_DRILL_2 | 2025 | 32 | 32 | 1 | 0.865 | 37 | 7.85 | 0.92 | 1.00 | no | none |
| THREE_CONE_DRILL | 2023 | 59 | 45 | 5 | 0.281 | 160 | 7.80 | 0.50 | 1.31 | no | DB (6 athletes), TE (3 athletes), WR (5 athletes) |
| THREE_CONE_DRILL | 2024 | 77 | 60 | 5 | 0.339 | 177 | 7.80 | 0.60 | 1.28 | no | TE (8 athletes) |
| THREE_CONE_DRILL | 2025 | 67 | 55 | 5 | 0.318 | 173 | 7.80 | 0.70 | 1.22 | no | DB (8 athletes), TE (8 athletes), WR (9 athletes) |
| WAVE_DRILL | 2023 | 4 | 4 | 1 | 0.108 | 37 | 11.75 | 0.42 | 1.00 | n/a | DL (4 athletes) |
| WAVE_DRILL | 2024 | 0 | 0 | 0 | 0.000 | 37 | n/a | n/a | n/a | n/a | none |
| WAVE_DRILL | 2025 | 0 | 0 | 0 | 0.000 | 44 | n/a | n/a | n/a | n/a | none |
| WHEEL_ROUTE_LEFT | 2023 | 14 | 11 | 1 | 0.917 | 12 | 5.65 | 0.18 | 1.27 | yes | none |
| WHEEL_ROUTE_LEFT | 2024 | 15 | 13 | 1 | 1.000 | 13 | 6.00 | 0.15 | 1.15 | yes | none |
| WHEEL_ROUTE_LEFT | 2025 | 16 | 16 | 1 | 0.941 | 17 | 4.90 | 0.23 | 1.00 | yes | none |
| W_DRILL | 2023 | 35 | 35 | 1 | 1.000 | 35 | 7.60 | 0.55 | 1.00 | no | none |
| W_DRILL | 2024 | 50 | 49 | 1 | 0.980 | 50 | 8.10 | 0.60 | 1.02 | no | none |
| W_DRILL | 2025 | 39 | 37 | 1 | 1.000 | 37 | 8.10 | 0.70 | 1.05 | no | none |

## 5. Drill table, one row per drill

One row per drill. `n_attempts`, `n_athletes`, `n_positions` and `attempts_per_athlete` pool the three years of the drill. `coverage` is the smallest coverage of the three years and names the year it belongs to. `duration_median` and `duration_iqr` are attempt durations in **seconds**, pooled over the three years. `class_mean_shift_sd` is in pooled standard deviations, `variance_ratio_log` is a natural logarithm and `rank_separation_r` is the rank-biserial correlation of section 3; the three of them are the worst value over the three year pairs. `rules` names the rules that fired.

| drill | n_attempts | n_athletes | n_positions | coverage | duration_median (s) | duration_iqr (s) | class_mean_shift_sd | variance_ratio_log | rank_separation_r | attempts_per_athlete | verdict | rules | classes kept out of the rules |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 124 | 122 | 1 | 1.000 (2023) | 6.60 | 0.80 | -0.805 | -1.780 | -0.583 | 1.02 | RED | protocol, b, shift, variance, rank, attempts | none |
| BACK_PEDAL_AND_REACT | 62 | 59 | 1 | 0.409 (2025) | 10.50 | 1.00 | -0.901 | 0.268 | -0.539 | 1.05 | RED | protocol, a, b, attempts | none |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 241 | 122 | 1 | 1.000 (2023) | 9.70 | 4.90 | 9.616 | -3.284 | -1.000 | 1.98 | RED | d, b, shift, variance, rank | none |
| BLOCK_EXPLOSION | 40 | 39 | 1 | 0.750 (2023) | 4.95 | 2.53 | -0.840 | -1.396 | -0.398 | 1.03 | RED | protocol, a, b, attempts | 2023-2024: TE (9/13 athletes); 2023-2025: TE (9/17 athletes) |
| BODY_CONTROL_DRILL | 113 | 111 | 1 | 0.892 (2023) | 5.60 | 0.80 | -1.407 | -2.790 | 0.762 | 1.02 | RED | protocol, b, shift, variance, rank, attempts | none |
| BOX_DRILL | 125 | 122 | 1 | 1.000 (2023) | 7.40 | 0.60 | 0.417 | -2.078 | 0.647 | 1.02 | YELLOW | protocol, rank, attempts | none |
| CIRCUS_ROUTE_LEFT | 43 | 37 | 1 | 0.000 (2023) | 5.50 | 0.70 | n/a | n/a | n/a | 1.16 | RED | protocol, a, attempts | 2023-2024: WR (0/0 athletes); 2023-2025: WR (0/37 athletes); 2024-2025: WR (0/37 athletes) |
| COMEBACK_ROUTE_RIGHT | 110 | 98 | 1 | 0.903 (2024) | 5.30 | 1.80 | 2.288 | 2.936 | 0.941 | 1.12 | RED | protocol, b, shift, variance, rank, attempts | none |
| CORNER_ROUTE | 61 | 30 | 1 | 0.083 (2023) | 6.80 | 0.90 | -2.255 | -0.762 | -0.909 | 2.03 | RED | protocol, a, b, shift, rank, attempts | 2023-2024: TE (1/13 athletes); 2023-2025: TE (1/16 athletes) |
| CURL_ROUTE_RIGHT | 110 | 103 | 1 | 0.949 (2023) | 5.50 | 0.80 | -1.760 | -1.146 | -0.838 | 1.07 | RED | protocol, b, shift, variance, rank, attempts | none |
| DAGGER_ROUTE_LEFT | 115 | 107 | 1 | 1.000 (2023) | 6.30 | 0.55 | -0.369 | -2.085 | -0.245 | 1.07 | RED | protocol, b, attempts | none |
| END_ZONE_FADE_RIGHT | 35 | 28 | 1 | 0.000 (2023) | 4.10 | 0.60 | 0.262 | -0.417 | 0.277 | 1.25 | RED | protocol, a, b, attempts | 2023-2024: TE (0/13 athletes); 2023-2025: TE (0/15 athletes) |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 120 | 120 | 1 | 0.973 (2023) | 15.30 | 3.32 | -2.609 | -0.240 | -0.930 | 1.00 | YELLOW | protocol, shift, rank, attempts | none |
| FLAT_ROUTE_LEFT | 42 | 42 | 1 | 1.000 (2023) | 5.10 | 0.48 | -1.721 | 2.829 | 0.981 | 1.00 | RED | protocol, b, rank, attempts | none |
| FORTY_YARD_DASH | 793 | 418 | 5 | 0.769 (2025) | 5.00 | 0.50 | 1.871 | -1.637 | 0.812 | 1.90 | RED | c, rank | 2023-2024: TE (9/11 athletes); 2023-2025: TE (9/14 athletes) |
| FOUR_BAG_AGILITY_DRILL | 112 | 112 | 1 | 0.892 (2023) | 10.45 | 1.85 | -2.291 | -1.826 | -0.898 | 1.00 | YELLOW | protocol, shift, rank, attempts | none |
| FOUR_BAG_SHUFFLE_DRILL | 3 | 3 | 1 | 0.000 (2024) | 12.30 | 0.75 | n/a | n/a | n/a | 1.00 | RED | protocol, a, attempts | 2023-2024: DL (3/0 athletes); 2023-2025: DL (3/0 athletes); 2024-2025: DL (0/0 athletes) |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 112 | 112 | 1 | 0.865 (2023) | 11.55 | 3.00 | -5.049 | -1.885 | -1.000 | 1.00 | YELLOW | protocol, shift, rank, attempts | none |
| GAUNTLET_DRILL | 404 | 267 | 3 | 0.979 (2024) | 9.15 | 1.23 | 5.897 | 1.689 | 1.000 | 1.51 | RED | protocol, c, variance, rank, attempts | none |
| GO_ROUTE_RIGHT | 105 | 98 | 1 | 0.897 (2023) | 7.10 | 0.50 | -0.631 | 0.630 | -0.461 | 1.07 | RED | protocol, b, attempts | none |
| HOOK_ROUTE_RIGHT | 45 | 41 | 1 | 0.917 (2023) | 6.30 | 0.50 | 1.622 | -1.103 | 0.776 | 1.10 | RED | protocol, b, rank, attempts | none |
| IN_ROUTE_LEFT | 43 | 40 | 1 | 0.833 (2023) | 6.20 | 0.50 | -1.574 | 1.320 | -0.919 | 1.07 | RED | protocol, b, shift, rank, attempts | none |
| LINE | 50 | 33 | 1 | 0.000 (2024) | 7.00 | 0.20 | n/a | n/a | n/a | 1.52 | RED | protocol, a, attempts | 2023-2024: DB (33/0 athletes); 2023-2025: DB (33/0 athletes); 2024-2025: DB (0/0 athletes) |
| LINE_DRILL | 167 | 85 | 1 | 0.000 (2023) | 6.70 | 1.60 | 0.170 | 1.672 | -0.037 | 1.96 | RED | protocol, a | 2023-2024: DB (0/48 athletes); 2023-2025: DB (0/37 athletes) |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 98 | 98 | 1 | 0.500 (2024) | 4.30 | 0.60 | -1.082 | -3.218 | -0.833 | 1.00 | RED | protocol, a, b, rank, attempts | none |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 119 | 119 | 1 | 0.946 (2023) | 3.70 | 0.65 | 1.167 | -3.788 | 0.799 | 1.00 | RED | protocol, b, shift, rank, attempts | none |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 93 | 93 | 1 | 0.500 (2024) | 4.90 | 0.70 | -1.126 | 1.100 | -0.634 | 1.00 | YELLOW | protocol, a, shift, rank, attempts | none |
| OVER_SHOULDER_ADJUST | 135 | 130 | 2 | 0.725 (2023) | 6.30 | 0.70 | 1.234 | 2.481 | -0.801 | 1.04 | YELLOW | protocol, a, shift, rank, attempts | 2023-2024: TE (0/13 athletes); 2023-2025: TE (0/17 athletes) |
| OVER_THE_SHOULDER_ADJUST | 12 | 12 | 1 | 0.000 (2024) | 6.15 | 0.55 | n/a | n/a | n/a | 1.00 | RED | protocol, a, b, attempts | 2023-2024: TE (12/0 athletes); 2023-2025: TE (12/0 athletes); 2024-2025: TE (0/0 athletes) |
| PASS_PRO-MIRROR_DRILL | 84 | 84 | 1 | 0.000 (2023) | 8.25 | 1.23 | -0.692 | -1.138 | -0.453 | 1.00 | RED | protocol, a, rank, attempts | 2023-2024: OL (0/46 athletes); 2023-2025: OL (0/38 athletes) |
| PASS_PRO_MIRROR_DRILL | 37 | 37 | 1 | 0.000 (2024) | 8.80 | 1.60 | n/a | n/a | n/a | 1.00 | RED | protocol, a, attempts | 2023-2024: OL (37/0 athletes); 2023-2025: OL (37/0 athletes); 2024-2025: OL (0/0 athletes) |
| PASS_RUSH_DRILL | 225 | 118 | 1 | 1.000 (2023) | 4.40 | 0.40 | 0.443 | -2.447 | 0.608 | 1.91 | YELLOW | protocol, rank | none |
| PASS_RUSH_DROP | 239 | 120 | 1 | 0.973 (2023) | 4.30 | 0.40 | -0.405 | 0.640 | -0.450 | 1.99 | RED | protocol, d, rank | none |
| POST_CORNER_ROUTE_LEFT | 80 | 70 | 1 | 0.000 (2025) | 5.20 | 0.50 | 0.207 | 0.629 | 0.074 | 1.14 | RED | protocol, a, attempts | 2023-2025: WR (39/0 athletes); 2024-2025: WR (31/0 athletes) |
| POST_CORNER_ROUTE_RIGHT | 111 | 96 | 1 | 0.838 (2025) | 7.00 | 0.95 | 2.163 | -1.362 | 0.876 | 1.16 | RED | protocol, b, shift, variance, rank, attempts | none |
| RED_ZONE_FADE_RIGHT | 112 | 98 | 1 | 0.892 (2025) | 4.30 | 0.60 | -0.819 | -2.403 | -0.582 | 1.14 | RED | protocol, b, shift, variance, rank, attempts | none |
| RUN_AND_CLUB_DRILL | 113 | 112 | 1 | 0.892 (2023) | 7.00 | 0.70 | 1.878 | -0.513 | 0.887 | 1.01 | YELLOW | protocol, shift, rank, attempts | none |
| RUN_THE_HOOP_DRILL | 119 | 109 | 1 | 0.865 (2023) | 7.50 | 0.55 | 0.530 | 0.479 | 0.273 | 1.09 | YELLOW | protocol, attempts | none |
| SCREEN_DRILL | 120 | 119 | 1 | 0.946 (2023) | 6.60 | 1.13 | -0.966 | 0.535 | -0.520 | 1.01 | RED | protocol, b, shift, rank, attempts | none |
| SHORT_SHUTTLE | 223 | 170 | 5 | 0.287 (2023) | 5.00 | 0.60 | -0.872 | 3.790 | -0.324 | 1.31 | YELLOW | shift, variance, attempts | 2023-2024: DB (9/9 athletes), DL (8/15 athletes), TE (4/7 athletes), WR (12/8 athletes); 2023-2025: DB (9/10 athletes), DL (8/15 athletes), TE (4/10 athletes), WR (12/9 athletes); 2024-2025: DB (9/10 athletes), TE (7/10 athletes), WR (8/9 athletes) |
| SHORT_ZONE_BREAKS | 119 | 40 | 1 | 0.000 (2025) | 7.30 | 2.65 | -2.299 | -1.734 | -0.995 | 2.98 | RED | protocol, a, shift, rank | 2023-2025: DL (23/0 athletes); 2024-2025: DL (17/0 athletes) |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 20 | 20 | 1 | 0.000 (2023) | 11.40 | 1.93 | n/a | n/a | n/a | 1.00 | RED | protocol, a, b, attempts | 2023-2024: DL (0/0 athletes); 2023-2025: DL (0/20 athletes); 2024-2025: DL (0/20 athletes) |
| SHORT_ZONE_BREAK_FORWARD | 20 | 20 | 1 | 0.000 (2023) | 5.75 | 1.15 | n/a | n/a | n/a | 1.00 | RED | protocol, a, b, attempts | 2023-2024: DL (0/0 athletes); 2023-2025: DL (0/20 athletes); 2024-2025: DL (0/20 athletes) |
| SHORT_ZONE_BREAK_INSIDE | 18 | 18 | 1 | 0.000 (2023) | 7.80 | 1.57 | n/a | n/a | n/a | 1.00 | RED | protocol, a, b, attempts | 2023-2024: DL (0/0 athletes); 2023-2025: DL (0/18 athletes); 2024-2025: DL (0/18 athletes) |
| SHUFFLE_SPRINT_AND_COD_DRILL | 4 | 4 | 1 | 0.000 (2024) | 9.60 | 0.55 | n/a | n/a | n/a | 1.00 | RED | protocol, a, attempts | 2023-2024: DL (4/0 athletes); 2023-2025: DL (4/0 athletes); 2024-2025: DL (0/0 athletes) |
| SLANT_ROUTE_LEFT | 110 | 107 | 1 | 1.000 (2023) | 4.20 | 1.70 | -7.593 | -0.462 | -1.000 | 1.03 | RED | protocol, b, shift, rank, attempts | none |
| SLOT_SAIL_ROUTE_RIGHT | 106 | 98 | 1 | 0.846 (2023) | 6.80 | 0.77 | -1.082 | 1.723 | -0.768 | 1.08 | YELLOW | protocol, shift, rank, attempts | none |
| SLOT_STRIKE_ROUTE_LEFT | 102 | 101 | 1 | 0.903 (2024) | 6.05 | 0.40 | 0.748 | -3.014 | -0.557 | 1.01 | YELLOW | protocol, shift, rank, attempts | none |
| SPEED_OUT_LEFT | 37 | 31 | 1 | 0.000 (2023) | 4.40 | 0.40 | n/a | n/a | n/a | 1.19 | RED | protocol, a, attempts | 2023-2024: WR (0/31 athletes); 2023-2025: WR (0/0 athletes); 2024-2025: WR (31/0 athletes) |
| SPEED_OUT_ROUTE_LEFT | 87 | 76 | 1 | 0.000 (2024) | 4.10 | 0.70 | 1.745 | 2.276 | 0.942 | 1.14 | RED | protocol, a, b, shift, variance, rank, attempts | 2023-2024: WR (39/0 athletes); 2024-2025: WR (0/37 athletes) |
| TERYL_AUSTIN_DRILL_1 | 103 | 101 | 1 | 0.486 (2023) | 7.50 | 1.05 | -2.454 | 0.124 | -0.927 | 1.02 | RED | protocol, a, b, shift, rank, attempts | none |
| TERYL_AUSTIN_DRILL_2 | 113 | 111 | 1 | 0.865 (2025) | 8.30 | 0.80 | -1.230 | 1.375 | -0.696 | 1.02 | YELLOW | protocol, shift, rank, attempts | none |
| THREE_CONE_DRILL | 203 | 160 | 5 | 0.281 (2023) | 7.80 | 0.60 | -0.354 | 3.850 | -0.131 | 1.27 | YELLOW | attempts | 2023-2024: DB (6/10 athletes), TE (3/8 athletes), WR (5/10 athletes); 2023-2025: DB (6/8 athletes), TE (3/8 athletes), WR (5/9 athletes); 2024-2025: DB (10/8 athletes), TE (8/8 athletes), WR (10/9 athletes) |
| WAVE_DRILL | 4 | 4 | 1 | 0.000 (2024) | 11.75 | 0.42 | n/a | n/a | n/a | 1.00 | RED | protocol, a, attempts | 2023-2024: DL (4/0 athletes); 2023-2025: DL (4/0 athletes); 2024-2025: DL (0/0 athletes) |
| WHEEL_ROUTE_LEFT | 45 | 40 | 1 | 0.917 (2023) | 5.60 | 1.00 | -5.822 | 2.033 | -1.000 | 1.12 | RED | protocol, b, shift, rank, attempts | none |
| W_DRILL | 124 | 121 | 1 | 0.980 (2024) | 8.00 | 0.70 | 0.255 | -2.143 | 0.492 | 1.02 | YELLOW | protocol, rank, attempts | none |

The verdict is the more severe of the three levels: red beats yellow beats green, and one red year makes the drill red.

## 6. Duration distribution of every cell

One row per drill and year. The durations are attempt durations in **seconds** on the player only basis; the columns with the suffix `combined` keep the rows of the carried ball as well. `p95_censored` and `ceiling` are the two censoring checks of the definitions.

| drill | year | n_attempts | n_athletes | coverage | participants | eligible | duration_median (s) | duration_iqr (s) | duration_p10 (s) | duration_p90 (s) | duration_p95 (s) | duration_median_combined (s) | duration_iqr_combined (s) | p95_censored | ceiling | single_attempt_share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023 | 35 | 35 | 1.000 | 35 | 35 | 7.00 | 0.65 | 6.54 | 8.26 | 9.04 | 7.00 | 0.65 | no | yes | 1.00 |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2024 | 51 | 50 | 1.000 | 50 | 50 | 6.20 | 1.20 | 5.30 | 7.50 | 8.20 | 6.20 | 1.20 | no | no | 0.98 |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2025 | 38 | 37 | 1.000 | 37 | 37 | 6.50 | 0.47 | 6.10 | 7.33 | 7.51 | 6.50 | 0.47 | no | no | 0.97 |
| BACK_PEDAL_AND_REACT | 2023 | 26 | 24 | 0.649 | 24 | 37 | 10.85 | 0.68 | 9.50 | 11.25 | 11.38 | 10.85 | 0.68 | no | no | 0.92 |
| BACK_PEDAL_AND_REACT | 2024 | 18 | 17 | 0.459 | 17 | 37 | 10.55 | 0.57 | 9.24 | 11.25 | 11.70 | 10.55 | 0.57 | no | yes | 0.94 |
| BACK_PEDAL_AND_REACT | 2025 | 18 | 18 | 0.409 | 18 | 44 | 9.95 | 0.88 | 9.20 | 10.80 | 10.92 | 9.95 | 0.88 | no | yes | 1.00 |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023 | 69 | 35 | 1.000 | 35 | 35 | 11.50 | 1.20 | 10.40 | 13.14 | 13.50 | 11.50 | 1.20 | no | no | 0.03 |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2024 | 99 | 50 | 1.000 | 50 | 50 | 5.90 | 0.50 | 5.50 | 6.30 | 6.41 | 5.90 | 0.50 | yes | no | 0.02 |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2025 | 73 | 37 | 1.000 | 37 | 37 | 10.00 | 1.00 | 9.20 | 11.08 | 11.34 | 10.00 | 1.00 | no | no | 0.03 |
| BLOCK_EXPLOSION | 2023 | 10 | 9 | 0.750 | 9 | 12 | 7.25 | 2.12 | 4.84 | 9.46 | 10.18 | 7.25 | 2.12 | no | n/a | 0.89 |
| BLOCK_EXPLOSION | 2024 | 13 | 13 | 1.000 | 13 | 13 | 5.80 | 2.30 | 4.40 | 7.90 | 8.44 | 5.80 | 2.30 | no | yes | 1.00 |
| BLOCK_EXPLOSION | 2025 | 17 | 17 | 1.000 | 17 | 17 | 4.60 | 0.80 | 4.06 | 5.52 | 6.00 | 4.60 | 0.80 | yes | yes | 1.00 |
| BODY_CONTROL_DRILL | 2023 | 34 | 33 | 0.892 | 33 | 37 | 5.10 | 0.38 | 4.63 | 5.74 | 7.15 | 5.10 | 0.38 | no | yes | 0.97 |
| BODY_CONTROL_DRILL | 2024 | 36 | 36 | 0.973 | 36 | 37 | 6.25 | 0.93 | 5.45 | 7.00 | 7.13 | 6.25 | 0.93 | no | no | 1.00 |
| BODY_CONTROL_DRILL | 2025 | 43 | 42 | 0.955 | 42 | 44 | 5.50 | 0.45 | 5.30 | 6.00 | 6.10 | 5.50 | 0.45 | no | no | 0.98 |
| BOX_DRILL | 2023 | 36 | 35 | 1.000 | 35 | 35 | 7.10 | 0.40 | 6.75 | 7.60 | 7.63 | 7.10 | 0.40 | no | no | 0.97 |
| BOX_DRILL | 2024 | 51 | 50 | 1.000 | 50 | 50 | 7.50 | 0.65 | 6.90 | 8.10 | 8.25 | 7.50 | 0.65 | no | no | 0.98 |
| BOX_DRILL | 2025 | 38 | 37 | 1.000 | 37 | 37 | 7.55 | 0.40 | 7.20 | 8.13 | 8.23 | 7.55 | 0.40 | no | no | 0.97 |
| CIRCUS_ROUTE_LEFT | 2023 | 0 | 0 | 0.000 | 0 | 39 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| CIRCUS_ROUTE_LEFT | 2024 | 0 | 0 | 0.000 | 0 | 31 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| CIRCUS_ROUTE_LEFT | 2025 | 43 | 37 | 1.000 | 37 | 37 | 5.50 | 0.70 | 5.02 | 6.48 | 6.99 | 5.50 | 0.70 | n/a | no | 0.84 |
| COMEBACK_ROUTE_RIGHT | 2023 | 37 | 36 | 0.923 | 36 | 39 | 5.20 | 0.40 | 4.80 | 5.70 | 5.84 | 5.20 | 0.40 | yes | yes | 0.97 |
| COMEBACK_ROUTE_RIGHT | 2024 | 33 | 28 | 0.903 | 28 | 31 | 5.00 | 0.40 | 4.80 | 5.48 | 5.50 | 5.00 | 0.40 | yes | no | 0.82 |
| COMEBACK_ROUTE_RIGHT | 2025 | 40 | 34 | 0.919 | 34 | 37 | 6.90 | 0.85 | 6.38 | 8.47 | 10.28 | 6.90 | 0.85 | no | yes | 0.82 |
| CORNER_ROUTE | 2023 | 1 | 1 | 0.083 | 1 | 12 | 6.50 | 0.00 | 6.50 | 6.50 | 6.50 | 6.50 | 0.00 | no | n/a | 1.00 |
| CORNER_ROUTE | 2024 | 26 | 13 | 1.000 | 13 | 13 | 7.30 | 0.50 | 6.40 | 8.20 | 8.90 | 7.30 | 0.50 | no | yes | 0.00 |
| CORNER_ROUTE | 2025 | 34 | 16 | 0.941 | 16 | 17 | 6.35 | 0.60 | 6.03 | 6.87 | 7.01 | 6.35 | 0.60 | no | no | 0.00 |
| CURL_ROUTE_RIGHT | 2023 | 43 | 37 | 0.949 | 37 | 39 | 5.30 | 0.75 | 3.42 | 6.08 | 6.47 | 5.30 | 0.75 | no | no | 0.84 |
| CURL_ROUTE_RIGHT | 2024 | 31 | 30 | 0.968 | 30 | 31 | 6.10 | 0.40 | 5.60 | 6.60 | 7.15 | 6.10 | 0.40 | no | no | 0.97 |
| CURL_ROUTE_RIGHT | 2025 | 36 | 36 | 0.973 | 36 | 37 | 5.30 | 0.43 | 4.75 | 5.80 | 6.20 | 5.30 | 0.43 | no | yes | 1.00 |
| DAGGER_ROUTE_LEFT | 2023 | 43 | 39 | 1.000 | 39 | 39 | 6.40 | 0.45 | 6.00 | 7.50 | 8.79 | 6.40 | 0.45 | no | no | 0.90 |
| DAGGER_ROUTE_LEFT | 2024 | 32 | 31 | 1.000 | 31 | 31 | 6.20 | 0.40 | 5.81 | 7.07 | 7.35 | 6.20 | 0.40 | no | no | 0.97 |
| DAGGER_ROUTE_LEFT | 2025 | 40 | 37 | 1.000 | 37 | 37 | 6.20 | 0.52 | 5.80 | 7.14 | 7.50 | 6.20 | 0.52 | no | yes | 0.92 |
| END_ZONE_FADE_RIGHT | 2023 | 0 | 0 | 0.000 | 0 | 12 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| END_ZONE_FADE_RIGHT | 2024 | 16 | 13 | 1.000 | 13 | 13 | 3.95 | 0.33 | 3.70 | 4.50 | 4.80 | 3.95 | 0.33 | n/a | yes | 0.77 |
| END_ZONE_FADE_RIGHT | 2025 | 19 | 15 | 0.882 | 15 | 17 | 4.20 | 0.60 | 3.60 | 4.72 | 4.80 | 4.20 | 0.60 | n/a | no | 0.73 |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023 | 36 | 36 | 0.973 | 36 | 37 | 15.75 | 1.47 | 14.40 | 18.70 | 19.20 | 15.75 | 1.47 | no | no | 1.00 |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2024 | 46 | 46 | 1.000 | 46 | 46 | 16.00 | 2.25 | 14.65 | 19.05 | 19.25 | 16.00 | 2.25 | no | no | 1.00 |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2025 | 38 | 38 | 1.000 | 38 | 38 | 12.10 | 1.82 | 10.84 | 13.94 | 15.51 | 12.10 | 1.82 | no | no | 1.00 |
| FLAT_ROUTE_LEFT | 2023 | 12 | 12 | 1.000 | 12 | 12 | 5.00 | 0.23 | 4.81 | 5.20 | 5.20 | 5.00 | 0.23 | no | yes | 1.00 |
| FLAT_ROUTE_LEFT | 2024 | 13 | 13 | 1.000 | 13 | 13 | 5.60 | 0.70 | 5.30 | 6.08 | 6.90 | 5.60 | 0.70 | no | yes | 1.00 |
| FLAT_ROUTE_LEFT | 2025 | 17 | 17 | 1.000 | 17 | 17 | 4.80 | 0.30 | 4.60 | 5.14 | 5.22 | 4.80 | 0.30 | no | no | 1.00 |
| FORTY_YARD_DASH | 2023 | 262 | 138 | 0.863 | 138 | 160 | 5.00 | 0.47 | 4.70 | 5.60 | 5.70 | 5.00 | 0.47 | no | no | 0.10 |
| FORTY_YARD_DASH | 2024 | 269 | 147 | 0.831 | 147 | 177 | 5.00 | 0.40 | 4.80 | 5.60 | 5.80 | 5.00 | 0.40 | no | no | 0.17 |
| FORTY_YARD_DASH | 2025 | 262 | 133 | 0.769 | 133 | 173 | 5.10 | 0.40 | 4.80 | 5.70 | 5.80 | 5.10 | 0.40 | no | no | 0.03 |
| FOUR_BAG_AGILITY_DRILL | 2023 | 33 | 33 | 0.892 | 33 | 37 | 10.80 | 0.80 | 10.50 | 12.06 | 12.38 | 10.80 | 0.80 | no | no | 1.00 |
| FOUR_BAG_AGILITY_DRILL | 2024 | 35 | 35 | 0.946 | 35 | 37 | 11.00 | 1.75 | 9.94 | 12.46 | 12.53 | 11.00 | 1.75 | no | no | 1.00 |
| FOUR_BAG_AGILITY_DRILL | 2025 | 44 | 44 | 1.000 | 44 | 44 | 9.30 | 0.65 | 8.63 | 10.07 | 10.19 | 9.30 | 0.65 | no | no | 1.00 |
| FOUR_BAG_SHUFFLE_DRILL | 2023 | 3 | 3 | 0.081 | 3 | 37 | 12.30 | 0.75 | 11.42 | 12.62 | 12.66 | 12.30 | 0.75 | n/a | n/a | 1.00 |
| FOUR_BAG_SHUFFLE_DRILL | 2024 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| FOUR_BAG_SHUFFLE_DRILL | 2025 | 0 | 0 | 0.000 | 0 | 44 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023 | 32 | 32 | 0.865 | 32 | 37 | 11.65 | 1.15 | 10.61 | 12.95 | 13.97 | 11.65 | 1.15 | no | no | 1.00 |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2024 | 36 | 36 | 0.973 | 36 | 37 | 13.10 | 1.10 | 12.40 | 14.20 | 14.30 | 13.10 | 1.10 | no | no | 1.00 |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2025 | 44 | 44 | 1.000 | 44 | 44 | 9.60 | 0.82 | 8.73 | 10.50 | 10.89 | 9.60 | 0.82 | no | no | 1.00 |
| GAUNTLET_DRILL | 2023 | 129 | 85 | 0.988 | 85 | 86 | 8.70 | 0.60 | 8.20 | 9.30 | 9.50 | 8.70 | 0.60 | no | no | 0.48 |
| GAUNTLET_DRILL | 2024 | 135 | 92 | 0.979 | 92 | 94 | 9.30 | 1.20 | 8.60 | 10.70 | 11.03 | 9.30 | 1.20 | no | no | 0.53 |
| GAUNTLET_DRILL | 2025 | 140 | 90 | 0.989 | 90 | 91 | 9.55 | 1.60 | 8.60 | 11.10 | 11.20 | 9.55 | 1.60 | no | no | 0.44 |
| GO_ROUTE_RIGHT | 2023 | 41 | 35 | 0.897 | 35 | 39 | 7.20 | 0.50 | 6.80 | 7.80 | 8.00 | 7.20 | 0.50 | no | no | 0.83 |
| GO_ROUTE_RIGHT | 2024 | 30 | 29 | 0.935 | 29 | 31 | 6.90 | 0.38 | 6.70 | 7.71 | 7.91 | 6.90 | 0.38 | no | no | 0.97 |
| GO_ROUTE_RIGHT | 2025 | 34 | 34 | 0.919 | 34 | 37 | 7.10 | 0.48 | 6.70 | 7.64 | 8.15 | 7.10 | 0.48 | no | yes | 1.00 |
| HOOK_ROUTE_RIGHT | 2023 | 14 | 11 | 0.917 | 11 | 12 | 5.95 | 0.70 | 4.72 | 6.54 | 6.70 | 5.95 | 0.70 | no | no | 0.73 |
| HOOK_ROUTE_RIGHT | 2024 | 13 | 13 | 1.000 | 13 | 13 | 6.60 | 0.60 | 6.32 | 7.08 | 7.22 | 6.60 | 0.60 | no | yes | 1.00 |
| HOOK_ROUTE_RIGHT | 2025 | 18 | 17 | 1.000 | 17 | 17 | 6.30 | 0.35 | 5.90 | 6.89 | 7.38 | 6.30 | 0.35 | no | yes | 0.94 |
| IN_ROUTE_LEFT | 2023 | 11 | 10 | 0.833 | 10 | 12 | 6.10 | 0.40 | 5.80 | 6.40 | 6.75 | 6.10 | 0.40 | no | yes | 0.90 |
| IN_ROUTE_LEFT | 2024 | 14 | 13 | 1.000 | 13 | 13 | 6.65 | 0.30 | 6.26 | 8.10 | 8.14 | 6.65 | 0.30 | no | yes | 0.92 |
| IN_ROUTE_LEFT | 2025 | 18 | 17 | 1.000 | 17 | 17 | 6.00 | 0.30 | 5.70 | 6.40 | 6.42 | 6.00 | 0.30 | no | no | 0.94 |
| LINE | 2023 | 50 | 33 | 0.943 | 33 | 35 | 7.00 | 0.20 | 6.60 | 7.40 | 7.50 | 7.00 | 0.20 | n/a | no | 0.48 |
| LINE | 2024 | 0 | 0 | 0.000 | 0 | 50 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| LINE | 2025 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| LINE_DRILL | 2023 | 0 | 0 | 0.000 | 0 | 35 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| LINE_DRILL | 2024 | 95 | 48 | 0.960 | 48 | 50 | 6.90 | 1.60 | 6.00 | 8.00 | 8.20 | 6.90 | 1.60 | n/a | no | 0.02 |
| LINE_DRILL | 2025 | 72 | 37 | 1.000 | 37 | 37 | 6.60 | 1.62 | 5.90 | 8.60 | 9.35 | 6.60 | 1.62 | n/a | no | 0.05 |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023 | 37 | 37 | 1.000 | 37 | 37 | 4.60 | 0.40 | 4.20 | 5.24 | 5.76 | 4.60 | 0.40 | no | no | 1.00 |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2024 | 23 | 23 | 0.500 | 23 | 46 | 3.80 | 0.40 | 3.62 | 4.48 | 4.50 | 3.80 | 0.40 | no | no | 1.00 |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2025 | 38 | 38 | 1.000 | 38 | 38 | 4.20 | 0.20 | 3.97 | 4.50 | 4.54 | 4.20 | 0.20 | no | yes | 1.00 |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023 | 35 | 35 | 0.946 | 35 | 37 | 3.90 | 0.60 | 3.40 | 4.56 | 7.33 | 3.90 | 0.60 | no | no | 1.00 |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2024 | 46 | 46 | 1.000 | 46 | 46 | 3.30 | 0.60 | 2.70 | 3.70 | 3.80 | 3.30 | 0.60 | yes | no | 1.00 |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2025 | 38 | 38 | 1.000 | 38 | 38 | 3.85 | 0.30 | 3.50 | 4.35 | 5.44 | 3.85 | 0.30 | no | no | 1.00 |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023 | 32 | 32 | 0.865 | 32 | 37 | 5.30 | 0.42 | 4.71 | 5.60 | 5.75 | 5.30 | 0.42 | no | no | 1.00 |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2024 | 23 | 23 | 0.500 | 23 | 46 | 4.90 | 0.45 | 4.34 | 5.30 | 5.30 | 4.90 | 0.45 | no | no | 1.00 |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2025 | 38 | 38 | 1.000 | 38 | 38 | 4.70 | 0.30 | 4.40 | 5.29 | 5.63 | 4.70 | 0.30 | no | no | 1.00 |
| OVER_SHOULDER_ADJUST | 2023 | 38 | 37 | 0.725 | 37 | 51 | 6.10 | 0.65 | 5.70 | 6.86 | 7.10 | 6.10 | 0.65 | no | no | 0.97 |
| OVER_SHOULDER_ADJUST | 2024 | 43 | 42 | 0.955 | 42 | 44 | 6.40 | 0.45 | 6.00 | 6.88 | 6.99 | 6.40 | 0.45 | no | no | 0.98 |
| OVER_SHOULDER_ADJUST | 2025 | 54 | 51 | 0.944 | 51 | 54 | 6.50 | 0.80 | 5.70 | 7.21 | 7.40 | 6.50 | 0.80 | no | no | 0.94 |
| OVER_THE_SHOULDER_ADJUST | 2023 | 12 | 12 | 1.000 | 12 | 12 | 6.15 | 0.55 | 5.90 | 6.78 | 6.94 | 6.15 | 0.55 | n/a | yes | 1.00 |
| OVER_THE_SHOULDER_ADJUST | 2024 | 0 | 0 | 0.000 | 0 | 13 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| OVER_THE_SHOULDER_ADJUST | 2025 | 0 | 0 | 0.000 | 0 | 17 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| PASS_PRO-MIRROR_DRILL | 2023 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| PASS_PRO-MIRROR_DRILL | 2024 | 46 | 46 | 1.000 | 46 | 46 | 8.60 | 1.20 | 7.50 | 9.55 | 9.70 | 8.60 | 1.20 | n/a | no | 1.00 |
| PASS_PRO-MIRROR_DRILL | 2025 | 38 | 38 | 1.000 | 38 | 38 | 7.95 | 0.83 | 7.07 | 8.60 | 8.75 | 7.95 | 0.83 | n/a | no | 1.00 |
| PASS_PRO_MIRROR_DRILL | 2023 | 37 | 37 | 1.000 | 37 | 37 | 8.80 | 1.60 | 7.86 | 10.04 | 10.46 | 8.80 | 1.60 | n/a | no | 1.00 |
| PASS_PRO_MIRROR_DRILL | 2024 | 0 | 0 | 0.000 | 0 | 46 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| PASS_PRO_MIRROR_DRILL | 2025 | 0 | 0 | 0.000 | 0 | 38 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| PASS_RUSH_DRILL | 2023 | 69 | 37 | 1.000 | 37 | 37 | 4.10 | 0.30 | 3.88 | 4.62 | 4.96 | 4.10 | 0.30 | no | no | 0.14 |
| PASS_RUSH_DRILL | 2024 | 67 | 37 | 1.000 | 37 | 37 | 4.40 | 0.30 | 4.10 | 4.90 | 5.07 | 4.40 | 0.30 | no | no | 0.19 |
| PASS_RUSH_DRILL | 2025 | 89 | 44 | 1.000 | 44 | 44 | 4.60 | 0.50 | 4.20 | 4.90 | 5.00 | 4.60 | 0.50 | no | no | 0.00 |
| PASS_RUSH_DROP | 2023 | 72 | 36 | 0.973 | 36 | 37 | 4.50 | 0.40 | 4.10 | 4.90 | 5.04 | 4.50 | 0.40 | no | no | 0.00 |
| PASS_RUSH_DROP | 2024 | 91 | 46 | 1.000 | 46 | 46 | 4.30 | 0.30 | 4.00 | 5.00 | 5.75 | 4.30 | 0.30 | no | no | 0.04 |
| PASS_RUSH_DROP | 2025 | 76 | 38 | 1.000 | 38 | 38 | 4.20 | 0.40 | 3.80 | 4.65 | 4.93 | 4.20 | 0.40 | no | no | 0.00 |
| POST_CORNER_ROUTE_LEFT | 2023 | 41 | 39 | 1.000 | 39 | 39 | 5.20 | 0.40 | 4.90 | 5.60 | 5.90 | 5.20 | 0.40 | n/a | no | 0.95 |
| POST_CORNER_ROUTE_LEFT | 2024 | 39 | 31 | 1.000 | 31 | 31 | 5.20 | 0.60 | 4.68 | 6.02 | 6.22 | 5.20 | 0.60 | n/a | no | 0.74 |
| POST_CORNER_ROUTE_LEFT | 2025 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| POST_CORNER_ROUTE_RIGHT | 2023 | 38 | 36 | 0.923 | 36 | 39 | 6.40 | 0.40 | 5.87 | 7.18 | 7.73 | 6.40 | 0.40 | no | yes | 0.94 |
| POST_CORNER_ROUTE_RIGHT | 2024 | 33 | 29 | 0.935 | 29 | 31 | 7.60 | 0.80 | 7.10 | 8.54 | 8.96 | 7.60 | 0.80 | no | no | 0.86 |
| POST_CORNER_ROUTE_RIGHT | 2025 | 40 | 31 | 0.838 | 31 | 37 | 7.00 | 0.52 | 6.59 | 7.41 | 7.60 | 7.00 | 0.52 | no | no | 0.71 |
| RED_ZONE_FADE_RIGHT | 2023 | 43 | 36 | 0.923 | 36 | 39 | 4.40 | 0.55 | 3.92 | 4.88 | 5.27 | 4.40 | 0.55 | no | no | 0.83 |
| RED_ZONE_FADE_RIGHT | 2024 | 36 | 29 | 0.935 | 29 | 31 | 4.35 | 0.62 | 3.95 | 5.50 | 7.75 | 4.35 | 0.62 | no | yes | 0.76 |
| RED_ZONE_FADE_RIGHT | 2025 | 33 | 33 | 0.892 | 33 | 37 | 4.10 | 0.40 | 3.62 | 4.48 | 4.58 | 4.10 | 0.40 | yes | yes | 1.00 |
| RUN_AND_CLUB_DRILL | 2023 | 33 | 33 | 0.892 | 33 | 37 | 6.70 | 0.50 | 6.50 | 7.38 | 7.40 | 6.70 | 0.50 | no | no | 1.00 |
| RUN_AND_CLUB_DRILL | 2024 | 36 | 36 | 0.973 | 36 | 37 | 6.75 | 0.55 | 6.15 | 7.15 | 7.35 | 6.75 | 0.55 | no | no | 1.00 |
| RUN_AND_CLUB_DRILL | 2025 | 44 | 43 | 0.977 | 43 | 44 | 7.50 | 0.60 | 7.23 | 8.24 | 8.50 | 7.50 | 0.60 | no | no | 0.98 |
| RUN_THE_HOOP_DRILL | 2023 | 32 | 32 | 0.865 | 32 | 37 | 7.40 | 0.43 | 7.10 | 8.10 | 8.33 | 7.40 | 0.43 | no | no | 1.00 |
| RUN_THE_HOOP_DRILL | 2024 | 40 | 35 | 0.946 | 35 | 37 | 7.35 | 0.43 | 7.09 | 8.02 | 8.31 | 7.35 | 0.43 | no | no | 0.86 |
| RUN_THE_HOOP_DRILL | 2025 | 47 | 42 | 0.955 | 42 | 44 | 7.60 | 0.70 | 7.00 | 8.38 | 8.57 | 7.60 | 0.70 | no | no | 0.88 |
| SCREEN_DRILL | 2023 | 35 | 35 | 0.946 | 35 | 37 | 7.10 | 0.70 | 6.16 | 7.90 | 8.06 | 7.10 | 0.70 | no | no | 1.00 |
| SCREEN_DRILL | 2024 | 47 | 46 | 1.000 | 46 | 46 | 6.60 | 1.25 | 5.50 | 7.34 | 7.50 | 6.60 | 1.25 | no | no | 0.98 |
| SCREEN_DRILL | 2025 | 38 | 38 | 1.000 | 38 | 38 | 6.30 | 0.68 | 5.27 | 7.73 | 7.93 | 6.30 | 0.68 | no | yes | 1.00 |
| SHORT_SHUTTLE | 2023 | 65 | 46 | 0.287 | 46 | 160 | 4.90 | 0.40 | 4.60 | 5.36 | 5.66 | 4.90 | 0.40 | no | no | 0.72 |
| SHORT_SHUTTLE | 2024 | 84 | 61 | 0.345 | 61 | 177 | 5.20 | 0.45 | 4.83 | 6.17 | 7.16 | 5.20 | 0.45 | no | no | 0.69 |
| SHORT_SHUTTLE | 2025 | 74 | 63 | 0.364 | 63 | 173 | 5.00 | 0.60 | 3.77 | 5.77 | 5.90 | 5.00 | 0.60 | no | no | 0.84 |
| SHORT_ZONE_BREAKS | 2023 | 62 | 23 | 0.622 | 23 | 37 | 8.10 | 2.08 | 6.50 | 10.59 | 10.99 | 8.10 | 2.08 | n/a | no | 0.04 |
| SHORT_ZONE_BREAKS | 2024 | 57 | 17 | 0.459 | 17 | 37 | 6.00 | 2.50 | 5.20 | 8.64 | 8.96 | 6.00 | 2.50 | n/a | no | 0.00 |
| SHORT_ZONE_BREAKS | 2025 | 0 | 0 | 0.000 | 0 | 44 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2023 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2024 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2025 | 20 | 20 | 0.455 | 20 | 44 | 11.40 | 1.93 | 10.39 | 13.51 | 13.68 | 11.40 | 1.93 | n/a | yes | 1.00 |
| SHORT_ZONE_BREAK_FORWARD | 2023 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_FORWARD | 2024 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_FORWARD | 2025 | 20 | 20 | 0.455 | 20 | 44 | 5.75 | 1.15 | 5.09 | 6.82 | 7.29 | 5.75 | 1.15 | n/a | yes | 1.00 |
| SHORT_ZONE_BREAK_INSIDE | 2023 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_INSIDE | 2024 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_INSIDE | 2025 | 18 | 18 | 0.409 | 18 | 44 | 7.80 | 1.57 | 6.97 | 11.04 | 12.51 | 7.80 | 1.57 | n/a | yes | 1.00 |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2023 | 4 | 4 | 0.108 | 4 | 37 | 9.60 | 0.55 | 9.12 | 9.94 | 9.97 | 9.60 | 0.55 | n/a | n/a | 1.00 |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2024 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2025 | 0 | 0 | 0.000 | 0 | 44 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SLANT_ROUTE_LEFT | 2023 | 39 | 39 | 1.000 | 39 | 39 | 4.50 | 0.30 | 4.28 | 4.90 | 5.01 | 4.50 | 0.30 | no | no | 1.00 |
| SLANT_ROUTE_LEFT | 2024 | 34 | 31 | 1.000 | 31 | 31 | 4.20 | 0.20 | 4.00 | 4.47 | 4.64 | 4.20 | 0.20 | no | no | 0.90 |
| SLANT_ROUTE_LEFT | 2025 | 37 | 37 | 1.000 | 37 | 37 | 2.70 | 0.20 | 2.46 | 2.94 | 3.00 | 2.70 | 0.20 | yes | no | 1.00 |
| SLOT_SAIL_ROUTE_RIGHT | 2023 | 38 | 33 | 0.846 | 33 | 39 | 7.30 | 0.40 | 6.70 | 7.80 | 8.28 | 7.30 | 0.40 | no | no | 0.85 |
| SLOT_SAIL_ROUTE_RIGHT | 2024 | 33 | 30 | 0.968 | 30 | 31 | 6.50 | 0.70 | 5.80 | 6.90 | 8.94 | 6.50 | 0.70 | no | no | 0.90 |
| SLOT_SAIL_ROUTE_RIGHT | 2025 | 35 | 35 | 0.946 | 35 | 37 | 6.70 | 0.60 | 6.30 | 7.20 | 7.26 | 6.70 | 0.60 | no | no | 1.00 |
| SLOT_STRIKE_ROUTE_LEFT | 2023 | 37 | 37 | 0.949 | 37 | 39 | 6.20 | 0.40 | 5.76 | 6.70 | 6.88 | 6.20 | 0.40 | no | no | 1.00 |
| SLOT_STRIKE_ROUTE_LEFT | 2024 | 28 | 28 | 0.903 | 28 | 31 | 5.90 | 0.40 | 5.47 | 6.19 | 6.40 | 5.90 | 0.40 | no | no | 1.00 |
| SLOT_STRIKE_ROUTE_LEFT | 2025 | 37 | 36 | 0.973 | 36 | 37 | 6.10 | 0.30 | 5.86 | 6.40 | 6.42 | 6.10 | 0.30 | no | no | 0.97 |
| SPEED_OUT_LEFT | 2023 | 0 | 0 | 0.000 | 0 | 39 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SPEED_OUT_LEFT | 2024 | 37 | 31 | 1.000 | 31 | 31 | 4.40 | 0.40 | 4.10 | 4.80 | 4.82 | 4.40 | 0.40 | n/a | no | 0.81 |
| SPEED_OUT_LEFT | 2025 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SPEED_OUT_ROUTE_LEFT | 2023 | 46 | 39 | 1.000 | 39 | 39 | 3.90 | 0.30 | 3.60 | 4.20 | 4.20 | 3.90 | 0.30 | n/a | no | 0.82 |
| SPEED_OUT_ROUTE_LEFT | 2024 | 0 | 0 | 0.000 | 0 | 31 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SPEED_OUT_ROUTE_LEFT | 2025 | 41 | 37 | 1.000 | 37 | 37 | 4.60 | 0.60 | 4.10 | 5.20 | 6.60 | 4.60 | 0.60 | n/a | yes | 0.89 |
| TERYL_AUSTIN_DRILL_1 | 2023 | 18 | 17 | 0.486 | 17 | 35 | 8.10 | 0.57 | 7.60 | 8.83 | 9.02 | 8.10 | 0.57 | no | yes | 0.94 |
| TERYL_AUSTIN_DRILL_1 | 2024 | 47 | 47 | 0.940 | 47 | 50 | 6.80 | 0.65 | 6.22 | 7.54 | 7.80 | 6.80 | 0.65 | no | no | 1.00 |
| TERYL_AUSTIN_DRILL_1 | 2025 | 38 | 37 | 1.000 | 37 | 37 | 7.60 | 0.65 | 7.20 | 8.43 | 8.57 | 7.60 | 0.65 | no | no | 0.97 |
| TERYL_AUSTIN_DRILL_2 | 2023 | 34 | 33 | 0.943 | 33 | 35 | 8.00 | 0.60 | 7.53 | 8.50 | 8.63 | 8.00 | 0.60 | no | no | 0.97 |
| TERYL_AUSTIN_DRILL_2 | 2024 | 47 | 46 | 0.920 | 46 | 50 | 8.60 | 0.60 | 8.12 | 9.44 | 9.84 | 8.60 | 0.60 | no | no | 0.98 |
| TERYL_AUSTIN_DRILL_2 | 2025 | 32 | 32 | 0.865 | 32 | 37 | 7.85 | 0.92 | 6.90 | 8.50 | 8.69 | 7.85 | 0.92 | no | no | 1.00 |
| THREE_CONE_DRILL | 2023 | 59 | 45 | 0.281 | 45 | 160 | 7.80 | 0.50 | 7.30 | 8.32 | 8.92 | 7.80 | 0.50 | no | no | 0.73 |
| THREE_CONE_DRILL | 2024 | 77 | 60 | 0.339 | 60 | 177 | 7.80 | 0.60 | 7.20 | 8.30 | 8.54 | 7.80 | 0.60 | no | no | 0.77 |
| THREE_CONE_DRILL | 2025 | 67 | 55 | 0.318 | 55 | 173 | 7.80 | 0.70 | 7.36 | 8.60 | 8.90 | 7.80 | 0.70 | no | no | 0.78 |
| WAVE_DRILL | 2023 | 4 | 4 | 0.108 | 4 | 37 | 11.75 | 0.42 | 11.35 | 12.36 | 12.48 | 11.75 | 0.42 | n/a | n/a | 1.00 |
| WAVE_DRILL | 2024 | 0 | 0 | 0.000 | 0 | 37 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| WAVE_DRILL | 2025 | 0 | 0 | 0.000 | 0 | 44 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| WHEEL_ROUTE_LEFT | 2023 | 14 | 11 | 0.917 | 11 | 12 | 5.65 | 0.18 | 5.60 | 5.90 | 5.90 | 5.65 | 0.18 | no | yes | 0.73 |
| WHEEL_ROUTE_LEFT | 2024 | 15 | 13 | 1.000 | 13 | 13 | 6.00 | 0.15 | 5.64 | 6.32 | 6.58 | 6.00 | 0.15 | no | yes | 0.85 |
| WHEEL_ROUTE_LEFT | 2025 | 16 | 16 | 0.941 | 16 | 17 | 4.90 | 0.23 | 4.70 | 5.00 | 5.02 | 4.90 | 0.23 | no | yes | 1.00 |
| W_DRILL | 2023 | 35 | 35 | 1.000 | 35 | 35 | 7.60 | 0.55 | 7.10 | 8.72 | 10.74 | 7.60 | 0.55 | no | no | 1.00 |
| W_DRILL | 2024 | 50 | 49 | 0.980 | 49 | 50 | 8.10 | 0.60 | 7.39 | 8.81 | 8.96 | 8.10 | 0.60 | no | no | 0.98 |
| W_DRILL | 2025 | 39 | 37 | 1.000 | 37 | 37 | 8.10 | 0.70 | 7.60 | 9.20 | 9.58 | 8.10 | 0.70 | no | no | 0.95 |

## 7. Intervals and the family correction

One row per drill and statistic. The interval is the percentile interval of **2000** resamples. The p value of the class mean shift and of the log variance ratio is the normal approximation built from the bootstrap standard error of the same resampling; the p value of the rank separation is the normal approximation of the Mann-Whitney test with continuity correction. The family holds every drill by metric test of the three inferential statistics (**105** tests, Holm-Bonferroni at the 5% level). The family holds the class_mean_shift, log_variance_ratio, rank_separation.

| drill | shift class | shift pair | class_mean_shift_sd | shift interval | shift p | shift family decision | classes at or above the shift limit | variance class | variance pair | variance_ratio_log | variance interval | variance p | variance family decision | rank class | rank pair | rank_separation_r | rank interval | rank p | rank family decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | DB | 2023-2025 | -0.805 | [-1.155, -0.490] | 0.0000 | reject (p 0.0000 <= 0.0008) | 1 at or above 0.30, 0 at or above 0.15 | DB | 2024-2025 | -1.780 | [-2.679, -0.696] | 0.0007 | reject (p 0.0007 <= 0.0014) | DB | 2023-2024 | -0.583 | [-0.774, -0.382] | 0.0000 | reject (p 0.0000 <= 0.0008) |
| BACK_PEDAL_AND_REACT | DL | 2023-2025 | -0.901 | [-1.911, -0.309] | 0.0296 | keep (p 0.0296 > 0.0056) | 1 at or above 0.30, 0 at or above 0.15 | DL | 2023-2024 | 0.268 | [-1.072, 1.483] | 0.6831 | n/a | DL | 2023-2025 | -0.539 | [-0.824, -0.238] | 0.0032 | keep (p 0.0032 > 0.0018) |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | DB | 2024-2025 | 9.616 | [8.450, 11.681] | 0.0000 | reject (p 0.0000 <= 0.0005) | 1 at or above 0.30, 0 at or above 0.15 | DB | 2023-2024 | -3.284 | [-4.011, -2.281] | 0.0000 | reject (p 0.0000 <= 0.0005) | DB | 2023-2024 | -1.000 | [-1.000, -1.000] | 0.0000 | reject (p 0.0000 <= 0.0005) |
| BLOCK_EXPLOSION | TE | 2024-2025 | -0.840 | [-1.756, -0.176] | 0.0358 | keep (p 0.0358 > 0.0063) | 1 at or above 0.30, 0 at or above 0.15 | TE | 2024-2025 | -1.396 | [-2.799, -0.268] | 0.0440 | keep (p 0.0440 > 0.0083) | TE | 2024-2025 | -0.398 | [-0.778, 0.032] | 0.0683 | keep (p 0.0683 > 0.0100) |
| BODY_CONTROL_DRILL | DL | 2024-2025 | -1.407 | [-2.009, -0.928] | 0.0000 | reject (p 0.0000 <= 0.0007) | 1 at or above 0.30, 0 at or above 0.15 | DL | 2023-2025 | -2.790 | [-3.699, -0.257] | 0.0007 | reject (p 0.0007 <= 0.0014) | DL | 2023-2024 | 0.762 | [0.564, 0.926] | 0.0000 | reject (p 0.0000 <= 0.0006) |
| BOX_DRILL | DB | 2023-2025 | 0.417 | [-0.072, 1.517] | 0.3681 | n/a | 0 at or above 0.30, 0 at or above 0.15 | DB | 2023-2025 | -2.078 | [-3.404, 1.120] | 0.0857 | n/a | DB | 2023-2025 | 0.647 | [0.439, 0.829] | 0.0000 | reject (p 0.0000 <= 0.0007) |
| CIRCUS_ROUTE_LEFT | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| COMEBACK_ROUTE_RIGHT | WR | 2024-2025 | 2.288 | [1.810, 3.557] | 0.0000 | reject (p 0.0000 <= 0.0007) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2024-2025 | 2.936 | [1.699, 4.004] | 0.0000 | reject (p 0.0000 <= 0.0007) | WR | 2024-2025 | 0.941 | [0.824, 1.000] | 0.0000 | reject (p 0.0000 <= 0.0006) |
| CORNER_ROUTE | TE | 2024-2025 | -2.255 | [-3.476, -1.570] | 0.0000 | reject (p 0.0000 <= 0.0008) | 1 at or above 0.30, 0 at or above 0.15 | TE | 2024-2025 | -0.762 | [-1.992, 0.490] | 0.2255 | n/a | TE | 2024-2025 | -0.909 | [-1.000, -0.726] | 0.0000 | reject (p 0.0000 <= 0.0009) |
| CURL_ROUTE_RIGHT | WR | 2024-2025 | -1.760 | [-2.410, -1.355] | 0.0000 | reject (p 0.0000 <= 0.0006) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2023-2025 | -1.146 | [-1.820, -0.525] | 0.0006 | reject (p 0.0006 <= 0.0013) | WR | 2024-2025 | -0.838 | [-0.948, -0.693] | 0.0000 | reject (p 0.0000 <= 0.0006) |
| DAGGER_ROUTE_LEFT | WR | 2023-2024 | -0.369 | [-0.685, 0.003] | 0.0285 | n/a | 0 at or above 0.30, 0 at or above 0.15 | WR | 2023-2024 | -2.085 | [-3.403, 0.284] | 0.0464 | n/a | WR | 2023-2024 | -0.245 | [-0.512, 0.020] | 0.0806 | keep (p 0.0806 > 0.0125) |
| END_ZONE_FADE_RIGHT | TE | 2024-2025 | 0.262 | [-0.471, 1.420] | 0.5751 | n/a | 0 at or above 0.30, 0 at or above 0.15 | TE | 2024-2025 | -0.417 | [-1.731, 1.406] | 0.5807 | n/a | TE | 2024-2025 | 0.277 | [-0.185, 0.703] | 0.2210 | keep (p 0.2210 > 0.0250) |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | OL | 2024-2025 | -2.609 | [-3.299, -2.111] | 0.0000 | reject (p 0.0000 <= 0.0005) | 1 at or above 0.30, 0 at or above 0.15 | OL | 2023-2025 | -0.240 | [-0.956, 0.470] | 0.5231 | n/a | OL | 2024-2025 | -0.930 | [-0.992, -0.848] | 0.0000 | reject (p 0.0000 <= 0.0005) |
| FLAT_ROUTE_LEFT | TE | 2024-2025 | -1.721 | [-3.703, -1.378] | 0.0098 | keep (p 0.0098 > 0.0023) | 1 at or above 0.30, 0 at or above 0.15 | TE | 2023-2024 | 2.829 | [0.506, 4.231] | 0.0090 | keep (p 0.0090 > 0.0022) | TE | 2023-2024 | 0.981 | [0.923, 1.000] | 0.0000 | reject (p 0.0000 <= 0.0009) |
| FORTY_YARD_DASH | TE | 2024-2025 | 1.871 | [1.095, 3.180] | 0.0004 | reject (p 0.0004 <= 0.0012) | 3 at or above 0.30, 0 at or above 0.15 | DB | 2023-2025 | -1.637 | [-2.859, 0.844] | 0.1747 | keep (p 0.0202 > 0.0045) | TE | 2024-2025 | 0.812 | [0.539, 0.987] | 0.0007 | reject (p 0.0007 <= 0.0013) |
| FOUR_BAG_AGILITY_DRILL | DL | 2023-2025 | -2.291 | [-3.247, -1.670] | 0.0000 | reject (p 0.0000 <= 0.0006) | 1 at or above 0.30, 0 at or above 0.15 | DL | 2024-2025 | -1.826 | [-3.047, -0.201] | 0.0162 | keep (p 0.0162 > 0.0038) | DL | 2023-2025 | -0.898 | [-1.000, -0.759] | 0.0000 | reject (p 0.0000 <= 0.0005) |
| FOUR_BAG_SHUFFLE_DRILL | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | DL | 2024-2025 | -5.049 | [-6.021, -4.371] | 0.0000 | reject (p 0.0000 <= 0.0005) | 1 at or above 0.30, 0 at or above 0.15 | DL | 2023-2024 | -1.885 | [-2.763, -0.294] | 0.0047 | keep (p 0.0047 > 0.0020) | DL | 2024-2025 | -1.000 | [-1.000, -1.000] | 0.0000 | reject (p 0.0000 <= 0.0005) |
| GAUNTLET_DRILL | TE | 2023-2025 | 5.897 | [4.777, 8.533] | 0.0000 | reject (p 0.0000 <= 0.0006) | 2 at or above 0.30, 0 at or above 0.15 | TE | 2023-2025 | 1.689 | [0.703, 2.685] | 0.0008 | reject (p 0.0008 <= 0.0014) | TE | 2023-2025 | 1.000 | [1.000, 1.000] | 0.0000 | reject (p 0.0000 <= 0.0008) |
| GO_ROUTE_RIGHT | WR | 2023-2024 | -0.631 | [-1.229, -0.150] | 0.0208 | keep (p 0.0208 > 0.0050) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2023-2025 | 0.630 | [-0.866, 1.897] | 0.3561 | n/a | WR | 2023-2024 | -0.461 | [-0.713, -0.183] | 0.0016 | keep (p 0.0016 > 0.0016) |
| HOOK_ROUTE_RIGHT | TE | 2023-2024 | 1.622 | [0.907, 2.911] | 0.0018 | keep (p 0.0018 > 0.0017) | 1 at or above 0.30, 0 at or above 0.15 | TE | 2023-2024 | -1.103 | [-2.119, 0.184] | 0.0573 | n/a | TE | 2023-2024 | 0.776 | [0.469, 0.986] | 0.0014 | reject (p 0.0014 <= 0.0015) |
| IN_ROUTE_LEFT | TE | 2024-2025 | -1.574 | [-2.280, -1.239] | 0.0000 | reject (p 0.0000 <= 0.0006) | 1 at or above 0.30, 0 at or above 0.15 | TE | 2023-2024 | 1.320 | [-0.623, 2.631] | 0.0800 | n/a | TE | 2024-2025 | -0.919 | [-1.000, -0.756] | 0.0000 | reject (p 0.0000 <= 0.0009) |
| LINE | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| LINE_DRILL | DB | 2024-2025 | 0.170 | [-0.329, 0.531] | 0.4332 | n/a | 0 at or above 0.30, 0 at or above 0.15 | DB | 2024-2025 | 1.672 | [0.611, 2.551] | 0.0019 | keep (p 0.0019 > 0.0017) | DB | 2024-2025 | -0.037 | [-0.308, 0.226] | 0.7732 | n/a |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | OL | 2023-2024 | -1.082 | [-2.414, -0.837] | 0.0125 | keep (p 0.0125 > 0.0029) | 1 at or above 0.30, 0 at or above 0.15 | OL | 2023-2025 | -3.218 | [-4.457, -0.474] | 0.0045 | keep (p 0.0045 > 0.0019) | OL | 2023-2024 | -0.833 | [-0.959, -0.646] | 0.0000 | reject (p 0.0000 <= 0.0006) |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | OL | 2024-2025 | 1.167 | [0.918, 1.874] | 0.0000 | reject (p 0.0000 <= 0.0008) | 1 at or above 0.30, 0 at or above 0.15 | OL | 2023-2024 | -3.788 | [-4.973, 0.293] | 0.0106 | n/a | OL | 2024-2025 | 0.799 | [0.650, 0.918] | 0.0000 | reject (p 0.0000 <= 0.0006) |
| OL_PULL_DRILL_LONG_PULL_RIGHT | OL | 2023-2024 | -1.126 | [-1.809, -0.590] | 0.0002 | reject (p 0.0002 <= 0.0011) | 1 at or above 0.30, 0 at or above 0.15 | OL | 2024-2025 | 1.100 | [-0.658, 2.139] | 0.1649 | n/a | OL | 2023-2025 | -0.634 | [-0.824, -0.424] | 0.0000 | reject (p 0.0000 <= 0.0008) |
| OVER_SHOULDER_ADJUST | WR | 2024-2025 | 1.234 | [0.775, 1.795] | 0.0000 | reject (p 0.0000 <= 0.0007) | 1 at or above 0.30, 0 at or above 0.15 | TE | 2024-2025 | 2.481 | [-0.847, 3.903] | 0.1198 | keep (p 0.0115 > 0.0025) | TE | 2024-2025 | -0.801 | [-1.000, -0.520] | 0.0002 | reject (p 0.0002 <= 0.0011) |
| OVER_THE_SHOULDER_ADJUST | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| PASS_PRO-MIRROR_DRILL | OL | 2024-2025 | -0.692 | [-1.298, -0.235] | 0.0102 | keep (p 0.0102 > 0.0024) | 1 at or above 0.30, 0 at or above 0.15 | OL | 2024-2025 | -1.138 | [-1.785, -0.344] | 0.0017 | keep (p 0.0017 > 0.0016) | OL | 2024-2025 | -0.453 | [-0.660, -0.221] | 0.0004 | reject (p 0.0004 <= 0.0012) |
| PASS_PRO_MIRROR_DRILL | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| PASS_RUSH_DRILL | DL | 2023-2025 | 0.443 | [-0.041, 1.748] | 0.3224 | n/a | 0 at or above 0.30, 0 at or above 0.15 | DL | 2024-2025 | -2.447 | [-3.637, 0.493] | 0.0858 | keep (p 0.0043 > 0.0019) | DL | 2023-2025 | 0.608 | [0.383, 0.808] | 0.0000 | reject (p 0.0000 <= 0.0008) |
| PASS_RUSH_DROP | OL | 2024-2025 | -0.405 | [-0.859, 0.012] | 0.0685 | n/a | 0 at or above 0.30, 0 at or above 0.15 | OL | 2023-2024 | 0.640 | [-0.554, 1.678] | 0.2504 | n/a | OL | 2023-2025 | -0.450 | [-0.695, -0.192] | 0.0009 | reject (p 0.0009 <= 0.0015) |
| POST_CORNER_ROUTE_LEFT | WR | 2023-2024 | 0.207 | [-0.230, 0.722] | 0.4011 | n/a | 0 at or above 0.30, 0 at or above 0.15 | WR | 2023-2024 | 0.629 | [-0.257, 1.748] | 0.2318 | n/a | WR | 2023-2024 | 0.074 | [-0.193, 0.372] | 0.5977 | n/a |
| POST_CORNER_ROUTE_RIGHT | WR | 2023-2024 | 2.163 | [1.576, 3.082] | 0.0000 | reject (p 0.0000 <= 0.0006) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2024-2025 | -1.362 | [-2.043, -0.549] | 0.0003 | reject (p 0.0003 <= 0.0011) | WR | 2023-2024 | 0.876 | [0.724, 0.985] | 0.0000 | reject (p 0.0000 <= 0.0006) |
| RED_ZONE_FADE_RIGHT | WR | 2023-2025 | -0.819 | [-1.384, -0.569] | 0.0000 | reject (p 0.0000 <= 0.0009) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2024-2025 | -2.403 | [-3.238, -0.794] | 0.0001 | reject (p 0.0001 <= 0.0010) | WR | 2023-2025 | -0.582 | [-0.786, -0.360] | 0.0000 | reject (p 0.0000 <= 0.0009) |
| RUN_AND_CLUB_DRILL | DL | 2024-2025 | 1.878 | [1.521, 2.432] | 0.0000 | reject (p 0.0000 <= 0.0005) | 1 at or above 0.30, 0 at or above 0.15 | DL | 2023-2024 | -0.513 | [-1.532, 1.086] | 0.5069 | n/a | DL | 2024-2025 | 0.887 | [0.777, 0.974] | 0.0000 | reject (p 0.0000 <= 0.0005) |
| RUN_THE_HOOP_DRILL | DL | 2024-2025 | 0.530 | [0.104, 0.966] | 0.0159 | keep (p 0.0159 > 0.0036) | 1 at or above 0.30, 0 at or above 0.15 | DL | 2024-2025 | 0.479 | [-0.260, 1.263] | 0.2080 | n/a | DL | 2024-2025 | 0.273 | [0.012, 0.508] | 0.0405 | keep (p 0.0405 > 0.0071) |
| SCREEN_DRILL | OL | 2023-2024 | -0.966 | [-1.452, -0.529] | 0.0001 | reject (p 0.0001 <= 0.0010) | 1 at or above 0.30, 0 at or above 0.15 | OL | 2023-2025 | 0.535 | [-0.236, 1.282] | 0.1609 | n/a | OL | 2023-2025 | -0.520 | [-0.744, -0.298] | 0.0001 | reject (p 0.0001 <= 0.0010) |
| SHORT_SHUTTLE | OL | 2024-2025 | -0.872 | [-1.361, -0.401] | 0.0004 | reject (p 0.0004 <= 0.0012) | 1 at or above 0.30, 0 at or above 0.15 | OL | 2023-2025 | 3.790 | [2.633, 5.226] | 0.0000 | reject (p 0.0000 <= 0.0006) | OL | 2023-2025 | -0.324 | [-0.664, 0.077] | 0.1283 | keep (p 0.1283 > 0.0167) |
| SHORT_ZONE_BREAKS | DL | 2023-2024 | -2.299 | [-3.727, -1.779] | 0.0000 | reject (p 0.0000 <= 0.0009) | 1 at or above 0.30, 0 at or above 0.15 | DL | 2023-2024 | -1.734 | [-2.852, -0.357] | 0.0123 | keep (p 0.0123 > 0.0026) | DL | 2023-2024 | -0.995 | [-1.000, -0.977] | 0.0000 | reject (p 0.0000 <= 0.0007) |
| SHORT_ZONE_BREAK_FLAT_WHEEL | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_FORWARD | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_INSIDE | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SHUFFLE_SPRINT_AND_COD_DRILL | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SLANT_ROUTE_LEFT | WR | 2023-2025 | -7.593 | [-9.284, -6.555] | 0.0000 | reject (p 0.0000 <= 0.0005) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2023-2025 | -0.462 | [-1.295, 0.348] | 0.2650 | n/a | WR | 2023-2025 | -1.000 | [-1.000, -1.000] | 0.0000 | reject (p 0.0000 <= 0.0005) |
| SLOT_SAIL_ROUTE_RIGHT | WR | 2023-2025 | -1.082 | [-1.766, -0.875] | 0.0000 | reject (p 0.0000 <= 0.0007) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2023-2024 | 1.723 | [-1.228, 3.820] | 0.1811 | n/a | WR | 2023-2025 | -0.768 | [-0.902, -0.610] | 0.0000 | reject (p 0.0000 <= 0.0006) |
| SLOT_STRIKE_ROUTE_LEFT | WR | 2024-2025 | 0.748 | [0.432, 1.318] | 0.0006 | reject (p 0.0006 <= 0.0013) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2023-2025 | -3.014 | [-4.147, -0.457] | 0.0127 | keep (p 0.0127 > 0.0031) | WR | 2023-2024 | -0.557 | [-0.768, -0.320] | 0.0001 | reject (p 0.0001 <= 0.0010) |
| SPEED_OUT_LEFT | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| SPEED_OUT_ROUTE_LEFT | WR | 2023-2025 | 1.745 | [1.423, 2.699] | 0.0000 | reject (p 0.0000 <= 0.0007) | 1 at or above 0.30, 0 at or above 0.15 | WR | 2023-2025 | 2.276 | [0.845, 3.089] | 0.0001 | reject (p 0.0001 <= 0.0010) | WR | 2023-2025 | 0.942 | [0.872, 0.988] | 0.0000 | reject (p 0.0000 <= 0.0005) |
| TERYL_AUSTIN_DRILL_1 | DB | 2023-2024 | -2.454 | [-3.319, -1.939] | 0.0000 | reject (p 0.0000 <= 0.0005) | 1 at or above 0.30, 0 at or above 0.15 | DB | 2023-2025 | 0.124 | [-1.004, 1.500] | 0.8453 | n/a | DB | 2023-2024 | -0.927 | [-0.991, -0.830] | 0.0000 | reject (p 0.0000 <= 0.0006) |
| TERYL_AUSTIN_DRILL_2 | DB | 2024-2025 | -1.230 | [-1.799, -0.840] | 0.0000 | reject (p 0.0000 <= 0.0007) | 1 at or above 0.30, 0 at or above 0.15 | DB | 2023-2024 | 1.375 | [0.250, 2.189] | 0.0052 | keep (p 0.0052 > 0.0021) | DB | 2024-2025 | -0.696 | [-0.863, -0.511] | 0.0000 | reject (p 0.0000 <= 0.0007) |
| THREE_CONE_DRILL | DL | 2023-2024 | -0.354 | [-0.855, 0.673] | 0.3664 | n/a | 0 at or above 0.30, 0 at or above 0.15 | OL | 2023-2024 | 3.850 | [0.465, 5.970] | 0.0188 | keep (p 0.0188 > 0.0042) | OL | 2024-2025 | -0.131 | [-0.503, 0.256] | 0.5130 | keep (p 0.5130 > 0.0500) |
| WAVE_DRILL | n/a | n/a | n/a | n/a | n/a | n/a | 0 at or above 0.30, 0 at or above 0.15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| WHEEL_ROUTE_LEFT | TE | 2023-2025 | -5.822 | [-7.609, -5.099] | 0.0000 | reject (p 0.0000 <= 0.0005) | 1 at or above 0.30, 0 at or above 0.15 | TE | 2023-2024 | 2.033 | [0.024, 3.278] | 0.0128 | keep (p 0.0128 > 0.0033) | TE | 2023-2025 | -1.000 | [-1.000, -1.000] | 0.0000 | reject (p 0.0000 <= 0.0008) |
| W_DRILL | DB | 2024-2025 | 0.255 | [-0.182, 0.644] | 0.2277 | n/a | 0 at or above 0.30, 0 at or above 0.15 | DB | 2023-2024 | -2.143 | [-3.217, -0.032] | 0.0124 | keep (p 0.0124 > 0.0028) | DB | 2023-2025 | 0.492 | [0.253, 0.720] | 0.0003 | reject (p 0.0003 <= 0.0011) |

## 8. Detection limit

One row per drill, year pair and position class. The limit is the smallest class mean difference the test can detect with 80% power from the measured variance and the measured sample sizes. `limit_sd` is in pooled standard deviations of the athlete metric, `limit_s` in **seconds** of attempt duration.

| drill | pair | position class | athletes y1 | athletes y2 | pooled SD (s) | limit_sd | limit_s | in the rules |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023-2024 | DB | 35 | 50 | 1.044 | 0.617 | 0.645 | yes |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023-2025 | DB | 35 | 37 | 0.746 | 0.661 | 0.493 | yes |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2024-2025 | DB | 50 | 37 | 0.867 | 0.608 | 0.527 | yes |
| BACK_PEDAL_AND_REACT | 2023-2024 | DL | 24 | 17 | 0.716 | 0.888 | 0.636 | yes |
| BACK_PEDAL_AND_REACT | 2023-2025 | DL | 24 | 18 | 0.679 | 0.874 | 0.593 | yes |
| BACK_PEDAL_AND_REACT | 2024-2025 | DL | 17 | 18 | 0.728 | 0.947 | 0.690 | yes |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023-2024 | DB | 35 | 50 | 0.753 | 0.617 | 0.465 | yes |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023-2025 | DB | 35 | 37 | 0.847 | 0.661 | 0.560 | yes |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2024-2025 | DB | 50 | 37 | 0.438 | 0.608 | 0.266 | yes |
| BLOCK_EXPLOSION | 2024-2025 | TE | 13 | 17 | 1.317 | 1.032 | 1.360 | yes |
| BODY_CONTROL_DRILL | 2023-2024 | DL | 33 | 36 | 0.969 | 0.675 | 0.654 | yes |
| BODY_CONTROL_DRILL | 2023-2025 | DL | 33 | 42 | 0.897 | 0.652 | 0.585 | yes |
| BODY_CONTROL_DRILL | 2024-2025 | DL | 36 | 42 | 0.476 | 0.636 | 0.303 | yes |
| BOX_DRILL | 2023-2024 | DB | 35 | 50 | 0.952 | 0.617 | 0.588 | yes |
| BOX_DRILL | 2023-2025 | DB | 35 | 37 | 0.935 | 0.661 | 0.617 | yes |
| BOX_DRILL | 2024-2025 | DB | 50 | 37 | 0.477 | 0.608 | 0.290 | yes |
| COMEBACK_ROUTE_RIGHT | 2023-2024 | WR | 36 | 28 | 0.342 | 0.706 | 0.242 | yes |
| COMEBACK_ROUTE_RIGHT | 2023-2025 | WR | 36 | 34 | 0.955 | 0.670 | 0.640 | yes |
| COMEBACK_ROUTE_RIGHT | 2024-2025 | WR | 28 | 34 | 0.940 | 0.715 | 0.672 | yes |
| CORNER_ROUTE | 2024-2025 | TE | 13 | 16 | 0.387 | 1.046 | 0.405 | yes |
| CURL_ROUTE_RIGHT | 2023-2024 | WR | 37 | 30 | 0.651 | 0.688 | 0.448 | yes |
| CURL_ROUTE_RIGHT | 2023-2025 | WR | 37 | 36 | 0.590 | 0.656 | 0.387 | yes |
| CURL_ROUTE_RIGHT | 2024-2025 | WR | 30 | 36 | 0.493 | 0.693 | 0.341 | yes |
| DAGGER_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | 1.041 | 0.674 | 0.702 | yes |
| DAGGER_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | 1.052 | 0.643 | 0.676 | yes |
| DAGGER_ROUTE_LEFT | 2024-2025 | WR | 31 | 37 | 0.512 | 0.682 | 0.349 | yes |
| END_ZONE_FADE_RIGHT | 2024-2025 | TE | 13 | 15 | 0.386 | 1.062 | 0.410 | yes |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023-2024 | OL | 36 | 46 | 1.691 | 0.623 | 1.054 | yes |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023-2025 | OL | 36 | 38 | 1.635 | 0.652 | 1.065 | yes |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2024-2025 | OL | 46 | 38 | 1.594 | 0.614 | 0.979 | yes |
| FLAT_ROUTE_LEFT | 2023-2024 | TE | 12 | 13 | 0.548 | 1.122 | 0.615 | yes |
| FLAT_ROUTE_LEFT | 2023-2025 | TE | 12 | 17 | 0.204 | 1.056 | 0.216 | yes |
| FLAT_ROUTE_LEFT | 2024-2025 | TE | 13 | 17 | 0.556 | 1.032 | 0.574 | yes |
| FORTY_YARD_DASH | 2023-2024 | DB | 33 | 40 | 0.306 | 0.659 | 0.202 | yes |
| FORTY_YARD_DASH | 2023-2024 | DL | 33 | 31 | 0.262 | 0.701 | 0.184 | yes |
| FORTY_YARD_DASH | 2023-2024 | OL | 30 | 37 | 0.229 | 0.688 | 0.158 | yes |
| FORTY_YARD_DASH | 2023-2024 | WR | 33 | 28 | 0.134 | 0.720 | 0.096 | yes |
| FORTY_YARD_DASH | 2023-2025 | DB | 33 | 29 | 0.296 | 0.713 | 0.211 | yes |
| FORTY_YARD_DASH | 2023-2025 | DL | 33 | 29 | 0.253 | 0.713 | 0.180 | yes |
| FORTY_YARD_DASH | 2023-2025 | OL | 30 | 28 | 0.199 | 0.736 | 0.147 | yes |
| FORTY_YARD_DASH | 2023-2025 | WR | 33 | 33 | 0.134 | 0.690 | 0.092 | yes |
| FORTY_YARD_DASH | 2024-2025 | DB | 40 | 29 | 0.186 | 0.683 | 0.127 | yes |
| FORTY_YARD_DASH | 2024-2025 | DL | 31 | 29 | 0.231 | 0.724 | 0.167 | yes |
| FORTY_YARD_DASH | 2024-2025 | OL | 37 | 28 | 0.236 | 0.702 | 0.166 | yes |
| FORTY_YARD_DASH | 2024-2025 | TE | 11 | 14 | 0.112 | 1.129 | 0.126 | yes |
| FORTY_YARD_DASH | 2024-2025 | WR | 28 | 33 | 0.162 | 0.720 | 0.117 | yes |
| FOUR_BAG_AGILITY_DRILL | 2023-2024 | DL | 33 | 35 | 1.359 | 0.680 | 0.924 | yes |
| FOUR_BAG_AGILITY_DRILL | 2023-2025 | DL | 33 | 44 | 0.750 | 0.645 | 0.484 | yes |
| FOUR_BAG_AGILITY_DRILL | 2024-2025 | DL | 35 | 44 | 1.334 | 0.635 | 0.846 | yes |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023-2024 | DL | 32 | 36 | 1.309 | 0.681 | 0.891 | yes |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023-2025 | DL | 32 | 44 | 1.329 | 0.651 | 0.865 | yes |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2024-2025 | DL | 36 | 44 | 0.709 | 0.630 | 0.447 | yes |
| GAUNTLET_DRILL | 2023-2024 | DB | 34 | 48 | 0.672 | 0.628 | 0.422 | yes |
| GAUNTLET_DRILL | 2023-2024 | TE | 12 | 13 | 0.253 | 1.122 | 0.284 | yes |
| GAUNTLET_DRILL | 2023-2024 | WR | 39 | 31 | 0.404 | 0.674 | 0.273 | yes |
| GAUNTLET_DRILL | 2023-2025 | DB | 34 | 37 | 0.501 | 0.666 | 0.333 | yes |
| GAUNTLET_DRILL | 2023-2025 | TE | 12 | 16 | 0.399 | 1.070 | 0.427 | yes |
| GAUNTLET_DRILL | 2023-2025 | WR | 39 | 37 | 0.376 | 0.643 | 0.242 | yes |
| GAUNTLET_DRILL | 2024-2025 | DB | 48 | 37 | 0.682 | 0.613 | 0.418 | yes |
| GAUNTLET_DRILL | 2024-2025 | TE | 13 | 16 | 0.417 | 1.046 | 0.436 | yes |
| GAUNTLET_DRILL | 2024-2025 | WR | 31 | 37 | 0.373 | 0.682 | 0.254 | yes |
| GO_ROUTE_RIGHT | 2023-2024 | WR | 35 | 29 | 0.442 | 0.703 | 0.311 | yes |
| GO_ROUTE_RIGHT | 2023-2025 | WR | 35 | 34 | 0.530 | 0.675 | 0.357 | yes |
| GO_ROUTE_RIGHT | 2024-2025 | WR | 29 | 34 | 0.530 | 0.708 | 0.375 | yes |
| HOOK_ROUTE_RIGHT | 2023-2024 | TE | 11 | 13 | 0.522 | 1.148 | 0.599 | yes |
| HOOK_ROUTE_RIGHT | 2023-2025 | TE | 11 | 17 | 0.556 | 1.084 | 0.603 | yes |
| HOOK_ROUTE_RIGHT | 2024-2025 | TE | 13 | 17 | 0.415 | 1.032 | 0.428 | yes |
| IN_ROUTE_LEFT | 2023-2024 | TE | 10 | 13 | 0.516 | 1.178 | 0.608 | yes |
| IN_ROUTE_LEFT | 2023-2025 | TE | 10 | 17 | 0.436 | 1.117 | 0.487 | yes |
| IN_ROUTE_LEFT | 2024-2025 | TE | 13 | 17 | 0.587 | 1.032 | 0.605 | yes |
| LINE_DRILL | 2024-2025 | DB | 48 | 37 | 0.512 | 0.613 | 0.314 | yes |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023-2024 | OL | 37 | 23 | 0.898 | 0.744 | 0.668 | yes |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023-2025 | OL | 37 | 38 | 0.872 | 0.647 | 0.564 | yes |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2024-2025 | OL | 23 | 38 | 0.322 | 0.740 | 0.238 | yes |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023-2024 | OL | 35 | 46 | 2.132 | 0.628 | 1.340 | yes |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023-2025 | OL | 35 | 38 | 2.207 | 0.656 | 1.449 | yes |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2024-2025 | OL | 46 | 38 | 0.727 | 0.614 | 0.446 | yes |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023-2024 | OL | 32 | 23 | 0.345 | 0.766 | 0.264 | yes |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023-2025 | OL | 32 | 38 | 0.483 | 0.672 | 0.325 | yes |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2024-2025 | OL | 23 | 38 | 0.479 | 0.740 | 0.354 | yes |
| OVER_SHOULDER_ADJUST | 2023-2024 | WR | 37 | 29 | 0.686 | 0.695 | 0.477 | yes |
| OVER_SHOULDER_ADJUST | 2023-2025 | WR | 37 | 34 | 0.735 | 0.666 | 0.489 | yes |
| OVER_SHOULDER_ADJUST | 2024-2025 | TE | 13 | 17 | 0.787 | 1.032 | 0.812 | yes |
| OVER_SHOULDER_ADJUST | 2024-2025 | WR | 29 | 34 | 0.378 | 0.708 | 0.267 | yes |
| PASS_PRO-MIRROR_DRILL | 2024-2025 | OL | 46 | 38 | 0.831 | 0.614 | 0.510 | yes |
| PASS_RUSH_DRILL | 2023-2024 | DL | 37 | 37 | 0.755 | 0.651 | 0.492 | yes |
| PASS_RUSH_DRILL | 2023-2025 | DL | 37 | 44 | 0.526 | 0.625 | 0.329 | yes |
| PASS_RUSH_DRILL | 2024-2025 | DL | 37 | 44 | 0.590 | 0.625 | 0.369 | yes |
| PASS_RUSH_DROP | 2023-2024 | OL | 36 | 46 | 0.502 | 0.623 | 0.313 | yes |
| PASS_RUSH_DROP | 2023-2025 | OL | 36 | 38 | 0.430 | 0.652 | 0.280 | yes |
| PASS_RUSH_DROP | 2024-2025 | OL | 46 | 38 | 0.513 | 0.614 | 0.315 | yes |
| POST_CORNER_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | 0.459 | 0.674 | 0.310 | yes |
| POST_CORNER_ROUTE_RIGHT | 2023-2024 | WR | 36 | 29 | 0.585 | 0.699 | 0.409 | yes |
| POST_CORNER_ROUTE_RIGHT | 2023-2025 | WR | 36 | 31 | 0.448 | 0.686 | 0.307 | yes |
| POST_CORNER_ROUTE_RIGHT | 2024-2025 | WR | 29 | 31 | 0.490 | 0.724 | 0.355 | yes |
| RED_ZONE_FADE_RIGHT | 2023-2024 | WR | 36 | 29 | 0.968 | 0.699 | 0.677 | yes |
| RED_ZONE_FADE_RIGHT | 2023-2025 | WR | 36 | 33 | 0.641 | 0.675 | 0.433 | yes |
| RED_ZONE_FADE_RIGHT | 2024-2025 | WR | 29 | 33 | 0.795 | 0.713 | 0.567 | yes |
| RUN_AND_CLUB_DRILL | 2023-2024 | DL | 33 | 36 | 0.512 | 0.675 | 0.345 | yes |
| RUN_AND_CLUB_DRILL | 2023-2025 | DL | 33 | 43 | 0.570 | 0.648 | 0.370 | yes |
| RUN_AND_CLUB_DRILL | 2024-2025 | DL | 36 | 43 | 0.509 | 0.633 | 0.322 | yes |
| RUN_THE_HOOP_DRILL | 2023-2024 | DL | 32 | 35 | 0.471 | 0.685 | 0.323 | yes |
| RUN_THE_HOOP_DRILL | 2023-2025 | DL | 32 | 42 | 0.523 | 0.657 | 0.344 | yes |
| RUN_THE_HOOP_DRILL | 2024-2025 | DL | 35 | 42 | 0.472 | 0.641 | 0.303 | yes |
| SCREEN_DRILL | 2023-2024 | OL | 35 | 46 | 0.702 | 0.628 | 0.441 | yes |
| SCREEN_DRILL | 2023-2025 | OL | 35 | 38 | 0.745 | 0.656 | 0.489 | yes |
| SCREEN_DRILL | 2024-2025 | OL | 46 | 38 | 0.798 | 0.614 | 0.490 | yes |
| SHORT_SHUTTLE | 2023-2024 | OL | 13 | 22 | 0.221 | 0.980 | 0.216 | yes |
| SHORT_SHUTTLE | 2023-2025 | OL | 13 | 19 | 0.815 | 1.008 | 0.822 | yes |
| SHORT_SHUTTLE | 2024-2025 | DL | 15 | 15 | 0.406 | 1.023 | 0.416 | yes |
| SHORT_SHUTTLE | 2024-2025 | OL | 22 | 19 | 0.826 | 0.877 | 0.725 | yes |
| SHORT_ZONE_BREAKS | 2023-2024 | DL | 23 | 17 | 0.921 | 0.896 | 0.826 | yes |
| SLANT_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | 0.248 | 0.674 | 0.167 | yes |
| SLANT_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | 0.247 | 0.643 | 0.159 | yes |
| SLANT_ROUTE_LEFT | 2024-2025 | WR | 31 | 37 | 0.218 | 0.682 | 0.149 | yes |
| SLOT_SAIL_ROUTE_RIGHT | 2023-2024 | WR | 33 | 30 | 1.337 | 0.707 | 0.945 | yes |
| SLOT_SAIL_ROUTE_RIGHT | 2023-2025 | WR | 33 | 35 | 0.779 | 0.680 | 0.529 | yes |
| SLOT_SAIL_ROUTE_RIGHT | 2024-2025 | WR | 30 | 35 | 1.361 | 0.697 | 0.948 | yes |
| SLOT_STRIKE_ROUTE_LEFT | 2023-2024 | WR | 37 | 28 | 0.815 | 0.702 | 0.572 | yes |
| SLOT_STRIKE_ROUTE_LEFT | 2023-2025 | WR | 37 | 36 | 0.725 | 0.656 | 0.475 | yes |
| SLOT_STRIKE_ROUTE_LEFT | 2024-2025 | WR | 28 | 36 | 0.434 | 0.706 | 0.306 | yes |
| SPEED_OUT_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | 0.536 | 0.643 | 0.345 | yes |
| TERYL_AUSTIN_DRILL_1 | 2023-2024 | DB | 17 | 47 | 0.558 | 0.793 | 0.442 | yes |
| TERYL_AUSTIN_DRILL_1 | 2023-2025 | DB | 17 | 37 | 0.568 | 0.821 | 0.466 | yes |
| TERYL_AUSTIN_DRILL_1 | 2024-2025 | DB | 47 | 37 | 0.576 | 0.616 | 0.354 | yes |
| TERYL_AUSTIN_DRILL_2 | 2023-2024 | DB | 33 | 46 | 0.692 | 0.639 | 0.442 | yes |
| TERYL_AUSTIN_DRILL_2 | 2023-2025 | DB | 33 | 32 | 0.559 | 0.695 | 0.388 | yes |
| TERYL_AUSTIN_DRILL_2 | 2024-2025 | DB | 46 | 32 | 0.773 | 0.645 | 0.499 | yes |
| THREE_CONE_DRILL | 2023-2024 | DL | 19 | 12 | 0.795 | 1.033 | 0.821 | yes |
| THREE_CONE_DRILL | 2023-2024 | OL | 12 | 20 | 1.202 | 1.023 | 1.230 | yes |
| THREE_CONE_DRILL | 2023-2025 | DL | 19 | 14 | 0.376 | 0.987 | 0.371 | yes |
| THREE_CONE_DRILL | 2023-2025 | OL | 12 | 16 | 0.574 | 1.070 | 0.614 | yes |
| THREE_CONE_DRILL | 2024-2025 | DL | 12 | 14 | 0.780 | 1.102 | 0.860 | yes |
| THREE_CONE_DRILL | 2024-2025 | OL | 20 | 16 | 1.309 | 0.940 | 1.230 | yes |
| WHEEL_ROUTE_LEFT | 2023-2024 | TE | 11 | 13 | 0.290 | 1.148 | 0.333 | yes |
| WHEEL_ROUTE_LEFT | 2023-2025 | TE | 11 | 16 | 0.142 | 1.097 | 0.156 | yes |
| WHEEL_ROUTE_LEFT | 2024-2025 | TE | 13 | 16 | 0.291 | 1.046 | 0.305 | yes |
| W_DRILL | 2023-2024 | DB | 35 | 49 | 1.323 | 0.620 | 0.821 | yes |
| W_DRILL | 2023-2025 | DB | 35 | 37 | 1.365 | 0.661 | 0.901 | yes |
| W_DRILL | 2024-2025 | DB | 49 | 37 | 0.692 | 0.610 | 0.422 | yes |

## 9. Position class detail

One row per drill, year pair and position class. `shift` is in pooled standard deviations, `log_vr` a natural logarithm and `rank` the rank-biserial correlation. The classes kept out of the rules are marked.

| drill | pair | position class | athletes y1 | athletes y2 | class_mean_shift_sd | shift interval | variance_ratio_log | variance interval | rank_separation_r | rank interval | rank p | in the rules | excluded because |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023-2024 | DB | 35 | 50 | -0.786 | [-1.372, -0.332] | 0.362 | [-0.833, 1.965] | -0.583 | [-0.774, -0.382] | 0.0000 | yes |  |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023-2025 | DB | 35 | 37 | -0.805 | [-1.155, -0.490] | -1.418 | [-2.390, 0.176] | -0.509 | [-0.718, -0.276] | 0.0002 | yes |  |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2024-2025 | DB | 50 | 37 | 0.254 | [-0.140, 0.857] | -1.780 | [-2.679, -0.696] | 0.291 | [0.050, 0.507] | 0.0208 | yes |  |
| BACK_PEDAL_AND_REACT | 2023-2024 | DL | 24 | 17 | -0.178 | [-0.966, 0.433] | 0.268 | [-1.072, 1.483] | -0.228 | [-0.583, 0.142] | 0.2230 | yes |  |
| BACK_PEDAL_AND_REACT | 2023-2025 | DL | 24 | 18 | -0.901 | [-1.911, -0.309] | 0.074 | [-0.913, 1.223] | -0.539 | [-0.824, -0.238] | 0.0032 | yes |  |
| BACK_PEDAL_AND_REACT | 2024-2025 | DL | 17 | 18 | -0.665 | [-1.440, -0.018] | -0.194 | [-1.171, 1.003] | -0.376 | [-0.716, -0.013] | 0.0588 | yes |  |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023-2024 | DB | 35 | 50 | -7.568 | [-11.940, -5.802] | -3.284 | [-4.011, -2.281] | -1.000 | [-1.000, -1.000] | 0.0000 | yes |  |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023-2025 | DB | 35 | 37 | -1.748 | [-2.522, -1.230] | -1.157 | [-1.900, -0.162] | -0.841 | [-0.960, -0.682] | 0.0000 | yes |  |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2024-2025 | DB | 50 | 37 | 9.616 | [8.450, 11.681] | 2.127 | [1.616, 2.622] | 1.000 | [1.000, 1.000] | 0.0000 | yes |  |
| BLOCK_EXPLOSION | 2023-2024 | TE | 9 | 13 | -0.677 | [-1.749, 0.134] | -0.448 | [-1.530, 0.967] | -0.376 | [-0.804, 0.111] | 0.1503 | no | fewer than 10 athletes in one of the two years |
| BLOCK_EXPLOSION | 2023-2025 | TE | 9 | 17 | -1.502 | [-2.838, -0.790] | -1.845 | [-3.275, -0.383] | -0.739 | [-1.000, -0.373] | 0.0025 | no | fewer than 10 athletes in one of the two years |
| BLOCK_EXPLOSION | 2024-2025 | TE | 13 | 17 | -0.840 | [-1.756, -0.176] | -1.396 | [-2.799, -0.268] | -0.398 | [-0.778, 0.032] | 0.0683 | yes |  |
| BODY_CONTROL_DRILL | 2023-2024 | DL | 33 | 36 | 0.902 | [0.289, 2.390] | -1.441 | [-2.331, 1.064] | 0.762 | [0.564, 0.926] | 0.0000 | yes |  |
| BODY_CONTROL_DRILL | 2023-2025 | DL | 33 | 42 | 0.228 | [-0.201, 1.442] | -2.790 | [-3.699, -0.257] | 0.558 | [0.336, 0.779] | 0.0000 | yes |  |
| BODY_CONTROL_DRILL | 2024-2025 | DL | 36 | 42 | -1.407 | [-2.009, -0.928] | -1.350 | [-1.858, -0.813] | -0.653 | [-0.822, -0.442] | 0.0000 | yes |  |
| BOX_DRILL | 2023-2024 | DB | 35 | 50 | 0.280 | [-0.172, 1.111] | -1.784 | [-2.884, 1.418] | 0.447 | [0.221, 0.648] | 0.0005 | yes |  |
| BOX_DRILL | 2023-2025 | DB | 35 | 37 | 0.417 | [-0.072, 1.517] | -2.078 | [-3.404, 1.120] | 0.647 | [0.439, 0.829] | 0.0000 | yes |  |
| BOX_DRILL | 2024-2025 | DB | 50 | 37 | 0.257 | [-0.178, 0.666] | -0.294 | [-1.239, 0.414] | 0.127 | [-0.123, 0.364] | 0.3140 | yes |  |
| COMEBACK_ROUTE_RIGHT | 2023-2024 | WR | 36 | 28 | -0.428 | [-0.945, 0.042] | -0.489 | [-1.476, 0.505] | -0.257 | [-0.530, 0.014] | 0.0797 | yes |  |
| COMEBACK_ROUTE_RIGHT | 2023-2025 | WR | 36 | 34 | 2.099 | [1.669, 3.283] | 2.447 | [1.164, 3.474] | 0.934 | [0.809, 1.000] | 0.0000 | yes |  |
| COMEBACK_ROUTE_RIGHT | 2024-2025 | WR | 28 | 34 | 2.288 | [1.810, 3.557] | 2.936 | [1.699, 4.004] | 0.941 | [0.824, 1.000] | 0.0000 | yes |  |
| CORNER_ROUTE | 2024-2025 | TE | 13 | 16 | -2.255 | [-3.476, -1.570] | -0.762 | [-1.992, 0.490] | -0.909 | [-1.000, -0.726] | 0.0000 | yes |  |
| CURL_ROUTE_RIGHT | 2023-2024 | WR | 37 | 30 | 1.295 | [0.890, 1.812] | -0.509 | [-1.873, 0.379] | 0.677 | [0.479, 0.855] | 0.0000 | yes |  |
| CURL_ROUTE_RIGHT | 2023-2025 | WR | 37 | 36 | -0.043 | [-0.509, 0.416] | -1.146 | [-1.820, -0.525] | -0.050 | [-0.313, 0.221] | 0.7154 | yes |  |
| CURL_ROUTE_RIGHT | 2024-2025 | WR | 30 | 36 | -1.760 | [-2.410, -1.355] | -0.638 | [-1.532, 0.714] | -0.838 | [-0.948, -0.693] | 0.0000 | yes |  |
| DAGGER_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | -0.369 | [-0.685, 0.003] | -2.085 | [-3.403, 0.284] | -0.245 | [-0.512, 0.020] | 0.0806 | yes |  |
| DAGGER_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | -0.349 | [-0.651, 0.054] | -1.911 | [-3.138, 0.596] | -0.231 | [-0.483, 0.017] | 0.0841 | yes |  |
| DAGGER_ROUTE_LEFT | 2024-2025 | WR | 31 | 37 | 0.033 | [-0.458, 0.515] | 0.174 | [-0.740, 1.079] | 0.005 | [-0.270, 0.280] | 0.9754 | yes |  |
| END_ZONE_FADE_RIGHT | 2024-2025 | TE | 13 | 15 | 0.262 | [-0.471, 1.420] | -0.417 | [-1.731, 1.406] | 0.277 | [-0.185, 0.703] | 0.2210 | yes |  |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023-2024 | OL | 36 | 46 | 0.252 | [-0.182, 0.708] | -0.092 | [-0.667, 0.571] | 0.118 | [-0.133, 0.376] | 0.3621 | yes |  |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023-2025 | OL | 36 | 38 | -2.284 | [-3.075, -1.710] | -0.240 | [-0.956, 0.470] | -0.868 | [-0.963, -0.735] | 0.0000 | yes |  |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2024-2025 | OL | 46 | 38 | -2.609 | [-3.299, -2.111] | -0.148 | [-0.854, 0.438] | -0.930 | [-0.992, -0.848] | 0.0000 | yes |  |
| FLAT_ROUTE_LEFT | 2023-2024 | TE | 12 | 13 | 1.502 | [1.184, 3.196] | 2.829 | [0.506, 4.231] | 0.981 | [0.923, 1.000] | 0.0000 | yes |  |
| FLAT_ROUTE_LEFT | 2023-2025 | TE | 12 | 17 | -0.650 | [-1.633, 0.077] | 0.400 | [-0.514, 1.517] | -0.392 | [-0.760, 0.010] | 0.0788 | yes |  |
| FLAT_ROUTE_LEFT | 2024-2025 | TE | 13 | 17 | -1.721 | [-3.703, -1.378] | -2.429 | [-3.573, -0.154] | -0.973 | [-1.000, -0.905] | 0.0000 | yes |  |
| FORTY_YARD_DASH | 2023-2024 | DB | 33 | 40 | -0.063 | [-0.407, 0.563] | -1.281 | [-2.680, 1.356] | 0.075 | [-0.201, 0.339] | 0.5861 | yes |  |
| FORTY_YARD_DASH | 2023-2024 | DL | 33 | 31 | 0.025 | [-0.451, 0.540] | -0.314 | [-0.828, 0.311] | 0.027 | [-0.249, 0.304] | 0.8558 | yes |  |
| FORTY_YARD_DASH | 2023-2024 | OL | 30 | 37 | 0.222 | [-0.252, 0.690] | 0.633 | [0.108, 1.226] | 0.125 | [-0.154, 0.390] | 0.3839 | yes |  |
| FORTY_YARD_DASH | 2023-2024 | TE | 9 | 11 | -0.799 | [-2.003, 0.031] | 0.300 | [-0.769, 1.361] | -0.515 | [-0.879, -0.050] | 0.0568 | no | fewer than 10 athletes in one of the two years |
| FORTY_YARD_DASH | 2023-2024 | WR | 33 | 28 | 0.621 | [0.113, 1.224] | 1.023 | [0.001, 1.801] | 0.393 | [0.114, 0.654] | 0.0087 | yes |  |
| FORTY_YARD_DASH | 2023-2025 | DB | 33 | 29 | 0.031 | [-0.346, 0.849] | -1.637 | [-2.859, 0.844] | 0.218 | [-0.076, 0.483] | 0.1415 | yes |  |
| FORTY_YARD_DASH | 2023-2025 | DL | 33 | 29 | 0.717 | [0.217, 1.315] | -0.496 | [-1.112, 0.145] | 0.443 | [0.179, 0.671] | 0.0028 | yes |  |
| FORTY_YARD_DASH | 2023-2025 | OL | 30 | 28 | 0.589 | [0.073, 1.169] | 0.161 | [-0.484, 0.799] | 0.326 | [0.033, 0.592] | 0.0335 | yes |  |
| FORTY_YARD_DASH | 2023-2025 | TE | 9 | 14 | 1.221 | [0.459, 2.318] | 0.394 | [-0.493, 1.412] | 0.587 | [0.175, 0.897] | 0.0206 | no | fewer than 10 athletes in one of the two years |
| FORTY_YARD_DASH | 2023-2025 | WR | 33 | 33 | 1.259 | [0.874, 1.769] | 1.024 | [0.069, 1.802] | 0.665 | [0.450, 0.852] | 0.0000 | yes |  |
| FORTY_YARD_DASH | 2024-2025 | DB | 40 | 29 | 0.152 | [-0.305, 0.689] | -0.356 | [-1.140, 0.629] | 0.150 | [-0.129, 0.428] | 0.2919 | yes |  |
| FORTY_YARD_DASH | 2024-2025 | DL | 31 | 29 | 0.758 | [0.264, 1.320] | -0.182 | [-0.675, 0.301] | 0.422 | [0.141, 0.665] | 0.0051 | yes |  |
| FORTY_YARD_DASH | 2024-2025 | OL | 37 | 28 | 0.281 | [-0.205, 0.808] | -0.473 | [-1.161, 0.103] | 0.166 | [-0.110, 0.444] | 0.2570 | yes |  |
| FORTY_YARD_DASH | 2024-2025 | TE | 11 | 14 | 1.871 | [1.095, 3.180] | 0.094 | [-0.849, 1.227] | 0.812 | [0.539, 0.987] | 0.0007 | yes |  |
| FORTY_YARD_DASH | 2024-2025 | WR | 28 | 33 | 0.526 | [0.027, 1.074] | 0.001 | [-1.028, 1.101] | 0.337 | [0.045, 0.618] | 0.0245 | yes |  |
| FOUR_BAG_AGILITY_DRILL | 2023-2024 | DL | 33 | 35 | -0.031 | [-0.424, 0.549] | 1.581 | [0.039, 2.755] | 0.023 | [-0.268, 0.307] | 0.8732 | yes |  |
| FOUR_BAG_AGILITY_DRILL | 2023-2025 | DL | 33 | 44 | -2.291 | [-3.247, -1.670] | -0.244 | [-1.264, 0.776] | -0.898 | [-1.000, -0.759] | 0.0000 | yes |  |
| FOUR_BAG_AGILITY_DRILL | 2024-2025 | DL | 35 | 44 | -1.256 | [-2.559, -0.571] | -1.826 | [-3.047, -0.201] | -0.847 | [-0.965, -0.691] | 0.0000 | yes |  |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023-2024 | DL | 32 | 36 | 1.231 | [0.857, 2.265] | -1.885 | [-2.763, -0.294] | 0.781 | [0.585, 0.951] | 0.0000 | yes |  |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023-2025 | DL | 32 | 44 | -1.483 | [-2.848, -0.743] | -1.681 | [-2.706, -0.062] | -0.876 | [-0.983, -0.721] | 0.0000 | yes |  |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2024-2025 | DL | 36 | 44 | -5.049 | [-6.021, -4.371] | 0.204 | [-0.335, 0.708] | -1.000 | [-1.000, -1.000] | 0.0000 | yes |  |
| GAUNTLET_DRILL | 2023-2024 | DB | 34 | 48 | 2.678 | [2.112, 3.540] | 1.029 | [0.421, 1.658] | 0.925 | [0.836, 0.991] | 0.0000 | yes |  |
| GAUNTLET_DRILL | 2023-2024 | TE | 12 | 13 | 1.375 | [0.594, 2.735] | 0.452 | [-1.269, 1.544] | 0.699 | [0.339, 0.974] | 0.0032 | yes |  |
| GAUNTLET_DRILL | 2023-2024 | WR | 39 | 31 | 0.756 | [0.305, 1.263] | -0.030 | [-0.881, 0.722] | 0.413 | [0.169, 0.636] | 0.0032 | yes |  |
| GAUNTLET_DRILL | 2023-2025 | DB | 34 | 37 | 4.024 | [3.421, 4.975] | 0.107 | [-0.538, 0.716] | 0.998 | [0.992, 1.000] | 0.0000 | yes |  |
| GAUNTLET_DRILL | 2023-2025 | TE | 12 | 16 | 5.897 | [4.777, 8.533] | 1.689 | [0.703, 2.685] | 1.000 | [1.000, 1.000] | 0.0000 | yes |  |
| GAUNTLET_DRILL | 2023-2025 | WR | 39 | 37 | 0.153 | [-0.291, 0.643] | -0.351 | [-1.349, 0.440] | 0.143 | [-0.119, 0.390] | 0.2840 | yes |  |
| GAUNTLET_DRILL | 2024-2025 | DB | 48 | 37 | 0.318 | [-0.093, 0.753] | -0.922 | [-1.587, -0.230] | 0.188 | [-0.055, 0.426] | 0.1397 | yes |  |
| GAUNTLET_DRILL | 2024-2025 | TE | 13 | 16 | 4.817 | [3.914, 7.138] | 1.237 | [0.133, 2.933] | 1.000 | [1.000, 1.000] | 0.0000 | yes |  |
| GAUNTLET_DRILL | 2024-2025 | WR | 31 | 37 | -0.665 | [-1.141, -0.235] | -0.321 | [-1.293, 0.641] | -0.350 | [-0.612, -0.085] | 0.0135 | yes |  |
| GO_ROUTE_RIGHT | 2023-2024 | WR | 35 | 29 | -0.631 | [-1.229, -0.150] | 0.006 | [-1.057, 1.177] | -0.461 | [-0.713, -0.183] | 0.0016 | yes |  |
| GO_ROUTE_RIGHT | 2023-2025 | WR | 35 | 34 | -0.265 | [-0.824, 0.215] | 0.630 | [-0.866, 1.897] | -0.268 | [-0.519, 0.010] | 0.0558 | yes |  |
| GO_ROUTE_RIGHT | 2024-2025 | WR | 29 | 34 | 0.262 | [-0.259, 0.732] | 0.624 | [-0.864, 1.773] | 0.213 | [-0.073, 0.514] | 0.1486 | yes |  |
| HOOK_ROUTE_RIGHT | 2023-2024 | TE | 11 | 13 | 1.622 | [0.907, 2.911] | -1.103 | [-2.119, 0.184] | 0.776 | [0.469, 0.986] | 0.0014 | yes |  |
| HOOK_ROUTE_RIGHT | 2023-2025 | TE | 11 | 17 | 0.998 | [0.270, 1.967] | -0.673 | [-1.993, 0.617] | 0.529 | [0.070, 0.883] | 0.0209 | yes |  |
| HOOK_ROUTE_RIGHT | 2024-2025 | TE | 13 | 17 | -0.704 | [-1.752, -0.020] | 0.430 | [-0.978, 1.520] | -0.475 | [-0.810, -0.122] | 0.0288 | yes |  |
| IN_ROUTE_LEFT | 2023-2024 | TE | 10 | 13 | 1.483 | [0.997, 2.314] | 1.320 | [-0.623, 2.631] | 0.823 | [0.554, 1.000] | 0.0010 | yes |  |
| IN_ROUTE_LEFT | 2023-2025 | TE | 10 | 17 | -0.363 | [-1.022, 0.443] | 0.871 | [-1.420, 2.396] | -0.124 | [-0.588, 0.330] | 0.6140 | yes |  |
| IN_ROUTE_LEFT | 2024-2025 | TE | 13 | 17 | -1.574 | [-2.280, -1.239] | -0.449 | [-2.889, 1.667] | -0.919 | [-1.000, -0.756] | 0.0000 | yes |  |
| LINE_DRILL | 2024-2025 | DB | 48 | 37 | 0.170 | [-0.329, 0.531] | 1.672 | [0.611, 2.551] | -0.037 | [-0.308, 0.226] | 0.7732 | yes |  |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023-2024 | OL | 37 | 23 | -1.082 | [-2.414, -0.837] | -2.289 | [-3.700, 0.537] | -0.833 | [-0.959, -0.646] | 0.0000 | yes |  |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023-2025 | OL | 37 | 38 | -0.790 | [-1.674, -0.633] | -3.218 | [-4.457, -0.474] | -0.698 | [-0.864, -0.508] | 0.0000 | yes |  |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2024-2025 | OL | 23 | 38 | 0.876 | [0.299, 1.787] | -0.929 | [-1.749, 0.127] | 0.549 | [0.237, 0.826] | 0.0003 | yes |  |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023-2024 | OL | 35 | 46 | -0.647 | [-1.657, -0.543] | -3.788 | [-4.973, 0.293] | -0.790 | [-0.908, -0.653] | 0.0000 | yes |  |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023-2025 | OL | 35 | 38 | -0.240 | [-0.525, 0.277] | -2.342 | [-4.798, 1.582] | -0.047 | [-0.305, 0.226] | 0.7314 | yes |  |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2024-2025 | OL | 46 | 38 | 1.167 | [0.918, 1.874] | 1.446 | [-0.686, 2.513] | 0.799 | [0.650, 0.918] | 0.0000 | yes |  |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023-2024 | OL | 32 | 23 | -1.126 | [-1.809, -0.590] | -0.079 | [-0.687, 0.519] | -0.596 | [-0.807, -0.348] | 0.0002 | yes |  |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023-2025 | OL | 32 | 38 | -0.857 | [-1.952, -0.274] | 1.021 | [-0.731, 2.070] | -0.634 | [-0.824, -0.424] | 0.0000 | yes |  |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2024-2025 | OL | 23 | 38 | -0.054 | [-0.736, 0.363] | 1.100 | [-0.658, 2.139] | -0.193 | [-0.484, 0.106] | 0.2104 | yes |  |
| OVER_SHOULDER_ADJUST | 2023-2024 | WR | 37 | 29 | -0.050 | [-0.384, 0.642] | -2.470 | [-3.680, -0.503] | 0.170 | [-0.107, 0.433] | 0.2406 | yes |  |
| OVER_SHOULDER_ADJUST | 2023-2025 | WR | 37 | 34 | 0.587 | [0.068, 1.682] | -1.413 | [-2.660, 0.615] | 0.585 | [0.361, 0.781] | 0.0000 | yes |  |
| OVER_SHOULDER_ADJUST | 2024-2025 | TE | 13 | 17 | -0.570 | [-3.447, 0.114] | 2.481 | [-0.847, 3.903] | -0.801 | [-1.000, -0.520] | 0.0002 | yes |  |
| OVER_SHOULDER_ADJUST | 2024-2025 | WR | 29 | 34 | 1.234 | [0.775, 1.795] | 1.057 | [0.293, 1.849] | 0.629 | [0.397, 0.817] | 0.0000 | yes |  |
| PASS_PRO-MIRROR_DRILL | 2024-2025 | OL | 46 | 38 | -0.692 | [-1.298, -0.235] | -1.138 | [-1.785, -0.344] | -0.453 | [-0.660, -0.221] | 0.0004 | yes |  |
| PASS_RUSH_DRILL | 2023-2024 | DL | 37 | 37 | 0.315 | [-0.137, 1.035] | 0.253 | [-3.052, 2.620] | 0.516 | [0.263, 0.741] | 0.0001 | yes |  |
| PASS_RUSH_DRILL | 2023-2025 | DL | 37 | 44 | 0.443 | [-0.041, 1.748] | -2.195 | [-3.057, -0.146] | 0.608 | [0.383, 0.808] | 0.0000 | yes |  |
| PASS_RUSH_DRILL | 2024-2025 | DL | 37 | 44 | -0.008 | [-0.338, 0.889] | -2.447 | [-3.637, 0.493] | 0.267 | [0.003, 0.506] | 0.0395 | yes |  |
| PASS_RUSH_DROP | 2023-2024 | OL | 36 | 46 | 0.079 | [-0.385, 0.468] | 0.640 | [-0.554, 1.678] | -0.162 | [-0.412, 0.099] | 0.2120 | yes |  |
| PASS_RUSH_DROP | 2023-2025 | OL | 36 | 38 | -0.391 | [-1.087, 0.068] | 0.117 | [-1.766, 1.216] | -0.450 | [-0.695, -0.192] | 0.0009 | yes |  |
| PASS_RUSH_DROP | 2024-2025 | OL | 46 | 38 | -0.405 | [-0.859, 0.012] | -0.523 | [-2.471, 0.730] | -0.354 | [-0.577, -0.126] | 0.0055 | yes |  |
| POST_CORNER_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | 0.207 | [-0.230, 0.722] | 0.629 | [-0.257, 1.748] | 0.074 | [-0.193, 0.372] | 0.5977 | yes |  |
| POST_CORNER_ROUTE_RIGHT | 2023-2024 | WR | 36 | 29 | 2.163 | [1.576, 3.082] | 0.231 | [-0.668, 1.356] | 0.876 | [0.724, 0.985] | 0.0000 | yes |  |
| POST_CORNER_ROUTE_RIGHT | 2023-2025 | WR | 36 | 31 | 1.287 | [0.694, 2.219] | -1.131 | [-1.911, -0.074] | 0.735 | [0.526, 0.899] | 0.0000 | yes |  |
| POST_CORNER_ROUTE_RIGHT | 2024-2025 | WR | 29 | 31 | -1.409 | [-1.973, -0.955] | -1.362 | [-2.043, -0.549] | -0.709 | [-0.880, -0.476] | 0.0000 | yes |  |
| RED_ZONE_FADE_RIGHT | 2023-2024 | WR | 36 | 29 | 0.130 | [-0.381, 0.601] | 0.481 | [-1.290, 2.599] | -0.042 | [-0.327, 0.247] | 0.7764 | yes |  |
| RED_ZONE_FADE_RIGHT | 2023-2025 | WR | 36 | 33 | -0.819 | [-1.384, -0.569] | -1.922 | [-2.976, 0.183] | -0.582 | [-0.786, -0.360] | 0.0000 | yes |  |
| RED_ZONE_FADE_RIGHT | 2024-2025 | WR | 29 | 33 | -0.819 | [-1.187, -0.537] | -2.403 | [-3.238, -0.794] | -0.532 | [-0.752, -0.285] | 0.0003 | yes |  |
| RUN_AND_CLUB_DRILL | 2023-2024 | DL | 33 | 36 | -0.308 | [-0.709, 0.173] | -0.513 | [-1.532, 1.086] | -0.067 | [-0.339, 0.207] | 0.6339 | yes |  |
| RUN_AND_CLUB_DRILL | 2023-2025 | DL | 33 | 43 | 1.401 | [0.755, 2.424] | -0.017 | [-1.387, 1.709] | 0.817 | [0.650, 0.944] | 0.0000 | yes |  |
| RUN_AND_CLUB_DRILL | 2024-2025 | DL | 36 | 43 | 1.878 | [1.521, 2.432] | 0.497 | [-0.530, 1.340] | 0.887 | [0.777, 0.974] | 0.0000 | yes |  |
| RUN_THE_HOOP_DRILL | 2023-2024 | DL | 32 | 35 | -0.268 | [-0.724, 0.242] | -0.471 | [-1.411, 0.677] | -0.118 | [-0.401, 0.174] | 0.4098 | yes |  |
| RUN_THE_HOOP_DRILL | 2023-2025 | DL | 32 | 42 | 0.237 | [-0.213, 0.784] | 0.007 | [-0.915, 1.208] | 0.168 | [-0.092, 0.438] | 0.2187 | yes |  |
| RUN_THE_HOOP_DRILL | 2024-2025 | DL | 35 | 42 | 0.530 | [0.104, 0.966] | 0.479 | [-0.260, 1.263] | 0.273 | [0.012, 0.508] | 0.0405 | yes |  |
| SCREEN_DRILL | 2023-2024 | OL | 35 | 46 | -0.966 | [-1.452, -0.529] | 0.339 | [-0.211, 1.007] | -0.489 | [-0.683, -0.264] | 0.0002 | yes |  |
| SCREEN_DRILL | 2023-2025 | OL | 35 | 38 | -0.857 | [-1.482, -0.417] | 0.535 | [-0.236, 1.282] | -0.520 | [-0.744, -0.298] | 0.0001 | yes |  |
| SCREEN_DRILL | 2024-2025 | OL | 46 | 38 | 0.049 | [-0.412, 0.481] | 0.196 | [-0.517, 0.797] | -0.003 | [-0.266, 0.258] | 0.9821 | yes |  |
| SHORT_SHUTTLE | 2023-2024 | DB | 9 | 9 | 0.771 | [0.501, 2.101] | 4.534 | [0.614, 7.382] | 0.654 | [0.185, 1.000] | 0.0214 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2024 | DL | 8 | 15 | 1.120 | [0.741, 2.163] | 2.638 | [0.730, 4.124] | 0.692 | [0.300, 0.942] | 0.0079 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2024 | OL | 13 | 22 | 0.167 | [-0.517, 0.808] | 0.841 | [-0.132, 2.388] | -0.003 | [-0.388, 0.381] | 1.0000 | yes |  |
| SHORT_SHUTTLE | 2023-2024 | TE | 4 | 7 | 1.013 | [0.043, 3.105] | 0.982 | [-1.425, 31.167] | 0.607 | [-0.071, 1.000] | 0.1297 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2024 | WR | 12 | 8 | 1.028 | [0.115, 3.196] | 2.388 | [1.064, 3.264] | 0.427 | [-0.177, 1.000] | 0.1214 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2025 | DB | 9 | 10 | -0.116 | [-0.981, 1.006] | -0.628 | [-1.954, 2.012] | -0.044 | [-0.589, 0.478] | 0.9021 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2025 | DL | 8 | 15 | 0.995 | [0.283, 1.915] | 1.377 | [0.477, 2.578] | 0.492 | [0.050, 0.825] | 0.0590 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2025 | OL | 13 | 19 | -0.839 | [-1.340, -0.361] | 3.790 | [2.633, 5.226] | -0.324 | [-0.664, 0.077] | 0.1283 | yes |  |
| SHORT_SHUTTLE | 2023-2025 | TE | 4 | 10 | 0.143 | [-0.763, 5.046] | 1.512 | [-2.199, 31.728] | 0.300 | [-0.400, 1.000] | 0.4362 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2025 | WR | 12 | 9 | 1.140 | [0.420, 2.434] | 3.001 | [1.202, 4.058] | 0.685 | [0.185, 1.000] | 0.0092 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2024-2025 | DB | 9 | 10 | -0.787 | [-2.241, -0.567] | -5.162 | [-6.495, -1.170] | -0.711 | [-1.000, -0.244] | 0.0099 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2024-2025 | DL | 15 | 15 | -0.500 | [-1.101, 0.227] | -1.262 | [-2.447, 0.720] | -0.249 | [-0.627, 0.191] | 0.2531 | yes |  |
| SHORT_SHUTTLE | 2024-2025 | OL | 22 | 19 | -0.872 | [-1.361, -0.401] | 2.950 | [1.970, 3.854] | -0.316 | [-0.620, 0.046] | 0.0857 | yes |  |
| SHORT_SHUTTLE | 2024-2025 | TE | 7 | 10 | -0.598 | [-1.353, 0.365] | 0.530 | [-3.164, 3.073] | -0.086 | [-0.657, 0.543] | 0.8071 | no | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2024-2025 | WR | 8 | 9 | 0.304 | [-0.773, 1.214] | 0.613 | [-1.245, 1.934] | 0.056 | [-0.542, 0.584] | 0.8844 | no | fewer than 10 athletes in one of the two years |
| SHORT_ZONE_BREAKS | 2023-2024 | DL | 23 | 17 | -2.299 | [-3.727, -1.779] | -1.734 | [-2.852, -0.357] | -0.995 | [-1.000, -0.977] | 0.0000 | yes |  |
| SLANT_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | -1.509 | [-2.112, -1.027] | -0.453 | [-1.322, 0.294] | -0.751 | [-0.893, -0.562] | 0.0000 | yes |  |
| SLANT_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | -7.593 | [-9.284, -6.555] | -0.462 | [-1.295, 0.348] | -1.000 | [-1.000, -1.000] | 0.0000 | yes |  |
| SLANT_ROUTE_LEFT | 2024-2025 | WR | 31 | 37 | -6.902 | [-8.749, -5.904] | -0.009 | [-0.881, 0.903] | -1.000 | [-1.000, -1.000] | 0.0000 | yes |  |
| SLOT_SAIL_ROUTE_RIGHT | 2023-2024 | WR | 33 | 30 | -0.438 | [-1.957, 0.099] | 1.723 | [-1.228, 3.820] | -0.747 | [-0.929, -0.505] | 0.0000 | yes |  |
| SLOT_SAIL_ROUTE_RIGHT | 2023-2025 | WR | 33 | 35 | -1.082 | [-1.766, -0.875] | 0.214 | [-2.149, 2.336] | -0.768 | [-0.902, -0.610] | 0.0000 | yes |  |
| SLOT_SAIL_ROUTE_RIGHT | 2024-2025 | WR | 30 | 35 | -0.189 | [-0.510, 0.549] | -1.508 | [-3.917, 1.578] | 0.226 | [-0.043, 0.508] | 0.1196 | yes |  |
| SLOT_STRIKE_ROUTE_LEFT | 2023-2024 | WR | 37 | 28 | -0.712 | [-1.287, -0.512] | -1.118 | [-3.403, 1.845] | -0.557 | [-0.768, -0.320] | 0.0001 | yes |  |
| SLOT_STRIKE_ROUTE_LEFT | 2023-2025 | WR | 37 | 36 | -0.352 | [-0.674, -0.010] | -3.014 | [-4.147, -0.457] | -0.194 | [-0.443, 0.076] | 0.1549 | yes |  |
| SLOT_STRIKE_ROUTE_LEFT | 2024-2025 | WR | 28 | 36 | 0.748 | [0.432, 1.318] | -1.896 | [-2.931, -0.103] | 0.494 | [0.232, 0.732] | 0.0007 | yes |  |
| SPEED_OUT_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | 1.745 | [1.423, 2.699] | 2.276 | [0.845, 3.089] | 0.942 | [0.872, 0.988] | 0.0000 | yes |  |
| TERYL_AUSTIN_DRILL_1 | 2023-2024 | DB | 17 | 47 | -2.454 | [-3.319, -1.939] | 0.056 | [-0.741, 1.251] | -0.927 | [-0.991, -0.830] | 0.0000 | yes |  |
| TERYL_AUSTIN_DRILL_1 | 2023-2025 | DB | 17 | 37 | -0.831 | [-1.548, -0.273] | 0.124 | [-1.004, 1.500] | -0.552 | [-0.777, -0.270] | 0.0012 | yes |  |
| TERYL_AUSTIN_DRILL_1 | 2024-2025 | DB | 47 | 37 | 1.558 | [1.187, 2.106] | 0.069 | [-0.984, 0.904] | 0.784 | [0.642, 0.910] | 0.0000 | yes |  |
| TERYL_AUSTIN_DRILL_2 | 2023-2024 | DB | 33 | 46 | 1.076 | [0.731, 1.566] | 1.375 | [0.250, 2.189] | 0.652 | [0.453, 0.821] | 0.0000 | yes |  |
| TERYL_AUSTIN_DRILL_2 | 2023-2025 | DB | 33 | 32 | -0.369 | [-0.902, 0.096] | 0.804 | [0.124, 1.465] | -0.211 | [-0.484, 0.063] | 0.1448 | yes |  |
| TERYL_AUSTIN_DRILL_2 | 2024-2025 | DB | 46 | 32 | -1.230 | [-1.799, -0.840] | -0.571 | [-1.387, 0.558] | -0.696 | [-0.863, -0.511] | 0.0000 | yes |  |
| THREE_CONE_DRILL | 2023-2024 | DB | 6 | 10 | 0.442 | [-0.489, 1.713] | 0.156 | [-1.223, 2.701] | 0.267 | [-0.300, 0.817] | 0.4139 | no | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2024 | DL | 19 | 12 | -0.354 | [-0.855, 0.673] | 1.901 | [-1.514, 3.543] | -0.004 | [-0.404, 0.421] | 1.0000 | yes |  |
| THREE_CONE_DRILL | 2023-2024 | OL | 12 | 20 | -0.226 | [-0.607, 0.705] | 3.850 | [0.465, 5.970] | 0.021 | [-0.358, 0.421] | 0.9376 | yes |  |
| THREE_CONE_DRILL | 2023-2024 | TE | 3 | 8 | 0.669 | [-0.415, 1.712] | 2.067 | [0.211, 3.908] | 0.292 | [-0.458, 0.917] | 0.5394 | no | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2024 | WR | 5 | 10 | -0.224 | [-1.325, 1.031] | -0.216 | [-1.660, 4.067] | -0.140 | [-0.700, 0.500] | 0.7111 | no | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2025 | DB | 6 | 8 | 0.563 | [-0.538, 1.886] | -0.208 | [-1.602, 2.287] | 0.292 | [-0.375, 0.833] | 0.4003 | no | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2025 | DL | 19 | 14 | -0.076 | [-0.718, 0.635] | -0.327 | [-1.414, 0.971] | -0.011 | [-0.402, 0.391] | 0.9708 | yes |  |
| THREE_CONE_DRILL | 2023-2025 | OL | 12 | 16 | -0.350 | [-0.852, 0.499] | 2.297 | [-0.430, 4.304] | -0.125 | [-0.542, 0.318] | 0.5880 | yes |  |
| THREE_CONE_DRILL | 2023-2025 | TE | 3 | 8 | -0.802 | [-6.031, 0.217] | 1.854 | [-1.582, 3.823] | -0.667 | [-1.000, -0.081] | 0.1249 | no | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2025 | WR | 5 | 9 | 1.496 | [0.703, 3.028] | 1.228 | [-0.350, 5.474] | 0.778 | [0.200, 1.000] | 0.0231 | no | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2024-2025 | DB | 10 | 8 | 0.076 | [-0.974, 1.050] | -0.364 | [-1.742, 0.885] | 0.025 | [-0.512, 0.563] | 0.9643 | no | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2024-2025 | DL | 12 | 14 | 0.323 | [-0.823, 0.797] | -2.227 | [-3.537, 1.193] | -0.006 | [-0.476, 0.435] | 1.0000 | yes |  |
| THREE_CONE_DRILL | 2024-2025 | OL | 20 | 16 | 0.054 | [-0.816, 0.530] | -1.553 | [-4.553, 2.107] | -0.131 | [-0.503, 0.256] | 0.5130 | yes |  |
| THREE_CONE_DRILL | 2024-2025 | TE | 8 | 8 | -1.105 | [-2.874, -0.233] | -0.212 | [-3.729, 2.048] | -0.750 | [-1.000, -0.250] | 0.0135 | no | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2024-2025 | WR | 10 | 9 | 1.676 | [1.105, 2.979] | 1.444 | [-0.255, 2.976] | 0.856 | [0.556, 1.000] | 0.0019 | no | fewer than 10 athletes in one of the two years |
| WHEEL_ROUTE_LEFT | 2023-2024 | TE | 11 | 13 | 1.153 | [0.485, 2.597] | 2.033 | [0.024, 3.278] | 0.678 | [0.280, 1.000] | 0.0051 | yes |  |
| WHEEL_ROUTE_LEFT | 2023-2025 | TE | 11 | 16 | -5.822 | [-7.609, -5.099] | 0.058 | [-0.744, 1.216] | -1.000 | [-1.000, -1.000] | 0.0000 | yes |  |
| WHEEL_ROUTE_LEFT | 2024-2025 | TE | 13 | 16 | -3.982 | [-8.771, -2.927] | -1.975 | [-3.030, 0.141] | -1.000 | [-1.000, -1.000] | 0.0000 | yes |  |
| W_DRILL | 2023-2024 | DB | 35 | 49 | 0.092 | [-0.299, 0.911] | -2.143 | [-3.217, -0.032] | 0.415 | [0.160, 0.644] | 0.0013 | yes |  |
| W_DRILL | 2023-2025 | DB | 35 | 37 | 0.218 | [-0.181, 1.086] | -1.670 | [-3.119, 0.607] | 0.492 | [0.253, 0.720] | 0.0003 | yes |  |
| W_DRILL | 2024-2025 | DB | 49 | 37 | 0.255 | [-0.182, 0.644] | 0.473 | [-0.660, 1.299] | 0.067 | [-0.190, 0.310] | 0.5971 | yes |  |

## 10. Excluded cells and the statistics that are n/a

Nothing is dropped. Every cell, class and pair that cannot carry a statistic is listed here with the reason.

| drill | pair | position class | athletes y1 | athletes y2 | reason |
| --- | --- | --- | --- | --- | --- |
| BLOCK_EXPLOSION | 2023-2024 | TE | 9 | 13 | fewer than 10 athletes in one of the two years |
| BLOCK_EXPLOSION | 2023-2025 | TE | 9 | 17 | fewer than 10 athletes in one of the two years |
| CIRCUS_ROUTE_LEFT | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| CIRCUS_ROUTE_LEFT | 2023-2024 | WR | 0 | 0 | fewer than two athletes in one of the two years |
| CIRCUS_ROUTE_LEFT | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| CIRCUS_ROUTE_LEFT | 2023-2025 | WR | 0 | 37 | fewer than two athletes in one of the two years |
| CIRCUS_ROUTE_LEFT | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| CIRCUS_ROUTE_LEFT | 2024-2025 | WR | 0 | 37 | fewer than two athletes in one of the two years |
| CORNER_ROUTE | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| CORNER_ROUTE | 2023-2024 | TE | 1 | 13 | fewer than two athletes in one of the two years |
| CORNER_ROUTE | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| CORNER_ROUTE | 2023-2025 | TE | 1 | 16 | fewer than two athletes in one of the two years |
| END_ZONE_FADE_RIGHT | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| END_ZONE_FADE_RIGHT | 2023-2024 | TE | 0 | 13 | fewer than two athletes in one of the two years |
| END_ZONE_FADE_RIGHT | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| END_ZONE_FADE_RIGHT | 2023-2025 | TE | 0 | 15 | fewer than two athletes in one of the two years |
| FORTY_YARD_DASH | 2023-2024 | TE | 9 | 11 | fewer than 10 athletes in one of the two years |
| FORTY_YARD_DASH | 2023-2025 | TE | 9 | 14 | fewer than 10 athletes in one of the two years |
| FOUR_BAG_SHUFFLE_DRILL | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| FOUR_BAG_SHUFFLE_DRILL | 2023-2024 | DL | 3 | 0 | fewer than two athletes in one of the two years |
| FOUR_BAG_SHUFFLE_DRILL | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| FOUR_BAG_SHUFFLE_DRILL | 2023-2025 | DL | 3 | 0 | fewer than two athletes in one of the two years |
| FOUR_BAG_SHUFFLE_DRILL | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| FOUR_BAG_SHUFFLE_DRILL | 2024-2025 | DL | 0 | 0 | fewer than two athletes in one of the two years |
| LINE | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| LINE | 2023-2024 | DB | 33 | 0 | fewer than two athletes in one of the two years |
| LINE | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| LINE | 2023-2025 | DB | 33 | 0 | fewer than two athletes in one of the two years |
| LINE | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| LINE | 2024-2025 | DB | 0 | 0 | fewer than two athletes in one of the two years |
| LINE_DRILL | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| LINE_DRILL | 2023-2024 | DB | 0 | 48 | fewer than two athletes in one of the two years |
| LINE_DRILL | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| LINE_DRILL | 2023-2025 | DB | 0 | 37 | fewer than two athletes in one of the two years |
| OVER_SHOULDER_ADJUST | 2023-2024 | TE | 0 | 13 | fewer than two athletes in one of the two years |
| OVER_SHOULDER_ADJUST | 2023-2025 | TE | 0 | 17 | fewer than two athletes in one of the two years |
| OVER_THE_SHOULDER_ADJUST | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| OVER_THE_SHOULDER_ADJUST | 2023-2024 | TE | 12 | 0 | fewer than two athletes in one of the two years |
| OVER_THE_SHOULDER_ADJUST | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| OVER_THE_SHOULDER_ADJUST | 2023-2025 | TE | 12 | 0 | fewer than two athletes in one of the two years |
| OVER_THE_SHOULDER_ADJUST | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| OVER_THE_SHOULDER_ADJUST | 2024-2025 | TE | 0 | 0 | fewer than two athletes in one of the two years |
| PASS_PRO-MIRROR_DRILL | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| PASS_PRO-MIRROR_DRILL | 2023-2024 | OL | 0 | 46 | fewer than two athletes in one of the two years |
| PASS_PRO-MIRROR_DRILL | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| PASS_PRO-MIRROR_DRILL | 2023-2025 | OL | 0 | 38 | fewer than two athletes in one of the two years |
| PASS_PRO_MIRROR_DRILL | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| PASS_PRO_MIRROR_DRILL | 2023-2024 | OL | 37 | 0 | fewer than two athletes in one of the two years |
| PASS_PRO_MIRROR_DRILL | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| PASS_PRO_MIRROR_DRILL | 2023-2025 | OL | 37 | 0 | fewer than two athletes in one of the two years |
| PASS_PRO_MIRROR_DRILL | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| PASS_PRO_MIRROR_DRILL | 2024-2025 | OL | 0 | 0 | fewer than two athletes in one of the two years |
| POST_CORNER_ROUTE_LEFT | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| POST_CORNER_ROUTE_LEFT | 2023-2025 | WR | 39 | 0 | fewer than two athletes in one of the two years |
| POST_CORNER_ROUTE_LEFT | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| POST_CORNER_ROUTE_LEFT | 2024-2025 | WR | 31 | 0 | fewer than two athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2024 | DB | 9 | 9 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2024 | DL | 8 | 15 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2024 | TE | 4 | 7 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2024 | WR | 12 | 8 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2025 | DB | 9 | 10 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2025 | DL | 8 | 15 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2025 | TE | 4 | 10 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2023-2025 | WR | 12 | 9 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2024-2025 | DB | 9 | 10 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2024-2025 | TE | 7 | 10 | fewer than 10 athletes in one of the two years |
| SHORT_SHUTTLE | 2024-2025 | WR | 8 | 9 | fewer than 10 athletes in one of the two years |
| SHORT_ZONE_BREAKS | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAKS | 2023-2025 | DL | 23 | 0 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAKS | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAKS | 2024-2025 | DL | 17 | 0 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2023-2024 | DL | 0 | 0 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2023-2025 | DL | 0 | 20 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_FLAT_WHEEL | 2024-2025 | DL | 0 | 20 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_FORWARD | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_FORWARD | 2023-2024 | DL | 0 | 0 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_FORWARD | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_FORWARD | 2023-2025 | DL | 0 | 20 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_FORWARD | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_FORWARD | 2024-2025 | DL | 0 | 20 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_INSIDE | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_INSIDE | 2023-2024 | DL | 0 | 0 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_INSIDE | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_INSIDE | 2023-2025 | DL | 0 | 18 | fewer than two athletes in one of the two years |
| SHORT_ZONE_BREAK_INSIDE | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHORT_ZONE_BREAK_INSIDE | 2024-2025 | DL | 0 | 18 | fewer than two athletes in one of the two years |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2023-2024 | DL | 4 | 0 | fewer than two athletes in one of the two years |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2023-2025 | DL | 4 | 0 | fewer than two athletes in one of the two years |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SHUFFLE_SPRINT_AND_COD_DRILL | 2024-2025 | DL | 0 | 0 | fewer than two athletes in one of the two years |
| SPEED_OUT_LEFT | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SPEED_OUT_LEFT | 2023-2024 | WR | 0 | 31 | fewer than two athletes in one of the two years |
| SPEED_OUT_LEFT | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SPEED_OUT_LEFT | 2023-2025 | WR | 0 | 0 | fewer than two athletes in one of the two years |
| SPEED_OUT_LEFT | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SPEED_OUT_LEFT | 2024-2025 | WR | 31 | 0 | fewer than two athletes in one of the two years |
| SPEED_OUT_ROUTE_LEFT | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SPEED_OUT_ROUTE_LEFT | 2023-2024 | WR | 39 | 0 | fewer than two athletes in one of the two years |
| SPEED_OUT_ROUTE_LEFT | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| SPEED_OUT_ROUTE_LEFT | 2024-2025 | WR | 0 | 37 | fewer than two athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2024 | DB | 6 | 10 | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2024 | TE | 3 | 8 | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2024 | WR | 5 | 10 | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2025 | DB | 6 | 8 | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2025 | TE | 3 | 8 | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2023-2025 | WR | 5 | 9 | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2024-2025 | DB | 10 | 8 | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2024-2025 | TE | 8 | 8 | fewer than 10 athletes in one of the two years |
| THREE_CONE_DRILL | 2024-2025 | WR | 10 | 9 | fewer than 10 athletes in one of the two years |
| WAVE_DRILL | 2023-2024 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| WAVE_DRILL | 2023-2024 | DL | 4 | 0 | fewer than two athletes in one of the two years |
| WAVE_DRILL | 2023-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| WAVE_DRILL | 2023-2025 | DL | 4 | 0 | fewer than two athletes in one of the two years |
| WAVE_DRILL | 2024-2025 | - | - | - | the year pair holds fewer than 1 position classes with at least two athletes |
| WAVE_DRILL | 2024-2025 | DL | 0 | 0 | fewer than two athletes in one of the two years |

## 11. The verdict rules

* **RED (a) coverage** - the coverage of a year below 50% of the median coverage of the other two years.
* **RED (b) censoring** - the duration distribution of a year cut at the top.
* **RED (c) class mean shift** - a class mean shift of at least 0.30 pooled standard deviations with a bootstrap interval that excludes zero, holding in at least two position classes.
* **RED (d) host statement** - the drill is one of the two the host named in section 12.
* **YELLOW (shift) class mean shift** - a class mean shift of at least 0.15 pooled standard deviations with a bootstrap interval that excludes zero.
* **YELLOW (variance) log variance ratio** - a log variance ratio of at least 0.20 in absolute value with a bootstrap interval that excludes zero.
* **YELLOW (rank) rank separation** - a rank separation of at least 0.10 in absolute value whose test survives the family correction.
* **YELLOW (a) coverage** - the coverage of a year below 80% of the median coverage of the other two years.
* **YELLOW (attempts) single attempt** - more than 40% of the athletes of a year with a single attempt.
* **GREEN** - otherwise. The more severe level wins.
* The three inferential rules, the class mean shift, the log variance ratio and the rank separation, are corrected over the family of drill by metric tests with the Holm-Bonferroni step down procedure. The coverage rules and the censoring rules are data integrity checks and are not corrected.
* The requirement of two position classes holds for the red rule of the class mean shift only. It is the only place where a shift has to persist in more than one position class.

## 12. The two drills the host named

These two drills are red whatever the numbers say. The host states that the repeated attempts of these drills are not the same task, and the file holds no field that tells the two repetitions apart.

* **BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION** - host post 757318, https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/757318
  > While most drills are consistent across attempts, back pedal and transition 45 reaction is uniquely different by attempt.
* **PASS_RUSH_DROP** - host post 751165, https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/751165
  > The pass rush drop drill is done two times, one from right and one from left. This difference between repetitions is unique (almost every other drill's repetitions are the same).

## 13. Appendix: the rank separation and its threshold

**The statistic.** The three draft classes do not overlap, so no athlete is measured twice and a paired rank correlation between two years does not exist. The statistic of the rules is the rank-biserial correlation of the athlete metric between two years inside one position class, `r = 2U / (n1 * n2) - 1`, with `U` the Mann-Whitney count of the pairs in which an athlete of the second year beats an athlete of the first year, ties counted as half a pair on the pooled ranks. The value lies in [-1, 1] and reaches 1 when the two years do not overlap at all.

**The auxiliary scale.** Beside it the report keeps the correlation of the pooled ranks with the year label. Both read the same separation of the two cohorts, but the auxiliary scale cannot exceed `sqrt(3 * n1 * n2 / (N * N - 1))`, which stays below 0.9 for the class sizes of this layer, so it cannot carry a threshold of its own. The rules and the threshold use the rank-biserial correlation; the auxiliary scale is printed in the appendix table below for reading only.

**Where the threshold comes from.** For two samples of equal size drawn from a normal distribution whose means differ by `d` standard deviations, the share of pairs in which the second year wins is `Phi(d / sqrt(2))`, so `r = 2 * Phi(d / sqrt(2)) - 1`. Reversing it gives the limit of the rule in the unit of the other two rules: `d = 0.15` standard deviations gives `r = 0.085`, `d = 0.30` standard deviations gives `r = 0.168`, and `r = 0.10` corresponds to `d = 0.18` standard deviations. The threshold of **0.10** therefore sits between the 0.15 and the 0.30 standard deviation limits of the class mean shift.

One row per drill, year pair and position class, with the auxiliary scale beside the statistic of the rules.

| drill | pair | position class | athletes y1 | athletes y2 | rank_separation_r | auxiliary pooled rank and year scale | in the rules |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023-2024 | DB | 35 | 50 | -0.583 | -0.498 | yes |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023-2025 | DB | 35 | 37 | -0.509 | -0.441 | yes |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2024-2025 | DB | 50 | 37 | 0.291 | 0.250 | yes |
| BACK_PEDAL_AND_REACT | 2023-2024 | DL | 24 | 17 | -0.228 | -0.195 | yes |
| BACK_PEDAL_AND_REACT | 2023-2025 | DL | 24 | 18 | -0.539 | -0.463 | yes |
| BACK_PEDAL_AND_REACT | 2024-2025 | DL | 17 | 18 | -0.376 | -0.327 | yes |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023-2024 | DB | 35 | 50 | -1.000 | -0.853 | yes |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023-2025 | DB | 35 | 37 | -0.841 | -0.728 | yes |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2024-2025 | DB | 50 | 37 | 1.000 | 0.857 | yes |
| BLOCK_EXPLOSION | 2023-2024 | TE | 9 | 13 | -0.376 | -0.321 | no |
| BLOCK_EXPLOSION | 2023-2025 | TE | 9 | 17 | -0.739 | -0.609 | no |
| BLOCK_EXPLOSION | 2024-2025 | TE | 13 | 17 | -0.398 | -0.342 | yes |
| BODY_CONTROL_DRILL | 2023-2024 | DL | 33 | 36 | 0.762 | 0.660 | yes |
| BODY_CONTROL_DRILL | 2023-2025 | DL | 33 | 42 | 0.558 | 0.482 | yes |
| BODY_CONTROL_DRILL | 2024-2025 | DL | 36 | 42 | -0.653 | -0.565 | yes |
| BOX_DRILL | 2023-2024 | DB | 35 | 50 | 0.447 | 0.382 | yes |
| BOX_DRILL | 2023-2025 | DB | 35 | 37 | 0.647 | 0.561 | yes |
| BOX_DRILL | 2024-2025 | DB | 50 | 37 | 0.127 | 0.109 | yes |
| COMEBACK_ROUTE_RIGHT | 2023-2024 | WR | 36 | 28 | -0.257 | -0.222 | yes |
| COMEBACK_ROUTE_RIGHT | 2023-2025 | WR | 36 | 34 | 0.934 | 0.809 | yes |
| COMEBACK_ROUTE_RIGHT | 2024-2025 | WR | 28 | 34 | 0.941 | 0.812 | yes |
| CORNER_ROUTE | 2024-2025 | TE | 13 | 16 | -0.909 | -0.784 | yes |
| CURL_ROUTE_RIGHT | 2023-2024 | WR | 37 | 30 | 0.677 | 0.583 | yes |
| CURL_ROUTE_RIGHT | 2023-2025 | WR | 37 | 36 | -0.050 | -0.044 | yes |
| CURL_ROUTE_RIGHT | 2024-2025 | WR | 30 | 36 | -0.838 | -0.724 | yes |
| DAGGER_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | -0.245 | -0.211 | yes |
| DAGGER_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | -0.231 | -0.200 | yes |
| DAGGER_ROUTE_LEFT | 2024-2025 | WR | 31 | 37 | 0.005 | 0.005 | yes |
| END_ZONE_FADE_RIGHT | 2024-2025 | TE | 13 | 15 | 0.277 | 0.240 | yes |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023-2024 | OL | 36 | 46 | 0.118 | 0.102 | yes |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023-2025 | OL | 36 | 38 | -0.868 | -0.752 | yes |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2024-2025 | OL | 46 | 38 | -0.930 | -0.802 | yes |
| FLAT_ROUTE_LEFT | 2023-2024 | TE | 12 | 13 | 0.981 | 0.852 | yes |
| FLAT_ROUTE_LEFT | 2023-2025 | TE | 12 | 17 | -0.392 | -0.336 | yes |
| FLAT_ROUTE_LEFT | 2024-2025 | TE | 13 | 17 | -0.973 | -0.837 | yes |
| FORTY_YARD_DASH | 2023-2024 | DB | 33 | 40 | 0.075 | 0.065 | yes |
| FORTY_YARD_DASH | 2023-2024 | DL | 33 | 31 | 0.027 | 0.024 | yes |
| FORTY_YARD_DASH | 2023-2024 | OL | 30 | 37 | 0.125 | 0.108 | yes |
| FORTY_YARD_DASH | 2023-2024 | TE | 9 | 11 | -0.515 | -0.446 | no |
| FORTY_YARD_DASH | 2023-2024 | WR | 33 | 28 | 0.393 | 0.340 | yes |
| FORTY_YARD_DASH | 2023-2025 | DB | 33 | 29 | 0.218 | 0.189 | yes |
| FORTY_YARD_DASH | 2023-2025 | DL | 33 | 29 | 0.443 | 0.383 | yes |
| FORTY_YARD_DASH | 2023-2025 | OL | 30 | 28 | 0.326 | 0.283 | yes |
| FORTY_YARD_DASH | 2023-2025 | TE | 9 | 14 | 0.587 | 0.500 | no |
| FORTY_YARD_DASH | 2023-2025 | WR | 33 | 33 | 0.665 | 0.577 | yes |
| FORTY_YARD_DASH | 2024-2025 | DB | 40 | 29 | 0.150 | 0.129 | yes |
| FORTY_YARD_DASH | 2024-2025 | DL | 31 | 29 | 0.422 | 0.365 | yes |
| FORTY_YARD_DASH | 2024-2025 | OL | 37 | 28 | 0.166 | 0.143 | yes |
| FORTY_YARD_DASH | 2024-2025 | TE | 11 | 14 | 0.812 | 0.700 | yes |
| FORTY_YARD_DASH | 2024-2025 | WR | 28 | 33 | 0.337 | 0.291 | yes |
| FOUR_BAG_AGILITY_DRILL | 2023-2024 | DL | 33 | 35 | 0.023 | 0.020 | yes |
| FOUR_BAG_AGILITY_DRILL | 2023-2025 | DL | 33 | 44 | -0.898 | -0.770 | yes |
| FOUR_BAG_AGILITY_DRILL | 2024-2025 | DL | 35 | 44 | -0.847 | -0.729 | yes |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023-2024 | DL | 32 | 36 | 0.781 | 0.676 | yes |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023-2025 | DL | 32 | 44 | -0.876 | -0.750 | yes |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2024-2025 | DL | 36 | 44 | -1.000 | -0.862 | yes |
| GAUNTLET_DRILL | 2023-2024 | DB | 34 | 48 | 0.925 | 0.790 | yes |
| GAUNTLET_DRILL | 2023-2024 | TE | 12 | 13 | 0.699 | 0.607 | yes |
| GAUNTLET_DRILL | 2023-2024 | WR | 39 | 31 | 0.413 | 0.355 | yes |
| GAUNTLET_DRILL | 2023-2025 | DB | 34 | 37 | 0.998 | 0.864 | yes |
| GAUNTLET_DRILL | 2023-2025 | TE | 12 | 16 | 1.000 | 0.858 | yes |
| GAUNTLET_DRILL | 2023-2025 | WR | 39 | 37 | 0.143 | 0.124 | yes |
| GAUNTLET_DRILL | 2024-2025 | DB | 48 | 37 | 0.188 | 0.162 | yes |
| GAUNTLET_DRILL | 2024-2025 | TE | 13 | 16 | 1.000 | 0.862 | yes |
| GAUNTLET_DRILL | 2024-2025 | WR | 31 | 37 | -0.350 | -0.303 | yes |
| GO_ROUTE_RIGHT | 2023-2024 | WR | 35 | 29 | -0.461 | -0.398 | yes |
| GO_ROUTE_RIGHT | 2023-2025 | WR | 35 | 34 | -0.268 | -0.233 | yes |
| GO_ROUTE_RIGHT | 2024-2025 | WR | 29 | 34 | 0.213 | 0.184 | yes |
| HOOK_ROUTE_RIGHT | 2023-2024 | TE | 11 | 13 | 0.776 | 0.671 | yes |
| HOOK_ROUTE_RIGHT | 2023-2025 | TE | 11 | 17 | 0.529 | 0.449 | yes |
| HOOK_ROUTE_RIGHT | 2024-2025 | TE | 13 | 17 | -0.475 | -0.410 | yes |
| IN_ROUTE_LEFT | 2023-2024 | TE | 10 | 13 | 0.823 | 0.708 | yes |
| IN_ROUTE_LEFT | 2023-2025 | TE | 10 | 17 | -0.124 | -0.104 | yes |
| IN_ROUTE_LEFT | 2024-2025 | TE | 13 | 17 | -0.919 | -0.791 | yes |
| LINE_DRILL | 2024-2025 | DB | 48 | 37 | -0.037 | -0.032 | yes |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023-2024 | OL | 37 | 23 | -0.833 | -0.703 | yes |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023-2025 | OL | 37 | 38 | -0.698 | -0.606 | yes |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2024-2025 | OL | 23 | 38 | 0.549 | 0.463 | yes |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023-2024 | OL | 35 | 46 | -0.790 | -0.679 | yes |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023-2025 | OL | 35 | 38 | -0.047 | -0.041 | yes |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2024-2025 | OL | 46 | 38 | 0.799 | 0.690 | yes |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023-2024 | OL | 32 | 23 | -0.596 | -0.511 | yes |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023-2025 | OL | 32 | 38 | -0.634 | -0.548 | yes |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2024-2025 | OL | 23 | 38 | -0.193 | -0.163 | yes |
| OVER_SHOULDER_ADJUST | 2023-2024 | WR | 37 | 29 | 0.170 | 0.146 | yes |
| OVER_SHOULDER_ADJUST | 2023-2025 | WR | 37 | 34 | 0.585 | 0.507 | yes |
| OVER_SHOULDER_ADJUST | 2024-2025 | TE | 13 | 17 | -0.801 | -0.689 | yes |
| OVER_SHOULDER_ADJUST | 2024-2025 | WR | 29 | 34 | 0.629 | 0.544 | yes |
| PASS_PRO-MIRROR_DRILL | 2024-2025 | OL | 46 | 38 | -0.453 | -0.390 | yes |
| PASS_RUSH_DRILL | 2023-2024 | DL | 37 | 37 | 0.516 | 0.447 | yes |
| PASS_RUSH_DRILL | 2023-2025 | DL | 37 | 44 | 0.608 | 0.525 | yes |
| PASS_RUSH_DRILL | 2024-2025 | DL | 37 | 44 | 0.267 | 0.231 | yes |
| PASS_RUSH_DROP | 2023-2024 | OL | 36 | 46 | -0.162 | -0.139 | yes |
| PASS_RUSH_DROP | 2023-2025 | OL | 36 | 38 | -0.450 | -0.390 | yes |
| PASS_RUSH_DROP | 2024-2025 | OL | 46 | 38 | -0.354 | -0.305 | yes |
| POST_CORNER_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | 0.074 | 0.064 | yes |
| POST_CORNER_ROUTE_RIGHT | 2023-2024 | WR | 36 | 29 | 0.876 | 0.756 | yes |
| POST_CORNER_ROUTE_RIGHT | 2023-2025 | WR | 36 | 31 | 0.735 | 0.635 | yes |
| POST_CORNER_ROUTE_RIGHT | 2024-2025 | WR | 29 | 31 | -0.709 | -0.614 | yes |
| RED_ZONE_FADE_RIGHT | 2023-2024 | WR | 36 | 29 | -0.042 | -0.036 | yes |
| RED_ZONE_FADE_RIGHT | 2023-2025 | WR | 36 | 33 | -0.582 | -0.504 | yes |
| RED_ZONE_FADE_RIGHT | 2024-2025 | WR | 29 | 33 | -0.532 | -0.460 | yes |
| RUN_AND_CLUB_DRILL | 2023-2024 | DL | 33 | 36 | -0.067 | -0.058 | yes |
| RUN_AND_CLUB_DRILL | 2023-2025 | DL | 33 | 43 | 0.817 | 0.703 | yes |
| RUN_AND_CLUB_DRILL | 2024-2025 | DL | 36 | 43 | 0.887 | 0.766 | yes |
| RUN_THE_HOOP_DRILL | 2023-2024 | DL | 32 | 35 | -0.118 | -0.102 | yes |
| RUN_THE_HOOP_DRILL | 2023-2025 | DL | 32 | 42 | 0.168 | 0.145 | yes |
| RUN_THE_HOOP_DRILL | 2024-2025 | DL | 35 | 42 | 0.273 | 0.236 | yes |
| SCREEN_DRILL | 2023-2024 | OL | 35 | 46 | -0.489 | -0.421 | yes |
| SCREEN_DRILL | 2023-2025 | OL | 35 | 38 | -0.520 | -0.451 | yes |
| SCREEN_DRILL | 2024-2025 | OL | 46 | 38 | -0.003 | -0.003 | yes |
| SHORT_SHUTTLE | 2023-2024 | DB | 9 | 9 | 0.654 | 0.569 | no |
| SHORT_SHUTTLE | 2023-2024 | DL | 8 | 15 | 0.692 | 0.573 | no |
| SHORT_SHUTTLE | 2023-2024 | OL | 13 | 22 | -0.003 | -0.003 | yes |
| SHORT_SHUTTLE | 2023-2024 | TE | 4 | 7 | 0.607 | 0.509 | no |
| SHORT_SHUTTLE | 2023-2024 | WR | 12 | 8 | 0.427 | 0.364 | no |
| SHORT_SHUTTLE | 2023-2025 | DB | 9 | 10 | -0.044 | -0.039 | no |
| SHORT_SHUTTLE | 2023-2025 | DL | 8 | 15 | 0.492 | 0.409 | no |
| SHORT_SHUTTLE | 2023-2025 | OL | 13 | 19 | -0.324 | -0.277 | yes |
| SHORT_SHUTTLE | 2023-2025 | TE | 4 | 10 | 0.300 | 0.236 | no |
| SHORT_SHUTTLE | 2023-2025 | WR | 12 | 9 | 0.685 | 0.590 | no |
| SHORT_SHUTTLE | 2024-2025 | DB | 9 | 10 | -0.711 | -0.617 | no |
| SHORT_SHUTTLE | 2024-2025 | DL | 15 | 15 | -0.249 | -0.216 | yes |
| SHORT_SHUTTLE | 2024-2025 | OL | 22 | 19 | -0.316 | -0.274 | yes |
| SHORT_SHUTTLE | 2024-2025 | TE | 7 | 10 | -0.086 | -0.073 | no |
| SHORT_SHUTTLE | 2024-2025 | WR | 8 | 9 | 0.056 | 0.048 | no |
| SHORT_ZONE_BREAKS | 2023-2024 | DL | 23 | 17 | -0.995 | -0.853 | yes |
| SLANT_ROUTE_LEFT | 2023-2024 | WR | 39 | 31 | -0.751 | -0.648 | yes |
| SLANT_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | -1.000 | -0.868 | yes |
| SLANT_ROUTE_LEFT | 2024-2025 | WR | 31 | 37 | -1.000 | -0.865 | yes |
| SLOT_SAIL_ROUTE_RIGHT | 2023-2024 | WR | 33 | 30 | -0.747 | -0.647 | yes |
| SLOT_SAIL_ROUTE_RIGHT | 2023-2025 | WR | 33 | 35 | -0.768 | -0.666 | yes |
| SLOT_SAIL_ROUTE_RIGHT | 2024-2025 | WR | 30 | 35 | 0.226 | 0.195 | yes |
| SLOT_STRIKE_ROUTE_LEFT | 2023-2024 | WR | 37 | 28 | -0.557 | -0.479 | yes |
| SLOT_STRIKE_ROUTE_LEFT | 2023-2025 | WR | 37 | 36 | -0.194 | -0.168 | yes |
| SLOT_STRIKE_ROUTE_LEFT | 2024-2025 | WR | 28 | 36 | 0.494 | 0.427 | yes |
| SPEED_OUT_ROUTE_LEFT | 2023-2025 | WR | 39 | 37 | 0.942 | 0.817 | yes |
| TERYL_AUSTIN_DRILL_1 | 2023-2024 | DB | 17 | 47 | -0.927 | -0.710 | yes |
| TERYL_AUSTIN_DRILL_1 | 2023-2025 | DB | 17 | 37 | -0.552 | -0.445 | yes |
| TERYL_AUSTIN_DRILL_1 | 2024-2025 | DB | 47 | 37 | 0.784 | 0.675 | yes |
| TERYL_AUSTIN_DRILL_2 | 2023-2024 | DB | 33 | 46 | 0.652 | 0.558 | yes |
| TERYL_AUSTIN_DRILL_2 | 2023-2025 | DB | 33 | 32 | -0.211 | -0.183 | yes |
| TERYL_AUSTIN_DRILL_2 | 2024-2025 | DB | 46 | 32 | -0.696 | -0.593 | yes |
| THREE_CONE_DRILL | 2023-2024 | DB | 6 | 10 | 0.267 | 0.225 | no |
| THREE_CONE_DRILL | 2023-2024 | DL | 19 | 12 | -0.004 | -0.004 | yes |
| THREE_CONE_DRILL | 2023-2024 | OL | 12 | 20 | 0.021 | 0.018 | yes |
| THREE_CONE_DRILL | 2023-2024 | TE | 3 | 8 | 0.292 | 0.226 | no |
| THREE_CONE_DRILL | 2023-2024 | WR | 5 | 10 | -0.140 | -0.115 | no |
| THREE_CONE_DRILL | 2023-2025 | DB | 6 | 8 | 0.292 | 0.251 | no |
| THREE_CONE_DRILL | 2023-2025 | DL | 19 | 14 | -0.011 | -0.010 | yes |
| THREE_CONE_DRILL | 2023-2025 | OL | 12 | 16 | -0.125 | -0.109 | yes |
| THREE_CONE_DRILL | 2023-2025 | TE | 3 | 8 | -0.667 | -0.518 | no |
| THREE_CONE_DRILL | 2023-2025 | WR | 5 | 9 | 0.778 | 0.649 | no |
| THREE_CONE_DRILL | 2024-2025 | DB | 10 | 8 | 0.025 | 0.022 | no |
| THREE_CONE_DRILL | 2024-2025 | DL | 12 | 14 | -0.006 | -0.005 | yes |
| THREE_CONE_DRILL | 2024-2025 | OL | 20 | 16 | -0.131 | -0.113 | yes |
| THREE_CONE_DRILL | 2024-2025 | TE | 8 | 8 | -0.750 | -0.651 | no |
| THREE_CONE_DRILL | 2024-2025 | WR | 10 | 9 | 0.856 | 0.742 | no |
| WHEEL_ROUTE_LEFT | 2023-2024 | TE | 11 | 13 | 0.678 | 0.590 | yes |
| WHEEL_ROUTE_LEFT | 2023-2025 | TE | 11 | 16 | -1.000 | -0.856 | yes |
| WHEEL_ROUTE_LEFT | 2024-2025 | TE | 13 | 16 | -1.000 | -0.867 | yes |
| W_DRILL | 2023-2024 | DB | 35 | 49 | 0.415 | 0.354 | yes |
| W_DRILL | 2023-2025 | DB | 35 | 37 | 0.492 | 0.426 | yes |
| W_DRILL | 2024-2025 | DB | 49 | 37 | 0.067 | 0.058 | yes |

## 14. Where the numbers come from

* Every count, duration, coverage and statistic of this report is measured by this script from the official CSVs listed in section 2.
* The attempt count published on the competition data page, 6,310 attempts, is the official figure and is quoted as such in section 2.
* The two host statements of section 12 are quoted from the competition discussion threads they name.
* No other published figure is used. The durations of the discussion threads are not used, they are the measurement of a participant and not a figure of the competition.
