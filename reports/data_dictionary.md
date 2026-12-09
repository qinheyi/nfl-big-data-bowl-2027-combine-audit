# Data dictionary — NFL Big Data Bowl 2027

One row per field. The type, the missing rate and the notes are read from the files, not from a description. The unit column is a guess from the field name and has to be confirmed against the competition data page before it is used in a write up.

## `combine_results.csv`

Rows: 510 (logical rows (csv parsed)). Profiled sample: 510 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| draft_year | int |  | no | 3 |  |
| nfl_id | int | id | no | 510 | The player identifier used in the combine and game tracking files.; unique per row, a key candidate |
| combine_position | string |  | no | 5 |  |
| combine_height | float | in | no | 95 |  |
| combine_weight | int | lbs | no | 149 |  |
| hand_size | float |  | no | 27 |  |
| arm_length | float |  | no | 60 |  |
| wing_span | float |  | no | 114 |  |
| ten_yd_split | float |  | no | 47 |  |
| forty | float |  | no | 107 |  |
| vertical | float |  | no | 42 |  |
| broad_jump | int |  | no | 43 |  |
| three_cone | float |  | no | 96 |  |
| short_shuttle | float |  | no | 89 |  |
| bench_reps | int |  | no | 26 |  |
| ngs_athleticism_score | int |  | no | 48 |  |
| ngs_college_production_score | int |  | no | 45 |  |
| ngs_final_score | int |  | no | 43 |  |

## `combine_tracking.csv`

Rows: 463,189 (logical rows (csv parsed)). Profiled sample: 50,000 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| draft_year | int |  | no | 1 | constant value |
| event_id | string |  | no | 727 |  |
| nfl_id | int | id | no | 67 | The player identifier used in the combine and game tracking files. |
| entity_type | string |  | no | 2 |  |
| time | string | s | no | 20000+ |  |
| drill_type | string |  | no | 8 |  |
| drill_name | string |  | no | 47 |  |
| attempt | int |  | no | 17 |  |
| x | float |  | no | 20000+ | Position in the tracking coordinate system of that file; not the field coordinate system. |
| y | float |  | no | 20000+ | Position in the tracking coordinate system of that file; not the field coordinate system. |
| s | float |  | no | 20000+ |  |
| a | float |  | no | 20000+ |  |
| dis | float |  | no | 20000+ |  |
| dir | float |  | no | 20000+ |  |

## `game_tracking_2023.csv`

Rows: 3,665,443 (logical rows (csv parsed)). Profiled sample: 50,000 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| game_id | int | id | no | 260 | Join key to games.csv and the game tracking files. |
| play_id | int | id | no | 631 | Join key to the play level tables. In the combine tracking files it identifies an attempt. |
| nfl_id | int | id | no | 121 | The player identifier used in the combine and game tracking files. |
| time | string | s | no | 20000+ |  |
| x | float |  | no | 10091 | Position in the tracking coordinate system of that file; not the field coordinate system. |
| y | float |  | no | 5294 | Position in the tracking coordinate system of that file; not the field coordinate system. |
| s | float |  | no | 984 |  |
| a | float |  | no | 700 |  |
| dis | float |  | no | 105 |  |
| o | float |  | no | 20000+ |  |
| dir | float |  | no | 20000+ |  |
| event | string |  | no | 37 |  |

## `game_tracking_2024.csv`

Rows: 7,827,944 (logical rows (csv parsed)). Profiled sample: 50,000 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| game_id | int | id | no | 285 | Join key to games.csv and the game tracking files. |
| play_id | int | id | no | 631 | Join key to the play level tables. In the combine tracking files it identifies an attempt. |
| nfl_id | int | id | no | 225 | The player identifier used in the combine and game tracking files. |
| time | string | s | no | 20000+ |  |
| x | float |  | no | 10201 | Position in the tracking coordinate system of that file; not the field coordinate system. |
| y | float |  | no | 5109 | Position in the tracking coordinate system of that file; not the field coordinate system. |
| s | float |  | no | 956 |  |
| a | float |  | no | 687 |  |
| dis | float |  | no | 100 |  |
| o | float |  | no | 20000+ |  |
| dir | float |  | no | 20000+ |  |
| event | string |  | no | 36 |  |

## `game_tracking_2025.csv`

Rows: 11,160,903 (logical rows (csv parsed)). Profiled sample: 50,000 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| game_id | int | id | no | 285 | Join key to games.csv and the game tracking files. |
| play_id | int | id | no | 643 | Join key to the play level tables. In the combine tracking files it identifies an attempt. |
| nfl_id | int | id | no | 263 | The player identifier used in the combine and game tracking files. |
| time | string | s | no | 20000+ |  |
| x | float |  | no | 10239 | Position in the tracking coordinate system of that file; not the field coordinate system. |
| y | float |  | no | 5049 | Position in the tracking coordinate system of that file; not the field coordinate system. |
| s | float |  | no | 929 |  |
| a | float |  | no | 684 |  |
| dis | float |  | no | 104 |  |
| o | float |  | no | 20000+ |  |
| dir | float |  | no | 20000+ |  |
| event | string |  | no | 37 |  |

## `games.csv`

Rows: 1,002 (logical rows (csv parsed)). Profiled sample: 1,002 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| game_id | int | id | no | 1002 | Join key to games.csv and the game tracking files.; unique per row, a key candidate |
| game_key | int |  | no | 1002 | unique per row, a key candidate |
| season | int |  | no | 3 |  |
| season_type | string |  | no | 3 |  |
| week | int | week | no | 23 | Game week. Only meaningful for the game tracking files. |
| home_team_abbr | string |  | no | 33 |  |
| visitor_team_abbr | string |  | no | 33 |  |

## `player_career_successes.csv`

Rows: 510 (logical rows (csv parsed)). Profiled sample: 510 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| nfl_id | int | id | no | 510 | The player identifier used in the combine and game tracking files.; unique per row, a key candidate |
| career_offensive_snaps | int |  | no | 195 |  |
| career_defensive_snaps | int |  | no | 183 |  |
| career_special_teams_snaps | int |  | no | 224 |  |
| career_games_active | int |  | no | 51 |  |
| career_games_started | int |  | no | 46 |  |
| ap_all_pro_1st_team | int |  | no | 2 |  |
| ap_all_pro_2nd_team | int |  | no | 2 |  |
| pro_bowl_original_ballot | int |  | no | 3 |  |

## `player_play.csv`

Rows: 314,197 (logical rows (csv parsed)). Profiled sample: 50,000 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| game_id | int | id | no | 998 | Join key to games.csv and the game tracking files. |
| play_id | int | id | no | 4737 | Join key to the play level tables. In the combine tracking files it identifies an attempt. |
| team_abbr | string |  | no | 33 |  |
| nfl_id | int | id | no | 497 | The player identifier used in the combine and game tracking files. |
| lined_up_position | string |  | no | 18 |  |
| play_description | string |  | no | 20000+ |  |
| quarter | int |  | no | 5 |  |
| down | int |  | no | 5 |  |
| yards_to_go | int |  | no | 38 |  |
| possession_team | string |  | no | 33 |  |
| yardline_side | string |  | no | 34 |  |
| yardline_number | int |  | no | 50 |  |
| game_clock | string |  | no | 901 |  |
| pre_snap_home_score | int |  | no | 51 |  |
| pre_snap_visitor_score | int |  | no | 46 |  |
| play_direction | string |  | no | 3 |  |
| pre_snap_home_team_win_probability | float |  | no | 20000+ |  |
| pre_snap_visitor_team_win_probability | float |  | no | 20000+ |  |
| home_team_win_probability_added | float |  | no | 20000+ |  |
| visitor_team_win_probility_added | float |  | no | 20000+ |  |
| expected_points_added | float |  | no | 20000+ |  |
| expected_points | float |  | no | 20000+ |  |
| offense_formation | string |  | no | 8 |  |
| receiver_alignment | string |  | no | 15 |  |
| pass_result | string |  | 32.9% | 5 | 32.9% of the sampled rows are empty |
| pass_length | int |  | no | 76 |  |
| play_nullified_by_penalty | string |  | no | 2 |  |
| penalty_yards | int |  | no | 59 |  |
| pre_penalty_yards_gained | int |  | no | 109 |  |
| yards_gained | int |  | no | 124 |  |
| team_coverage_man_zone | string | years | no | 3 |  |
| team_coverage_type | string | years | no | 9 |  |
| in_motion_at_ball_snap | string |  | no | 3 |  |
| target | string |  | no | 2 |  |
| rec_yards | int |  | no | 65 |  |
| rush_yards | string |  | no | 2 |  |
| yards_after_catch | int |  | no | 42 |  |
| fumble | int |  | no | 2 |  |
| fumble_lost | int |  | no | 3 |  |
| route_ran | string |  | no | 13 |  |
| separation_at_pass_forward | float |  | no | 6723 |  |
| cushion | float |  | no | 1259 |  |
| expected_yards_after_catch | float |  | no | 1382 |  |
| dropback_duration | float |  | no | 3601 |  |
| extended_sack_allowed | int |  | no | 4 |  |
| pass_rushers_encountered | int |  | no | 4 |  |
| peak_pressure_probability_allowed | float |  | no | 1292 |  |
| pressure_allowed | string |  | no | 3 |  |
| sack_allowed | float |  | no | 4 |  |
| time_to_pressure_allowed | float | s | no | 57 |  |
| quick_pressure | string |  | no | 3 |  |
| unblocked_pressure | string |  | no | 3 |  |
| blitzing | string |  | no | 3 |  |
| player_get_off | float |  | no | 1356 |  |
| sack | float |  | no | 4 |  |
| tackle | int |  | no | 3 |  |
| assist | int |  | no | 3 |  |
| caused_forced_fumble | int |  | no | 3 |  |
| recovered_fumble | string |  | no | 3 |  |
| tackle_for_loss | string |  | no | 3 |  |
| time_to_pressure | float | s | no | 56 |  |
| time_to_qb_hurry | float | s | no | 56 |  |
| coverage_assignment | string | years | no | 21 |  |
| coverage_assignment_at_snap | string | years | no | 21 |  |

## `players.csv`

Rows: 510 (logical rows (csv parsed)). Profiled sample: 510 rows.

| field | type | unit (guess) | nullable | distinct | notes |
| --- | --- | --- | --- | --- | --- |
| nfl_id | int | id | no | 510 | The player identifier used in the combine and game tracking files.; unique per row, a key candidate |
| display_name | string |  | no | 508 |  |
| draft_year | int |  | no | 3 |  |
| nfl_position | string |  | no | 17 |  |
| birth_date | datetime | date | no | 441 |  |
| college_name | string |  | no | 112 |  |
| college_conference | string |  | no | 21 |  |
| draft_round | int |  | no | 8 |  |
| draft_pick_within_round | int |  | no | 43 |  |
| draft_overall_pick | int |  | no | 223 |  |

## Known traps that apply to the whole competition

- The official stopwatch values are best attempts and cannot be aligned to one tracking attempt (host post 751371). Check 1 measures the gap.
- The 2024 defensive back drill pull is truncated: its tracking median is about 5.9 s against 11.5 s in 2023 and 10.0 s in 2025 (host post 757318). Check 2 prints the gate a drill has to pass before a cross year comparison.
- `game_tracking` holds only the selected players of the 23-25 seasons, and the career success table holds regular season games only (host post 752544).
- Acceleration is a magnitude and never negative (host post 761103).
- The tracking coordinate system is the file's own, not the field's.
- Names are not keys. Use the id, and read check 3 for where that rule breaks.
