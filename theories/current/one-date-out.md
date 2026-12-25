# T-2824 · Which of our findings fall when one recording day is taken away?

[#2824](https://github.com/DenisSergeevitch/whales2human/pull/2824) · @NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · audit on reused recordings · [plan](../../experiments/one-date-out/plan.md) · [replay](#replay) · [corrected after review](#corrected-after-review)

**One day, 2 March 2015, holds a third of our main tables of sperm whale calls. Do our findings lean on it? By the rule fixed in advance: undecided.** Five of 26 findings (19%, range 9 to 38%) say no without that day, and still say yes after most cuts of the same size that are spread over all days. I had predicted a clear "they do not lean on it". For the next two days, 31 March and 26 March 2015, that is the verdict: 1 of 28 each.

**Three of the five are weak whichever calls are lost, and a fourth changes with a known correction.** The plan compared the day with six even cuts, and that was too few. With 26 to 500 cuts for the doubtful ones, made after the score, one finding of 30 rests on 2 March, two on 31 March and none on 26 March. Read this way the rule says "does not lean" for all three days. This is a later reading and does not replace the planned one.

**So it is not always the same day.** Of 31 findings that could be tested 20 keep their verdict without each of the three days.

This is about our records. It says nothing new about whales.

## Why it matters

A *coda* is a short pattern of clicks that sperm whales use as a call. Most of our work on codas reads two tables from Dominica, [S19A](../../SOURCES.md#s19a-retagged-deployment) with 14 days and [S01](../../SOURCES.md#s01-dominica-dialogues) with 13 of the same days. In S19A 1,270 of the 3,933 codas come from one whale's recorder on one day. A finding that needs this day could be one family's mood. But any test gets weaker with a third less data, so a lost verdict alone proves nothing.

## What we did

We took 32 findings that say yes: 7 pages in `discoveries` and 25 in `theories/current`, on these tables, with a program that runs in under a minute. We ran each program again, with

- **the day gone:** all codas of 2 March (32% of the codas), of 31 March (16%) or of 26 March 2015 (11%),
- **an even cut:** about as many codas gone, the same share from each of the 14 days, in whole conversations. Six different cuts for each day.

Then we read the verdict by the page's own written rule. **Four pages have no such rule, so the audit supplied one:** for [closing](../../discoveries/closing.md) that of [T-78](../../experiments/retagged-closing-plan.md) (30 cases on four dates), for [dive](../../discoveries/dive.md) that of [its later test](../../experiments/w02-later-plan.md), for [gap order](../../discoveries/closing-gap-order.md) and [way down](way-down.md) a simple one of mine, given in the [plan](../../experiments/one-date-out/plan.md#how-a-verdict-is-read).

"Rests on the day" means: no without the day, yes in at least five of six even cuts.

## Result

| Day taken away | Rest on it, as planned (six even cuts) | Rule of the plan | Rest on it, many even cuts (after the score) | The same rule |
| --- | ---: | --- | ---: | --- |
| **2 March 2015** | 5 of 26, 19% (9 to 38%) | **undecided** | 1 of 30, 3% (1 to 17%) | does not lean |
| 31 March 2015 | 1 of 28, 4% (1 to 18%) | does not lean | 2 of 30, 7% (2 to 21%) | does not lean |
| 26 March 2015 | 1 of 28, 4% (1 to 18%) | does not lean | 0 of 30, 0% (0 to 11%) | does not lean |

*Two more things differ on the right. Four programs print less when few cases are left, and this is now read as "condition not met". The finding on [codas and dives](next-move.md) is scored with the correction that its own page publishes.*

**The "undecided" for 2 March sits near the line.** It turns to "does not lean" as soon as the upper end falls below 33.3%:

| 2 March, six even cuts | As planned | A missing line read as "not met" |
| --- | ---: | ---: |
| All findings | 5 of 26, up to 37.9% | 5 of 30, up to 33.6% |
| One vote for each group of related pages (planned, left out of the first output) | 3.7 of 23, up to 35.5% | 3.5 of 26, up to **31.3%** |
| The slowdown, in two tables, counted once | 4 of 25, up to 34.7% | 4 of 29, up to **30.6%** |
| Only pages with a rule of their own | 4 of 23, up to 37.1% | 4 of 26, up to 33.5% |
| Without three pages that limit their own yes | 4 of 24, up to 35.9% | 4 of 28, up to **31.5%** |
| Codas and dives as corrected | 4 of 26, up to 33.5% | 4 of 30, up to **29.7%** |

By the plan's own reading it stays undecided in every row. For the other two days every row says "does not lean".

### The findings that lose their verdict

"Even cuts" counts all that were made, the first six included.

| Finding, owner | Without | Effect left | What fails | Even cuts that keep it | |
| --- | --- | ---: | --- | ---: | --- |
| [Joint starts are not made by double marks](double-marks.md), @NikitaZhidkov | 2 March | 99% | A range from 1.46, the rule wants above 1.5 | 26 of 26 | **rests on it**, by a hair |
| [A slowdown near the end](../../discoveries/closing.md), Dominica part, @DenisSergeevitch | 2 March | 90% | 18 cases. The rule of T-78, borrowed here, wants 30 | 306 of 500 | thin |
| [The same in the other table](../../discoveries/closing-retagged.md), @siriusfreak | 2 March | 90% | 17 cases, the rule wants 30 | 291 of 500 | thin |
| [After a joint start the companion calls next less often](after-overlap.md), @venglov | 2 March | 97% | Its range now reaches zero (−1.17 to +0.15) | 15 of 26 | thin |
| [Whales turn less around a call](stillness.md), @lazarevtill ¹ | 2 March | 138% | One more date may not be left out | 0 of 6 | thin |
| [After a coda few deep dives start](next-move.md), @Danikanik ¹, corrected | 31 March | **31%** | p = .040, the rule wants .025 | 26 of 26 | **rests on it** |
| [Depth helps to forecast the "vowel" of a call](spectrum-depth.md), @alitsvin | 31 March | 44% | Gain on 3 dates, the rule wants 4 | 96 of 100 | **rests on it,** or on its number of days |
| [Alike because of the stage of the dive](setting-dive.md), @makifag | 26 March | 74% | Share .92, but its range starts at .31, the rule wants .5 | 70 of 100 | thin |
| The same | 31 March | 98% | The same range, from .39 | 16 of 26 | thin |
| [An opening in between helps the forecast](uneven-return.md), @weals-theater | 31 March | 60% | 5% gain wanted | 19 of 26 | thin |
| [Roles and arrival differences](role-arrival.md), @gulldan ² | 31 March | 221% | Only one date with enough pairs | 11 of 26 | thin |
| [Codas come just after leaving the surface](hush-then-call.md), @Danikanik ¹ | 26 March | 77% | p | 18 of 26 | thin |

*Thin* means: it often loses its verdict with that many codas gone, whichever they are.

¹ These pages already limit their own yes: [stillness](stillness.md) is inconclusive in one of its halves on repaired sensor files, [hush-then-call](hush-then-call.md) misses its limit without two dates that had been used before, and [next-move](next-move.md) calls its result open against alike moments. ² [Its page](role-arrival.md) says that nearly all of the effect comes from 1 April 2015.

- **Codas and dives changes with the correction.** The planned program, which we ran first, read a gap of 11 seconds in one record as a surfacing. There the finding fell without 2 March (p = .038) and was thin without 31 March. As corrected on its page it keeps its verdict without 2 March (p = .006) and loses it without 31 March. **Either way less than a third of the corrected effect is left** (30% and 31%), while even cuts of the size of 2 March leave 55 to 99%. The page says that nearly all of it comes from two dates.
- **The two slowdown rows are one finding in two tables.** Only the count of cases falls below the smallest number asked for. The forecast itself does as well as before (17 of 18 right, 11.2 expected). The Pacific part of that discovery does not use this day.
- **The vowel finding has only six dates.** Without two or three other whole days in place of 31 March it falls as well, in three draws of three. So it may need its number of days more than this day.

### How much of the effects is left

The middle finding keeps 103% of its effect without 2 March, 98% without 31 March and 99% without 26 March. **But without the two smaller days more effects shrink than luck would give.** Without 31 March 10 of 28 are smaller than after every one of the six even cuts, without 26 March 8 of 29. Luck gives 4. Without 2 March it is 1 of 28. The findings share their data, so this is a hint and no proof.

### How many verdicts are lost

Without 2 March 6 of 30 are lost, in the even cuts 9, 6, 6, 7, 5 and 4. Without 31 March 5, in the even cuts 6, 5, 3, 3, 1, 3. Without 26 March 2, in the even cuts 3, 3, 4, 1, 0, 2. **Equal totals do not show that the day is like any other,** because the two kinds of cut lose different findings. Of the six that fall without 2 March an even cut loses one to four, and three to five others that hold without the day. An even cut thins every date, and a rule that asks for some cases on each date then fails.

### These 20 keep it without each of the three days

[Gap order](../../discoveries/closing-gap-order.md) and [smooth cut](../../discoveries/smooth-cut.md) at the end of a call · [the fourth click](../../discoveries/fourth-click-dominica.md) and [its later rhythm](../../discoveries/fourth-click-tails.md) · [five clicks and a long dive](../../discoveries/dive.md) · [caller's depth](caller-depth.md) · [tempo of recordings](tempo-weights.md) · [pulse direction](pulse-direction.md) · [scale of agreement](agreement-scale.md) · [alternating voices](alternating-voices.md) · [companions' even calls](companion-regular.md) · [close starts](pre-pair-onset-grid.md) · [idle roles](idle-roles.md) · [the longer role](coda-1389.md) · [what an exchange tells](exchange-state.md) · [equal gaps](tempoalias.md) · [a pause on two tags](pause-across-tags.md) · [the first click's pulse](opening-pulse-pair.md) · [the call for the way down](way-down.md) · [dependence between voices](voice-dependence.md).

Some of these are thin as well: way-down keeps its verdict in only 1 of 6 even cuts of a third of the codas, smooth-cut in 2.

## What a reader can take from it

1. **"It is all one day" is not shown for most of these findings, and not excluded by the planned test.** We can name one that rests on 2 March, and there only the width of a range is at stake. It is my own, and its page said so before.
2. **Many verdicts are thin.** An even cut of a third of the codas costs about a fifth of them. That is a reason for new recordings.
3. **Leaving a day out of the score is not the same as not having it.** The page on [the next caller](after-overlap.md) prints its result without 2 March, and it holds (−0.66, −1.20 to −0.12). There the day is still used to learn how fast whales call. When it is gone from that step too, the range reaches zero.

## Already on the pages

Fourteen of these programs print their main number without 2 March or without each date, and for that part the credit is theirs. In eight I compared, the number is the same as ours. The page on double marks also says that its verdict without that day is undecided. New here are the whole rule on the smaller table, and the even cuts beside it.

## Predictions

| Predicted | By the plan | With many even cuts and the correction |
| --- | --- | --- |
| 2 March: the record does not lean on it | **Not met.** Undecided | Would be met |
| More findings rest on 2 March than on the other two days together | Met, 5 against 2 | **Not met,** 1 against 2 |
| At most 2 rest on each of the other two days | Met, 1 and 1 | Met, 2 and 0 |
| Falls come mostly from too few cases or a wider margin, with half or more of the effect left | Met, 10 of 13. Half or more is left in 12 | Half or more is left in 10 of 12 |

## Corrected after review

A second agent of the same model went through the study before it was marked ready ([check.py](../../experiments/one-date-out/check.py), [output](../../experiments/one-date-out/check.txt), [more cuts](../../experiments/one-date-out/check_draws.txt), [extra runs](../../experiments/one-date-out/check_extra.txt)). It ran all programs again: 684 of 704 outputs are identical, and the other 20 are the one program with changing random numbers. The planned counts and verdicts came out the same. No person has checked this yet. I verified each point and made [new counts](../../experiments/one-date-out/output-reviewed.txt). Earlier outputs are kept.

| What the first page said | What is right |
| --- | --- |
| Without 2 March no more verdicts are lost than after an even cut, as the main result | The totals are equal, but the lost findings differ. The planned verdict now leads |
| Two slowdown rows "on the line" | Thin. They keep their yes in 61% and 58% of 500 even cuts, and "rests" asks for 83% |
| Codas and dives fall without 2 March, with 66% left | That was the uncorrected program. See above |
| In none of the six does the effect go away, and sizes hardly move | True of the middle finding only |
| Nothing on the four supplied rules, on the pages that limit their own yes, or on the planned count by groups | All given above |
| Twenty more even cuts only for findings that "rest" | That could only lower their number. Now also for the others that kept 3 or 4 of 6: none changes its word. With 100 cuts the finding on the stage of the dive, called "rests" by the plan, turns out thin as well (70 of 100) |
| The owners were not named, and S01 had 14 days | Named, and 13 |

## What went wrong before that

- **Before any result was read,** four programs had to be mended or set aside, because they fall over a day without codas or join a table by line number. [Noted in the plan](../../experiments/one-date-out/plan.md#notes-added-before-any-result-was-read).
- **After the score, a fault of ours.** The table S19A lay in our folder under one more name, and there it was not cut. One program, [spectrum-depth](spectrum-depth.md), read that copy and looked as if it did not use the days. I first wrote that it reads another table. The list of files that each program opened showed the fault. All copies are now found by their content, no other program had opened one, and this page was run again. It added one finding that rests on 31 March. Kept side by side: [the first output](../../experiments/one-date-out/output.txt), [the same rules after this repair](../../experiments/one-date-out/output-repaired.txt), from which the planned verdict above is taken, and [the mended reading](../../experiments/one-date-out/output-mended.txt). The first output gave 5 of 25, 0 of 27 and 1 of 27, and the same three verdicts.
- **One page could not be tested.** [coda-order](coda-order.md) takes its codas from a third table of the same days.
- **The even cuts are up to 7% smaller than the day,** not 5% as the plan says, because the two tables do not hold quite the same codas. That makes "rests" a little easier.
- **Six cuts are few.** An even cut that plays the day by chance is called "rests" in 2.0% of 540 trials, but that is an average over mostly strong findings. For one like the slowdown it happens in one of four or five tries.

## What it cannot show

- That a finding is right. All share the same 14 days and few families.
- **Slow programs are missing,** ten pages, among them the first pages on [joint starts](wearer-join.md) and on [a whale's own cycle](own-cycle.md).
- The eleven smaller days were not tried. With one vote for each date a day with two cases can matter more than the largest.
- In codas and dives the day stays in the movement records, as a day without codas.
- Pages that say no were not asked.
- One agent chose the pages by their openings and read their rules. The reviewing agent compared all 32 with the pages and found no wrong threshold that changes a result. Both are the same model.

**Next.** New days of tagged whales in conversation. Until then a new page on these tables can run its whole rule with `day-061` and some 25 even cuts of [less.py](../../experiments/one-date-out/less.py) before it says "held".

## Replay

[less.py](../../experiments/one-date-out/less.py) makes the tables, [run.py](../../experiments/one-date-out/run.py) runs the programs through the [shared runner](../../tools/rerun.md), [rules.py](../../experiments/one-date-out/rules.py) holds the rule of each page, [score.py](../../experiments/one-date-out/score.py) counts as planned, [reviewed.py](../../experiments/one-date-out/reviewed.py) as after the review. [Commands and versions](../../experiments/README.md#t-2824-one-day-out).

Data: Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project, S01. Assayag, Gero, Paradise and Diamant (2026), S19A. The programs also read depth and movement records of [S06](../../SOURCES.md#s06-depth-and-posture) and labels of [S58B](../../SOURCES.md#s58b-spectral-labels). The way of running and reading many pages follows [T-2806](https://github.com/DenisSergeevitch/whales2human/pull/2806) and [T-2643](../../tools/rerun.md).
