# NFL BDB 2027 Writeup — framing draft (2026-12-13)

**Status.** The framing is settled; the numbers are not. The final figures come from the
first published run (12-21 → 12-22, after the freeze is public), and every number below
marked `[FINAL]` is a placeholder for that run. The framing, the artifact list, the
disclosure and the figure order are fixed now, because they are what the whole submission
hangs on and because they follow from rules that were frozen before any statistic existed.

---

## 1. The one-sentence claim

> **Across the 2023, 2024 and 2025 drafts, the Combine tracking battery is not comparable
> for cross-draft ranking — and we can say, drill by drill, which ones fail, for which of
> four enumerated reasons, and what a team would have to change to make them comparable.**

Not "the drills are comparable". Not "the drills differ". **A decision artifact**: which
Combine metrics a scouting organisation can still trust when it ranks this year's class
against last year's, and what to demand of the Combine operator.

## 2. Why this is a finding and not a null

The host's own framing gives the licence: *"a well-executed null finding is as valuable as
a breakthrough."* But "null" in that sentence means **no drill fired the rules** — and here
drills did fire. What we have is stronger than a null and weaker than a discovery:

| | what a reader gets |
| --- | --- |
| a plain null | "nothing to report" |
| **what we have** | a per-drill verdict, the enumerated reason, and a protocol that would fix it |
| a discovery | a new predictor of NFL performance |

The middle row is the one a football club can act on this week. The judge quote from the
Meta Kaggle first prize is the target: *"useful suggestions… compelling… end-to-end analysis
and proof of concept."* The verdict table **is** the useful suggestion; the audit that
produced it is the proof of concept.

## 3. The four reasons a drill fails, and why the enumeration is the contribution

The verdict rules fire for four distinct reasons, and they need different fixes. A writeup
that reported "37 of 56 drills are flagged" would be useless. One that reports **which
reason, for which drill, and what changes it** is the artifact a club can use.

| reason | how many | what it means | the fix a team would ask for |
| --- | --- | --- | --- |
| **no published protocol** | 52 of 56 | the host documents only a handful of drills; our window rule is ours, not theirs | publish the measurement protocol per drill, or publish the window definition we used |
| **single-attempt athletes** | most cells | most athletes have one recorded attempt per drill, so within-athlete variability is unmeasured | release more attempts per athlete, or release the attempt count |
| **coverage drop across drafts** | some | fewer released attempts in one year, and the release is a selection (attempts with poor tracking are excluded), so this can be protocol **or** tracking quality | release the tracking-quality filter, so the two readings separate |
| **the host's own two non-repeatable drills** | 2 | `back pedal and transition 45 reaction` and `pass rush drop` are not the same task on the second repetition | treat them as distinct tasks in any longitudinal use |

The fourth reason is the host's, quoted. The third carries an explicit alternative reading,
because the released files cannot separate it from the second. **Stating the alternative is
part of the finding**, not a hedge.

## 4. The eight artifacts, in the order the judge will read them

| # | artifact | what it must show | why it is here |
| --- | --- | --- | --- |
| 1 | **The comparability table** (per drill × year) | counts, coverage, duration distribution, and the verdict | the deliverable; a reader can act on a row without reading prose |
| 2 | **Drill coverage heat map** (drill × draft year) | where the released attempts thin out | the coverage finding at a glance |
| 3 | **Duration distribution overlay** (2023 / 2024 / 2025) | whether a year's durations are cut at the top | the truncation finding, and the host's 2024 back-pedal episode in the same visual grammar |
| 4 | **Class-mean shift forest plot** (SD units) | which drills moved, how much, and whether the interval excludes zero | the invariance evidence |
| 5 | **Cross-year rank-agreement matrix** | where two drafts rank athletes alike | the rank-separation finding, and its honest limit: it is driven by significance, not effect size |
| 6 | **The four reasons, one small multiple each** | the enumeration | the contribution |
| 7 | **The standardised protocol checklist** | what to demand, per drill, to make it comparable | the actionable output |
| 8 | **The audit of our own instrument** | oracle, no-op and shortcut for every rule; the two runs compared cell by cell | why the verdicts should be believed at all |

Artifact 8 is the one no competitor has and it is the reason the first seven are worth
reading. The point of the pre-registration was that the rules could not have been chosen
after seeing the answer — and the audit shows the instrument itself was tested before the
answer was published.

## 5. The disclosure section, written as a strength

The writeup carries a short section — **"What we froze, and what we found afterwards"** —
with the four freezes, their timestamps and their manifest hashes, the six engine
defects the audit found, and the one deviation (the frozen estimator was run on real
identities before the freeze was published).

The honest framing of the deviation is the framing that is true: **the thresholds and the
rules were fixed in the first freeze, before any statistic existed; the engine was then
audited, found to deviate from that frozen plan in six ways, and was corrected and
re-frozen before the first published run; no threshold changed, and a cell-by-cell
comparison of the two runs found 4,536 statistic values identical and 0 different.** A
reviewer who checks the commit history can verify every sentence of that paragraph.

## 6. What still has to happen, in order

1. **Publish the freeze** (both repositories public) — the first real-identity run is
   gated on this.
2. **12-21 → 12-22: the first published run.** Fill every `[FINAL]` below from it.
3. **The detection floor** (§5.3) — the minimum detectable shift at 80% power, from the
   observed per-cell variances. If it exceeds 0.30 SD for most cells, the writeup says
   the rules are "not powered to detect shifts smaller than X".
4. **Layer A′** (the game-side linkage, §2.4) — A′-2 for every green drill. **On the
   current verdicts there are no green drills**, so A′-2 has no drill to run on; the writeup
   must say so rather than silently drop it. A′-1 (the rank-inversion cost of a flagged
   drill) is the part that still runs. **This is the single biggest open item in the
   writeup** and it needs a decision from Eason: if no drill is green, does the submission
   still satisfy Gate 1's "explicitly links Combine sensor tracking data to regular-season
   NFL game performance"? Our own question to the host asks exactly that, and the answer
   has not come.
5. **The eight artifacts** rendered, with the writeup body under 2,000 words and the
   per-cell tables, the exclusion log and the host quotes in the appendix (which does not
   count).

## 7. The open question that could change the shape of the submission

With no green drill, Layer A′ cannot produce an A′-2 association, and the submission's
explicit Combine-to-regular-season linkage rests on A′-1 alone. Two ways forward, both
legitimate, and the choice is Eason's:

- **A.** Report A′ as what it is — the cost of the comparability flag, computed on the
  497 with on-field plays — and make the linkage explicit and narrow. Risk: a judge may
  read Gate 1 as unsatisfied.
- **B.** Report the linkage for the four drills that do have a published protocol
  (`forty-yard dash`, `three-cone drill`, `short shuttle`, `back-pedal and transition`),
  flagging each with its own verdict, so the linkage is demonstrated on the drills whose
  measurement is defined by the host. Risk: the four are exactly the ones with the
  strongest caveats, so the linkage is reported with its caveats attached.

**B is the stronger submission**, and it is what the frozen rules actually point to: the
host published a protocol for four drills, and those are the only ones where our window
rule is not our own invention. The writeup says so, and the §9.8e boundary section
already shows we are not claiming a novelty we do not have.

---

### `[FINAL]` placeholders

Every number below is filled from the first published run. Nothing here is written before
that run, and no number from the audit run is quoted as a result.

| placeholder | value | source |
| --- | --- | --- |
| red / yellow / green drill counts | `[FINAL]` | the published run's per-drill verdicts |
| drills with a published protocol | 4 | frozen lock file, `plan/drills.lock.json` |
| drills failing on the protocol rule | `[FINAL]` | published run |
| attempts / athletes in the cohort | 6,310 / 510 | measured, frozen plan §3.1 |
| athletes with on-field plays | 497 | host 747108 + measured `player_play` coverage |
| athletes with no on-field play | 13 | named in the plan §3 |
| minimum detectable shift at 80% power | `[FINAL]` | §5.3 |
| statistic values identical between the two engine versions | 4,536 of 4,536 | the audit's cell-by-cell comparison |

---

## 8. Added 2026-12-14 — two things the writeup must now carry

### 8.1 A gate risk we had not seen: does Gate 1 require a *play outcome*?

On 2026-12-14 the discussion thread we already relied on (**760644**) was re-read in full. It
has **three** replies, not the two our archive recorded. The one we had missed is a question
from another participant:

> *…does that in-game movement count as "regular-season NFL game performance" for Gate 1? Or
> does Gate 1 also require a play outcome such as separation, pressure, or EPA?*
> — Yi Yu, 760644 (verbatim, `competitions/nfl-new-threads-verbatim-2026-12-14.md` §2.3)

Tom Bliss answered the first half twice — `Yes -- that would qualify as a performance
outcome.` and `Using in game movement such as speed or acceleration is fine to use as an
outcome metric.` — but **the second half, "does Gate 1 also require a play outcome", has no
answer.** Our Layer A′ outcome metric is exactly *in-game movement* (regular-season in-game
top speed), so this is not somebody else's problem: a judge who reads Gate 1 as requiring
separation / pressure / EPA could hold that our explicit linkage does not satisfy the gate.

**What this changes.** It does not change route B — route B is still the stronger submission
— but it changes what route B has to *say*. The writeup must:

1. quote the host twice, verbatim, so the reader sees the metric was blessed;
2. state plainly that the host has **not** said whether a play-level outcome is additionally
   required, and that we therefore chose the outcome metric the host blessed and named the
   unresolved question in Limitations;
3. say that our linkage is a **measurement** linkage — the same kinematic quantity on the
   10 Hz scale, in the Combine and on the field — not a claim that Combine predicts outcome.

**What this changes about the host question.** The two-question draft needs a third question
or a widened first question: "if the linkage is explicit but the association is not
significant — **and** if the outcome is an in-game movement measure rather than a play
outcome — does Gate 1 still hold?" Both halves are unanswered; both are generic; both bear
directly on our submission's shape. The draft now carries the third question as an optional
block (`competitions/nfl-host-question-draft.md` §3B) with a recommendation.

### 8.2 A quote that belongs in the method section, not only in the internal notes

> `…however the judges are primarily focused on submissions that predominantly use the data
> provided as the core of their submission`
> — Addison Howard (Kaggle Staff), 759641 (verbatim, `competitions/nfl-new-threads-verbatim-2026-12-14.md` §3.3)

Every estimate we report is computed from the competition's own CSVs and nothing else — no
external roster, contract, injury or media data enters any published number. The writeup's
method section should say that in one sentence **and cite this quote**, because it turns "we
used no external data" from a limitation into a demonstration that we sit exactly where the
judges are looking. The same applies to 760842: `Anything like above derived from the 2027
Big Data Bowl data is of course fine to use` — the aggregate tables we publish are officially
permitted, so the method section can say so instead of hoping.

### 8.3 One closed item

The official default Project Description template **does not exist in the public forum**: the
participant who deleted theirs asked for a copy on 767625 and got **zero replies**
(`competitions/nfl-new-threads-verbatim-2026-12-14.md` §9). Together with the official
submission checklist, which checks five items and no sections at all, this settles the open
question — **we do not build a draft to go looking for the template.** The writeup structure
is ours, per this document.
