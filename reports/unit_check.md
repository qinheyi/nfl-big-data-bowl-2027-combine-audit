# Unit check — the `dis` column of the Combine tracking file

The competition data page does not declare the unit of `dis`. A participant measured it and reported on the forum (discussion 764565, 2026-12-03) that `dis` is in **metres** in `combine_tracking.csv` while `x` and `y` are in **yards**, and that the two tracking files therefore use different units for the same column name. The host did not reply to that thread, so the claim is a third-party measurement and not an official statement. This report tests it independently against the delivered file.

## 1. The test, and what it can and cannot settle

For every attempt, two quantities: the sum of the `dis` column over the attempt's frames, and the path length rebuilt from `x` and `y` as the sum of the per-frame `hypot(dx, dy)` over the same frames. If the two columns share a unit the ratio is 1. If `dis` is in metres and `x`/`y` are in yards the ratio is 1 / 1.0936 = **0.9144**.

Two things limit what this test can settle, and both are stated here rather than buried:

1. **The path rebuilt from `x`/`y` is not the athlete's true path.** It is the sum of the raw coordinate steps, and raw coordinate steps carry the tracking noise. The noise inflates every short step, and the drills with many direction changes have many short steps. The ratio therefore falls below 1 for reasons that have nothing to do with units.
2. **`dis` is not the raw per-frame coordinate step.** Reading the frames of a forty-yard dash directly: while the athlete is still accelerating, `dis` climbs and then **plateaus at about 0.035 per frame while the coordinate step keeps growing past 0.5**. A quantity that stops growing while the athlete keeps accelerating cannot be a per-frame or a cumulative distance in the athlete's frame. It is a smoothed displacement. So the ratio measures a smoothed quantity against a noisy one, and it is not a clean unit test.

What the test can settle is where the geometry is unambiguous: the straight-line drill, where the rebuilt path and the net displacement are the same thing and there are no direction changes to inflate the path.

## 2. The result

| drill type | attempts | median sum(dis) / path(x,y) | metres would be | same unit would be |
| --- | --- | --- | --- | --- |
| FORTY_YARD_DASH | 793 | 0.9114 | 0.9144 | 1.0000 |
| SHORT_SHUTTLE | 223 | 0.3797 | 0.9144 | 1.0000 |
| SKILL_DRILLS_DB | 1170 | 0.5765 | 0.9144 | 1.0000 |
| SKILL_DRILLS_DL | 1007 | 0.4539 | 0.9144 | 1.0000 |
| SKILL_DRILLS_LB | 37 | 0.5260 | 0.9144 | 1.0000 |
| SKILL_DRILLS_OL | 910 | 0.3894 | 0.9144 | 1.0000 |
| SKILL_DRILLS_TE | 438 | 0.6422 | 0.9144 | 1.0000 |
| SKILL_DRILLS_WR | 1529 | 0.6425 | 0.9144 | 1.0000 |
| THREE_CONE_DRILL | 203 | 0.3447 | 0.9144 | 1.0000 |

**All attempts: 6310.** The straight-line drill sits on the metres value; the direction-changing drills sit well below both candidates, which is what the inflated rebuilt path predicts and is not evidence about units either way.

**The forty-yard dash, where the test is clean.** The athlete runs in a straight line, so the path rebuilt from `x`/`y` is the net displacement and there is nothing to inflate it. Over 793 attempts the median ratio is **0.9114**, against **0.9144** for the metres reading and 1.0000 for the same-unit reading — a difference of 0.0030, which is 0.3% of the candidate. **Our own measurement of the delivered file reproduces the third-party claim for this drill.**

## 3. What we can say, and what we cannot

- **We can say, on our own measurement:** `dis` is **not** the raw per-frame coordinate step in this file. That is verifiable from the frames alone and it holds independently of any unit.
- **We can say for the straight-line drill:** the ratio between the summed `dis` and the rebuilt path matches the metres-to-yards conversion to within 0.0030. The third-party claim is **reproduced by us** on the geometry where the test is unambiguous.
- **We cannot say, and do not claim:** that `dis` is in metres for every drill. For the direction-changing drills the ratio is far below both candidates, and the rebuilt path is inflated by tracking noise at short steps. The unit of `dis` in those drills is **not settled by this test**.
- **We cannot say at all** that the host confirmed the unit: the thread has zero replies.

## 4. What it changes, and what it does not

- **Any path-length feature built from `dis` in this file must be checked against the same file's `x`/`y` before it is compared with a displacement taken from `x`/`y`,** and a path efficiency of net displacement over path length would exceed 1.0 — physically impossible — wherever the two are mixed.
- **The Layer A metric is not affected.** It is a duration, taken from the `time` column, and a duration has no unit to mix up. The three timed drills compare against the official stopwatch values, which are seconds.
- **The game-tracking files are not affected either.** Their `dis` is consistent with their own `x`/`y`.

## 5. `dir` at near-zero speed

The same participant reports that `dir` is noise at low speed: a stationary athlete produces angular velocities up to about 1,800 degrees per second in this file. The check reports the largest change of heading between two consecutive frames, which at 10 Hz is one tenth of the per-second rate.

- **Largest per-frame heading change anywhere: 180.0 degrees** (1800 degrees per second at 10 Hz), in drill type `SKILL_DRILLS_WR`.
- **Largest per-frame heading change while the athlete was moving slower than 1.0 yd/s: 180.0 degrees** (1800 degrees per second), in drill type `SKILL_DRILLS_WR`.

A heading change of that size between two frames 0.1 s apart is not a turn a human performed. Any angular feature must be masked below a speed floor, and the floor has to be stated.

## 6. Provenance

- The third-party claim: discussion 764565, papajams, posted 2026-12-03, **0 comments — the host did not confirm it**. Read verbatim in `competitions/nfl-new-threads-verbatim-2026-12-11.md`.
- The measurements in this report: our own, from the delivered `combine_tracking.csv`, by this script.
