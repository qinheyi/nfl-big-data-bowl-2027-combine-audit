# Leakage audit — NFL Big Data Bowl 2027

Four checks, because the price of a leak is not a docked point but a voided submission: the 2026 Prediction round was voided and the leaderboard reset after a structural leak.

## 1. Time leakage

The Combine is measured in a window in late February and early March of the draft year. The rookie season of that class runs from September of the same year into January. Any frame outside the Combine window, or any outcome measured after it, is a time leak.

| draft class | Combine window | rookie season window | Combine files | first frame | last frame | frames outside the Combine window |
| --- | --- | --- | --- | --- | --- | --- |
| 2023 | 2023-02-27 to 2023-03-06 | 2023-09 to 2024-01 | combine_tracking.csv | 2023-03-02T20:09:33.900 | 2023-03-05T21:52:55.300 | 0 |
| 2024 | 2024-02-29 to 2024-03-03 | 2024-09 to 2025-01 | combine_tracking.csv | 2024-02-29T20:10:34.500 | 2024-03-03T22:09:03.700 | 0 |
| 2025 | 2025-02-27 to 2025-03-02 | 2025-09 to 2026-01 | combine_tracking.csv | 2025-02-27T20:20:21.200 | 2025-03-02T21:22:17.600 | 0 |

**Findings**

- [ok] 2023 every frame of the 2023 Combine file sits inside the published Combine window (2023-02-27 to 2023-03-06)
- [ok] 2024 every frame of the 2024 Combine file sits inside the published Combine window (2024-02-29 to 2024-03-03)
- [ok] 2025 every frame of the 2025 Combine file sits inside the published Combine window (2025-02-27 to 2025-03-02)

## 2. Cross draft leakage

The joins that can attach one athlete to another: the player id, the name and the college, across players, player_play, game_tracking and combine_tracking.

| severity | kind | what happens |
| --- | --- | --- |
| medium | one college split into several keys | in players.csv the college 'alabama a m' and 'alabama' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'south alabama' and 'alabama' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'arizona state' and 'arizona' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'arkansas pine bluff' and 'arkansas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'central arkansas' and 'arkansas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'arkansas' and 'kansas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'southern california' and 'california' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'central arkansas' and 'kansas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'central florida' and 'florida' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'central michigan' and 'michigan' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'colorado state' and 'colorado' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'eastern michigan' and 'michigan' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'florida a m' and 'florida' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'florida state' and 'florida' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'georgia tech' and 'georgia' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'houston christian' and 'houston' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'iowa state' and 'iowa' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'kansas state' and 'kansas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'western kentucky' and 'kentucky' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'michigan state' and 'michigan' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'western michigan' and 'michigan' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'mississippi state' and 'mississippi' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'southern mississippi' and 'mississippi' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'southeast missouri' and 'missouri' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'nevada las vegas' and 'nevada' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'north carolina charlotte' and 'north carolina' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'north carolina state' and 'north carolina' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'oklahoma state' and 'oklahoma' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'oregon state' and 'oregon' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'south dakota state' and 'south dakota' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'texas a m' and 'texas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'texas christian' and 'texas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'texas san antonio' and 'texas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'texas tech' and 'texas' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'utah state' and 'utah' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'virginia tech' and 'virginia' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'west virginia' and 'virginia' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |
| medium | one college split into several keys | in players.csv the college 'washington state' and 'washington' are the same school under different spellings, so the normalisation keeps them apart and a college grouping would count it twice |

## 3. Label leakage

The columns that are the outcome. None of them may be an input to a model that predicts performance from Combine measurements.

| file | column | why it is forbidden |
| --- | --- | --- |
| player_career_successes.csv | career_offensive_snaps | career outcome, measured after the Combine and over the regular season only |
| player_career_successes.csv | career_defensive_snaps | career outcome, measured after the Combine and over the regular season only |
| player_career_successes.csv | career_special_teams_snaps | career outcome, measured after the Combine and over the regular season only |
| player_career_successes.csv | career_games_active | career outcome, measured after the Combine and over the regular season only |
| player_career_successes.csv | career_games_started | career outcome, measured after the Combine and over the regular season only |
| player_play.csv | yards_to_go, pre_snap_home_score, pre_snap_visitor_score, pre_snap_home_team_win_probability, pre_snap_visitor_team_win_probability, home_team_win_probability_added, visitor_team_win_probility_added, receiver_alignment … | game outcome, usable as the outcome, never as an input |
- [high] player_career_successes.csv holds 5 outcome columns. Every one of them is forbidden as a feature for a model that predicts performance from Combine measurements: they are the label, not a predictor

## 3b. The official precedent for a leak, and what it cost

The following three posts are from Kaggle staff on the **2026 Prediction** competition forum. They are a **historical precedent of how the platform handled a structural leak and a public high score, not a rule of the 2027 round**, which is a hackathon with no leaderboard and no test split.

- **Leak invalidation** — Sohier Dane (Kaggle Staff), post 613048: "we will be invalidating all previous submissions, effectively resetting the leaderboard"; and "This API ensures that at each prediction point, no future player position data is made available to your model." The leak was identified by the competitor @victorshlepov. https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-prediction/discussion/613048
- **Closing of that round** — Elizabeth Park (Kaggle Staff), post 670967: "We've cleaned the leaderboard and disqualified some teams that have violated the rules." https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-prediction/discussion/670967
- **Publication boundary** — Addison Howard (Kaggle Staff), post 651508: sharing the work "permits you to share it, even if it's highly frowned upon and not in the spirit of Kaggle competitions"; "not standard practice for us to make this a penalty-inducing rule"; and "We haven't always implemented the T-7 rule for all competition types." https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-prediction/discussion/651508

The staff statement about the T-7 window says it is the usual practice and that it has not been applied to every competition type. It does not name this round, so this submission assumes no publication rule for the 2027 round: it publishes the plan and the negative results, and never a reproducible high scoring recipe.


## 4. Which conclusion rests on which tracking column

This table is the evidence that the submission really uses the player tracking data, and it says what breaks if a column is missing.

| conclusion | files | columns used | what breaks without them |
| --- | --- | --- | --- |
| the duration of one Combine attempt, and therefore every cross year comparability statement | combine_tracking_YYYY.csv | the time column, the attempt column, the player id column | no duration exists at all, so the audit has nothing to measure |
| how many attempts each athlete has per drill, and the coverage of every class | combine_tracking_YYYY.csv | the attempt column, the player id column | coverage cannot be computed, and a class with no attempts looks like a class with a short drill |
| the measurement drift inside one drill | combine_tracking_YYYY.csv | the velocity columns, the speed column, the acceleration columns | only the duration survives, and the audit degenerates into a duration check |
| which drills are comparable, and the standardisation protocol | combine_tracking_YYYY.csv plus combine_results.csv | the attempt column, the time column, the official stopwatch columns | the stopwatch baseline is gone, so no drill can be ranked |
| the in game outcome the Combine is linked to | game_tracking_YYYY.csv and player_play.csv | the play column, the player id column, the outcome columns | the link between a Combine measurement and regular season performance cannot be made, and the submission does not meet the gate |

**Columns actually present**

| file | time | attempt | player | speed | acceleration | velocity |
| --- | --- | --- | --- | --- | --- | --- |
| combine_tracking.csv | time | attempt | nfl_id | s | a | — |
| game_tracking_2023.csv | time | play_id | nfl_id | s | a | — |
| game_tracking_2024.csv | time | play_id | nfl_id | s | a | — |
| game_tracking_2025.csv | time | play_id | nfl_id | s | a | — |

## 4b. Module isolation

Plan section 8.3.1, rule 1: the three files that carry game or career information (`game_tracking_*`, `player_play.csv`, `player_career_successes.csv`) may be opened in exactly one module of the analysis, `layer_a_prime.py`, and by no other module of the analysis. The modules of the analysis layer are the ones that compute a number; the audit scripts read the schema and the row counts of the same files to write this audit, and they are listed here rather than left out.

| module | kind | game side files it names | allowed |
| --- | --- | --- | --- |
| 01_download.py | other | — | no |
| 02_profile.py | audit | — | no |
| 02b_reconcile_row_counts.py | audit | — | no |
| 03_check_stopwatch.py | other | — | no |
| 04_check_drill_coverage.py | other | — | no |
| 05_check_entity_aliases.py | audit | game_tracking, player_career_successes, player_play | no |
| 06_build_data_dictionary.py | audit | game_tracking | no |
| 10_shuffle_dry_run.py | audit | game_tracking, player_career_successes, player_play | no |
| 11_freeze_hash.py | other | — | no |
| 12_check_units.py | audit | — | no |
| 13_freeze.py | other | — | no |
| check_leakage.py | audit | game_tracking, player_career_successes, player_play | no |
| layer_a/__init__.py | analysis | — | no |
| layer_a/features.py | analysis | — | no |
| layer_a/run_layer_a.py | analysis | — | no |
| layer_a/stats.py | analysis | — | no |
| layer_a/verdicts.py | analysis | — | no |
| layer_a_prime.py | analysis | game_tracking, player_career_successes, player_play | yes |
| nfl_common.py | audit | game_tracking, player_career_successes, player_play | no |
- [ok] no module of the analysis layer names a game side file except layer_a_prime.py

## 6. Sources

Every discussion post this project cites, in its canonical form. The short form kaggle.com/general/<id> redirects and is never used.

| post | canonical url | what it is |
| --- | --- | --- |
| post | canonical url | what it is |
| --- | --- | --- |
| 751371 | https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/751371 | host answer on the 2027 forum: the stopwatch value is the best attempt |
| 752669 | https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/752669 | host answer on the 2027 forum: the coordinate systems and the drills |
| 757318 | https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/757318 | host answer on the 2027 forum: the defensive back drill definition |
| 761103 | https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/761103 | host answer on the 2027 forum: acceleration is a magnitude |
| 752544 | https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/752544 | host answer on the 2027 forum: what the tracking and career tables hold |
| 613048 | https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-prediction/discussion/613048 | Kaggle staff, 2026 Prediction round: the leak and the leaderboard reset |
| 651508 | https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-prediction/discussion/651508 | Kaggle staff, 2026 Prediction round: the publication boundary |
| 670967 | https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-prediction/discussion/670967 | Kaggle staff, 2026 Prediction round: the leaderboard was cleaned |

## 5. Verdict

- 42 finding(s); 1 of them high severity.
- The list above is the current state of the data. It is regenerated from the files, so re-running the script after a data refresh re-states it.
