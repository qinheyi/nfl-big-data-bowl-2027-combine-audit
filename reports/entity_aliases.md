# Check 3 — name aliases, near collisions and join stability

The rule this file exists to protect: **join on the id, never on the name.** Two entities with almost the same name are exactly what breaks a name join, and the same defect has already cost one project a brand.

## 1. What each file joins on

| file | name column | id column | distinct raw names | distinct canonical names |
| --- | --- | --- | --- | --- |
| players.csv | display_name | nfl_id | 508 | 508 |
| combine_results.csv | (none) | nfl_id | 0 | 0 |
| combine_tracking.csv | (none) | nfl_id | 0 | 0 |
| player_play.csv | (none) | nfl_id | 0 | 0 |
| player_career_successes.csv | (none) | nfl_id | 0 | 0 |
| games.csv | (none) | (none) | 0 | 0 |

## 2. Alias clusters (one canonical name, several raw spellings)

These are the same entity written in more than one way. Normalising them is safe; matching them by exact string is not.

(none)

## 3. Near collisions (different entities, almost the same name)

A fuzzy join or a human reading a table will merge these. Each pair is a concrete wrong-association risk.

| file | name A | name B | ids of A | ids of B | relation |
| --- | --- | --- | --- | --- | --- |
| players.csv | andru phillips | clark phillips | 57191 | 55978 | DIFFERENT ids |
| players.csv | anthony johnson | antonio johnson | 56107, 56629 | 56025 | DIFFERENT ids |
| players.csv | anthony johnson | theo johnson | 56107, 56629 | 57228 | DIFFERENT ids |
| players.csv | arian smith | maason smith | 58315 | 57169 | DIFFERENT ids |
| players.csv | arian smith | jaylin smith | 58315 | 58302 | DIFFERENT ids |
| players.csv | christian haynes | christian jones | 57202 | 57283 | DIFFERENT ids |
| players.csv | darius robinson | tavius robinson | 57148 | 55989 | DIFFERENT ids |
| players.csv | deone walker | devontez walker | 58314 | 57234 | DIFFERENT ids |
| players.csv | isaiah bond | isaiah land | 59278 | 56456 | DIFFERENT ids |
| players.csv | jared wiley | jared wilson | 57252 | 58300 | DIFFERENT ids |
| players.csv | jarvis brownlee | jason brownlee | 57267 | 56248 | DIFFERENT ids |
| players.csv | jason taylor | mason taylor | 56099 | 58247 | DIFFERENT ids |
| players.csv | jayden reed | jaylen reed | 55915 | 58392 | DIFFERENT ids |
| players.csv | jaylin lane | jaylin noel | 58333 | 58284 | DIFFERENT ids |
| players.csv | john williams | nohl williams | 58455 | 58290 | DIFFERENT ids |
| players.csv | kyle williams | tyleik williams | 58274 | 58230 | DIFFERENT ids |
| players.csv | tez johnson | theo johnson | 58440 | 57228 | DIFFERENT ids |
| players.csv | zach frazier | zah frazier | 57172 | 58374 | DIFFERENT ids |

## 4. Id stability

One id with several names means the same player is spelled differently inside one file. One name with several ids means the name is not a key.

| file | kind | key | values |
| --- | --- | --- | --- |
| players.csv | one name, several ids | anthony johnson | 56107 | 56629 |
| players.csv | one name, several ids | leonard taylor | 56363 | 57434 |

## 5. Cross file id agreement

The same player id appearing in two files with different canonical names is a join that will not match on name.

(none: every shared id carries the same canonical name everywhere)

## 6. Team names in the game tables

If the game tables use abbreviations and the games table uses full names, a join on the team name fails silently.

| raw team value | canonical | near matches |
| --- | --- | --- |
| 0 | 0 | - |
| 1 | 1 | - |
| ARI | ari | - |
| ATL | atl | - |
| BAL | bal | - |
| BUF | buf | - |
| CAR | car | - |
| CHI | chi | - |
| CIN | cin | - |
| CLE | cle | - |
| DAL | dal | - |
| DEN | den | - |
| DET | det | - |
| GB | gb | - |
| HOU | hou | - |
| IND | ind | - |
| JAX | jax | - |
| KC | kc | - |
| LA | la | lar | lac |
| LAC | lac | la |
| LAR | lar | la |
| LV | lv | - |
| MIA | mia | - |
| MIN | min | - |
| NE | ne | - |
| NO | no | - |
| NYG | nyg | - |
| NYJ | nyj | - |
| PHI | phi | - |
| PIT | pit | - |
| SEA | sea | - |
| SF | sf | - |
| TB | tb | - |
| TEN | ten | - |
| WAS | was | - |

## 7. Conclusion

- Join player tables on `player_id`. Never on the name.
- The near collision table above lists the pairs that a name based join would merge. If one of those pairs shows up in the write up, check it by hand.
- The alias clusters are safe to merge, but keep the raw value in the output so a reader can trace the row back to the source file.
- The canonical mapping table is written to data/derived/canonical_entities.csv. It is derived work on CC BY-NC 4.0 data and stays on this machine.
