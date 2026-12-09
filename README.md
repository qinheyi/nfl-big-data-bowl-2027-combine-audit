# NFL Big Data Bowl 2027 — a measurement audit of the Combine tracking battery

**Question.** The 2027 Big Data Bowl gives 10 Hz optical tracking of NFL Scouting Combine
drill attempts next to regular-season game tracking. Everyone who works with this data
will eventually ask which drills can be compared across the 2023, 2024 and 2025 drafts
and which cannot. This repository answers that question, and answers it in the only way
that can be checked: the thresholds, the drill list and the hypotheses were fixed and
hashed **before** the analysis was run.

**What is here.**

| path | what it is |
| --- | --- |
| `plan/analysis_plan.md` | the analysis plan: hypotheses, explicit nulls, methods, decision rules, the reserved clause, and the publishing rules |
| `plan/thresholds.json` | every threshold, rule and seed, machine-readable |
| `plan/hypotheses.json` | H1–H4 with their nulls, and the pre-declared objects of the game-side linkage |
| `plan/drills.lock.json` | the locked drill list, in a fixed order |
| `plan/environment.md` | the machine and interpreter the numbers were produced on |
| `plan/requirements.lock.txt` | the dependencies — there are none for the analysis |
| `plan/manifest.sha256` | one SHA-256 per file of the frozen set |
| `plan/manifest.json` | the same, plus the single manifest hash over the sorted list |
| `src/` | the code |
| `tests/` | the tests |
| `CHANGELOG.md` | every change, with the rule that decides whether it is allowed or a violation |

**The data is not here and must not be here.** The competition data is licensed
CC BY-NC 4.0 and the rules forbid redistributing it. Everything this repository
publishes is derived from the official CSVs; the code rebuilds every derived table
from them. To reproduce a number, download the competition yourself and run the code.

```bash
# 1. get the data (Kaggle CLI, credentials from your own Kaggle account)
kaggle competitions download -c nfl-big-data-bowl-2027 -p data/raw

# 2. the checks
sh src/run_all.sh

# 3. the Layer A estimates
python3 src/layer_a/run_layer_a.py

# 4. verify that this checkout is the frozen one
python3 src/11_freeze_hash.py --root . --check
```

**Dependencies: none.** The analysis imports only the Python standard library, on
Python 3.9. That is deliberate — a bootstrap interval that can move because a
dependency was upgraded is not a reproducible number. See `plan/environment.md`.

**How to check the freeze.** `plan/manifest.sha256` lists the SHA-256 of every file of
the frozen set, sorted by path, and `plan/manifest.json` carries one manifest hash over
that list. `python3 src/11_freeze_hash.py --root . --check` recomputes them and exits
non-zero on any difference. The writeup cites the commit hash and the date of the
freeze, so a reader can confirm that the code which produced the numbers is the code
that was frozen.

**One thing worth saying plainly.** A pre-registration is not a scoring credential.
Kaggle's own staff say so in public: forum posts about pre-registrations have no effect
on judging. What the freeze buys here is self-discipline — the thresholds were written
before the numbers existed, and the commit hash and date let anyone confirm that. Every
deviation is logged in `CHANGELOG.md` and reported in the writeup's appendix.

**Scope.** The analysis is a measurement audit. It deliberately does **not** estimate
the quantities that other public pre-registrations in this competition already claim —
attempt-to-attempt reliability, split-half reliability, a reliability ceiling, the
increment of tracking kinematics over the official stopwatch, a Combine-to-game
translation coefficient, the number of snaps needed for Combine-grade reliability, or
the draft-market response. The plan names who froze what, and why sharing an object
would make a diffable overlap. The reserved clause is quoted in full in the plan.

**Licence.** MIT for the code in this repository. The competition data is not ours to
licence and is not included.
