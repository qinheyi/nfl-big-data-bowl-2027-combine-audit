# NFL Big Data Bowl 2027 — data exploration scripts

Standard library only (this machine has Python 3.9 and numpy, no pandas / polars /
pyarrow), so the scripts run as they are and stream the large tracking files.

> **Licence.** The competition data is **CC BY-NC 4.0**. The files stay on this
> machine, and every derived table under `data/derived/` is work on that data and must
> not be uploaded to a public repository either. `data/` is git-ignored for that reason.

## Current state

| Item | State |
|---|---|
| Scripts | Written, and run end to end against the real competition data |
| Real data | **Downloaded.** The nine official CSVs (2.3 GB) were fetched with the Kaggle CLI after the competition terms were accepted, and they are in `data/raw/` — git-ignored, because the data is CC BY-NC 4.0 and must not be redistributed |
| Reports in `reports/` | Produced from the **real data**. Every figure in them was checked against a published figure where the Data page publishes one; `plan/analysis_plan.md` §3.1 lists the measurements and the two published figures the delivered files do not meet |
| Machine | Python 3.9, standard library only for the analysis (numpy is present but the frozen code does not use it), no dataframe library |
| Layer A estimator | Implemented against the frozen definitions in `plan/analysis_plan.md` §4.9, with 60 unit tests. It refuses to compute statistics on real identities until the freeze is public (`--confirm-freeze`) |

To reproduce a report:

1. Kaggle account, accept the rules at
   <https://www.kaggle.com/competitions/nfl-big-data-bowl-2027>.
2. API token from <https://www.kaggle.com/settings/account>, saved as
   `~/.kaggle/kaggle.json` or `nfl/kaggle.json`, then `chmod 600` it.
3. `python3 src/01_download.py` — or the existing `sh src/fetch_data.sh`, which
   does the same thing in shell.

## Run order

```shell
python3 src/01_download.py               # precheck, download, checksum manifest
python3 src/02_profile.py                # fields, types, missing rates, keys, joinability
python3 src/02b_reconcile_row_counts.py  # row counts against the published figures
python3 src/03_check_stopwatch.py        # check 1: stopwatch value vs tracking attempts
python3 src/04_check_drill_coverage.py   # check 2: cross class comparability gate
python3 src/05_check_entity_aliases.py   # check 3: name aliases and join stability
python3 src/06_build_data_dictionary.py  # the data dictionary
python3 src/check_leakage.py             # check 4: the four leakage classes
sh src/run_all.sh                         # 02 to 06 in one go
```

Every script takes `--data-dir PATH` and also reads `NFL_DATA_DIR`.

## The three checks

### Check 1 — the official stopwatch value cannot be aligned to an attempt

Host post 751371: the tracking frames cover a whole drill attempt, while the official
stopwatch value is the athlete's **best** attempt, so the two cannot be matched attempt
by attempt.

`03_check_stopwatch.py` measures the gap instead of assuming it: frames are grouped into
attempts, each athlete's shortest tracked attempt is compared with the official value,
per drill and per file. The report gives the median gap and the share of athletes whose
tracked best is slower than the official value. Where the tracking file labels its
attempts, the pairing is scoped to the matching drill label; where it does not, the
report says the comparison was pooled.

- **May not be used**: "attempt 2 was slower by X seconds".
- **May be used**: a group level statement, with the median gap next to it.

### Check 2 — the cross year gate, and the 2024 defensive back drill

Host post 757318: the defensive back drill has its own start and end definition in the
tracking files, and the 2024 pull is truncated — median about 5.9 s against 11.5 s in
2023 and 10.0 s in 2025.

`04_check_drill_coverage.py` computes per year and drill group the athletes covered, the
attempts per athlete and the duration distribution, then applies the gate:

- at least 80% of the year's athletes have attempts;
- the median duration of two years differs by at most 20%;
- the median attempts per athlete differ by at most 1.5x;
- at most 25% of the attempts sit below 60% of their year median;
- the drill has the same start and end definition in every year.

A drill group that fails the gate must not be compared across years until the definition
is checked against the host's posts. The report names the failures.

### Check 3 — name aliases and join stability

The same class of defect cost another project a brand: two different entities whose
names share most of their characters were collapsed into one row, and a brand the
write up talked about did not exist in the data.

`05_check_entity_aliases.py` reports, per file: alias clusters (one canonical name,
several raw spellings); near collisions (two names within one or two characters, the
pairs a fuzzy join merges); id stability (one id with several names, one name with
several ids); cross file agreement for shared ids; and whether the game tables use team
names or abbreviations.

It writes `data/derived/canonical_entities.csv`, which stays local. The rule it
protects: **join on the id, never on the name.**

## Check 4 — leakage

`src/check_leakage.py` runs the four leakage classes, because the price of a leak is
not a docked point but a voided submission: the 2026 Prediction round was voided and the
leaderboard reset after a structural leak.

1. **Time leakage** — the Combine measurement window of each draft class against the
   rookie season of that class, with the timeline of every class listed. It also flags any
   post draft column that sits inside the Combine table.
2. **Cross draft leakage** — the joins that can attach one athlete to another: a player
   id in two Combine files, one name in two draft classes, an athlete with no draft
   information, and a college written in several ways.
3. **Label leakage** — the columns that are the outcome. Every column of
   `player_career_successes.csv` and every game level outcome column is listed as
   forbidden as a feature.
4. **Tracking dependency** — which conclusion rests on which tracking column, and what
   breaks without it. This is the evidence that the player tracking data is really used,
   which past rounds asked for in writing.

It writes `reports/leakage_report.md` and, from the same measurements,
`reports/leakage_statement.md`: the English paragraphs for the Limitations section of the
write up. The text is generated from the data, so it cannot drift away from it.

### The two published numbers about the 2024 defensive back drill

They are not the same kind of number, and **neither of them is a host figure**:

- **5.5 s** is a **censoring threshold** defined in the third party repository
  ptkguedes, used to trim the 2024 pull. Not a host figure, not a measurement.
- **5.9 s** (with 11.5 s and 10.0 s for 2023 and 2025) is the **median the questioner
  of thread 757318 reported** over 239 attempts. The host answered in that thread with
  the drill definition, and did not confirm the durations nor say why the 2024 records
  are shorter.
- The script measures the median itself and reports the share of each year below each
  threshold, so a statement can name exactly which figure it uses.

`04_check_drill_coverage.py` reports its own measured median and, for each year, the
share of attempts below each threshold, and it states which number a statement used.

## The file layout the official data page describes

One `combine_tracking.csv` and one `game_tracking.csv`, **not** one file per draft class.
Every script therefore takes the draft class from the data: from a class column when the
file has one, otherwise from the players table. A script that guessed the class from a file
name would silently drop two thirds of the material.

The Combine tracking file may hold one row per attempt, with the duration in a column, or
the frames of an attempt, with the duration as the span of the frames. The scripts detect
which one they got and print it in the report, because the two shapes need different
arithmetic.

## Row count reconciliation

`src/02b_reconcile_row_counts.py` compares every file against the figures the
competition data page publishes:

| file | published |
|---|---|
| `combine_tracking.csv` | 6,310 attempts over 14 columns, one file |
| `game_tracking.csv` | 431,094 PLAYER frames and 32,095 BALL frames |
| `games.csv` | 1,002 games |
| `players.csv` | 510 athletes |
| `player_play.csv` | about 140 MB, the page gives no row count |

The brief carries two versions of the same figure, which is often not a typo but a parse
that lost rows: a value with an embedded newline inside quotes makes a newline count come
out too low, and that would drag every published count down with it. The script therefore
counts **logical rows** with a csv parser, counts the rows a naive newline reader would
see, prints the difference, and names the rows where a value carries an embedded newline.

Every count in every script is a logical row. `nfl_common.count_rows` used to count by
newline above 200 MiB and by csv below it, which mixed two definitions in one number set.

## The instrument check

`03_check_stopwatch.py` carries an instrument check in the same shape another contestant
published: the official hand timed value against the tracking measurement of the attempt.
The family is pre specified and listed in the report, every p value is read against a
Bonferroni threshold of 0.0063 for 8 tests, and the report prints which results survive the
correction. Drills with no official stopwatch counterpart are listed as such instead of
being silently dropped, and the pooled test covers them.

## The four numbers around the Combine tracking file

The reconciliation report states, with a verdict, what each circulating number actually is:
the official row count and the official raw column count belong to the competition data
page; the other two are another contestant's own count of the attempts he featurised and
the features he expanded them into. Raw columns and expanded feature columns are reported
as two different numbers, and the report scans the project documents for the stale count
and for the discussion links that redirect.

## Discussion links

Every post this project cites is written in its canonical form,
`https://www.kaggle.com/competitions/<competition>/discussion/<id>`. The short form
`kaggle.com/general/<id>` redirects and is never used. The five threads the host answered
in live on the 2027 forum; the three platform level posts about a leak and about
publication live on the 2026 Prediction forum and are cited as a historical precedent,
never as a rule of this round.

## The structural stand-in

`fixtures/make_fixture.py` generates small CSVs with the column names the competition is
expected to use, so the scripts can be run and their output checked on a machine with
no Kaggle access. It plants the three situations the checks exist for: an alias
cluster, a one character near collision, a truncated 2024 file, and an official
stopwatch value better than any tracked attempt.

It is **not** competition data. Every report built from it says so in its first lines,
and `fixtures/THIS_IS_A_SCHEMA_STANDIN.txt` sits next to the files.

## Layout

```
nfl/
├── src/
│   ├── nfl_common.py               shared helpers, schema resolution, licence notes
│   ├── 01_download.py              disk precheck, resumable download, checksum manifest
│   ├── 02_profile.py               fields, types, missing rates, keys, joinability
│   ├── 03_check_stopwatch.py       check 1
│   ├── 04_check_drill_coverage.py  check 2
│   ├── 05_check_entity_aliases.py  check 3
│   ├── 06_build_data_dictionary.py the data dictionary
│   ├── fetch_data.sh               the shell download script (already in the project)
│   └── run_all.sh                  runs 02 to 06 in order
├── fixtures/                       the structural stand-in and its generator
├── data/                           the competition files (git-ignored, CC BY-NC)
│   ├── raw/                        the downloaded CSVs
│   ├── derived/                    derived tables (git-ignored, CC BY-NC)
│   └── manifest.json               size and sha256 of every downloaded file
└── reports/                        the generated markdown reports
```

## Reports

| Report | What it answers |
|---|---|
| `download_manifest.md` | What was downloaded, how big, with which checksum |
| `data_profile.md` | Fields, types, missing rates, row counts, key and join candidates |
| `stopwatch_alignment.md` | How far the official stopwatch value is from the tracked attempts |
| `drill_coverage.md` | Which drills may be compared across years, and which may not |
| `entity_aliases.md` | Where a name based join would merge two different entities |
| `data_dictionary.md` | One row per field, with unit, nullability and known traps |

## Environment notes

- `count_rows` counts rows exactly for files under 200 MiB and by newline count above
  that; the profile report says which method was used. A newline inside a quoted field
  would make the newline count slightly high.
- The unit column of the data dictionary is a guess from the field name. Confirm it
  against the competition data page before it is used in a write up.
- The schema is read from the files at run time. Nothing in the scripts assumes a column
  that does not exist; every check prints which real column it used, or that it found
  none of the candidates.
