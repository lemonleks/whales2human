# T-1443 re-check · Does a tagged whale take up a coda type it has not been using, right after another whale makes it?

@aklto with Claude Code (Claude Opus 5.5, corrections by Claude Opus 5.6) · branch `listener-foreign-type` · 26 December 2026 · **exploratory**, no new recordings · [Plan](../../experiments/listener-foreign-type/plan.md), committed before any score · [Program](../../experiments/listener-foreign-type/score.py) · [Output](../../experiments/listener-foreign-type/results.txt) · Post hoc: [first checks](../../experiments/listener-foreign-type/posthoc.txt), [review checks](../../experiments/listener-foreign-type/review.txt), [limits and input faults](../../experiments/listener-foreign-type/limits.txt)

**Not found.** Take another whale's coda of a type the tag wearer had not used in its last five codas (a *foreign* type). The wearer's next coda had that type **once in 75** cases that allow a comparison. The other foreign types of the same minute predict **2.18** (exact one-sided p = 0.94). Over all 162 foreign cues the wearer took up the type 4 times (2.5%). The Listener stage's **found** check does not pass.

**The question was asked before.** [T-1443](wearer-heard-type.md) tested on the same table and dates whether the type a wearer just heard helps to forecast its next one, and found no gain: −0.0021 bits on [corrected input](wearer-heard-type.md#corrected-input-and-a-limit-on-copying) ([#2709](https://github.com/DenisSergeevitch/whales2human/pull/2709)). This is a re-check on the cues whose type is new to the wearer, with another comparison. 63 of our 162 wearer codas are also among its 155 cases.

**What it excludes depends on how long a decision lasts.** If the wearer decides anew at every cue, take-up above about 6% is excluded. If one decision holds for a whole tag record, up to about 25% stays open, and with one decision per connected group about 39% ([table](#what-the-counts-exclude)). An earlier version said that 20% or more is excluded. That was a power figure, not a limit, and [is withdrawn](#corrected-on-26-december-2026).

## The question and the comparison

Earlier tests asked whether the type another whale just made improves a forecast of the wearer's next type. They pooled every cue, and most cues share a type with the wearer's own habit (see the [coda-choice guide](../current/coda-choice-summary.md)). The [planted-answer study](../current/planted-answer.md) showed that pooled tests miss rare copying. The guide asks for "unused encounters with independently identified callers" and for cases "where the two histories disagree, including uncommon counts". This test meets only the second wish. Its dates are all spent and it pools the callers.

- **Cue:** the credited non-wearer coda (`Focal == 0`) that immediately precedes a wearer coda (`Focal == 1`) in the same excerpt (`REC`), ends before it starts and ends at most 10 s before it starts. Its type must be outside the wearer's last five types. At least two earlier wearer codas in that excerpt are required.
- **Outcome:** the wearer's next coda has the cue's type (`guy_coda_type`).
- **Comparison:** the other foreign types that non-wearers made before the cue, in the 60 s before the wearer's coda starts. If the latest coda is not special, each type in this set is equally likely to be the one heard last. That counts a type once however often it was made. The expected count is Σ 1/|S| over targets whose type is in the set S. The null distribution is exact (Poisson-binomial). This keeps the wearer's history, the group's repertoire and the minute's mix the same for the cue and the decoys.
- **Rival it cannot remove:** the latest cue is always nearest in time. A mix that changes within seconds would favour the cue. That bias works for the hypothesis.

## Data and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. table of Dominica Sperm Whale Project / Project CETI tag recordings 2014–2016, SHA-256 `17b37605…` checked by the program. One table, so no clock offsets. The wearer credit `Focal` comes from the annotators and has not been checked against a cue other than loudness ([T-1232](../current/wrong-labels.md)). It is disputed on 29 April 2014 ([T-1443](wearer-heard-type.md)), and `sw061b` label 2 may hold two voices ([T-2524](../current/second-voice.md)). Non-wearer codas pool every other whale. A recorder hearing a coda does not show that the wearer heard it.

**What is published here.** The source repository carries an [Apache 2.0 LICENSE file](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/LICENSE) and its [README](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/README.md#L64-L66) names MIT. No separate licence for the table was identified, and our ledger says link only. No table rows are copied. Our outputs do list single cases: tag, start time, cue type and wearer type of the 75 scored cases in `results.txt` and in 10 lines of `review.txt`, and tag and time of 10 faulty cases in `limits.txt`. The merged [W04 list](../../experiments/retagged-w04-cases.csv) already names single codas of this table, by row number, with tag, both type labels and three gaps. Ours give start times and no gaps, click counts or row numbers.

**Was the tag on the whale?** The plan did not check this. By the [times on the whale](../../experiments/behaviour-labels/deployments.csv) of T-1632, `sw106a` came off at 30,598 s. Seven of its cases, at 30,881 to 31,397 s on 16 April 2014, are later. Three of them are among the 75 and one is among the 24 changes of type below. None is a take-up. The [corrected rows](#result) leave them out.

**Rows on two tags.** On two-tag days one call can appear on both tags ([open #3074](https://github.com/DenisSergeevitch/whales2human/pull/3074): 454 of 3,933 rows). Three targets are credited to the wearers of two tags: `sw090a` 29,898.49 s, `sw090b` 28,448.83 s and `sw091b` 28,130.89 s. The first two are one event, so the 162 count it twice, as [T-1443](wearer-heard-type.md#checks) had already found for its own cases. None of the three is among the 75 or a take-up. A cue on one tag can also be the other wearer's coda. Uncertainty is computed over **connected groups**: tags joined by a shared date or a shared wearer `IDN`, which gives 7 groups. S4 keeps one tag per date.

## Counts

| Stage | Count |
| --- | ---: |
| Wearer codas | 1,423 |
| No earlier coda in excerpt | 101 |
| Previous coda not a credited non-wearer coda | 541 |
| Cue overlaps the target | 316 |
| Cue ended more than 10 s before | 6 |
| Fewer than 2 earlier wearer codas | 67 |
| Cue type among the wearer's last five (not scored) | 230 |
| **Foreign cues scored** | **162** |
| No other foreign type in the minute (no comparison; 3 adopted) | 87 |
| **Informative targets** | **75** (11 dates) |

## Result

| Set | N | Adopted M | Expected E | p |
| --- | ---: | ---: | ---: | ---: |
| **Primary** | 75 | 1 | 2.176 | 0.943 |
| S1 echo screen (none flagged) | 75 | 1 | 2.176 | 0.943 |
| S2 decoy window 20 s | 47 | 1 | 1.500 | 0.875 |
| S3 without 29 April 2014 | 74 | 1 | 2.176 | 0.943 |
| S4 one tag per date | 59 | 0 | 1.676 | 1.000 |
| S5 own last coda < 10 s before | 66 | 1 | 2.033 | 0.933 |
| S5 own last coda ≥ 10 s before | 9 | 0 | 0.143 | 1.000 |
| Development dates | 59 | 0 | 1.676 | 1.000 |
| Later dates | 16 | 1 | 0.500 | 0.500 |
| P1 placebo: a later non-wearer coda takes the wearer's new type | 53 | 3 | 2.976 | 0.632 |
| *Post hoc:* without the seven cases after the tag came off | 72 | 1 | 2.176 | 0.943 |
| *Post hoc:* also without codas credited to two wearers | 72 | 1 | 2.176 | 0.943 |
| *Post hoc:* the table's other type column (`decision_tree_coda_type`) | 82 | 2 | 3.450 | 0.924 |
| *Post hoc:* each foreign coda, not each type, equally likely to be last | 75 | 1 | 2.351 | 0.978 |

The frozen rule prints `NOT PASSED` for each of the first three post hoc rows too. Without the tag-off cases 155 foreign cues remain. Without double credits as well (target or history coda, or a cue that copies a wearer row, the rules of #2709) 151 remain, with the same 4 take-ups. The two type columns differ on 265 of 3,933 rows.

Group bootstrap of (M − E)/N: −0.016 (95% −0.034 to +0.029). Without `sw061b` (39 targets, the largest group by size) M − E is +0.36. Without the group with the largest M − E, which holds the single adoption, it is −1.68. The exact p treats targets as independent. 39 of 75 sit on one tag. It does not decide the verdict, because M < E. Pass conditions: 1 true (≥ 20 targets on ≥ 3 dates), 2, 3 and 4 false. The program prints `FOUND: NOT PASSED`.

**The single adoption** is on 10 April 2015 (`sw100b`, t = 10,056.67 s). A non-wearer `1+1+3` came when `1+1+3` was not among the wearer's last five types, and the wearer's next coda was `1+1+3`. The full list of 75 cases is in the [output](../../experiments/listener-foreign-type/results.txt). 39 of them are on one tag, `sw061b`, on 2 March 2015.

## Independent recount

[check.py](../../experiments/listener-foreign-type/check.py) was written by a separate agent from the plan text alone, without seeing `score.py` or any output. Its [output](../../experiments/listener-foreign-type/check.txt) matches every stage count, N = 75 on 11 dates, M = 1, E = 2.176, p = 0.9429, the per-date table, the placebo (53, 3, 2.976, p = 0.6323) and the verdict. It omits the bootstrap and S2–S5, and does not check the SHA-256. It reads the same table, so it checks the arithmetic, not the data.

[recount.py](../../experiments/listener-foreign-type/recount.py) covers what was added later: the 6, 24, 15, 4 and 138 below, the other reading of P1, the corrected rows and the limits. It shares no code with the other programs here, but the same agent wrote it after `limits.py`. All its lines [agree](../../experiments/listener-foreign-type/recount.txt). The power figures, the limits with one group left out, the bootstrap and S2–S5 have no second count here.

## Rules settled while coding

Both were settled before the first run but were not committed as a dated note before it, so they are named here. `score.py` was first committed together with its output, about three minutes after the plan. The history shows the plan before the results. It does not show how often the program ran, or that `posthoc.txt` came after the score.

- The plan defines the placebo P1 for "t", the scored target. The program uses exactly the 162 foreign-cue targets of the primary, not every wearer coda.
- The table holds at most 40 click intervals. For codas of more than 41 clicks the echo screen compares the first 40. No target was flagged by the screen, so this changes nothing.

The frozen plan uses three names a reader cannot look up. `open-prs.tsv` is our local list of open pull requests. "Same lane file" and `cause-own-click-mask` refer to another question planned by the same owner and play no part here. The plan also quotes T-1443 before its correction (−0.0286 bits).

## What the counts exclude

Post hoc, from [limits.py](../../experiments/listener-foreign-type/limits.py). Copying the latest cue cannot be more frequent than taking up its type, so a limit on take-up also limits copying. The limits are exact, one-sided at 95%, and count a case without a copy as no take-up. As in [#2875](wearer-heard-type.md#when-the-decision-lasts), the answer depends on how many cases share one decision:

| One decision for | Limit from 1 of 75 | Limit from 4 of 162 | Chance of only 4 of 162 at a rate of 20% | *Power:* planned rule finds a 20% rate |
| --- | ---: | ---: | ---: | ---: |
| each case | 6.2% | 5.6% | below 0.01% | 99% |
| each excerpt (`REC`) | 16.0% | 11.5% | 0.14% | 72% |
| each tag | 27.5% | 23.7% | 9.1% | 46% |
| each connected group | 39.3% | 39.3% | 26% | 38% |

- **These rows are assumptions, not estimates.** One decision for a whole tag or group is an extreme case. How long a whale keeps to such a choice was not measured.
- Without the faulty cases (1 of 72 and 4 of 151) the limits rise by at most 1.4 points. With one decision per case and any one group left out they reach 12.5% and 9.7%.
- **Power is another question.** It says how often the planned rule would find a planted rate, not which rates the data exclude. With one decision per case the rule finds a 10% rate 51% of the time and a 5% rate 5% of the time. The [first run](../../experiments/listener-foreign-type/posthoc.txt), which asked only for p < 0.05, gave 502, 51 and 988 of 1,000 at 10%, 5% and 20%. The plan had no such calculation before scoring.
- **Any foreign type of the last minute.** The wearer's next coda had the latest or an earlier one in 9 of 162 cases (limit 9.5% with one decision per case).

## Checks after review (post hoc after review)

Added after a reviewer agent read the branch. The program writes them to [review.txt](../../experiments/listener-foreign-type/review.txt). The earlier outputs are unchanged.

- **What carries E.** 6 of the 75 informative targets have a type inside the candidate set: four on `sw061b` (2 March 2015), one on `sw078a` and one on `sw100b`. All of E = 2.176 comes from them, and they hold the single adoption. In the other 69 the wearer's next type was neither the cue's nor a decoy's. So the difference M − E rests on 6 cases. The evidence against copying does not: a copy in any of the 75 would have raised M.
- **How often the wearer switches at all.** Of the 162 foreign-cue targets, the wearer's next type was outside its last five 24 times (23 of 155 without the tag-off cases) and one of them 138 times. 4 of those 24 were the cue's type: `sw090a` 31 March 2015 (`5R2`), `sw100b` 10 April 2015 twice (`5R1`, `1+1+3`) and `sw119a` 29 April 2014 (`1+1+3`). Only the 10 April `1+1+3` case had a decoy and was scored. There is no chance level for 4 of 24. The 29 April 2014 tags carry disputed double credits.
- **The placebo under the other reading of the plan.** Using every wearer coda with at least two earlier wearer codas, not only the 162 primary targets: 182 informative, M = 7, E = 6.226, p = 0.436.
- **Recount independence.** The recount agent was told to read only the plan, and not the program, its outputs or this page. The page was committed 85 s before `check.py`, so commit order cannot prove that instruction was kept. P1 is the only number that depends on the reading the page names.
- **Shared calls across tags.** The echo screen compares a target only with its own cue. A cue or decoy that is the other wearer's coda seen on this tag is not screened. Open #3074 reports that the same-count, 2 ms rule misses about one duplicate pair in four.

## Reading

After a coda of a type the wearer had not been using, the wearer's next coda had another type in 158 of 162 cases. In 138 cases it was one of its own last five types. In 24 it was a new one, and in 4 of these the cue's. The planned comparison gives no sign that the latest cue is favoured over the other foreign types of the minute. Whether the rare changes of type follow the cue stays open: 15 of the 24 had another foreign type to compare, and in 6 of these the new type was one of those compared. This is not evidence about whether the wearer heard the cue, and it is not a timing result.

[T-1443's corrected count](wearer-heard-type.md#corrected-input-and-a-limit-on-copying) is the nearest one for tag wearers: the heard type differed from the wearer's *last* type in 65 of 145 cases, and in 10 of these the wearer went over to it. Here it had to differ from the last *five*, and 4 of 162 went over. [T-1280](repeat-dose.md#result) has the larger count on this table, for any caller and not only the wearer. When the other whale's type differed from the caller's own last one, the caller went over to it in 66 of 467 cases after a repeated type and 21 of 223 after a changed one (later dates 20 of 139 and 5 of 64). These shares have different denominators and should not be compared as rates of copying.

## Closest work and dates already used

Nothing here is a new encounter.

**Merged, on the same S19A table**
- [T-1443](wearer-heard-type.md), the parent, pools all cues on 155 cases (every tag but `sw114a` and `sw133b`). [#2709](../../experiments/heard-type-audit/README.md) corrected its input and replaced an exclusion read off a power figure by a limit. [#2875](../../experiments/copy-in-groups/README.md) showed that this limit fails if one decision holds for a tag. [#3001](../../experiments/recheck-wearer-repertoire/README.md) looked for cases where matching the other whale, returning to an earlier type and repeating differ, and found one.
- [T-896](heard-count.md) (click count of the wearer's next coda), [T-1280](repeat-dose.md) (hearing a type twice) and [T-1533](content-test.md) (any pairing of types, also on S04).

**Merged, on S01, whose recordings overlap S19A**
- [T-252](cross-transition.md) (type of the reply) and [T-269](../current/tempo-following.md) (tempo; the shared moment explains the gain).
- [T-135](type-switch.md) and [T-268](switch-contagion.md) ask whether one whale's change of click count makes the next caller change. No, in both. They score *that* the listener changes, and this study *to which type*.
- [T-2806](../current/planted-answer.md) planted copies in S01 and S19A and found that pooled tests miss rare copying.

**Open**
- [#3315](https://github.com/DenisSergeevitch/whales2human/pull/3315) asks whether there are enough answers to test the form of the next coda. It counts at most 366 disjoint ten-second windows with an answer, 577 with the best common length, where its best design needs 614 under an odds cap of 11/9. If a new forecast may start right after an answer there are 642, and 602 after a wait of half a second. That bears on the next test below.
- [#3283](https://github.com/DenisSergeevitch/whales2human/pull/3283) (same owner) forecasts a whale's next coda from its own last five and the coda two back. It has no heard cue.
- [#3192](https://github.com/DenisSergeevitch/whales2human/pull/3192) (the wearer's earlier sequence, follow-up of T-1443), [#1956](https://github.com/DenisSergeevitch/whales2human/pull/1956) (return to an own type under the two S19A labels), [#3155](https://github.com/DenisSergeevitch/whales2human/pull/3155) (call order in T-1280), [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) (copying the type just heard, S01, retired), [#4](https://github.com/DenisSergeevitch/whales2human/pull/4) (partner's coda against the shared session, S01), [#422](https://github.com/DenisSergeevitch/whales2human/pull/422) (repeating against copying a count) and [#3280](https://github.com/DenisSergeevitch/whales2human/pull/3280) (same owner, echo of an extra click, S01, inconclusive).
- [#3194](https://github.com/DenisSergeevitch/whales2human/pull/3194) (who calls next), [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) (rows two tags share). The same owner's [#3260](https://github.com/DenisSergeevitch/whales2human/pull/3260) has a partner's `1+1+3` coda as its cue and the listener's movement as its outcome, and [#3272](https://github.com/DenisSergeevitch/whales2human/pull/3272) looks for calls missing on the listener's tag.

We found no other study that restricts the cue to types outside the recipient's last five or compares it with the other foreign types of the same minute.

## Next test

**Which changes are new?** In the [history audit](../../experiments/foreign-history/README.md) ([#4340](https://github.com/DenisSergeevitch/whales2human/pull/4340)), three of the four matches already appeared in earlier B marks. The remaining case had only two prior B marks. In the sole match with another candidate, B had 11 earlier marks of this form in 19 and C had it first in the current bout. This limits a reading of first use. The original comparison stands.

The [#5066 boundary audit](../../experiments/foreign-boundary/README.md) retains the four original matches. The repaired table adds one on mixed tag sw061b. Hiding either assigned label removes that match.

Condition on the switch. Among wearer codas whose type is new to the wearer, ask whether the new type is the latest foreign cue's type more often than the types of the other foreign codas of the minute, with a chance level for 4 of 24. Use new encounters with each whale credited on its own tag, since every S19A date is spent for this question. First work out how many such changes are needed under decisions shared within a tag. In S19A there are 24, of which 15 have another foreign type to compare.

## Corrected on 26 December 2026

After a second review by another agent. The frozen plan, score and verdict are unchanged. These statements of the first version are withdrawn or narrowed:

- **"Only large effects are excluded", "this test excludes take-up of 20% or more" and "says nothing about rates near 5%".** They read a power figure as a limit, the error #2709 had already corrected on T-1443. The [limits](#what-the-counts-exclude) take their place. "The simulation overstates power a little" was wrong too: at a 20% rate power falls from 99% to 46% with one decision per tag.
- **"A call is never a target twice."** One event is.
- **The raw 4 of 162 "bounds" copying of any recent foreign type.** It counts the latest cue only. The count for any of them is 9 of 162.
- **All cited studies "used the same S19A dates".** T-252, T-269, T-135 and T-268 used S01.
- **"The comparison rests on 6 targets"** holds for M − E, not for the evidence against copying.
- **Added:** the times the tag was on the whale, codas credited twice, the corrections of T-1443, #3315, #3283, T-135 and T-268, and what is published for single events.
