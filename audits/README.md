# The audit of the Layer A verdict engine

| file | what it is |
| --- | --- |
| `verdict_audit.md` | the audit report: the rule table, the coverage, the defects, the judgment on the null report, and what rev. 4 changed |
| `verdict_cases.md` | the case table: every rule, its oracle and its shortcut, with the inputs, the expectation and the result in both states |
| `verdict_cases.py` | the harness; run it to reproduce every result |
| `realcase.py` | builds the integration file sets out of the real files of `nfl/data/raw/` |
| `compare_runs.py` | the verdict comparison between two runs of the pipeline |
| `_real_attempts.json`, `_realrun/`, `_realrun_fixed/` | derived from the competition data (CC BY-NC 4.0); local only, see `.gitignore` |

```bash
python3 audits/verdict_cases.py            # all 50 cases
python3 audits/verdict_cases.py --unit     # the rules driven directly
python3 audits/verdict_cases.py --list     # the table, no run
python3 audits/compare_runs.py audits/_realrun audits/_realrun_fixed
```

The two states: against the engine as first frozen (`1d3b573`, manifest
`5f795cfa…ef4d7e1`) the harness reports **45 of 50 passing**; after the
conformance fixes it reports **50 of 50**. The fixes are logged in
`nfl/CHANGELOG.md`. The freeze the audit ran against is named above; the
current freeze is the one named in `plan/FREEZE.md`.

`plan/thresholds.json` and `plan/analysis_plan.md` were not edited by the
audit or by the fixes: the code was brought to the frozen text, not the other
way round.
