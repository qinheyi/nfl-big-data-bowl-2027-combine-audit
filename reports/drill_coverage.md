# Check 2 — drill coverage and cross class comparability

The host states, in thread 757318, that the defensive back drill has its own start and end definition, and that back pedal and transition 45 reaction is uniquely different by attempt. This check measures the same thing from the data and decides whether a cross class comparison is allowed.

## 1. What the script read

### combine_tracking.csv

- player_id: used 'nfl_id'
- player_name: none of ['player_name', 'name', 'player_full_name'] found in combine_tracking.csv
- attempt_id: used 'attempt'
- event_id: used 'event_id'
- frame_id: none of ['frame_id', 'frame', 'frame_num'] found in combine_tracking.csv
- time_column: used 'time'
- event: used 'event_id' by partial match for 'event'
- speed: used 's'
- acceleration: used 'a'
- position: none of ['position', 'player_position', 'pos'] found in combine_tracking.csv
- height: none of ['player_height', 'height'] found in combine_tracking.csv
- weight: none of ['player_weight', 'weight'] found in combine_tracking.csv
- duration: none of ['duration_seconds', 'duration', 'attempt_duration', 'drill_duration', 'elapsed', 'elapsed_seconds', 'time_seconds', 'seconds'] found in combine_tracking.csv
- drill: used 'drill_name'
- draft class: used 'draft_year'
- attempt key: player + event_id + drill_name + attempt
- shape: frames per attempt

## 2. Per draft class and drill

| draft class | drill | athletes | attempts/athlete (median) | attempts/athlete (max) | duration median (s) | p10 | p90 | share below 60% of median |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 35 | 1.0 | 1 | 7.0 | 6.54 | 8.26 | 0% |
| 2023 | BACK_PEDAL_AND_REACT | 24 | 1.0 | 2 | 10.85 | 9.5 | 11.25 | 0% |
| 2023 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 35 | 2.0 | 2 | 11.5 | 10.4 | 13.14 | 1% |
| 2023 | BLOCK_EXPLOSION | 9 | 1.0 | 2 | 7.25 | 4.84 | 9.46 | 10% |
| 2023 | BODY_CONTROL_DRILL | 33 | 1.0 | 2 | 5.1 | 4.63 | 5.74 | 0% |
| 2023 | BOX_DRILL | 35 | 1.0 | 2 | 7.1 | 6.75 | 7.6 | 3% |
| 2023 | COMEBACK_ROUTE_RIGHT | 36 | 1.0 | 2 | 5.2 | 4.8 | 5.7 | 0% |
| 2023 | CORNER_ROUTE | 1 | 1 | 1 | 6.5 | 6.5 | 6.5 | 0% |
| 2023 | CURL_ROUTE_RIGHT | 37 | 1.0 | 2 | 5.3 | 3.42 | 6.08 | 9% |
| 2023 | DAGGER_ROUTE_LEFT | 39 | 1.0 | 2 | 6.4 | 6.0 | 7.5 | 0% |
| 2023 | FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 36 | 1.0 | 1 | 15.75 | 14.4 | 18.7 | 0% |
| 2023 | FLAT_ROUTE_LEFT | 12 | 1.0 | 1 | 5.0 | 4.81 | 5.2 | 0% |
| 2023 | FORTY_YARD_DASH | 138 | 2.0 | 2 | 5.0 | 4.7 | 5.6 | 0% |
| 2023 | FOUR_BAG_AGILITY_DRILL | 33 | 1.0 | 1 | 10.8 | 10.5 | 12.06 | 0% |
| 2023 | FOUR_BAG_SHUFFLE_DRILL | 3 | 1.0 | 1 | 12.3 | 11.42 | 12.62 | 0% |
| 2023 | FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 32 | 1.0 | 1 | 11.65 | 10.61 | 12.95 | 3% |
| 2023 | GAUNTLET_DRILL | 85 | 2.0 | 2 | 8.7 | 8.2 | 9.3 | 0% |
| 2023 | GO_ROUTE_RIGHT | 35 | 1.0 | 2 | 7.2 | 6.8 | 7.8 | 0% |
| 2023 | HOOK_ROUTE_RIGHT | 11 | 1.0 | 2 | 5.95 | 4.72 | 6.54 | 0% |
| 2023 | IN_ROUTE_LEFT | 10 | 1.0 | 2 | 6.1 | 5.8 | 6.4 | 0% |
| 2023 | LINE | 33 | 2.0 | 2 | 7.0 | 6.6 | 7.4 | 0% |
| 2023 | OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 37 | 1.0 | 1 | 4.6 | 4.2 | 5.24 | 0% |
| 2023 | OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 35 | 1.0 | 1 | 3.9 | 3.4 | 4.56 | 0% |
| 2023 | OL_PULL_DRILL_LONG_PULL_RIGHT | 32 | 1.0 | 1 | 5.3 | 4.71 | 5.6 | 0% |
| 2023 | OVER_SHOULDER_ADJUST | 37 | 1.0 | 2 | 6.1 | 5.7 | 6.86 | 0% |
| 2023 | OVER_THE_SHOULDER_ADJUST | 12 | 1.0 | 1 | 6.15 | 5.9 | 6.78 | 0% |
| 2023 | PASS_PRO_MIRROR_DRILL | 37 | 1.0 | 1 | 8.8 | 7.86 | 10.04 | 0% |
| 2023 | PASS_RUSH_DRILL | 37 | 2.0 | 2 | 4.1 | 3.88 | 4.62 | 0% |
| 2023 | PASS_RUSH_DROP | 36 | 2.0 | 2 | 4.5 | 4.1 | 4.9 | 1% |
| 2023 | POST_CORNER_ROUTE_LEFT | 39 | 1.0 | 2 | 5.2 | 4.9 | 5.6 | 0% |
| 2023 | POST_CORNER_ROUTE_RIGHT | 36 | 1.0 | 2 | 6.4 | 5.87 | 7.18 | 0% |
| 2023 | RED_ZONE_FADE_RIGHT | 36 | 1.0 | 3 | 4.4 | 3.92 | 4.88 | 0% |
| 2023 | RUN_AND_CLUB_DRILL | 33 | 1.0 | 1 | 6.7 | 6.5 | 7.38 | 0% |
| 2023 | RUN_THE_HOOP_DRILL | 32 | 1.0 | 1 | 7.4 | 7.1 | 8.1 | 0% |
| 2023 | SCREEN_DRILL | 35 | 1.0 | 1 | 7.1 | 6.16 | 7.9 | 0% |
| 2023 | SHORT_SHUTTLE | 46 | 1.0 | 4 | 4.9 | 4.6 | 5.36 | 0% |
| 2023 | SHORT_ZONE_BREAKS | 23 | 3.0 | 4 | 8.1 | 6.5 | 10.59 | 0% |
| 2023 | SHUFFLE_SPRINT_AND_COD_DRILL | 4 | 1.0 | 1 | 9.6 | 9.12 | 9.94 | 0% |
| 2023 | SLANT_ROUTE_LEFT | 39 | 1.0 | 1 | 4.5 | 4.28 | 4.9 | 0% |
| 2023 | SLOT_SAIL_ROUTE_RIGHT | 33 | 1.0 | 2 | 7.3 | 6.7 | 7.8 | 0% |
| 2023 | SLOT_STRIKE_ROUTE_LEFT | 37 | 1.0 | 1 | 6.2 | 5.76 | 6.7 | 0% |
| 2023 | SPEED_OUT_ROUTE_LEFT | 39 | 1.0 | 2 | 3.9 | 3.6 | 4.2 | 0% |
| 2023 | TERYL_AUSTIN_DRILL_1 | 17 | 1.0 | 2 | 8.1 | 7.6 | 8.83 | 0% |
| 2023 | TERYL_AUSTIN_DRILL_2 | 33 | 1.0 | 2 | 8.0 | 7.53 | 8.5 | 0% |
| 2023 | THREE_CONE_DRILL | 45 | 1.0 | 3 | 7.8 | 7.3 | 8.32 | 0% |
| 2023 | WAVE_DRILL | 4 | 1.0 | 1 | 11.75 | 11.35 | 12.36 | 0% |
| 2023 | WHEEL_ROUTE_LEFT | 11 | 1.0 | 2 | 5.65 | 5.6 | 5.9 | 0% |
| 2023 | W_DRILL | 35 | 1.0 | 1 | 7.6 | 7.1 | 8.72 | 0% |
| 2024 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 50 | 1.0 | 2 | 6.2 | 5.3 | 7.5 | 0% |
| 2024 | BACK_PEDAL_AND_REACT | 17 | 1.0 | 2 | 10.55 | 9.24 | 11.25 | 0% |
| 2024 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 50 | 2.0 | 2 | 5.9 | 5.5 | 6.3 | 0% |
| 2024 | BLOCK_EXPLOSION | 13 | 1.0 | 1 | 5.8 | 4.4 | 7.9 | 0% |
| 2024 | BODY_CONTROL_DRILL | 36 | 1.0 | 1 | 6.25 | 5.45 | 7.0 | 0% |
| 2024 | BOX_DRILL | 50 | 1.0 | 2 | 7.5 | 6.9 | 8.1 | 0% |
| 2024 | COMEBACK_ROUTE_RIGHT | 28 | 1.0 | 2 | 5.0 | 4.8 | 5.48 | 0% |
| 2024 | CORNER_ROUTE | 13 | 2.0 | 2 | 7.3 | 6.4 | 8.2 | 0% |
| 2024 | CURL_ROUTE_RIGHT | 30 | 1.0 | 2 | 6.1 | 5.6 | 6.6 | 0% |
| 2024 | DAGGER_ROUTE_LEFT | 31 | 1.0 | 2 | 6.2 | 5.81 | 7.07 | 0% |
| 2024 | END_ZONE_FADE_RIGHT | 13 | 1.0 | 2 | 3.95 | 3.7 | 4.5 | 0% |
| 2024 | FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 46 | 1.0 | 1 | 16.0 | 14.65 | 19.05 | 0% |
| 2024 | FLAT_ROUTE_LEFT | 13 | 1.0 | 1 | 5.6 | 5.3 | 6.08 | 0% |
| 2024 | FORTY_YARD_DASH | 147 | 2.0 | 2 | 5.0 | 4.8 | 5.6 | 0% |
| 2024 | FOUR_BAG_AGILITY_DRILL | 35 | 1.0 | 1 | 11.0 | 9.94 | 12.46 | 3% |
| 2024 | FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 36 | 1.0 | 1 | 13.1 | 12.4 | 14.2 | 0% |
| 2024 | GAUNTLET_DRILL | 92 | 1.0 | 2 | 9.3 | 8.6 | 10.7 | 0% |
| 2024 | GO_ROUTE_RIGHT | 29 | 1.0 | 2 | 6.9 | 6.7 | 7.71 | 0% |
| 2024 | HOOK_ROUTE_RIGHT | 13 | 1.0 | 1 | 6.6 | 6.32 | 7.08 | 0% |
| 2024 | IN_ROUTE_LEFT | 13 | 1.0 | 2 | 6.65 | 6.26 | 8.1 | 0% |
| 2024 | LINE_DRILL | 48 | 2.0 | 2 | 6.9 | 6.0 | 8.0 | 0% |
| 2024 | OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 23 | 1.0 | 1 | 3.8 | 3.62 | 4.48 | 0% |
| 2024 | OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 46 | 1.0 | 1 | 3.3 | 2.7 | 3.7 | 0% |
| 2024 | OL_PULL_DRILL_LONG_PULL_RIGHT | 23 | 1.0 | 1 | 4.9 | 4.34 | 5.3 | 0% |
| 2024 | OVER_SHOULDER_ADJUST | 42 | 1.0 | 2 | 6.4 | 6.0 | 6.88 | 0% |
| 2024 | PASS_PRO-MIRROR_DRILL | 46 | 1.0 | 1 | 8.6 | 7.5 | 9.55 | 0% |
| 2024 | PASS_RUSH_DRILL | 37 | 2.0 | 2 | 4.4 | 4.1 | 4.9 | 0% |
| 2024 | PASS_RUSH_DROP | 46 | 2.0 | 3 | 4.3 | 4.0 | 5.0 | 0% |
| 2024 | POST_CORNER_ROUTE_LEFT | 31 | 1.0 | 2 | 5.2 | 4.68 | 6.02 | 0% |
| 2024 | POST_CORNER_ROUTE_RIGHT | 29 | 1.0 | 2 | 7.6 | 7.1 | 8.54 | 0% |
| 2024 | RED_ZONE_FADE_RIGHT | 29 | 1.0 | 2 | 4.35 | 3.95 | 5.5 | 0% |
| 2024 | RUN_AND_CLUB_DRILL | 36 | 1.0 | 1 | 6.75 | 6.15 | 7.15 | 0% |
| 2024 | RUN_THE_HOOP_DRILL | 35 | 1.0 | 2 | 7.35 | 7.09 | 8.02 | 0% |
| 2024 | SCREEN_DRILL | 46 | 1.0 | 2 | 6.6 | 5.5 | 7.34 | 0% |
| 2024 | SHORT_SHUTTLE | 61 | 1.0 | 3 | 5.2 | 4.83 | 6.17 | 1% |
| 2024 | SHORT_ZONE_BREAKS | 17 | 3.0 | 5 | 6.0 | 5.2 | 8.64 | 0% |
| 2024 | SLANT_ROUTE_LEFT | 31 | 1.0 | 2 | 4.2 | 4.0 | 4.47 | 0% |
| 2024 | SLOT_SAIL_ROUTE_RIGHT | 30 | 1.0 | 2 | 6.5 | 5.8 | 6.9 | 0% |
| 2024 | SLOT_STRIKE_ROUTE_LEFT | 28 | 1.0 | 1 | 5.9 | 5.47 | 6.19 | 4% |
| 2024 | SPEED_OUT_LEFT | 31 | 1.0 | 2 | 4.4 | 4.1 | 4.8 | 0% |
| 2024 | TERYL_AUSTIN_DRILL_1 | 47 | 1.0 | 1 | 6.8 | 6.22 | 7.54 | 0% |
| 2024 | TERYL_AUSTIN_DRILL_2 | 46 | 1.0 | 2 | 8.6 | 8.12 | 9.44 | 0% |
| 2024 | THREE_CONE_DRILL | 60 | 1.0 | 3 | 7.8 | 7.2 | 8.3 | 4% |
| 2024 | WHEEL_ROUTE_LEFT | 13 | 1.0 | 2 | 6.0 | 5.64 | 6.32 | 0% |
| 2024 | W_DRILL | 49 | 1.0 | 2 | 8.1 | 7.39 | 8.81 | 0% |
| 2025 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 37 | 1.0 | 2 | 6.5 | 6.1 | 7.33 | 0% |
| 2025 | BACK_PEDAL_AND_REACT | 18 | 1.0 | 1 | 9.95 | 9.2 | 10.8 | 0% |
| 2025 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 37 | 2.0 | 2 | 10.0 | 9.2 | 11.08 | 0% |
| 2025 | BLOCK_EXPLOSION | 17 | 1.0 | 1 | 4.6 | 4.06 | 5.52 | 0% |
| 2025 | BODY_CONTROL_DRILL | 42 | 1.0 | 2 | 5.5 | 5.3 | 6.0 | 0% |
| 2025 | BOX_DRILL | 37 | 1.0 | 2 | 7.55 | 7.2 | 8.13 | 0% |
| 2025 | CIRCUS_ROUTE_LEFT | 37 | 1.0 | 2 | 5.5 | 5.02 | 6.48 | 0% |
| 2025 | COMEBACK_ROUTE_RIGHT | 34 | 1.0 | 2 | 6.9 | 6.38 | 8.47 | 0% |
| 2025 | CORNER_ROUTE | 16 | 2.0 | 4 | 6.35 | 6.03 | 6.87 | 0% |
| 2025 | CURL_ROUTE_RIGHT | 36 | 1.0 | 1 | 5.3 | 4.75 | 5.8 | 0% |
| 2025 | DAGGER_ROUTE_LEFT | 37 | 1.0 | 2 | 6.2 | 5.8 | 7.14 | 0% |
| 2025 | END_ZONE_FADE_RIGHT | 15 | 1.0 | 2 | 4.2 | 3.6 | 4.72 | 0% |
| 2025 | FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 38 | 1.0 | 1 | 12.1 | 10.84 | 13.94 | 0% |
| 2025 | FLAT_ROUTE_LEFT | 17 | 1.0 | 1 | 4.8 | 4.6 | 5.14 | 0% |
| 2025 | FORTY_YARD_DASH | 133 | 2.0 | 2 | 5.1 | 4.8 | 5.7 | 0% |
| 2025 | FOUR_BAG_AGILITY_DRILL | 44 | 1.0 | 1 | 9.3 | 8.63 | 10.07 | 0% |
| 2025 | FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 44 | 1.0 | 1 | 9.6 | 8.73 | 10.5 | 0% |
| 2025 | GAUNTLET_DRILL | 90 | 2.0 | 2 | 9.55 | 8.6 | 11.1 | 0% |
| 2025 | GO_ROUTE_RIGHT | 34 | 1.0 | 1 | 7.1 | 6.7 | 7.64 | 0% |
| 2025 | HOOK_ROUTE_RIGHT | 17 | 1.0 | 2 | 6.3 | 5.9 | 6.89 | 0% |
| 2025 | IN_ROUTE_LEFT | 17 | 1.0 | 2 | 6.0 | 5.7 | 6.4 | 0% |
| 2025 | LINE_DRILL | 37 | 2.0 | 2 | 6.6 | 5.9 | 8.6 | 0% |
| 2025 | OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 38 | 1.0 | 1 | 4.2 | 3.97 | 4.5 | 0% |
| 2025 | OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 38 | 1.0 | 1 | 3.85 | 3.5 | 4.35 | 0% |
| 2025 | OL_PULL_DRILL_LONG_PULL_RIGHT | 38 | 1.0 | 1 | 4.7 | 4.4 | 5.29 | 0% |
| 2025 | OVER_SHOULDER_ADJUST | 51 | 1.0 | 2 | 6.5 | 5.7 | 7.21 | 0% |
| 2025 | PASS_PRO-MIRROR_DRILL | 38 | 1.0 | 1 | 7.95 | 7.07 | 8.6 | 0% |
| 2025 | PASS_RUSH_DRILL | 44 | 2.0 | 3 | 4.6 | 4.2 | 4.9 | 0% |
| 2025 | PASS_RUSH_DROP | 38 | 2.0 | 2 | 4.2 | 3.8 | 4.65 | 0% |
| 2025 | POST_CORNER_ROUTE_RIGHT | 31 | 1.0 | 2 | 7.0 | 6.59 | 7.41 | 0% |
| 2025 | RED_ZONE_FADE_RIGHT | 33 | 1.0 | 1 | 4.1 | 3.62 | 4.48 | 0% |
| 2025 | RUN_AND_CLUB_DRILL | 43 | 1.0 | 2 | 7.5 | 7.23 | 8.24 | 0% |
| 2025 | RUN_THE_HOOP_DRILL | 42 | 1.0 | 2 | 7.6 | 7.0 | 8.38 | 0% |
| 2025 | SCREEN_DRILL | 38 | 1.0 | 1 | 6.3 | 5.27 | 7.73 | 0% |
| 2025 | SHORT_SHUTTLE | 63 | 1.0 | 3 | 5.0 | 3.77 | 5.77 | 7% |
| 2025 | SHORT_ZONE_BREAK_FLAT_WHEEL | 20 | 1.0 | 1 | 11.4 | 10.39 | 13.51 | 0% |
| 2025 | SHORT_ZONE_BREAK_FORWARD | 20 | 1.0 | 1 | 5.75 | 5.09 | 6.82 | 0% |
| 2025 | SHORT_ZONE_BREAK_INSIDE | 18 | 1.0 | 1 | 7.8 | 6.97 | 11.04 | 0% |
| 2025 | SLANT_ROUTE_LEFT | 37 | 1.0 | 1 | 2.7 | 2.46 | 2.94 | 0% |
| 2025 | SLOT_SAIL_ROUTE_RIGHT | 35 | 1.0 | 1 | 6.7 | 6.3 | 7.2 | 3% |
| 2025 | SLOT_STRIKE_ROUTE_LEFT | 36 | 1.0 | 2 | 6.1 | 5.86 | 6.4 | 0% |
| 2025 | SPEED_OUT_ROUTE_LEFT | 37 | 1.0 | 2 | 4.6 | 4.1 | 5.2 | 0% |
| 2025 | TERYL_AUSTIN_DRILL_1 | 37 | 1.0 | 2 | 7.6 | 7.2 | 8.43 | 0% |
| 2025 | TERYL_AUSTIN_DRILL_2 | 32 | 1.0 | 1 | 7.85 | 6.9 | 8.5 | 0% |
| 2025 | THREE_CONE_DRILL | 55 | 1.0 | 2 | 7.8 | 7.36 | 8.6 | 0% |
| 2025 | WHEEL_ROUTE_LEFT | 16 | 1.0 | 1 | 4.9 | 4.7 | 5.0 | 0% |
| 2025 | W_DRILL | 37 | 1.0 | 2 | 8.1 | 7.6 | 9.2 | 0% |

## 3. Cross class gate

For every drill present in more than one class, the medians and the attempt counts are compared. A drill passes only when every check passes for every class it appears in.

| drill | median duration by class (s) | median ratio | attempts/athlete by class | attempt ratio | gate |
| --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 2023: 7.0s, 2024: 6.2s, 2025: 6.5s | 0.89 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| BACK_PEDAL_AND_REACT | 2023: 10.85s, 2024: 10.55s, 2025: 9.95s | 0.92 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 2023: 11.5s, 2024: 5.9s, 2025: 10.0s | 0.51 | 2023: 2.0, 2024: 2.0, 2025: 2.0 | 1.00 | FAIL |
| BLOCK_EXPLOSION | 2023: 7.25s, 2024: 5.8s, 2025: 4.6s | 0.63 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | FAIL |
| BODY_CONTROL_DRILL | 2023: 5.1s, 2024: 6.25s, 2025: 5.5s | 0.82 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| BOX_DRILL | 2023: 7.1s, 2024: 7.5s, 2025: 7.55s | 0.94 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| COMEBACK_ROUTE_RIGHT | 2023: 5.2s, 2024: 5.0s, 2025: 6.9s | 0.72 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | FAIL |
| CORNER_ROUTE | 2023: 6.5s, 2024: 7.3s, 2025: 6.35s | 0.87 | 2023: 1, 2024: 2.0, 2025: 2.0 | 2.00 | FAIL |
| CURL_ROUTE_RIGHT | 2023: 5.3s, 2024: 6.1s, 2025: 5.3s | 0.87 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| DAGGER_ROUTE_LEFT | 2023: 6.4s, 2024: 6.2s, 2025: 6.2s | 0.97 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| END_ZONE_FADE_RIGHT | 2024: 3.95s, 2025: 4.2s | 0.94 | 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 2023: 15.75s, 2024: 16.0s, 2025: 12.1s | 0.76 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | FAIL |
| FLAT_ROUTE_LEFT | 2023: 5.0s, 2024: 5.6s, 2025: 4.8s | 0.86 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| FORTY_YARD_DASH | 2023: 5.0s, 2024: 5.0s, 2025: 5.1s | 0.98 | 2023: 2.0, 2024: 2.0, 2025: 2.0 | 1.00 | PASS |
| FOUR_BAG_AGILITY_DRILL | 2023: 10.8s, 2024: 11.0s, 2025: 9.3s | 0.85 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 2023: 11.65s, 2024: 13.1s, 2025: 9.6s | 0.73 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | FAIL |
| GAUNTLET_DRILL | 2023: 8.7s, 2024: 9.3s, 2025: 9.55s | 0.91 | 2023: 2.0, 2024: 1.0, 2025: 2.0 | 2.00 | FAIL |
| GO_ROUTE_RIGHT | 2023: 7.2s, 2024: 6.9s, 2025: 7.1s | 0.96 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| HOOK_ROUTE_RIGHT | 2023: 5.95s, 2024: 6.6s, 2025: 6.3s | 0.90 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| IN_ROUTE_LEFT | 2023: 6.1s, 2024: 6.65s, 2025: 6.0s | 0.90 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| LINE_DRILL | 2024: 6.9s, 2025: 6.6s | 0.96 | 2024: 2.0, 2025: 2.0 | 1.00 | PASS |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 2023: 4.6s, 2024: 3.8s, 2025: 4.2s | 0.83 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 2023: 3.9s, 2024: 3.3s, 2025: 3.85s | 0.85 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| OL_PULL_DRILL_LONG_PULL_RIGHT | 2023: 5.3s, 2024: 4.9s, 2025: 4.7s | 0.89 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| OVER_SHOULDER_ADJUST | 2023: 6.1s, 2024: 6.4s, 2025: 6.5s | 0.94 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| PASS_PRO-MIRROR_DRILL | 2024: 8.6s, 2025: 7.95s | 0.92 | 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| PASS_RUSH_DRILL | 2023: 4.1s, 2024: 4.4s, 2025: 4.6s | 0.89 | 2023: 2.0, 2024: 2.0, 2025: 2.0 | 1.00 | PASS |
| PASS_RUSH_DROP | 2023: 4.5s, 2024: 4.3s, 2025: 4.2s | 0.93 | 2023: 2.0, 2024: 2.0, 2025: 2.0 | 1.00 | PASS |
| POST_CORNER_ROUTE_LEFT | 2023: 5.2s, 2024: 5.2s | 1.00 | 2023: 1.0, 2024: 1.0 | 1.00 | PASS |
| POST_CORNER_ROUTE_RIGHT | 2023: 6.4s, 2024: 7.6s, 2025: 7.0s | 0.84 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| RED_ZONE_FADE_RIGHT | 2023: 4.4s, 2024: 4.35s, 2025: 4.1s | 0.93 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| RUN_AND_CLUB_DRILL | 2023: 6.7s, 2024: 6.75s, 2025: 7.5s | 0.89 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| RUN_THE_HOOP_DRILL | 2023: 7.4s, 2024: 7.35s, 2025: 7.6s | 0.97 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| SCREEN_DRILL | 2023: 7.1s, 2024: 6.6s, 2025: 6.3s | 0.89 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| SHORT_SHUTTLE | 2023: 4.9s, 2024: 5.2s, 2025: 5.0s | 0.94 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| SHORT_ZONE_BREAKS | 2023: 8.1s, 2024: 6.0s | 0.74 | 2023: 3.0, 2024: 3.0 | 1.00 | FAIL |
| SLANT_ROUTE_LEFT | 2023: 4.5s, 2024: 4.2s, 2025: 2.7s | 0.60 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | FAIL |
| SLOT_SAIL_ROUTE_RIGHT | 2023: 7.3s, 2024: 6.5s, 2025: 6.7s | 0.89 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| SLOT_STRIKE_ROUTE_LEFT | 2023: 6.2s, 2024: 5.9s, 2025: 6.1s | 0.95 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| SPEED_OUT_ROUTE_LEFT | 2023: 3.9s, 2025: 4.6s | 0.85 | 2023: 1.0, 2025: 1.0 | 1.00 | PASS |
| TERYL_AUSTIN_DRILL_1 | 2023: 8.1s, 2024: 6.8s, 2025: 7.6s | 0.84 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| TERYL_AUSTIN_DRILL_2 | 2023: 8.0s, 2024: 8.6s, 2025: 7.85s | 0.91 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| THREE_CONE_DRILL | 2023: 7.8s, 2024: 7.8s, 2025: 7.8s | 1.00 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| WHEEL_ROUTE_LEFT | 2023: 5.65s, 2024: 6.0s, 2025: 4.9s | 0.82 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |
| W_DRILL | 2023: 7.6s, 2024: 8.1s, 2025: 8.1s | 0.94 | 2023: 1.0, 2024: 1.0, 2025: 1.0 | 1.00 | PASS |

## 3b. The published numbers about the 2024 defensive back drill

Two numbers circulate and they do not mean the same thing, and neither of them is a host figure. This table measures the median from the data and reports how much of each class sits below each of them.

| draft class | drill | measured median (s) | share below 5.5 s | share below 5.9 s | attempts | median published in thread 757318 (s) |
| --- | --- | --- | --- | --- | --- | --- |
| 2023 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 7.0 | 0% | 0% | 35 | 11.5 |
| 2023 | BACK_PEDAL_AND_REACT | 10.85 | 0% | 0% | 26 | 11.5 |
| 2023 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 11.5 | 0% | 0% | 69 | 11.5 |
| 2023 | BLOCK_EXPLOSION | 7.25 | 20% | 20% | 10 | 11.5 |
| 2023 | BODY_CONTROL_DRILL | 5.1 | 76% | 91% | 34 | 11.5 |
| 2023 | BOX_DRILL | 7.1 | 3% | 3% | 36 | 11.5 |
| 2023 | COMEBACK_ROUTE_RIGHT | 5.2 | 76% | 95% | 37 | 11.5 |
| 2023 | CORNER_ROUTE | 6.5 | 0% | 0% | 1 | 11.5 |
| 2023 | CURL_ROUTE_RIGHT | 5.3 | 58% | 81% | 43 | 11.5 |
| 2023 | DAGGER_ROUTE_LEFT | 6.4 | 2% | 9% | 43 | 11.5 |
| 2023 | FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 15.75 | 0% | 0% | 36 | 11.5 |
| 2023 | FLAT_ROUTE_LEFT | 5.0 | 100% | 100% | 12 | 11.5 |
| 2023 | FORTY_YARD_DASH | 5.0 | 84% | 98% | 262 | 11.5 |
| 2023 | FOUR_BAG_AGILITY_DRILL | 10.8 | 0% | 0% | 33 | 11.5 |
| 2023 | FOUR_BAG_SHUFFLE_DRILL | 12.3 | 0% | 0% | 3 | 11.5 |
| 2023 | FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 11.65 | 3% | 3% | 32 | 11.5 |
| 2023 | GAUNTLET_DRILL | 8.7 | 0% | 0% | 129 | 11.5 |
| 2023 | GO_ROUTE_RIGHT | 7.2 | 0% | 0% | 41 | 11.5 |
| 2023 | HOOK_ROUTE_RIGHT | 5.95 | 21% | 50% | 14 | 11.5 |
| 2023 | IN_ROUTE_LEFT | 6.1 | 0% | 27% | 11 | 11.5 |
| 2023 | LINE | 7.0 | 0% | 0% | 50 | 11.5 |
| 2023 | OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 4.6 | 95% | 95% | 37 | 11.5 |
| 2023 | OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 3.9 | 91% | 91% | 35 | 11.5 |
| 2023 | OL_PULL_DRILL_LONG_PULL_RIGHT | 5.3 | 69% | 97% | 32 | 11.5 |
| 2023 | OVER_SHOULDER_ADJUST | 6.1 | 0% | 29% | 38 | 11.5 |
| 2023 | OVER_THE_SHOULDER_ADJUST | 6.15 | 0% | 25% | 12 | 11.5 |
| 2023 | PASS_PRO_MIRROR_DRILL | 8.8 | 0% | 0% | 37 | 11.5 |
| 2023 | PASS_RUSH_DRILL | 4.1 | 97% | 97% | 69 | 11.5 |
| 2023 | PASS_RUSH_DROP | 4.5 | 99% | 99% | 72 | 11.5 |
| 2023 | POST_CORNER_ROUTE_LEFT | 5.2 | 76% | 93% | 41 | 11.5 |
| 2023 | POST_CORNER_ROUTE_RIGHT | 6.4 | 0% | 11% | 38 | 11.5 |
| 2023 | RED_ZONE_FADE_RIGHT | 4.4 | 95% | 95% | 43 | 11.5 |
| 2023 | RUN_AND_CLUB_DRILL | 6.7 | 0% | 0% | 33 | 11.5 |
| 2023 | RUN_THE_HOOP_DRILL | 7.4 | 0% | 0% | 32 | 11.5 |
| 2023 | SCREEN_DRILL | 7.1 | 0% | 3% | 35 | 11.5 |
| 2023 | SHORT_SHUTTLE | 4.9 | 91% | 95% | 65 | 11.5 |
| 2023 | SHORT_ZONE_BREAKS | 8.1 | 0% | 0% | 62 | 11.5 |
| 2023 | SHUFFLE_SPRINT_AND_COD_DRILL | 9.6 | 0% | 0% | 4 | 11.5 |
| 2023 | SLANT_ROUTE_LEFT | 4.5 | 100% | 100% | 39 | 11.5 |
| 2023 | SLOT_SAIL_ROUTE_RIGHT | 7.3 | 0% | 0% | 38 | 11.5 |
| 2023 | SLOT_STRIKE_ROUTE_LEFT | 6.2 | 0% | 19% | 37 | 11.5 |
| 2023 | SPEED_OUT_ROUTE_LEFT | 3.9 | 100% | 100% | 46 | 11.5 |
| 2023 | TERYL_AUSTIN_DRILL_1 | 8.1 | 0% | 0% | 18 | 11.5 |
| 2023 | TERYL_AUSTIN_DRILL_2 | 8.0 | 0% | 0% | 34 | 11.5 |
| 2023 | THREE_CONE_DRILL | 7.8 | 0% | 0% | 59 | 11.5 |
| 2023 | WAVE_DRILL | 11.75 | 0% | 0% | 4 | 11.5 |
| 2023 | WHEEL_ROUTE_LEFT | 5.65 | 0% | 79% | 14 | 11.5 |
| 2023 | W_DRILL | 7.6 | 3% | 3% | 35 | 11.5 |
| 2024 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 6.2 | 20% | 35% | 51 | 5.9 |
| 2024 | BACK_PEDAL_AND_REACT | 10.55 | 0% | 0% | 18 | 5.9 |
| 2024 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 5.9 | 5% | 44% | 99 | 5.9 |
| 2024 | BLOCK_EXPLOSION | 5.8 | 46% | 54% | 13 | 5.9 |
| 2024 | BODY_CONTROL_DRILL | 6.25 | 11% | 28% | 36 | 5.9 |
| 2024 | BOX_DRILL | 7.5 | 0% | 0% | 51 | 5.9 |
| 2024 | COMEBACK_ROUTE_RIGHT | 5.0 | 88% | 97% | 33 | 5.9 |
| 2024 | CORNER_ROUTE | 7.3 | 0% | 0% | 26 | 5.9 |
| 2024 | CURL_ROUTE_RIGHT | 6.1 | 0% | 29% | 31 | 5.9 |
| 2024 | DAGGER_ROUTE_LEFT | 6.2 | 0% | 19% | 32 | 5.9 |
| 2024 | END_ZONE_FADE_RIGHT | 3.95 | 100% | 100% | 16 | 5.9 |
| 2024 | FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 16.0 | 0% | 0% | 46 | 5.9 |
| 2024 | FLAT_ROUTE_LEFT | 5.6 | 38% | 62% | 13 | 5.9 |
| 2024 | FORTY_YARD_DASH | 5.0 | 80% | 97% | 269 | 5.9 |
| 2024 | FOUR_BAG_AGILITY_DRILL | 11.0 | 3% | 3% | 35 | 5.9 |
| 2024 | FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 13.1 | 0% | 0% | 36 | 5.9 |
| 2024 | GAUNTLET_DRILL | 9.3 | 0% | 0% | 135 | 5.9 |
| 2024 | GO_ROUTE_RIGHT | 6.9 | 0% | 0% | 30 | 5.9 |
| 2024 | HOOK_ROUTE_RIGHT | 6.6 | 0% | 0% | 13 | 5.9 |
| 2024 | IN_ROUTE_LEFT | 6.65 | 0% | 0% | 14 | 5.9 |
| 2024 | LINE_DRILL | 6.9 | 0% | 4% | 95 | 5.9 |
| 2024 | OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 3.8 | 100% | 100% | 23 | 5.9 |
| 2024 | OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 3.3 | 100% | 100% | 46 | 5.9 |
| 2024 | OL_PULL_DRILL_LONG_PULL_RIGHT | 4.9 | 100% | 100% | 23 | 5.9 |
| 2024 | OVER_SHOULDER_ADJUST | 6.4 | 0% | 5% | 43 | 5.9 |
| 2024 | PASS_PRO-MIRROR_DRILL | 8.6 | 2% | 4% | 46 | 5.9 |
| 2024 | PASS_RUSH_DRILL | 4.4 | 99% | 99% | 67 | 5.9 |
| 2024 | PASS_RUSH_DROP | 4.3 | 95% | 95% | 91 | 5.9 |
| 2024 | POST_CORNER_ROUTE_LEFT | 5.2 | 67% | 82% | 39 | 5.9 |
| 2024 | POST_CORNER_ROUTE_RIGHT | 7.6 | 0% | 0% | 33 | 5.9 |
| 2024 | RED_ZONE_FADE_RIGHT | 4.35 | 89% | 92% | 36 | 5.9 |
| 2024 | RUN_AND_CLUB_DRILL | 6.75 | 0% | 3% | 36 | 5.9 |
| 2024 | RUN_THE_HOOP_DRILL | 7.35 | 0% | 0% | 40 | 5.9 |
| 2024 | SCREEN_DRILL | 6.6 | 9% | 32% | 47 | 5.9 |
| 2024 | SHORT_SHUTTLE | 5.2 | 75% | 85% | 84 | 5.9 |
| 2024 | SHORT_ZONE_BREAKS | 6.0 | 23% | 46% | 57 | 5.9 |
| 2024 | SLANT_ROUTE_LEFT | 4.2 | 100% | 100% | 34 | 5.9 |
| 2024 | SLOT_SAIL_ROUTE_RIGHT | 6.5 | 3% | 18% | 33 | 5.9 |
| 2024 | SLOT_STRIKE_ROUTE_LEFT | 5.9 | 11% | 54% | 28 | 5.9 |
| 2024 | SPEED_OUT_LEFT | 4.4 | 100% | 100% | 37 | 5.9 |
| 2024 | TERYL_AUSTIN_DRILL_1 | 6.8 | 0% | 4% | 47 | 5.9 |
| 2024 | TERYL_AUSTIN_DRILL_2 | 8.6 | 0% | 0% | 47 | 5.9 |
| 2024 | THREE_CONE_DRILL | 7.8 | 4% | 4% | 77 | 5.9 |
| 2024 | WHEEL_ROUTE_LEFT | 6.0 | 7% | 20% | 15 | 5.9 |
| 2024 | W_DRILL | 8.1 | 0% | 0% | 50 | 5.9 |
| 2025 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 6.5 | 0% | 5% | 38 | 10.0 |
| 2025 | BACK_PEDAL_AND_REACT | 9.95 | 0% | 0% | 18 | 10.0 |
| 2025 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 10.0 | 0% | 0% | 73 | 10.0 |
| 2025 | BLOCK_EXPLOSION | 4.6 | 88% | 94% | 17 | 10.0 |
| 2025 | BODY_CONTROL_DRILL | 5.5 | 33% | 81% | 43 | 10.0 |
| 2025 | BOX_DRILL | 7.55 | 0% | 0% | 38 | 10.0 |
| 2025 | CIRCUS_ROUTE_LEFT | 5.5 | 44% | 70% | 43 | 10.0 |
| 2025 | COMEBACK_ROUTE_RIGHT | 6.9 | 8% | 8% | 40 | 10.0 |
| 2025 | CORNER_ROUTE | 6.35 | 0% | 0% | 34 | 10.0 |
| 2025 | CURL_ROUTE_RIGHT | 5.3 | 69% | 89% | 36 | 10.0 |
| 2025 | DAGGER_ROUTE_LEFT | 6.2 | 0% | 18% | 40 | 10.0 |
| 2025 | END_ZONE_FADE_RIGHT | 4.2 | 100% | 100% | 19 | 10.0 |
| 2025 | FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 12.1 | 0% | 0% | 38 | 10.0 |
| 2025 | FLAT_ROUTE_LEFT | 4.8 | 100% | 100% | 17 | 10.0 |
| 2025 | FORTY_YARD_DASH | 5.1 | 77% | 98% | 262 | 10.0 |
| 2025 | FOUR_BAG_AGILITY_DRILL | 9.3 | 0% | 0% | 44 | 10.0 |
| 2025 | FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 9.6 | 0% | 0% | 44 | 10.0 |
| 2025 | GAUNTLET_DRILL | 9.55 | 0% | 0% | 140 | 10.0 |
| 2025 | GO_ROUTE_RIGHT | 7.1 | 0% | 0% | 34 | 10.0 |
| 2025 | HOOK_ROUTE_RIGHT | 6.3 | 0% | 17% | 18 | 10.0 |
| 2025 | IN_ROUTE_LEFT | 6.0 | 6% | 28% | 18 | 10.0 |
| 2025 | LINE_DRILL | 6.6 | 1% | 8% | 72 | 10.0 |
| 2025 | OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 4.2 | 100% | 100% | 38 | 10.0 |
| 2025 | OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 3.85 | 95% | 97% | 38 | 10.0 |
| 2025 | OL_PULL_DRILL_LONG_PULL_RIGHT | 4.7 | 89% | 97% | 38 | 10.0 |
| 2025 | OVER_SHOULDER_ADJUST | 6.5 | 2% | 17% | 54 | 10.0 |
| 2025 | PASS_PRO-MIRROR_DRILL | 7.95 | 0% | 0% | 38 | 10.0 |
| 2025 | PASS_RUSH_DRILL | 4.6 | 100% | 100% | 89 | 10.0 |
| 2025 | PASS_RUSH_DROP | 4.2 | 96% | 97% | 76 | 10.0 |
| 2025 | POST_CORNER_ROUTE_RIGHT | 7.0 | 0% | 0% | 40 | 10.0 |
| 2025 | RED_ZONE_FADE_RIGHT | 4.1 | 100% | 100% | 33 | 10.0 |
| 2025 | RUN_AND_CLUB_DRILL | 7.5 | 0% | 0% | 44 | 10.0 |
| 2025 | RUN_THE_HOOP_DRILL | 7.6 | 0% | 0% | 47 | 10.0 |
| 2025 | SCREEN_DRILL | 6.3 | 13% | 16% | 38 | 10.0 |
| 2025 | SHORT_SHUTTLE | 5.0 | 77% | 93% | 74 | 10.0 |
| 2025 | SHORT_ZONE_BREAK_FLAT_WHEEL | 11.4 | 0% | 0% | 20 | 10.0 |
| 2025 | SHORT_ZONE_BREAK_FORWARD | 5.75 | 30% | 55% | 20 | 10.0 |
| 2025 | SHORT_ZONE_BREAK_INSIDE | 7.8 | 0% | 0% | 18 | 10.0 |
| 2025 | SLANT_ROUTE_LEFT | 2.7 | 100% | 100% | 37 | 10.0 |
| 2025 | SLOT_SAIL_ROUTE_RIGHT | 6.7 | 3% | 6% | 35 | 10.0 |
| 2025 | SLOT_STRIKE_ROUTE_LEFT | 6.1 | 0% | 16% | 37 | 10.0 |
| 2025 | SPEED_OUT_ROUTE_LEFT | 4.6 | 90% | 93% | 41 | 10.0 |
| 2025 | TERYL_AUSTIN_DRILL_1 | 7.6 | 0% | 0% | 38 | 10.0 |
| 2025 | TERYL_AUSTIN_DRILL_2 | 7.85 | 0% | 0% | 32 | 10.0 |
| 2025 | THREE_CONE_DRILL | 7.8 | 1% | 1% | 67 | 10.0 |
| 2025 | WHEEL_ROUTE_LEFT | 4.9 | 100% | 100% | 16 | 10.0 |
| 2025 | W_DRILL | 8.1 | 0% | 0% | 39 | 10.0 |

**Which number is which**

The host gave the drill definition in thread 757318 (https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/757318) and did not publish a duration figure. The medians came from the questioner of that thread, and the censoring cutoff came from a third party repository.

- **5.5 s** — a censoring threshold defined in the third party repository ptkguedes to trim the 2024 pull. Not a host figure and not a measurement of the data.
- **5.9 s** — the median the questioner reported in thread 757318 over 239 attempts. The host gave the drill definition in that thread but did not confirm the duration.
- The median this script reports is its own measurement from the data. When a statement quotes a published number, it is attributed to whoever published it, and this report states which of the three it used.


## 4. The defensive back drill

| draft class | drill | attempts | measured median (s) | published median (s) | reading |
| --- | --- | --- | --- | --- | --- |
| 2023 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 35 | 7.0 | 11.5 | differs from the published median |
| 2023 | BACK_PEDAL_AND_REACT | 26 | 10.85 | 11.5 | matches the published median |
| 2023 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 69 | 11.5 | 11.5 | matches the published median |
| 2024 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 51 | 6.2 | 5.9 | matches the published median |
| 2024 | BACK_PEDAL_AND_REACT | 18 | 10.55 | 5.9 | differs from the published median |
| 2024 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 99 | 5.9 | 5.9 | matches the published median |
| 2025 | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 38 | 6.5 | 10.0 | differs from the published median |
| 2025 | BACK_PEDAL_AND_REACT | 18 | 9.95 | 10.0 | matches the published median |
| 2025 | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 73 | 10.0 | 10.0 | matches the published median |

## 5. The gate that has to pass before a cross class comparison

- every class has at least 80% of its athletes with attempts;
- the median attempt duration of two classes differs by at most 20%;
- the median attempts per athlete differ by at most 1.5x;
- at most 25% of the attempts sit below 60% of their class median;
- the drill has the same start and end definition in every class (host post 757318).

**Drill groups that failed the gate: BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION, BLOCK_EXPLOSION, COMEBACK_ROUTE_RIGHT, CORNER_ROUTE, FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE, FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION, GAUNTLET_DRILL, SHORT_ZONE_BREAKS, SLANT_ROUTE_LEFT.**
A failed group must not be compared across classes until the definition is checked against the host's posts.
