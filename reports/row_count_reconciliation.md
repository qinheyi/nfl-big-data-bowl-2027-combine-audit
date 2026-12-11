# Row count reconciliation — NFL Big Data Bowl 2027

The published figures of the competition data page are the yardstick. A script that counts differently from the official page would publish numbers a judge can contradict in one click.

**The two counts.** *Logical rows* is what a csv parser sees: a value with a newline inside quotes is one row. *Naive rows* is what a reader that counts newlines sees, which undercounts whenever a field carries an embedded newline. The difference between the two is the number of rows a naive parse would lose.

## 1. Every file against the published figures

| file | logical rows | published rows | difference | naive minus logical | columns | reading |
| --- | --- | --- | --- | --- | --- | --- |
| combine_results.csv | 510 | 510 | +0 | 0 | 18 | column count matches |
| combine_tracking.csv | 463189 | 6,310 attempts | — | 0 | 14 | column count matches; the file holds 463,189 10 Hz sample rows, which is our own count and not a published figure |
| game_tracking_2023.csv | 3665443 | — | — | 0 | 12 | column count matches |
| game_tracking_2024.csv | 7827944 | — | — | 0 | 12 | column count matches |
| game_tracking_2025.csv | 11160903 | — | — | 0 | 12 | column count matches |
| games.csv | 1002 | 1,002 | +0 | 0 | 7 | column count matches |
| player_career_successes.csv | 510 | 510 | +0 | 0 | 9 | column count matches |
| player_play.csv | 314197 | 316,338 | -2,141 | -12822 | 64 | the published row count is 2141 higher than the delivered file, which is a finding; column count matches |
| players.csv | 510 | 510 | +0 | 0 | 10 | column count matches |

## 1b. Raw columns and expanded feature columns

Two different numbers that are easy to quote as one. The raw column count is what the file header holds. The expanded feature count is what a featurisation can produce from it when a column carries a list or a nested object. Both are reported here so neither can be mistaken for the other.

| file | raw columns (header) | expanded feature columns | columns that expand | published raw column count |
| --- | --- | --- | --- | --- |
| combine_results.csv | 18 | 18 | — | 18 |
| combine_tracking.csv | 14 | 14 | — | 14 |
| game_tracking_2023.csv | 12 | 12 | — | 12 |
| game_tracking_2024.csv | 12 | 12 | — | 12 |
| game_tracking_2025.csv | 12 | 12 | — | 12 |
| games.csv | 7 | 7 | — | 7 |
| player_career_successes.csv | 9 | 9 | — | 9 |
| player_play.csv | 64 | 64 | — | 64 |
| players.csv | 10 | 10 | — | 10 |

## 1c. Where the numbers that circulate come from

Four numbers travel with the Combine tracking file. Only two of them are official. The reconciliation yardstick is the official one.

| number | what it actually is | how it may be used |
| --- | --- | --- |
| 6,310 | the official number of Combine drill attempts in combine_tracking.csv, from the competition data page (`across 6,310 Combine drill attempts`); one attempt is a distinct (event_id, nfl_id, drill_name, attempt) group. The file itself holds 463,189 10 Hz tracking-sample rows, which is a different number and is our own measurement, not an official figure | the yardstick the attempt count reconciliation compares against |
| 14 | the raw column count of combine_tracking.csv, from the competition data page | the yardstick the column count is compared against |
| 6,301 | Dilip Teneti's own count of the attempts he featurised, from his discussion post 760108 (`I featurised all 6,301 tracked attempts across 510 prospects`); it is not an official row count and it is not the file count | must never be cited as a file fact; if it appears in our own documents it is a stale note and has to be corrected |
| 24 | the number of feature columns nailong (Kaggle `vkmxoa`) expanded his rows into, from his public notebook log (`event features: 6310 attempts x 24 columns`); it is not the raw column count of the file | raw columns and expanded feature columns are two different things and must never be mixed |
- The official yardstick for the row count is the data page figure. A difference against it is a finding and is reported in section 1 with the rows named.
- The other two numbers come from two different contestants, and their scopes are different. 6,301 is the number of attempts Dilip Teneti says he featurised in his discussion post (760108); 24 is the number of feature columns nailong says he expanded his rows into, in his public notebook log (`6310 attempts x 24 columns` - note that his count is the official 6,310). Neither is a file fact. If either appears in our documents as one, it is a stale note and has to be corrected.


## 1c. The drill attempt count of the Combine tracking file

The tracking file holds one row per 10 Hz tracking sample. The data page publishes a count of drill attempts, which is a different unit. Counting the attempts the same way the page does is what makes the published figure reproducible, and the other groupings are shown so the difference between the units is visible rather than assumed.

| definition | distinct groups |
| --- | --- |
| event_id + nfl_id + drill_name + attempt | 6,310 |
| nfl_id + drill_name + attempt | 6,301 |
| nfl_id + drill_name | 4,986 |
| nfl_id | 510 |

The official attempt count is **6,310**. Counting the distinct (event_id, nfl_id, drill_name, attempt) groups gives **6,310**, which matches the published figure.

## 1d. Hunt for the stale count

Where the non official count still appears in this project's documents, and whether any filter of the data reproduces it.

| document | line | what it says |
| --- | --- | --- |
| competitions/nfl-cut1-analysis-plan.md | 133 | - **Each number carries its owner, and we never merge them into one:** **6,310** is the official **attempt** count of `combine_tracking.csv` (Data page) — **not |
| competitions/nfl-cut1-analysis-plan.md | 153 | - **What "6,310" actually is, settled by counting.** The tracking file holds one row per 10 Hz tracking sample, so its row count is not the published figure. Th |
| competitions/nfl-cut1-analysis-plan.md | 249 | **D2 — Attempt.** An attempt is a distinct `(event_id, nfl_id, drill_name, attempt)` group of rows. This is the definition that reproduces the published 6,310 ( |
| competitions/nfl-cut1-analysis-plan.md | 546 | Their artifact is a public discussion post, *"My entry — what the acceleration curve doesn't add beyond the 40-yard dash"*, with **his own count of 6,301 featur |
| competitions/nfl-cut1-analysis-plan.md | 547 | **Overlap:** both of us work at attempt level — we over the file's 6,310 attempts, he over the 6,301 he featurised — and both may report nulls. Their null is ab |
| competitions/nfl-host-verbatim.md | 81 | > `I featurised all 6,301 tracked attempts across 510 prospects and tested four pre-declared hypotheses — playing time, success rate, availability, and explosiv |
| competitions/nfl-host-verbatim.md | 83 | - **口径提醒**：`6,301` 是**他自己的计数**（官方 Data 页为 6,310 attempts），引用时要说清是参与者的计数；四个假设的**名字**现在有逐字依据（playing time / success rate / availability / explosive-play rate），不是二 |
| competitions/nfl-bdb-2027-brief.md | 14 | | 同上但**去掉** `event_id` | 6,301 | — | 与 Teneti 的 6,301 同源；官方 6,310 多的那 9 个是跨 event 的 | |
| competitions/nfl-bdb-2027-brief.md | 160 | - **可用特征**：combine_tracking **6,310 attempts**（官方 Data 页数；此前本简报写的 6,301 为旧口径）× **原表 14 列**（我们提取后的特征表 24 列，与公开 notebook 日志 `event features: 6310 attempts x 24 co |
| competitions/nfl-bdb-2027-brief.md | 234 | | My entry — what the acceleration curve doesn't add beyond the 40-yard dash | https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/760108 | Di |
| nfl/plan/analysis_plan.md | 133 | - **Each number carries its owner, and we never merge them into one:** **6,310** is the official **attempt** count of `combine_tracking.csv` (Data page) — **not |
| nfl/plan/analysis_plan.md | 153 | - **What "6,310" actually is, settled by counting.** The tracking file holds one row per 10 Hz tracking sample, so its row count is not the published figure. Th |
| nfl/plan/analysis_plan.md | 249 | **D2 — Attempt.** An attempt is a distinct `(event_id, nfl_id, drill_name, attempt)` group of rows. This is the definition that reproduces the published 6,310 ( |
| nfl/plan/analysis_plan.md | 546 | Their artifact is a public discussion post, *"My entry — what the acceleration curve doesn't add beyond the 40-yard dash"*, with **his own count of 6,301 featur |
| nfl/plan/analysis_plan.md | 547 | **Overlap:** both of us work at attempt level — we over the file's 6,310 attempts, he over the 6,301 he featurised — and both may report nulls. Their null is ab |
| nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 45 | | 6,301 | Dilip Teneti's own count of the attempts he featurised, from his discussion post 760108 (`I featurised all 6,301 tracked attempts across 510 prospects |
| nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 48 | - The other two numbers come from two different contestants, and their scopes are different. 6,301 is the number of attempts Dilip Teneti says he featurised in  |
| nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 58 | | nfl_id + drill_name + attempt | 6,301 | |
| nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 70 | | _pipeline_dry_run/reports/dry_run_data_profile.md | 187 | | pre_snap_home_team_win_probability | float | 0.0% | 20000+ |  |  |  | 0.488722234964371, 0.9257163 |
| nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 92 | | distinct nfl_id + drill_name + attempt | 6,301 | +0 against the target | |
| nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_data_profile.md | 187 | | pre_snap_home_team_win_probability | float | 0.0% | 20000+ |  |  |  | 0.488722234964371, 0.925716301426291 | |
| nfl/reports/row_count_reconciliation.md | 45 | | 6,301 | Dilip Teneti's own count of the attempts he featurised, from his discussion post 760108 (`I featurised all 6,301 tracked attempts across 510 prospects |
| nfl/reports/row_count_reconciliation.md | 48 | - The other two numbers come from two different contestants, and their scopes are different. 6,301 is the number of attempts Dilip Teneti says he featurised in  |
| nfl/reports/row_count_reconciliation.md | 58 | | nfl_id + drill_name + attempt | 6,301 | |
| nfl/reports/row_count_reconciliation.md | 73 | | competitions/nfl-cut1-analysis-plan.md | 524 | Their artifact is a public discussion post, *"My entry — what the acceleration curve doesn't add beyond the 40- |
| nfl/reports/row_count_reconciliation.md | 74 | | competitions/nfl-cut1-analysis-plan.md | 525 | **Overlap:** both of us work at attempt level — we over the file's 6,310 attempts, he over the 6,301 he featuri |
| nfl/reports/row_count_reconciliation.md | 75 | | competitions/nfl-host-verbatim.md | 81 | > `I featurised all 6,301 tracked attempts across 510 prospects and tested four pre-declared hypotheses — playing tim |
| nfl/reports/row_count_reconciliation.md | 76 | | competitions/nfl-host-verbatim.md | 83 | - **口径提醒**：`6,301` 是**他自己的计数**（官方 Data 页为 6,310 attempts），引用时要说清是参与者的计数；四个假设的**名字**现在有逐字依据（playing time / success rat |
| nfl/reports/row_count_reconciliation.md | 77 | | competitions/nfl-bdb-2027-brief.md | 14 | | 同上但**去掉** `event_id` | 6,301 | — | 与 Teneti 的 6,301 同源；官方 6,310 多的那 9 个是跨 event 的 | | |
| nfl/reports/row_count_reconciliation.md | 78 | | competitions/nfl-bdb-2027-brief.md | 160 | - **可用特征**：combine_tracking **6,310 attempts**（官方 Data 页数；此前本简报写的 6,301 为旧口径）× **原表 14 列**（我们提取后的特征表 24 列，与公开 noteb |
| nfl/reports/row_count_reconciliation.md | 83 | | nfl/plan/analysis_plan.md | 524 | Their artifact is a public discussion post, *"My entry — what the acceleration curve doesn't add beyond the 40-yard dash"*,  |
| nfl/reports/row_count_reconciliation.md | 84 | | nfl/plan/analysis_plan.md | 525 | **Overlap:** both of us work at attempt level — we over the file's 6,310 attempts, he over the 6,301 he featurised — and bot |
| nfl/reports/row_count_reconciliation.md | 85 | | nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 45 | | 6,301 | Dilip Teneti's own count of the attempts he featurised, from  |
| nfl/reports/row_count_reconciliation.md | 86 | | nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 48 | - The other two numbers come from two different contestants, and their  |
| nfl/reports/row_count_reconciliation.md | 87 | | nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 58 | | nfl_id + drill_name + attempt | 6,301 | | |
| nfl/reports/row_count_reconciliation.md | 89 | | nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_row_count_reconciliation.md | 92 | | distinct nfl_id + drill_name + attempt | 6,301 | +0 against the targe |
| nfl/reports/row_count_reconciliation.md | 90 | | nfl/data/shuffled/_pipeline_dry_run/reports/dry_run_data_profile.md | 187 | | pre_snap_home_team_win_probability | float | 0.0% | 20000+ |  |  |  | 0.48872223 |
| nfl/reports/row_count_reconciliation.md | 91 | | nfl/reports/row_count_reconciliation.md | 45 | | 6,301 | Dilip Teneti's own count of the attempts he featurised, from his discussion post 760108 (`I featurise |
| nfl/reports/row_count_reconciliation.md | 92 | | nfl/reports/row_count_reconciliation.md | 48 | - The other two numbers come from two different contestants, and their scopes are different. 6,301 is the numbe |
| nfl/reports/row_count_reconciliation.md | 93 | | nfl/reports/row_count_reconciliation.md | 58 | | nfl_id + drill_name + attempt | 6,301 | | |
| nfl/reports/row_count_reconciliation.md | 95 | | nfl/reports/row_count_reconciliation.md | 73 | | competitions/nfl-cut1-analysis-plan.md | 484 | **Overlap:** both of us work at attempt level — we over the fi |
| nfl/reports/row_count_reconciliation.md | 96 | | nfl/reports/row_count_reconciliation.md | 74 | | competitions/nfl-host-verbatim.md | 81 | > `I featurised all 6,301 tracked attempts across 510 prospects and  |
| nfl/reports/row_count_reconciliation.md | 97 | | nfl/reports/row_count_reconciliation.md | 75 | | competitions/nfl-host-verbatim.md | 83 | - **口径提醒**：`6,301` 是**他自己的计数**（官方 Data 页为 6,310 attempts），引用时要说清是参与者 |
| nfl/reports/row_count_reconciliation.md | 98 | | nfl/reports/row_count_reconciliation.md | 76 | | competitions/nfl-bdb-2027-brief.md | 133 | - **可用特征**：combine_tracking **6,310 attempts**（官方 Data 页数；此前本简报写的  |
| nfl/reports/row_count_reconciliation.md | 99 | | nfl/reports/row_count_reconciliation.md | 78 | | nfl/reports/row_count_reconciliation.md | 43 | | 6,301 | Dilip Teneti's own count of the attempts he featuris |
| nfl/reports/row_count_reconciliation.md | 100 | | nfl/reports/row_count_reconciliation.md | 79 | | nfl/reports/row_count_reconciliation.md | 46 | - The other two numbers come from two different contestants, a |
| nfl/reports/row_count_reconciliation.md | 102 | | nfl/reports/row_count_reconciliation.md | 83 | | nfl/reports/row_count_reconciliation.md | 64 | | competitions/nfl-host-verbatim.md | 81 | > `I featurised all |
| nfl/reports/row_count_reconciliation.md | 103 | | nfl/reports/row_count_reconciliation.md | 84 | | nfl/reports/row_count_reconciliation.md | 65 | | competitions/nfl-host-verbatim.md | 83 | - **口径提醒**：`6,301`  |
| nfl/reports/row_count_reconciliation.md | 105 | | nfl/reports/row_count_reconciliation.md | 86 | | nfl/reports/row_count_reconciliation.md | 68 | | nfl/reports/row_count_reconciliation.md | 45 | | 6,301 | Dil |
| nfl/reports/row_count_reconciliation.md | 108 | | nfl/reports/row_count_reconciliation.md | 90 | | nfl/reports/row_count_reconciliation.md | 74 | | nfl/reports/row_count_reconciliation.md | 61 | | competition |
| nfl/reports/row_count_reconciliation.md | 109 | | nfl/reports/row_count_reconciliation.md | 92 | | nfl/reports/row_count_reconciliation.md | 76 | | nfl/reports/row_count_reconciliation.md | 64 | | nfl/reports |
| nfl/reports/row_count_reconciliation.md | 112 | | nfl/reports/row_count_reconciliation.md | 100 | | nfl/reports/row_count_reconciliation.md | 90 | | nfl/reports/row_count_reconciliation.md | 85 | | reports/da |
| nfl/reports/row_count_reconciliation.md | 115 | | nfl/reports/row_count_reconciliation.md | 104 | | nfl/reports/row_count_reconciliation.md | 94 | | reports/daily-2026-12-05.md | 25 | - **修掉三处归属错误**：6,301 是参赛 |
| nfl/reports/row_count_reconciliation.md | 117 | | nfl/reports/row_count_reconciliation.md | 106 | | nfl/reports/row_count_reconciliation.md | 96 | | reports/daily-2026-12-06.md | 48 | - `combine_tracking.csv` |
| nfl/reports/row_count_reconciliation.md | 118 | | nfl/reports/row_count_reconciliation.md | 107 | | nfl/reports/row_count_reconciliation.md | 97 | | reports/daily-2026-12-07.md | 47 | - `combine_tracking.csv` |
| nfl/reports/row_count_reconciliation.md | 119 | | nfl/reports/row_count_reconciliation.md | 108 | | nfl/reports/data_profile.md | 187 | | pre_snap_home_team_win_probability | float | 0.0% | 20000+ |  |  |  |  |
| nfl/reports/row_count_reconciliation.md | 120 | | nfl/reports/row_count_reconciliation.md | 109 | | reports/daily-2026-12-05.md | 25 | - **修掉三处归属错误**：6,301 是参赛者 Teneti 自己 featurise 的 attempt 数（不是文件行数，官方是 6,31 |
| nfl/reports/row_count_reconciliation.md | 121 | | nfl/reports/row_count_reconciliation.md | 110 | | reports/daily-2026-12-05.md | 57 | - `combine_tracking.csv` 官方口径：**6,310 attempts × 14 列**；"24 列"是我们提取后的特征列数 |
| nfl/reports/row_count_reconciliation.md | 122 | | nfl/reports/row_count_reconciliation.md | 111 | | reports/daily-2026-12-06.md | 48 | - `combine_tracking.csv`：**6,310 attempts × 14 列**；"24 列"是提取后的特征列数；"6,301 |
| nfl/reports/row_count_reconciliation.md | 123 | | nfl/reports/row_count_reconciliation.md | 112 | | reports/daily-2026-12-07.md | 47 | - `combine_tracking.csv`：**6,310 attempts × 14 列**；"24 列"是提取后的特征列数；"6,301 |
| nfl/reports/row_count_reconciliation.md | 124 | | nfl/reports/row_count_reconciliation.md | 134 | | distinct nfl_id + drill_name + attempt | 6,301 | +0 against the target | | |
| nfl/reports/row_count_reconciliation.md | 125 | | nfl/reports/data_profile.md | 187 | | pre_snap_home_team_win_probability | float | 0.0% | 20000+ |  |  |  | 0.488722234964371, 0.925716301426291 | | |
| nfl/reports/row_count_reconciliation.md | 126 | | reports/daily-2026-12-05.md | 25 | - **修掉三处归属错误**：6,301 是参赛者 Teneti 自己 featurise 的 attempt 数（不是文件行数，官方是 6,310）；24 是 nailong 展开后的特征列数；5.9/11.5/10.0 秒是提问者自报、5.5 |
| nfl/reports/row_count_reconciliation.md | 127 | | reports/daily-2026-12-05.md | 57 | - `combine_tracking.csv` 官方口径：**6,310 attempts × 14 列**；"24 列"是我们提取后的特征列数；"6,301"是 Teneti 的计数 —— **这三个数是三个不同主体的三个不同的数**。 | |
| nfl/reports/row_count_reconciliation.md | 128 | | reports/daily-2026-12-06.md | 48 | - `combine_tracking.csv`：**6,310 attempts × 14 列**；"24 列"是提取后的特征列数；"6,301"是 **Dilip Teneti 自己 featurise 的计数**——三个数、三个不同主体。  |
| nfl/reports/row_count_reconciliation.md | 129 | | reports/daily-2026-12-07.md | 47 | - `combine_tracking.csv`：**6,310 attempts × 14 列**；"24 列"是提取后的特征列数；"6,301"是 **Dilip Teneti 自己 featurise 的计数**——三个数、三个不同主体。  |
| nfl/reports/row_count_reconciliation.md | 151 | | distinct nfl_id + drill_name + attempt | 6,301 | +0 against the target | |
| nfl/reports/data_profile.md | 187 | | pre_snap_home_team_win_probability | float | 0.0% | 20000+ |  |  |  | 0.488722234964371, 0.925716301426291 | |
| reports/daily-2026-12-05.md | 25 | - **修掉三处归属错误**：6,301 是参赛者 Teneti 自己 featurise 的 attempt 数（不是文件行数，官方是 6,310）；24 是 nailong 展开后的特征列数；5.9/11.5/10.0 秒是提问者自报、5.5 秒是第三方自定阈值。以及一个会让我们**所有按届分组的脚本读空**的文件 |
| reports/daily-2026-12-05.md | 57 | - `combine_tracking.csv` 官方口径：**6,310 attempts × 14 列**；"24 列"是我们提取后的特征列数；"6,301"是 Teneti 的计数 —— **这三个数是三个不同主体的三个不同的数**。 |
| reports/daily-2026-12-06.md | 48 | - `combine_tracking.csv`：**6,310 attempts × 14 列**；"24 列"是提取后的特征列数；"6,301"是 **Dilip Teneti 自己 featurise 的计数**——三个数、三个不同主体。 |
| reports/daily-2026-12-07.md | 47 | - `combine_tracking.csv`：**6,310 attempts × 14 列**；"24 列"是提取后的特征列数；"6,301"是 **Dilip Teneti 自己 featurise 的计数**——三个数、三个不同主体。 |

**Could a filter of the data reproduce it?**

| filter or definition | rows | against the target |
| --- | --- | --- |
| every logical row | 463,189 | +456888 against the target |
| rows with a non empty draft_year | 463,189 | +456888 against the target |
| rows with a non empty event_id | 463,189 | +456888 against the target |
| rows with a non empty nfl_id | 463,189 | +456888 against the target |
| rows with a non empty entity_type | 463,189 | +456888 against the target |
| rows with a non empty time | 463,189 | +456888 against the target |
| rows with a non empty drill_type | 463,189 | +456888 against the target |
| rows with a non empty drill_name | 463,189 | +456888 against the target |
| rows with a non empty attempt | 463,189 | +456888 against the target |
| rows with a non empty x | 463,189 | +456888 against the target |
| rows with a non empty y | 463,189 | +456888 against the target |
| rows with a non empty s | 463,189 | +456888 against the target |
| rows with a non empty a | 463,189 | +456888 against the target |
| rows with a non empty dis | 463,189 | +456888 against the target |
| rows with a non empty dir | 463,189 | +456888 against the target |
| distinct event_id + nfl_id + drill_name + attempt | 6,310 | +9 against the target |
| distinct nfl_id + drill_name + attempt | 6,301 | +0 against the target |
| distinct nfl_id + drill_name | 4,986 | -1315 against the target |
| distinct nfl_id | 510 | -5791 against the target |

## 1e. Redirecting discussion links in the project documents

The short forms kaggle.com/general/<id> and kaggle.com/discussions/<id> both redirect. The canonical form is kaggle.com/competitions/<competition>/discussion/<id>.

| document | line | redirecting link |
| --- | --- | --- |
| competitions/nfl-host-verbatim.md | 820 | https://www.kaggle.com/general/613048 |
| competitions/nfl-host-verbatim.md | 1167 | https://www.kaggle.com/general/613048 |
| champions/nfl-writeup-playbook_v2-prep2026-12-05.md | 200 | https://www.kaggle.com/general/750719 |
| champions/nfl-writeup-playbook_v2-prep2026-12-05.md | 215 | https://www.kaggle.com/general/756623 |
| champions/nfl-writeup-playbook_v2-prep2026-12-05.md | 366 | https://www.kaggle.com/general/756623 |

**How to read this table.** This report is excluded from its own scan (it quotes the short forms in order to name them). The two remaining hits in `nfl-host-verbatim.md` are the redirect itself, quoted on purpose: that file records the short link the team was given and the canonical form beside it. The hits in `champions/nfl-writeup-playbook_v2-prep2026-12-05.md` are inside the frozen snapshot of the playbook taken before the rewrite, kept as the before-state for audit. **Every short link in the live project documents has been rewritten to the canonical form.**

## 2. Where a naive parse would lose rows

Rows whose value carries an embedded newline inside quotes. Every one of them is a row a newline count would miss.

- **player_play.csv** — -12822 row(s) would be lost; first affected logical rows: [6, 54, 58, 104, 182, 212, 236, 303, 312, 324]

## 3. Frame kinds in the Combine tracking file

The tracking file's rows split into PLAYER and BALL rows by the entity_type column. These counts are our own measurement; the data page publishes no frame count.

| frame kind | logical rows | published |
| --- | --- | --- |
| BALL | 32,095 | our own count |
| PLAYER | 431,094 | our own count |

## 4. Size references

| file | size on disk | published reference | reading |
| --- | --- | --- | --- |

## 5. Verdict

- **1 file(s) differ from the published figure.** The difference is in the table above, with the rows a naive parse would lose named in section 2. Nothing is published until this is resolved.
- The column count of every file is read from its own header, not assumed. Where the data page states a column count, the comparison is in the table above.
- The scripts count logical rows everywhere, so a quoted value can never change a published count.
