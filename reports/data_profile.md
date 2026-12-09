# Data profile — NFL Big Data Bowl 2027

- Folder: `/Users/qhy/Desktop/ai-comp/nfl/data/raw`
- Column statistics over a sample of up to 200,000 rows per file; row counts cover the whole file.

## 1. Files at a glance

| file | rows | row count method | columns | bytes |
| --- | --- | --- | --- | --- |
| combine_results.csv | 510 | logical rows (csv parsed) | 18 | 41020 |
| combine_tracking.csv | 463,189 | logical rows (csv parsed) | 14 | 83788174 |
| game_tracking_2023.csv | 3,665,443 | logical rows (csv parsed) | 12 | 335463637 |
| game_tracking_2024.csv | 7,827,944 | logical rows (csv parsed) | 12 | 717952893 |
| game_tracking_2025.csv | 11,160,903 | logical rows (csv parsed) | 12 | 1022575093 |
| games.csv | 1,002 | logical rows (csv parsed) | 7 | 43174 |
| player_career_successes.csv | 510 | logical rows (csv parsed) | 9 | 13801 |
| player_play.csv | 314,197 | logical rows (csv parsed) | 64 | 146879042 |
| players.csv | 510 | logical rows (csv parsed) | 10 | 47301 |

## 2. Expected files

| file | present |
| --- | --- |
| players.csv | yes |
| combine_results.csv | yes |
| combine_tracking.csv | yes |
| games.csv | yes |
| player_play.csv | yes |
| player_career_successes.csv | yes |
| game_tracking*.csv | yes |

## 3.1 `combine_results.csv`

Rows: 510 (logical rows (csv parsed)). Profiled sample: 510 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| draft_year | int | 0.0% | 3 | 2023.0 | 2024.0 | 2025.0 | 2023, 2023 |
| nfl_id | int | 0.0% | 510 | 55867.0 | 57290.0 | 59278.0 | 56040, 56010 |
| combine_position | string | 0.0% | 5 |  |  |  | TE, DB |
| combine_height | float | 0.0% | 95 | 68.125 | 75.0 | 80.625 | 77.875, 70.625 |
| combine_weight | int | 0.0% | 149 | 154.0 | 245.5 | 374.0 | 245, 191 |
| hand_size | float | 0.0% | 27 | 8.0 | 9.5 | 11.625 | 10, 8.75 |
| arm_length | float | 0.0% | 60 | 28.5 | 32.375 | 36.875 | 32.25, 29.625 |
| wing_span | float | 0.0% | 114 | 69.0 | 78.5 | 88.25 | 79.75, 72.25 |
| ten_yd_split | float | 0.0% | 47 |  |  |  | 1.6, 1.58 |
| forty | float | 0.0% | 107 |  |  |  | 4.84, 4.59 |
| vertical | float | 0.0% | 42 |  |  |  | 38.5, 33.5 |
| broad_jump | int | 0.0% | 43 |  |  |  | 125, 116 |
| three_cone | float | 0.0% | 96 |  |  |  | NA, NA |
| short_shuttle | float | 0.0% | 89 |  |  |  | NA, NA |
| bench_reps | int | 0.0% | 26 |  |  |  | NA, 23 |
| ngs_athleticism_score | int | 0.0% | 48 | 51.0 | 73.0 | 99.0 | 60, 60 |
| ngs_college_production_score | int | 0.0% | 45 |  |  |  | NA, 77 |
| ngs_final_score | int | 0.0% | 43 |  |  |  | NA, 74 |

## 3.2 `combine_tracking.csv`

Rows: 463,189 (logical rows (csv parsed)). Profiled sample: 200,000 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| draft_year | int | 0.0% | 2 | 2024.0 | 2025.0 | 2025.0 | 2025, 2025 |
| event_id | string | 0.0% | 2483 | 2.024022910010017e+29 | 2.0250228100500173e+29 | 2.0250302101000173e+29 | 20250302100900_1740941802777, 20250302100900_1740941802777 |
| nfl_id | int | 0.0% | 204 | 57126.0 | 58363.0 | 59278.0 | 58286, 58286 |
| entity_type | string | 0.0% | 2 |  |  |  | PLAYER, PLAYER |
| time | string | 0.0% | 20000+ |  |  |  | 2025-03-02T18:56:38.200, 2025-03-02T18:56:38.300 |
| drill_type | string | 0.0% | 8 |  |  |  | SKILL_DRILLS_OL, SKILL_DRILLS_OL |
| drill_name | string | 0.0% | 50 |  |  |  | OL_PULL_DRILL_FOLD_BLOCK_RIG, OL_PULL_DRILL_FOLD_BLOCK_RIG |
| attempt | int | 0.0% | 17 | 1.0 | 5.0 | 17.0 | 4, 4 |
| x | float | 0.0% | 20000+ | 9.067 | 44.487 | 103.9 | 44.78592428, 44.72378031 |
| y | float | 0.0% | 20000+ | -11.46 | 26.267 | 66.283 | 28.28552755, 28.29739126 |
| s | float | 0.0% | 20000+ | 0.0 | 4.65 | 25.794 | 0.220828156, 0.332931499 |
| a | float | 0.0% | 20000+ | 0.0 | 2.417 | 44.607 | 0.682442751, 0.619550768 |
| dis | float | 0.0% | 20000+ | 0.0 | 0.192 | 45.285 | 0.011085185, 0.003864436 |
| dir | float | 0.0% | 20000+ | 0.0 | 117.254 | 360.0 | 250.2785762, 257.3192055 |

## 3.3 `game_tracking_2023.csv`

Rows: 3,665,443 (logical rows (csv parsed)). Profiled sample: 200,000 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| game_id | int | 0.0% | 321 | 2023080351.0 | 2023110504.0 | 2024021100.0 | 2024010707, 2024010707 |
| play_id | int | 0.0% | 2029 | 54.0 | 2150.0 | 4963.0 | 570, 570 |
| nfl_id | int | 0.0% | 152 | 55867.0 | 55942.0 | 56662.0 | 56450, 56450 |
| time | string | 0.0% | 20000+ |  |  |  | 2024-01-07T21:46:07.700, 2024-01-07T21:46:07.800 |
| x | float | 0.0% | 11402 | -3.95 | 61.47 | 123.29 | 42.17, 42.17 |
| y | float | 0.0% | 5787 | -6.07 | 26.81 | 58.13 | 25.29, 25.29 |
| s | float | 0.0% | 1002 | 0.0 | 2.05 | 10.06 | 0, 0 |
| a | float | 0.0% | 774 | 0.0 | 1.37 | 9.93 | 0, 0 |
| dis | float | 0.0% | 112 | 0.0 | 0.21 | 2.08 | 0, 0 |
| o | float | 0.0% | 20000+ | 0.0 | 180.29 | 360.0 | 290.97, 290.97 |
| dir | float | 0.0% | 20000+ | 0.0 | 178.225 | 360.0 | 213.26, 210.36 |
| event | string | 0.0% | 43 |  |  |  | NA, NA |

## 3.4 `game_tracking_2024.csv`

Rows: 7,827,944 (logical rows (csv parsed)). Profiled sample: 200,000 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| game_id | int | 0.0% | 333 | 2024080151.0 | 2024110300.0 | 2025020900.0 | 2024080952, 2024080952 |
| play_id | int | 0.0% | 2034 | 56.0 | 2147.0 | 5167.0 | 3379, 3379 |
| nfl_id | int | 0.0% | 286 | 55867.0 | 57128.0 | 57911.0 | 57367, 57367 |
| time | string | 0.0% | 20000+ |  |  |  | 2024-08-10T01:30:31.800, 2024-08-10T01:30:31.900 |
| x | float | 0.0% | 11595 | -3.55 | 60.58 | 123.39 | 87.09, 87.11 |
| y | float | 0.0% | 5769 | -7.37 | 26.91 | 61.16 | 22.52, 22.51 |
| s | float | 0.0% | 1012 | 0.0 | 2.09 | 10.56 | 0.28, 0.24 |
| a | float | 0.0% | 779 | 0.0 | 1.36 | 10.76 | 0.11, 0.18 |
| dis | float | 0.0% | 112 | 0.0 | 0.21 | 1.86 | 0.03, 0.02 |
| o | float | 0.0% | 20000+ | 0.0 | 181.38 | 360.0 | 98.51, 97.33 |
| dir | float | 0.0% | 20000+ | 0.0 | 179.895 | 360.0 | 126.08, 125.81 |
| event | string | 0.0% | 43 |  |  |  | NA, NA |

## 3.5 `game_tracking_2025.csv`

Rows: 11,160,903 (logical rows (csv parsed)). Profiled sample: 200,000 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| game_id | int | 0.0% | 334 | 2025073151.0 | 2025110202.0 | 2026020800.0 | 2025090701, 2025090701 |
| play_id | int | 0.0% | 2019 | 56.0 | 2151.0 | 5382.0 | 290, 290 |
| nfl_id | int | 0.0% | 387 | 55867.0 | 57207.0 | 59278.0 | 57347, 57347 |
| time | string | 0.0% | 20000+ |  |  |  | 2025-09-07T17:09:39.500, 2025-09-07T17:09:39.600 |
| x | float | 0.0% | 11446 | -4.55 | 60.12 | 121.85 | 83.06, 83.07 |
| y | float | 0.0% | 5692 | -7.49 | 26.84 | 57.18 | 32.06, 32.07 |
| s | float | 0.0% | 1004 | 0.0 | 2.02 | 10.44 | 0.1, 0.1 |
| a | float | 0.0% | 746 | 0.0 | 1.32 | 9.72 | 0.06, 0.07 |
| dis | float | 0.0% | 109 | 0.0 | 0.21 | 1.28 | 0.04, 0.02 |
| o | float | 0.0% | 20000+ | 0.0 | 179.87 | 360.0 | 8, 2.61 |
| dir | float | 0.0% | 20000+ | 0.0 | 180.23 | 360.0 | 18.86, 21.95 |
| event | string | 0.0% | 40 |  |  |  | NA, NA |

## 3.6 `games.csv`

Rows: 1,002 (logical rows (csv parsed)). Profiled sample: 1,002 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| game_id | int | 0.0% | 1002 | 2023080351.0 | 2024102709.5 | 2026020800.0 | 2023090700, 2023091000 |
| game_key | int | 0.0% | 1002 | 59173.0 | 59674.5 | 60176.0 | 59173, 59174 |
| season | int | 0.0% | 3 | 2023.0 | 2024.0 | 2025.0 | 2023, 2023 |
| season_type | string | 0.0% | 3 |  |  |  | REG, REG |
| week | int | 0.0% | 23 | 0.0 | 8.0 | 23.0 | 1, 1 |
| home_team_abbr | string | 0.0% | 33 |  |  |  | KC, ATL |
| visitor_team_abbr | string | 0.0% | 33 |  |  |  | DET, CAR |

## 3.7 `player_career_successes.csv`

Rows: 510 (logical rows (csv parsed)). Profiled sample: 510 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nfl_id | int | 0.0% | 510 | 55867.0 | 57290.0 | 59278.0 | 55867, 55870 |
| career_offensive_snaps | int | 0.0% | 195 | 0.0 | 0.0 | 3303.0 | 0, 2802 |
| career_defensive_snaps | int | 0.0% | 183 | 0.0 | 0.0 | 2666.0 | 1884, 0 |
| career_special_teams_snaps | int | 0.0% | 224 | 0.0 | 53.0 | 957.0 | 92, 169 |
| career_games_active | int | 0.0% | 51 | 0.0 | 17.0 | 51.0 | 51, 47 |
| career_games_started | int | 0.0% | 46 | 0.0 | 2.0 | 50.0 | 44, 43 |
| ap_all_pro_1st_team | int | 0.0% | 2 | 0.0 | 0.0 | 1.0 | 1, 0 |
| ap_all_pro_2nd_team | int | 0.0% | 2 | 0.0 | 0.0 | 1.0 | 0, 0 |
| pro_bowl_original_ballot | int | 0.0% | 3 | 0.0 | 0.0 | 2.0 | 1, 0 |

## 3.8 `player_play.csv`

Rows: 314,197 (logical rows (csv parsed)). Profiled sample: 200,000 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| game_id | int | 0.0% | 1000 | 2023080351.0 | 2025011800.0 | 2026020800.0 | 2025111610, 2026011701 |
| play_id | int | 0.0% | 4912 | 54.0 | 2171.0 | 5463.0 | 2279, 1626 |
| team_abbr | string | 0.0% | 33 |  |  |  | BAL, SF |
| nfl_id | int | 0.0% | 497 | 55867.0 | 57137.0 | 59278.0 | 57183, 58248 |
| lined_up_position | string | 0.0% | 18 |  |  |  | T, INTERIOR_LINE |
| play_description | string | 0.0% | 20000+ |  |  |  | (8:42) (Shotgun) L.Jackson p, (3:48) (Shotgun) K.Walker le |
| quarter | int | 0.0% | 5 | 1.0 | 3.0 | 5.0 | 3, 2 |
| down | int | 0.0% | 5 | 0.0 | 2.0 | 4.0 | 1, 2 |
| yards_to_go | int | 0.0% | 39 | 0.0 | 10.0 | 40.0 | 10, 7 |
| possession_team | string | 0.0% | 33 |  |  |  | BAL, SEA |
| yardline_side | string | 0.0% | 34 |  |  |  | BAL, SEA |
| yardline_number | int | 0.0% | 50 | 1.0 | 31.0 | 50.0 | 45, 23 |
| game_clock | string | 0.0% | 901 |  |  |  | 08:42, 03:48 |
| pre_snap_home_score | int | 0.0% | 52 | 0.0 | 10.0 | 70.0 | 16, 17 |
| pre_snap_visitor_score | int | 0.0% | 46 | 0.0 | 9.0 | 51.0 | 10, 6 |
| play_direction | string | 0.0% | 3 |  |  |  | right, left |
| pre_snap_home_team_win_probability | float | 0.0% | 20000+ |  |  |  | 0.488722234964371, 0.925716301426291 |
| pre_snap_visitor_team_win_probability | float | 0.0% | 20000+ |  |  |  | 0.511277765035629, 0.0742836985737085 |
| home_team_win_probability_added | float | 0.0% | 20000+ |  |  |  | 0.0309602059423923, -0.00236063823103905 |
| visitor_team_win_probility_added | float | 0.0% | 20000+ |  |  |  | -0.0309602059423923, 0.00236063823103905 |
| expected_points_added | float | 0.0% | 20000+ | -12.896 | -0.213 | 8.969 | -0.510282370261848, -0.0489634189289063 |
| expected_points | float | 0.0% | 20000+ | -2.9 | 2.137 | 6.657 | 2.7167631664779, 0.357381174108014 |
| offense_formation | string | 0.0% | 8 |  |  |  | SHOTGUN, SHOTGUN |
| receiver_alignment | string | 0.0% | 15 |  |  |  | 3x1, 2x1 |
| pass_result | string | 32.9% | 5 |  |  |  | I, R |
| pass_length | int | 0.0% | 82 |  |  |  | 22, NA |
| play_nullified_by_penalty | string | 0.0% | 2 |  |  |  | N, N |
| penalty_yards | int | 0.0% | 72 |  |  |  | NA, NA |
| pre_penalty_yards_gained | int | 0.0% | 120 | -28.0 | 3.0 | 98.0 | 0, 5 |
| yards_gained | int | 0.0% | 143 | -88.0 | 3.0 | 98.0 | 0, 5 |
| team_coverage_man_zone | string | 0.0% | 3 |  |  |  | MAN_COVERAGE, ZONE_COVERAGE |
| team_coverage_type | string | 0.0% | 9 |  |  |  | COVER_1_MAN, COVER_2_ZONE |
| in_motion_at_ball_snap | string | 0.0% | 3 |  |  |  | FALSE, NA |
| target | string | 0.0% | 2 |  |  |  | FALSE, FALSE |
| rec_yards | int | 0.0% | 84 |  |  |  | NA, NA |
| rush_yards | string | 0.0% | 8 |  |  |  | NA, NA |
| yards_after_catch | int | 0.0% | 59 |  |  |  | NA, NA |
| fumble | int | 0.0% | 2 |  |  |  | NA, NA |
| fumble_lost | int | 0.0% | 3 |  |  |  | NA, NA |
| route_ran | string | 0.0% | 13 |  |  |  | NA, NA |
| separation_at_pass_forward | float | 0.0% | 20000+ |  |  |  | NA, NA |
| cushion | float | 0.0% | 1411 |  |  |  | NA, NA |
| expected_yards_after_catch | float | 0.0% | 5658 |  |  |  | NA, NA |
| dropback_duration | float | 0.0% | 5406 |  |  |  | 2.0789999961853, NA |
| extended_sack_allowed | int | 0.0% | 4 |  |  |  | 0, NA |
| pass_rushers_encountered | int | 0.0% | 5 |  |  |  | 1, NA |
| peak_pressure_probability_allowed | float | 0.0% | 1546 |  |  |  | 0.153333336114883, NA |
| pressure_allowed | string | 0.0% | 3 |  |  |  | FALSE, NA |
| sack_allowed | float | 0.0% | 4 |  |  |  | 0, NA |
| time_to_pressure_allowed | float | 0.0% | 76 |  |  |  | NA, NA |
| quick_pressure | string | 0.0% | 3 |  |  |  | NA, NA |
| unblocked_pressure | string | 0.0% | 3 |  |  |  | NA, NA |
| blitzing | string | 0.0% | 3 |  |  |  | FALSE, NA |
| player_get_off | float | 0.0% | 1614 |  |  |  | NA, NA |
| sack | float | 0.0% | 4 |  |  |  | NA, NA |
| tackle | int | 0.0% | 4 |  |  |  | NA, NA |
| assist | int | 0.0% | 3 |  |  |  | NA, NA |
| caused_forced_fumble | int | 0.0% | 3 |  |  |  | NA, NA |
| recovered_fumble | string | 0.0% | 3 |  |  |  | NA, NA |
| tackle_for_loss | string | 0.0% | 3 |  |  |  | NA, NA |
| time_to_pressure | float | 0.0% | 73 |  |  |  | NA, NA |
| time_to_qb_hurry | float | 0.0% | 74 |  |  |  | NA, NA |
| coverage_assignment | string | 0.0% | 21 |  |  |  | NA, NA |
| coverage_assignment_at_snap | string | 0.0% | 21 |  |  |  | NA, NA |

## 3.9 `players.csv`

Rows: 510 (logical rows (csv parsed)). Profiled sample: 510 rows.

| column | type | missing | distinct | min | median | max | sample values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nfl_id | int | 0.0% | 510 | 55867.0 | 57290.0 | 59278.0 | 55867, 55870 |
| display_name | string | 0.0% | 508 |  |  |  | Will Anderson, Paris Johnson |
| draft_year | int | 0.0% | 3 | 2023.0 | 2024.0 | 2025.0 | 2023, 2023 |
| nfl_position | string | 0.0% | 17 |  |  |  | DE, T |
| birth_date | datetime | 0.0% | 441 |  |  |  | 2001-09-02, 2001-07-31 |
| college_name | string | 0.0% | 112 |  |  |  | Alabama, Ohio State |
| college_conference | string | 0.0% | 21 |  |  |  | Southeastern Conference, Big Ten Conference |
| draft_round | int | 0.0% | 8 |  |  |  | 1, 1 |
| draft_pick_within_round | int | 0.0% | 43 |  |  |  | 3, 6 |
| draft_overall_pick | int | 0.0% | 223 |  |  |  | 3, 6 |

## 4. Primary key candidates

A column with no missing value and as many distinct values as sampled rows.

| file | column |
| --- | --- |
| combine_results.csv | nfl_id |
| games.csv | game_id |
| games.csv | game_key |
| player_career_successes.csv | nfl_id |
| players.csv | nfl_id |

## 5. Join candidates (the same column name in more than one file)

These are the columns a join can be built on. Check the alias report before trusting any of them.

| file | column | also in |
| --- | --- | --- |
| combine_results.csv | draft_year | ['combine_results.csv', 'combine_tracking.csv', 'players.csv'] |
| combine_results.csv | nfl_id | ['combine_results.csv', 'combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_career_successes.csv', 'player_play.csv', 'players.csv'] |
| combine_tracking.csv | draft_year | ['combine_results.csv', 'combine_tracking.csv', 'players.csv'] |
| combine_tracking.csv | nfl_id | ['combine_results.csv', 'combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_career_successes.csv', 'player_play.csv', 'players.csv'] |
| combine_tracking.csv | time | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| combine_tracking.csv | x | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| combine_tracking.csv | y | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| combine_tracking.csv | s | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| combine_tracking.csv | a | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| combine_tracking.csv | dis | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| combine_tracking.csv | dir | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | game_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'games.csv', 'player_play.csv'] |
| game_tracking_2023.csv | play_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_play.csv'] |
| game_tracking_2023.csv | nfl_id | ['combine_results.csv', 'combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_career_successes.csv', 'player_play.csv', 'players.csv'] |
| game_tracking_2023.csv | time | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | x | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | y | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | s | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | a | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | dis | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | o | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | dir | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2023.csv | event | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | game_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'games.csv', 'player_play.csv'] |
| game_tracking_2024.csv | play_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_play.csv'] |
| game_tracking_2024.csv | nfl_id | ['combine_results.csv', 'combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_career_successes.csv', 'player_play.csv', 'players.csv'] |
| game_tracking_2024.csv | time | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | x | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | y | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | s | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | a | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | dis | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | o | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | dir | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2024.csv | event | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | game_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'games.csv', 'player_play.csv'] |
| game_tracking_2025.csv | play_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_play.csv'] |
| game_tracking_2025.csv | nfl_id | ['combine_results.csv', 'combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_career_successes.csv', 'player_play.csv', 'players.csv'] |
| game_tracking_2025.csv | time | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | x | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | y | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | s | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | a | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | dis | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | o | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | dir | ['combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| game_tracking_2025.csv | event | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv'] |
| games.csv | game_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'games.csv', 'player_play.csv'] |
| player_career_successes.csv | nfl_id | ['combine_results.csv', 'combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_career_successes.csv', 'player_play.csv', 'players.csv'] |
| player_play.csv | game_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'games.csv', 'player_play.csv'] |
| player_play.csv | play_id | ['game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_play.csv'] |
| player_play.csv | nfl_id | ['combine_results.csv', 'combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_career_successes.csv', 'player_play.csv', 'players.csv'] |
| players.csv | nfl_id | ['combine_results.csv', 'combine_tracking.csv', 'game_tracking_2023.csv', 'game_tracking_2024.csv', 'game_tracking_2025.csv', 'player_career_successes.csv', 'player_play.csv', 'players.csv'] |
| players.csv | draft_year | ['combine_results.csv', 'combine_tracking.csv', 'players.csv'] |
