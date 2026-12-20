# Freeze of the published run (rev. 4 final)

| item | value |
| --- | --- |
| **freeze timestamp (UTC)** | `2026-12-20T17:53:53Z` |
| **freeze timestamp (local)** | `2026-12-21 01:53:53 CST` |
| **manifest hash (SHA-256)** | `246e06034fd29b0a0f0ef7484945798d9f911f82e8e56a860526ce572ed302ca` |
| **files in the run output set** | 10 |
| **the commit this freeze sits on** | `76af85e` |

This is the **second** hash set of the project. The first one is the
pre-registration: `plan/manifest.sha256`, manifest hash
`b22ad1da28e0dc14b09baf15923a4baa34ca4c174672679f8e10bd36e5ff8d3f`, frozen at `2026-12-20T12:02:14Z` and committed as `76af85e`.

The plan (section 10, Step 4) asks for both: the method is fixed and published
before a single statistic is computed on a real athlete identity, and the
output of the run is then frozen again with its own timestamp, its own manifest
hash and its own commit. **Both commit hashes and both dates are cited in the
writeup.**

The run output set is:

* `reports/artifacts/artifact_01_verdict_table.md`
* `reports/artifacts/artifact_02_coverage_heatmap.svg`
* `reports/artifacts/artifact_03_duration_distributions.svg`
* `reports/artifacts/artifact_04_class_mean_shift_forest.svg`
* `reports/artifacts/artifact_05_rank_agreement_matrix.svg`
* `reports/artifacts/artifact_06_h2_consequence.svg`
* `reports/artifacts/artifact_07_green_drill_ranking.svg`
* `reports/artifacts/artifact_08_protocol_checklist.md`
* `reports/artifacts/layer_a_cells.csv`
* `reports/artifacts/layer_a_comparability.md`

It holds aggregate statistics only -- the eight artifacts of plan section 6,
the comparability report and the machine readable cell file. The player level
derived records stay out of the repository: the competition data is CC BY-NC
4.0 and the rules forbid redistributing it.

The manifest is verified by:

```bash
python3 scripts/freeze_run.py --dry-run
```

Like `plan/FREEZE.md`, this file is written **after** the manifest is verified
and is deliberately not part of any hashed set, so that recording the freeze
cannot invalidate the manifest it records.
