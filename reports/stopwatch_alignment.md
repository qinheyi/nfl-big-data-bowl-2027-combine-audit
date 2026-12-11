# Check 1 — official stopwatch value against the tracking attempts

The host's statement (forum post 751371): the tracking frames cover a whole drill attempt, and the official stopwatch value is the athlete's best attempt, so it cannot be aligned to one attempt in the tracking data. This check measures the gap instead of taking it on faith.

## 1. What the script used

- 40_yard_dash: used 'forty'
- 60_yard_shuttle: none of ['time_60_yard_shuttle', 'shuttle_60_time', 'time_60yd_shuttle'] found in combine_results.csv
- 3_cone_drill: used 'three_cone'
- 20_yard_shuttle: used 'short_shuttle'
- bench_press: none of ['time_bench_press', 'bench_press_time'] found in combine_results.csv
- broad_jump: none of ['time_broad_jump', 'broad_jump_time'] found in combine_results.csv
- vertical_jump: none of ['time_vertical_jump', 'vertical_jump_time'] found in combine_results.csv
- player key: nfl_id (used 'nfl_id')

## 2. Per file, per drill

### combine_tracking.csv

- - player_id: used 'nfl_id'
- - player_name: none of ['player_name', 'name', 'player_full_name'] found in combine_tracking.csv
- - attempt_id: used 'attempt'
- - event_id: used 'event_id'
- - frame_id: none of ['frame_id', 'frame', 'frame_num'] found in combine_tracking.csv
- - time_column: used 'time'
- - event: used 'event_id' by partial match for 'event'
- - speed: used 's'
- - acceleration: used 'a'
- - position: none of ['position', 'player_position', 'pos'] found in combine_tracking.csv
- - height: none of ['player_height', 'height'] found in combine_tracking.csv
- - weight: none of ['player_weight', 'weight'] found in combine_tracking.csv
- - duration: none of ['duration_seconds', 'duration', 'attempt_duration', 'drill_duration', 'elapsed', 'elapsed_seconds', 'time_seconds', 'seconds'] found in combine_tracking.csv
- - drill: used 'drill_name'
- - draft class: used 'draft_year'
- - attempt key: player + event_id + drill_name + attempt
- - shape: frames per attempt
- - player_id: used 'nfl_id'
- - player_name: none of ['player_name', 'name', 'player_full_name'] found in combine_tracking.csv
- - attempt_id: used 'attempt'
- - event_id: used 'event_id'
- - frame_id: none of ['frame_id', 'frame', 'frame_num'] found in combine_tracking.csv
- - time_column: used 'time'
- - event: used 'event_id' by partial match for 'event'
- - speed: used 's'
- - acceleration: used 'a'
- - position: none of ['position', 'player_position', 'pos'] found in combine_tracking.csv
- - height: none of ['player_height', 'height'] found in combine_tracking.csv
- - weight: none of ['player_weight', 'weight'] found in combine_tracking.csv
- - duration: none of ['duration_seconds', 'duration', 'attempt_duration', 'drill_duration', 'elapsed', 'elapsed_seconds', 'time_seconds', 'seconds'] found in combine_tracking.csv
- - drill: used 'drill_name'
- - draft class: used 'draft_year'
- - attempt key: player + event_id + drill_name + attempt
- - shape: frames per attempt

- attempts grouped: 6310

| drill | athletes compared | median gap (s) | p10 | p90 | reading | scope |
| --- | --- | --- | --- | --- | --- | --- |
| combine_tracking.csv | 20_yard_shuttle | 201 | -0.6 | -1.75 | 0.51 | 3% of athletes have a tracking best slower than the official value | attempts of the drill label SHORT_SHUTTLE |
| combine_tracking.csv | 3_cone_drill | 180 | -3.4 | -4.713 | -2.316 | 0% of athletes have a tracking best slower than the official value | attempts of the drill label THREE_CONE_DRILL |
| combine_tracking.csv | 40_yard_dash | 424 | -0.64 | -1.924 | 0.347 | 1% of athletes have a tracking best slower than the official value | attempts of the drill label FORTY_YARD_DASH |


## 3b. Instrument check: hand timing against tracking

The same instrument check another contestant published, in the same shape: the official hand timed value against the tracking measurement of the attempt. The family is pre specified, and every p value is read against a Bonferroni threshold of 0.0063 for 8 tests.

1. T1 per drill: official hand timed distribution against the tracking durations
2. T2 per drill: rank correlation between the official value and the best tracked attempt
3. T3 per drill: share of athletes whose official value sits inside their own tracked range
4. T4 per drill: share of athletes whose best tracked attempt is slower than the official value
5. T5 per drill: median gap between the official value and the best tracked attempt
6. T6 per drill: overlap of the top ten athletes by the two measures
7. T7 per drill: share of athletes with no tracked attempt inside the official value
8. T8 pooled: official distribution against every tracked attempt

| drill | athletes | Mann Whitney U | p | Spearman rho | p | inside range | tracked slower | median gap (s) | top ten overlap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3_cone_drill | 21 | 2870.5 | 0.32 | -0.303 | 0.17 | 100% | 0% | 2.5 | 5 |
| 40_yard_dash | 13 | 333.0 | 5.2e-05 | -0.621 | 0.0087 | 77% | 23% | 0.7 | 7 |
| (unmapped) | 475 | — | no official counterpart | — | no official counterpart | — | — | — | — |

Pooled (T8): n = 805, Mann Whitney U = 2459522.5, p = 2.9e-88, read against the corrected threshold of 0.0063.

Drills with no official stopwatch counterpart, so no per drill comparison is possible for them: (unmapped) (475 athletes).

**Results that survive the correction:** 40_yard_dash. The threshold is 0.0063 for the family of 8 tests. The point of the check is not to find a difference, it is to show which comparisons are allowed at all.


## 3. Conclusion across the files

A positive gap means the tracking best attempt takes **longer** than the official stopwatch value, which is what you expect when the two describe different attempts: the official value is the athlete's best, the tracking file holds one attempt.

| drill | athletes compared | median gap (s) | p10 | p90 | max | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| 20_yard_shuttle | 201 | -0.6 | -1.75 | 0.51 | 2.01 | comparable |
| 3_cone_drill | 180 | -3.4 | -4.713 | -2.316 | -0.81 | comparable |
| 40_yard_dash | 424 | -0.64 | -1.924 | 0.347 | 1.05 | comparable |

## 4. What may and may not be used

- **May not be used**: any claim of the form "attempt 2 of this athlete was slower by X seconds". The official value is a best attempt and has no attempt identity.
- **May be used**: a group level statement such as "the tracking durations of this drill run longer than the official times", with the median gap printed next to it.
- **Must be checked first**: whether the tracking file even contains the same drill. Check 2 (`04_check_drill_coverage.py`) reports the per year attempt coverage.
