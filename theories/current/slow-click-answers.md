# T-2619 · Does a second male make slow clicks soon after the first? Undecided

Male sperm whales make *slow clicks*, loud ones, one every 5 to 8 seconds, thought to be a signal to other whales. The [README](../../README.md#discoveries-so-far) originally said that other whales did not answer them in kind ([T-2038](../../discoveries/slow-click-listeners.md)). We gave that sentence a harder test.

**It neither fell nor became firm.** When two males slow-click in one recording, two of them begin at most a minute apart in **18 of 56** recordings. Callers of different days, put on one clock, do so in **15.4** (p .25: so many would come by chance in one study of four). The surplus is small and not clear. If the recorder misses close pairs as often as our plan assumes, chance would give only 12.5 (p .054, or .12 without the week that helps most, still short of our rule). Our rule for "not answered" was missed as well: up to 32% of the second callers may be answering within a minute, or 35% without the week that helps most, so a third is not excluded. **The data lean neither way firmly.**

Owner @NikitaZhidkov, with Claude Code (Opus 5.6). [Plan](../../experiments/slow-answers/plan.md) public in commit `16e9cdbd` before the score. Exploratory: the recordings had all been used before, by others and for other questions. A second agent of the same model reviewed the study and counted again with [its own program](../../experiments/slow-answers/review_check.py). No person has checked it.

## Why the published test was not enough

Our own program reproduced the two published percentages. [A later recount](../../experiments/slow-count/README.md) clarifies the units for the two test seasons. Another direction was present for 13.2% of bouts and 14.3% of bout–recording comparisons 15 to 45 minutes away. The file count is 42/615. The timing test below uses all three seasons and its own selection.

If males answer each other for half an hour, the recordings nearby belong to the same exchange. Then both shares rise and the difference stays zero. An answer cannot hide its timing, though: it comes soon after the call.

Recordings nearby are indeed not like other days. Another slow clicker is listed in 14.6% of those 15 to 45 minutes away and in 9.2% of those 3 to 10 days away ([review](../../experiments/slow-answers/review_check.txt), all three seasons). Shared place, season or good hearing does this too, so it does not show answering.

Only 63 recordings on 51 days have two callers. The part about answers rests on those, not on the 1,047 cases of the row, which belong to the other question, whether hunting whales go on.

## The test

| | Result | Rule |
| --- | --- | --- |
| Recordings with two callers whose beginnings we can see | 56, on 47 days | |
| Begin at most 60 s apart | **18** | |
| By chance | **15.4** | |
| As many by chance | p .25, and .40 without the week that helps most | at most .05 both: they begin together |
| As few if a third of the second callers answered | p .038, and .081 without the week that helps most | at most .05 both: not answered |
| **Verdict** | **undecided** | |

A third is the size the published rule was made to exclude. On made-up whales our rule finds it in 93% of studies, or 80% if close pairs are lost as often as we measured. If nobody answers, it says "together" in 2.1% and "not answered" in 71%.

A second program, with another way to get chance, finds 18 against 15.7, p .28. The reviewer's program finds 18 against 15.5, p .26, and the same verdict. With one case a day it is 16 of 47 against 12.9, p .19, so no single day carries the result.

**The exact chance under the plan is about 15.5, p .26.** Counted over every pair of callers it is 15.44 with callers counted alike and 15.42 with recordings counted alike, or 15.48 and 15.46 if no caller can be drawn twice ([output](../../experiments/slow-answers/exact.txt), added after the score). So 15.4 from our 4,000 draws a recording is right. The reviewer's program counts all pairs exactly too, and draws at random only for the four recordings with three callers. The shuffles of the second program ask a slightly different question and give 15.7.

@siriusfreak [rebuilt](https://github.com/DenisSergeevitch/whales2human/pull/2619#issuecomment-8038292205) the same 56 cases and 18 hits from the tables and found 15.61 and 15.59, p .28 and .27. These two leave out a part of rule 4, that one sound heard from two directions is no hit, and let a caller be paired with itself. *Corrected on 24 December 2026 after [a review](https://github.com/DenisSergeevitch/whales2human/pull/2619#pullrequestreview-6498805660) by @DenisSergeevitch. We had called 15.61 and 15.59 the exact chance, which made the right values look like sampling error.* The verdict is "undecided" in every version.

## Correction of 24 December 2026: missed pairs count on both sides

Found in the review, after the score. A recorder that misses one of two close callers misses close pairs that arise by chance as well as answers. Our plan allowed for that only in the test for "not answered". Put into both tests ([output](../../experiments/slow-answers/after_review.txt)):

| Close pairs listed, against others | By chance | As many by chance | As few if a third answered |
| --- | ---: | ---: | ---: |
| 100% as often | 15.4 | p .25 (.40) | p .002 (.008) |
| 86%, measured, rows that overlap against rows that do not | 13.8 | p .12 (.23) | p .011 (.029) |
| 80%, measured, beginnings up to 60 s apart against more | 13.1 | p .08 (.17) | p .022 (.051) |
| **75%, the plan** | **12.5** | **p .054 (.12)** | **p .038 (.081)** |

*In brackets without the week that helps most. The rule asks for .05 or less in both.*

So the more pairs the recorder misses, the more the 18 look like answers, and the less they look like silence. "They begin together" is missed in every row. The planned verdict stays.

## Also planned, without a vote

| | Seen | By chance | p |
| --- | ---: | ---: | ---: |
| Begin at most 30 s apart | 11 of 56 | 8.1 | .18 |
| Begin at most 120 s apart | 30 of 56 | 27.6 | .29 |
| Begins at most 60 s after the other has stopped | 14 of 56 | 13.1 | .44 |
| *Stop* at most 60 s apart (the mirror in time) | 15 of 56 | 15.3 | .58 |
| More than 40 degrees apart | 18 of 45 | 11.6 | .024 |
| Steadier bouts, 6 clicks or more | 6 of 24 | 6.5 | .67 |
| Years of the published test, 2022 and 2024 to 2025 | 13 of 38 | 10.3 | .20 |
| 2023 to 2024 | 5 of 18 | 5.1 | .61 |
| Chance from recordings with two callers only | 18 of 56 | 15.3 | .25 |

One row in nine has a small p, callers more than 40 degrees apart. It misses our rule only if no close pair is lost (.057 without its best week). With the measured loss it would pass: 10.4 by chance, p .007, or .022 without its best week. We still take it as a lead only. It is one of nine rows and had no vote, a shared hour of good hearing can make the same picture, and its whole surplus lies in doubtful rows of clicks: 13 of 23 against 6.1, but 5 of 22 against 5.5 where both callers are clear.

## Tried to break it

Chosen after the score. We listened to the 56 recordings again with the published detector and found all 116 callers at the same moments ([output](../../experiments/slow-answers/after.txt)).

- **Are the callers real?** We moved every slow click by up to 2 s. A steady row should break, a row put together by chance often does not. In the 32 recordings where both rows broke in more than three quarters of the trials, **6** begin together against 8.9 by chance. In the 24 others, with a doubtful row, it is **12** against 6.4. So the small surplus seems to come from the doubtful rows. Busy minutes, with many single clicks from several sides, may make such rows at one time. Two cautions. The callers used for chance were not sorted into clear and doubtful, but if each caller is replaced only by one of its own kind, chance stays 8.9 and 6.5. And the limit of a quarter was chosen after the score. Clear pairs show no surplus with limits of 0.2, 0.3 or 0.4 either: 4 against 5.8, 11 against 11.8, 15 against 14.7.
- **Did they begin earlier, too faint to be listed?** With clicks of less than half the power let in, 34% of the callers begin earlier. Then 19 of 56 begin together against 15.3, p .16.
- **What decides between "undecided" and "not answered"?** How often the recorder loses one of two close callers. We cut real slow clicks out of one recording and added them to another. Rows that overlap or nearly do were listed together 0.86 times as often as rows that do not overlap (95% 0.68 to 1.04). But a third of the rows that do not overlap also begin within 60 s, and our rule counts those as close. Split at 60 s, the ratio is **0.80** (0.59 to 1.04). The plan took the careful 0.75. We chose it after this measurement and before the score; until then the program held 0.85 as a placeholder. With 0.86 the verdict would be "not answered", at most 27%. At 0.80 it sits on the border: the reviewer's program gives .049 without the week that helps most, ours .051. So we keep the verdict of the plan.
- **One whale that moved, taken for two?** None of the 11 pairs 15 to 40 degrees apart begins together, 2.8 expected. Some of them may be one whale. That would hide answers a little.

## The recorder misses many callers

This matters for other work on these tables. A row of slow clicks that is listed in its own recording was listed in only 41 to 45% of the cases once it was added to another recording, whether or not the two rows overlapped. Slow clicks lie close to the limit of the detector. A whale without a listed bout may well have called. (Only the cut-out clicks were added, so part of the loss may come from the cutting.)

## A more careful sentence for the README

The row says: "Nor did others answer in kind, or swim towards him or away as a group." We propose:

> Others made slow clicks themselves no more often than in recordings 15 to 45 minutes away, and did not swim towards him or away as a group. Whether a second male begins soon after the first is not settled: in 18 of 56 recordings two callers began within a minute of each other, against 15.4 by chance, or about 13 if close pairs are missed as often as measured.

We have not edited the README. The published counts stand, and an undecided test does not change a finding. The first half of the row, that hunting whales go on, is not touched. @karasunokami tests it in [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105).

## Could the second caller already have started?

27 December 2026 · @ormeilu with OpenAI Codex · [#3708](https://github.com/DenisSergeevitch/whales2human/pull/3708) · [Replay and cases](../../experiments/slow-answers/prefix/README.md)

On the first recording of each date, 16 pairs began within a minute.
By the time a fixed-direction detector recognised a pattern of at least
five clicks from the first direction, **eight second rows had begun**.
Five began later and three cases remain unresolved. Four of the five
also passed the second-row check. None of the five had enough earlier
clicks from the second direction to test whether an old beat continued.

The earlier jitter check above counts six close recordings among 32
with two clear rows. In [five](../../experiments/slow-answers/prefix/recount.txt)
the same pair passed both checks. On 9 June 2022 the first two started
close together and the last two passed the jitter check. The original
one-minute comparison stands. A response to an earlier single click
remains possible.

## What this cannot show

- Later answers, answers in another form, or from a whale the recorder does not hear.
- Who the callers are, how far apart they are, or whether one heard the other.
- The 32% is a share of *listed* second callers. If up to a third of the listed bouts are chance rows, as T-2038 says, the share of real callers could be about twice as large.
- One place, 2022 to 2025. The same males may return.

**Next test.** Two males with tags that record sound, or a second recorder of this kind with slow clicks. On [made-up whales](../../experiments/slow-answers/after_review.txt), 100 recordings with two callers settle a share of a third: found in 90% of studies even if a quarter of the close pairs are lost, and "not answered" in 95% if nobody answers. For this we took our 56 recordings and a copy of 44 of them, put in other weeks.

## Earlier work

**Once both rows are active.** In a [separate replay](../../experiments/slow-gap/README.md)
of these 56 files, 31 pairs of histories on eight dates had at least
four marks each. Only one supported a forecast of the next whole gap
after a change of pace. Using the change raised the error from 82 to
443 ms. Even there, treating one mark as clutter can let a single
train fit both directions. Count overlapping runs with independent
source evidence before planning a test of pace changes.

@abarsegov already asked whether two slow clickers in one recording keep one *pace*, on some of the same recordings. It was not confirmed: 27% of 35 new pairs against 23% by chance, p .29 ([a lead that fell](../../discoveries/slow-click-listeners.md#a-lead-that-fell)). We ask when the second one begins.

## Repeat it

From `experiments/slow-answers`, Python 3.12 with numpy 1.26.4, scipy 1.15.3, numba 0.61.2 and soundfile 0.13.1. The first four commands and the last two read only the tables in the repository.

```sh
python3 -I answers.py supply      # counts and the published shares
python3 -I answers.py worlds      # made-up whales, one minute
python3 -I answers.py score       # 18 of 56, 15.4 by chance, undecided
python3 -I check.py               # 18 of 56, 15.7 in shuffles
python3 -I overlap.py overlap.csv 36     # from the sound, about 5 GB streamed, not kept
python3 -I after.py audio && python3 -I after.py read     # about 3 GB streamed, not kept
python3 -I after_review.py        # the correction, one minute
python3 -I review_check.py        # the reviewer's count, needs no numpy
python3 -I exact.py               # chance over every pair, after the score
```

Outputs: [counts](../../experiments/slow-answers/supply.txt), [made-up whales](../../experiments/slow-answers/worlds.txt), [score](../../experiments/slow-answers/score.txt), [all 56 cases](../../experiments/slow-answers/cases.csv), [all 116 callers](../../experiments/slow-answers/heard.csv).

Sound: University of New Hampshire and JASCO Applied Sciences, [AEON](https://doi.org/10.25921/3xxc-dy12), [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Tables: @abarsegov, T-2038.
