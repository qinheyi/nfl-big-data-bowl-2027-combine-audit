# Artifact 1 — comparability verdict table (drill x year)

One row per drill; the columns that carry a year carry the three draft years in the order 2023 / 2024 / 2025. The counts, the coverage and the duration distribution are the numbers of the drill's cells, the three invariance statistics are the worst value over the position classes and the year pairs, and the verdict is the more severe of the three levels (red beats yellow beats green; one red year makes the drill red).

* **Cohort**: every athlete of the Combine tracking file of the three drafts (510 athletes, 6310 attempts, 56 drills). The game side is not part of this table.
* **Units**: coverage is the share of the eligible athletes of the year who did the drill; the durations are attempt durations in seconds on the player only basis (the span of the tracking frames of the attempt); the class mean shift is in pooled standard deviations of the athlete level metric; the detection floor is the smallest class mean shift the test can detect at 80% power at the sample sizes of the cell.
* **Rules** (plan section 5.2): `protocol` no written protocol of the host, `a` coverage of a year below 80% (yellow) or 50% (red) of the median of the other two years, `b` the duration distribution of a year cut at the top, `c` / `shift` / `variance` / `rank` the three inferential rules with the Holm-Bonferroni correction, `attempts` more than 40% of the athletes of a year with a single attempt, `d` one of the two drills the host named as not repetition-consistent.

| drill | verdict | rules fired | n_attempts | n_athletes | n_positions | attempts/athlete | coverage 2023/2024/2025 | duration median 2023/2024/2025 (s) | duration IQR 2023/2024/2025 (s) | class mean shift (SD) | log variance ratio | rank separation r | detection floor (SD) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | RED | protocol, b, shift, variance, rank, attempts | 124 | 122 | 1 | 1.0163934426229508 | 100% / 100% / 100% | 7.00 / 6.20 / 6.50 | 0.65 / 1.20 / 0.47 | -0.805 | -1.780 | -0.583 | n/a |
| BACK_PEDAL_AND_REACT | RED | protocol, a, b, attempts | 62 | 59 | 1 | 1.0508474576271187 | 65% / 46% / 41% | 10.85 / 10.55 / 9.95 | 0.68 / 0.57 / 0.88 | -0.901 | 0.268 | -0.539 | n/a |
| BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | RED | d, b, shift, variance, rank | 241 | 122 | 1 | 1.9754098360655739 | 100% / 100% / 100% | 11.50 / 5.90 / 10.00 | 1.20 / 0.50 / 1.00 | 9.616 | -3.284 | -1.000 | n/a |
| BLOCK_EXPLOSION | RED | protocol, a, b, attempts | 40 | 39 | 1 | 1.0256410256410255 | 75% / 100% / 100% | 7.25 / 5.80 / 4.60 | 2.12 / 2.30 / 0.80 | -0.840 | -1.396 | -0.398 | n/a |
| BODY_CONTROL_DRILL | RED | protocol, b, shift, variance, rank, attempts | 113 | 111 | 1 | 1.018018018018018 | 89% / 97% / 95% | 5.10 / 6.25 / 5.50 | 0.38 / 0.93 / 0.45 | -1.407 | -2.790 | 0.762 | n/a |
| BOX_DRILL | YELLOW | protocol, rank, attempts | 125 | 122 | 1 | 1.0245901639344261 | 100% / 100% / 100% | 7.10 / 7.50 / 7.55 | 0.40 / 0.65 / 0.40 | 0.417 | -2.078 | 0.647 | n/a |
| CIRCUS_ROUTE_LEFT | RED | protocol, a, attempts | 43 | 37 | 1 | 1.162162162162162 | 0% / 0% / 100% | n/a / n/a / 5.50 | n/a / n/a / 0.70 | n/a | n/a | n/a | n/a |
| COMEBACK_ROUTE_RIGHT | RED | protocol, b, shift, variance, rank, attempts | 110 | 98 | 1 | 1.1224489795918366 | 92% / 90% / 92% | 5.20 / 5.00 / 6.90 | 0.40 / 0.40 / 0.85 | 2.288 | 2.936 | 0.941 | n/a |
| CORNER_ROUTE | RED | protocol, a, b, shift, rank, attempts | 61 | 30 | 1 | 2.033333333333333 | 8% / 100% / 94% | 6.50 / 7.30 / 6.35 | 0.00 / 0.50 / 0.60 | -2.255 | -0.762 | -0.909 | n/a |
| CURL_ROUTE_RIGHT | RED | protocol, b, shift, variance, rank, attempts | 110 | 103 | 1 | 1.0679611650485437 | 95% / 97% / 97% | 5.30 / 6.10 / 5.30 | 0.75 / 0.40 / 0.42 | -1.760 | -1.146 | -0.838 | n/a |
| DAGGER_ROUTE_LEFT | RED | protocol, b, attempts | 115 | 107 | 1 | 1.074766355140187 | 100% / 100% / 100% | 6.40 / 6.20 / 6.20 | 0.45 / 0.40 / 0.53 | -0.369 | -2.085 | -0.245 | n/a |
| END_ZONE_FADE_RIGHT | RED | protocol, a, b, attempts | 35 | 28 | 1 | 1.25 | 0% / 100% / 88% | n/a / 3.95 / 4.20 | n/a / 0.33 / 0.60 | 0.262 | -0.417 | 0.277 | n/a |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | YELLOW | protocol, shift, rank, attempts | 120 | 120 | 1 | 1.0 | 97% / 100% / 100% | 15.75 / 16.00 / 12.10 | 1.48 / 2.25 / 1.82 | -2.609 | -0.240 | -0.930 | n/a |
| FLAT_ROUTE_LEFT | RED | protocol, b, rank, attempts | 42 | 42 | 1 | 1.0 | 100% / 100% / 100% | 5.00 / 5.60 / 4.80 | 0.23 / 0.70 / 0.30 | -1.721 | 2.829 | 0.981 | n/a |
| FORTY_YARD_DASH | RED | c, rank | 793 | 418 | 5 | 1.8971291866028708 | 86% / 83% / 77% | 5.00 / 5.00 / 5.10 | 0.47 / 0.40 / 0.40 | 1.871 | -1.637 | 0.812 | n/a |
| FOUR_BAG_AGILITY_DRILL | YELLOW | protocol, shift, rank, attempts | 112 | 112 | 1 | 1.0 | 89% / 95% / 100% | 10.80 / 11.00 / 9.30 | 0.80 / 1.75 / 0.65 | -2.291 | -1.826 | -0.898 | n/a |
| FOUR_BAG_SHUFFLE_DRILL | RED | protocol, a, attempts | 3 | 3 | 1 | 1.0 | 8% / 0% / 0% | 12.30 / n/a / n/a | 0.75 / n/a / n/a | n/a | n/a | n/a | n/a |
| FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | YELLOW | protocol, shift, rank, attempts | 112 | 112 | 1 | 1.0 | 86% / 97% / 100% | 11.65 / 13.10 / 9.60 | 1.15 / 1.10 / 0.82 | -5.049 | -1.885 | -1.000 | n/a |
| GAUNTLET_DRILL | RED | protocol, c, variance, rank, attempts | 404 | 267 | 3 | 1.5131086142322097 | 99% / 98% / 99% | 8.70 / 9.30 / 9.55 | 0.60 / 1.20 / 1.60 | 5.897 | 1.689 | 1.000 | n/a |
| GO_ROUTE_RIGHT | RED | protocol, b, attempts | 105 | 98 | 1 | 1.0714285714285714 | 90% / 94% / 92% | 7.20 / 6.90 / 7.10 | 0.50 / 0.38 / 0.47 | -0.631 | 0.630 | -0.461 | n/a |
| HOOK_ROUTE_RIGHT | RED | protocol, b, rank, attempts | 45 | 41 | 1 | 1.0975609756097562 | 92% / 100% / 100% | 5.95 / 6.60 / 6.30 | 0.70 / 0.60 / 0.35 | 1.622 | -1.103 | 0.776 | n/a |
| IN_ROUTE_LEFT | RED | protocol, b, shift, rank, attempts | 43 | 40 | 1 | 1.075 | 83% / 100% / 100% | 6.10 / 6.65 / 6.00 | 0.40 / 0.30 / 0.30 | -1.574 | 1.320 | -0.919 | n/a |
| LINE | RED | protocol, a, attempts | 50 | 33 | 1 | 1.5151515151515151 | 94% / 0% / 0% | 7.00 / n/a / n/a | 0.20 / n/a / n/a | n/a | n/a | n/a | n/a |
| LINE_DRILL | RED | protocol, a | 167 | 85 | 1 | 1.964705882352941 | 0% / 96% / 100% | n/a / 6.90 / 6.60 | n/a / 1.60 / 1.62 | 0.170 | 1.672 | -0.037 | n/a |
| OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | RED | protocol, a, b, rank, attempts | 98 | 98 | 1 | 1.0 | 100% / 50% / 100% | 4.60 / 3.80 / 4.20 | 0.40 / 0.40 / 0.20 | -1.082 | -3.218 | -0.833 | n/a |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | RED | protocol, b, shift, rank, attempts | 119 | 119 | 1 | 1.0 | 95% / 100% / 100% | 3.90 / 3.30 / 3.85 | 0.60 / 0.60 / 0.30 | 1.167 | -3.788 | 0.799 | n/a |
| OL_PULL_DRILL_LONG_PULL_RIGHT | YELLOW | protocol, a, shift, rank, attempts | 93 | 93 | 1 | 1.0 | 86% / 50% / 100% | 5.30 / 4.90 / 4.70 | 0.42 / 0.45 / 0.30 | -1.126 | 1.100 | -0.634 | n/a |
| OVER_SHOULDER_ADJUST | YELLOW | protocol, a, shift, rank, attempts | 135 | 130 | 2 | 1.0384615384615385 | 73% / 95% / 94% | 6.10 / 6.40 / 6.50 | 0.65 / 0.45 / 0.80 | 1.234 | 2.481 | -0.801 | n/a |
| OVER_THE_SHOULDER_ADJUST | RED | protocol, a, b, attempts | 12 | 12 | 1 | 1.0 | 100% / 0% / 0% | 6.15 / n/a / n/a | 0.55 / n/a / n/a | n/a | n/a | n/a | n/a |
| PASS_PRO-MIRROR_DRILL | RED | protocol, a, rank, attempts | 84 | 84 | 1 | 1.0 | 0% / 100% / 100% | n/a / 8.60 / 7.95 | n/a / 1.20 / 0.82 | -0.692 | -1.138 | -0.453 | n/a |
| PASS_PRO_MIRROR_DRILL | RED | protocol, a, attempts | 37 | 37 | 1 | 1.0 | 100% / 0% / 0% | 8.80 / n/a / n/a | 1.60 / n/a / n/a | n/a | n/a | n/a | n/a |
| PASS_RUSH_DRILL | YELLOW | protocol, rank | 225 | 118 | 1 | 1.9067796610169492 | 100% / 100% / 100% | 4.10 / 4.40 / 4.60 | 0.30 / 0.30 / 0.50 | 0.443 | -2.447 | 0.608 | n/a |
| PASS_RUSH_DROP | RED | protocol, d, rank | 239 | 120 | 1 | 1.9916666666666667 | 97% / 100% / 100% | 4.50 / 4.30 / 4.20 | 0.40 / 0.30 / 0.40 | -0.405 | 0.640 | -0.450 | n/a |
| POST_CORNER_ROUTE_LEFT | RED | protocol, a, attempts | 80 | 70 | 1 | 1.1428571428571428 | 100% / 100% / 0% | 5.20 / 5.20 / n/a | 0.40 / 0.60 / n/a | 0.207 | 0.629 | 0.074 | n/a |
| POST_CORNER_ROUTE_RIGHT | RED | protocol, b, shift, variance, rank, attempts | 111 | 96 | 1 | 1.15625 | 92% / 94% / 84% | 6.40 / 7.60 / 7.00 | 0.40 / 0.80 / 0.53 | 2.163 | -1.362 | 0.876 | n/a |
| RED_ZONE_FADE_RIGHT | RED | protocol, b, shift, variance, rank, attempts | 112 | 98 | 1 | 1.1428571428571428 | 92% / 94% / 89% | 4.40 / 4.35 / 4.10 | 0.55 / 0.62 / 0.40 | -0.819 | -2.403 | -0.582 | n/a |
| RUN_AND_CLUB_DRILL | YELLOW | protocol, shift, rank, attempts | 113 | 112 | 1 | 1.0089285714285714 | 89% / 97% / 98% | 6.70 / 6.75 / 7.50 | 0.50 / 0.55 / 0.60 | 1.878 | -0.513 | 0.887 | n/a |
| RUN_THE_HOOP_DRILL | YELLOW | protocol, attempts | 119 | 109 | 1 | 1.091743119266055 | 86% / 95% / 95% | 7.40 / 7.35 / 7.60 | 0.42 / 0.42 / 0.70 | 0.530 | 0.479 | 0.273 | n/a |
| SCREEN_DRILL | RED | protocol, b, shift, rank, attempts | 120 | 119 | 1 | 1.0084033613445378 | 95% / 100% / 100% | 7.10 / 6.60 / 6.30 | 0.70 / 1.25 / 0.68 | -0.966 | 0.535 | -0.520 | n/a |
| SHORT_SHUTTLE | YELLOW | shift, variance, attempts | 223 | 170 | 5 | 1.311764705882353 | 29% / 34% / 36% | 4.90 / 5.20 / 5.00 | 0.40 / 0.45 / 0.60 | -0.872 | 3.790 | -0.324 | n/a |
| SHORT_ZONE_BREAKS | RED | protocol, a, shift, rank | 119 | 40 | 1 | 2.975 | 62% / 46% / 0% | 8.10 / 6.00 / n/a | 2.08 / 2.50 / n/a | -2.299 | -1.734 | -0.995 | n/a |
| SHORT_ZONE_BREAK_FLAT_WHEEL | RED | protocol, a, b, attempts | 20 | 20 | 1 | 1.0 | 0% / 0% / 45% | n/a / n/a / 11.40 | n/a / n/a / 1.93 | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_FORWARD | RED | protocol, a, b, attempts | 20 | 20 | 1 | 1.0 | 0% / 0% / 45% | n/a / n/a / 5.75 | n/a / n/a / 1.15 | n/a | n/a | n/a | n/a |
| SHORT_ZONE_BREAK_INSIDE | RED | protocol, a, b, attempts | 18 | 18 | 1 | 1.0 | 0% / 0% / 41% | n/a / n/a / 7.80 | n/a / n/a / 1.57 | n/a | n/a | n/a | n/a |
| SHUFFLE_SPRINT_AND_COD_DRILL | RED | protocol, a, attempts | 4 | 4 | 1 | 1.0 | 11% / 0% / 0% | 9.60 / n/a / n/a | 0.55 / n/a / n/a | n/a | n/a | n/a | n/a |
| SLANT_ROUTE_LEFT | RED | protocol, b, shift, rank, attempts | 110 | 107 | 1 | 1.02803738317757 | 100% / 100% / 100% | 4.50 / 4.20 / 2.70 | 0.30 / 0.20 / 0.20 | -7.593 | -0.462 | -1.000 | n/a |
| SLOT_SAIL_ROUTE_RIGHT | YELLOW | protocol, shift, rank, attempts | 106 | 98 | 1 | 1.0816326530612246 | 85% / 97% / 95% | 7.30 / 6.50 / 6.70 | 0.40 / 0.70 / 0.60 | -1.082 | 1.723 | -0.768 | n/a |
| SLOT_STRIKE_ROUTE_LEFT | YELLOW | protocol, shift, rank, attempts | 102 | 101 | 1 | 1.00990099009901 | 95% / 90% / 97% | 6.20 / 5.90 / 6.10 | 0.40 / 0.40 / 0.30 | 0.748 | -3.014 | -0.557 | n/a |
| SPEED_OUT_LEFT | RED | protocol, a, attempts | 37 | 31 | 1 | 1.1935483870967742 | 0% / 100% / 0% | n/a / 4.40 / n/a | n/a / 0.40 / n/a | n/a | n/a | n/a | n/a |
| SPEED_OUT_ROUTE_LEFT | RED | protocol, a, b, shift, variance, rank, attempts | 87 | 76 | 1 | 1.144736842105263 | 100% / 0% / 100% | 3.90 / n/a / 4.60 | 0.30 / n/a / 0.60 | 1.745 | 2.276 | 0.942 | n/a |
| TERYL_AUSTIN_DRILL_1 | RED | protocol, a, b, shift, rank, attempts | 103 | 101 | 1 | 1.0198019801980198 | 49% / 94% / 100% | 8.10 / 6.80 / 7.60 | 0.57 / 0.65 / 0.65 | -2.454 | 0.124 | -0.927 | n/a |
| TERYL_AUSTIN_DRILL_2 | YELLOW | protocol, shift, rank, attempts | 113 | 111 | 1 | 1.018018018018018 | 94% / 92% / 86% | 8.00 / 8.60 / 7.85 | 0.60 / 0.60 / 0.93 | -1.230 | 1.375 | -0.696 | n/a |
| THREE_CONE_DRILL | YELLOW | attempts | 203 | 160 | 5 | 1.26875 | 28% / 34% / 32% | 7.80 / 7.80 / 7.80 | 0.50 / 0.60 / 0.70 | -0.354 | 3.850 | -0.131 | n/a |
| WAVE_DRILL | RED | protocol, a, attempts | 4 | 4 | 1 | 1.0 | 11% / 0% / 0% | 11.75 / n/a / n/a | 0.42 / n/a / n/a | n/a | n/a | n/a | n/a |
| WHEEL_ROUTE_LEFT | RED | protocol, b, shift, rank, attempts | 45 | 40 | 1 | 1.125 | 92% / 100% / 94% | 5.65 / 6.00 / 4.90 | 0.17 / 0.15 / 0.23 | -5.822 | 2.033 | -1.000 | n/a |
| W_DRILL | YELLOW | protocol, rank, attempts | 124 | 121 | 1 | 1.024793388429752 | 100% / 98% / 100% | 7.60 / 8.10 / 8.10 | 0.55 / 0.60 / 0.70 | 0.255 | -2.143 | 0.492 | n/a |

*Generated from the machine readable output of the Layer A estimator (`layer_a_cells.csv`), seed 20261210, 2000 bootstrap resamples. The numbers of this table are recomputed by the published run; this file is the stand-in of that run.*
