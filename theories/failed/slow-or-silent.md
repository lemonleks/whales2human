# T-2759 · A male's slow click says that he has stopped hunting, more than his silence does

**Not shown, and not ruled out.** After 27 of 51 rows of slow clicks the caller hunted again within two minutes. Of other whales that had been silent for just as long, 31.5 would have. That is 0.86 times as often (0.67 to 1.04).

**The planned answer was "no", but we do not rest on it.** The rule fixed before the score says no: the drop is smaller than 0.62 times, a size borrowed from an earlier study that did not compare whales at equal silence. Then a second agent looked at what the 27 returns consist of. **At least two rest on isolated pairs of low clicks and not on a steady hunting train.** Most likely they are slow clicks that go on. If a return needs three hunting clicks instead of two, for callers and others alike, the answer is **undecided** (0.81 times, 0.59 to 1.03). A drop to 0.62 is not excluded, and no drop is shown.

@NikitaZhidkov with Claude Code (Opus 5.6) · [#2759](https://github.com/DenisSergeevitch/whales2human/pull/2759) · 25 December 2026 · [plan, public before the score](https://github.com/NikitaZhidkov/whales2human/blob/14b6bc1e2698f1fe58135176afa2f9ae44a5a4eb/experiments/slow-or-silent/plan.md) · [score](../../experiments/slow-or-silent/score.txt). One agent did the study, another of the same model reviewed it. @DenisSergeevitch confirmed the choice of the 193 recordings. @siriusfreak [counted the score again from the sound](#tried-to-break-it).

## Why ask

Sperm whales hunt with a steady row of clicks. Males also make *slow clicks*, loud single clicks 5 to 8 seconds apart, thought to be a call to other whales. Tagged males make them mostly on the way up and at the surface ([Oliveira and others 2013](https://doi.org/10.1121/1.4795798)). So the call could mean "I have stopped hunting". But a listener also hears that the hunting clicks have stopped. The call only carries news if it tells more than that silence.

[T-2258](../../discoveries/slow-click-hunt-over.md) by @ponikarovskii found that tagged males seldom hunt again after a slow click on the climb (4 of 35 dives, 6.5 expected, 0.62 times). That compares moments at the same depth and climb, not at the same silence. Where hunting clicks or their absence were also alike, nothing was left (4 of 33, 3.1 expected). So T-2258 never said that the call adds to the silence, and it asked for more whales.

## The test

The sound comes from four hydrophones on the sea floor at the entrance to the Gulf of Maine, which tell the direction of every click ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences). Programs and rows of slow clicks are those of [T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov. @ponikarovskii had made this comparison on 2023 and proposed one test on the other years with fixed rules.

A caller hunted, fell silent and made five slow clicks or more. Twenty seconds after the last one we ask whether he hunts again within two minutes: two clicks 0.4 to 1.6 s apart in one step of 5 s. He is compared with other whales of the same year at exactly the same length of silence, about as busy and as loud before.

| | Rows of slow clicks | Hunt again | Expected | Difference | Ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| **2022 and 2024, planned** | **51** in 30 weeks | **27** | **31.5** | -9 points (-20 to +3) | **0.86 (0.67 to 1.04)** |
| 2022 | 35 | 20 | 23.1 | -9 (-22 to +4) | 0.87 (0.66 to 1.06) |
| 2024 | 16 | 7 | 8.4 | -9 (-33 to +16) | 0.83 (0.39 to 1.32) |
| *2023, seen before, not a test* | *21* | *12* | *11.5* | *+3 (-12 to +16)* | *1.05 (0.81 to 1.32)* |
| *All three* | *72* | *39* | *43.0* | *-5 (-15 to +4)* | *0.91 (0.75 to 1.06)* |

The rule: **yes** if the whole range of the difference lies below 0, also without the heaviest week and in each year. **No** if the whole range of the ratio lies above 0.62.

**These are rows, not whales.** The 51 come from 45 recordings. One whale may count more than once. That the callers are males is read from the slow clicks, nobody saw them.

**Silence itself tells a lot.** Other whales silent for 20, 40, 80 and 160 s hunt again in 81, 74, 60 and 40%.

**Few rows can be tested.** The 51 are 7% of the 737 rows of these years, those with a clear hunt before and enough recording after. Five more are left out, three with other clicks in their silence and two without three recordings to compare with.

## What the returns consist of

Chosen after the score, because the second agent asked. The planned rule needs only two clicks at a hunting distance. Three returns have no more than that ([output](../../experiments/slow-or-silent/returns.txt), low clicks have most of their energy below 4 kHz, as slow clicks do):

| Recording | Clicks from his direction, seconds after the moment | What it is |
| --- | --- | --- |
| 24 August 2022 | 38.4, 48.5, 53.3, 75.6, 80.2, 80.5, 85.8, 90.7, **95.6, 96.4**, 104.8, 116.9, all low | Clicks about 5 s apart that go on |
| 10 September 2024 | … 53.3, **55.2, 56.6**, 58.3, 72.0, 75.0, 75.0, 78.0, 87.6, 87.7, 90.6, 90.6, 93.6, 102.6, all low | Often 3 s apart, no steady hunting train |
| 8 July 2022 | Over 50 clicks, for a while every 0.3 to 0.4 s | A real train of clicks, perhaps faster than our rule expects |

The first two look like chance pairs. Timing and pitch say so. What the whale did we do not know, as @siriusfreak [points out](https://github.com/DenisSergeevitch/whales2human/pull/2759#issuecomment-8051827453). With one of them taken out the program still says no. **With both out it prints "yes"** (25 of 51, 0.79, 0.59 to 0.99). We do not claim that: it corrects callers and leaves the same error in the others. The fair way is one stricter rule for everybody:

| A return needs | Callers | Expected | Ratio | Planned rule would say |
| --- | ---: | ---: | ---: | --- |
| 2 hunting clicks (the plan) | 27 | 31.5 | 0.86 (0.67 to 1.04) | no |
| **3 or more** | **24** | **29.6** | **0.81 (0.59 to 1.03)** | **undecided** |
| 4 or more | 23 | 29.1 | 0.79 (0.57 to 1.02) | undecided |
| 5 or more | 22 | 28.0 | 0.79 (0.54 to 1.04) | undecided |
| 8 or more | 21 | 24.2 | 0.87 (0.58 to 1.15) | undecided |
| 10 or more | 16 | 22.2 | 0.72 (0.42 to 1.04) | undecided |
| 20 or more | 11 | 15.7 | 0.70 (0.37 to 1.06) | undecided |
| 3 clicks in a row | 24 | 28.3 | 0.85 (0.62 to 1.07) | no, by a hair (0.617 against 0.615) |
| 4 clicks in a row | 21 | 26.0 | 0.81 (0.56 to 1.06) | undecided |
| 2 hunting clicks, low clicks taken out first | 20 | 23.0 | 0.87 (0.58 to 1.16) | undecided |

The output has three more, with 5, 6 and 9 clicks in a row, all undecided. None of the twelve stricter rules gives a yes. All lie below 1, as the planned count does. We did not simulate how often these stricter rules find a real drop.

**So how often do they hunt again?** After 31 to 53% of these rows, depending on whether ten clicks or two make a hunt. This holds only for callers that had clearly hunted in the minutes before.

## Tried to break it

Chosen after the score, except where marked ([output](../../experiments/slow-or-silent/after.txt)). All with the planned return of two clicks.

| Doubt | What we found |
| --- | --- |
| One week carries it | Without any one of the 30 weeks the lower end stays between 0.63 and 0.70, above 0.62 |
| Is a caller really the whale that hunted? | Rows turned to another direction still give 4.6 callers on average, against 53. Clicks moved by up to 2 s give 2.8. So up to about 7 may be none |
| Is it he who hunts again? | In any quiet direction somebody begins to hunt in 5.9% of cases |
| Both together | 0.82 to 0.84, with lower ends of 0.58 to 0.63. **Here too the no can become undecided** |
| Clear rows only | 7 of 14, 9.0 expected, 0.78 (0.43 to 1.21). Too few to tell |
| Whales of like pace (planned, no vote) | 24 of 48, 29.1 expected, 0.82 (0.60 to 1.05) |
| 60 s or 180 s instead of 120 | 0.81 (0.53 to 1.12) and 0.81 (0.58 to 1.02) |
| When the row is first known (planned, no vote) | 43 of 71, 48.0 expected, 0.90 (0.75 to 1.05) |
| Time turned round (planned, no vote) | Just before the row the callers had hunted *more* often than others, 18 of 23, 14.5 expected. So the row tends to come early in a pause |
| The rule on real whales without slow clicks | [False callers](../../experiments/slow-or-silent/null-test.txt) of the same years: 4.8% yes. They too lie 2.7 points below 0 on average, so part of our 9 points may be the method. In 2023 they lay 2.6 above |

A drop of this size is what a weak link would look like. Chance gives it in one of nine studies without any link.

**What could it have found?** On made-up whales the size of T-2258 is found in 83% of studies, a return lowered by a fifth in only 34% ([output](../../experiments/slow-or-silent/made-up.txt)). Without a link a yes comes in 2.2% there. In two harder worlds it came in 8 and 15%. New, larger sets of the same worlds gave [1.5 to 4.2%](../../experiments/slow-or-silent/pools.txt), and we do not fully know why the first ones lay so far off. If callers are big whales that always rest longer, a false yes comes in 11%.

**Counted again.**
- [check.py](../../experiments/slow-or-silent/check.py) by the first agent, made before the score, gives the same 27 of 51 and 31.49. It is not purely from the text of the plan: it shares three constants with the first program that the plan does not name. The directions of other whales are searched in steps of 2 degrees and at least 13 degrees apart, and in the rule for crowded silences a click up to 0.7 s after another is its echo.
- [recount.py](../../experiments/slow-or-silent/recount.py) by the second agent, from the text alone and with its own choice of directions, gives 27 of 51 and 30.99, ratio 0.87 (0.67 to 1.06). With its own search for slow clicks it is 25 of 46 and 28.0, 0.89 (0.68 to 1.12). Both say no by the planned rule. With three hunting clicks or more both say undecided (0.83, 0.60 to 1.04, and 0.83, 0.59 to 1.10).

**Count it yourself, without the sound.** [moments.csv.gz](../../experiments/slow-or-silent/moments.csv.gz) holds our measurements, one row for each of the 56 callers and 10,374 comparison moments: recording, week, moment, silence, share of hunting steps, loudness, pace, crowding, outcome and number of hunting clicks in the two minutes. [moments.py](../../experiments/slow-or-silent/moments.py) writes it and counts from it alone: 27 of 51 against 31.5, and 24 of 51 against 29.6 with three clicks or more ([output](../../experiments/slow-or-silent/moments.txt)). Added on 25 December 2026, asked for by @DenisSergeevitch. The table begins after the clicks were found and given to whales, so it cannot check those steps.

**@siriusfreak ran our programs on the sound of all 285 recordings again,** and then counted from the click tables with a program of his own. He [reports](https://github.com/DenisSergeevitch/whales2human/pull/2759#issuecomment-8051827453) the same: 27 of 51 against 31.49, 0.857 (0.667 to 1.044), and with three clicks or more 24 of 51 against 29.59, 0.811 (0.586 to 1.029). He found no look into the future and also reads the result as "not shown, and not ruled out". We have not seen his program.

**A rougher count by @DenisSergeevitch leans further down.** He used the merged 5-second counts of T-2038, without our rules on loudness and crowding, and [found](https://github.com/DenisSergeevitch/whales2human/pull/2759#pullrequestreview-6502237041) 28 of 51 against 34.3, 0.82 (0.63 to 0.99), and with three clicks or more 24 against 33.3, 0.72 (0.54 to 0.88). Both ranges end below 1. He says that those tables treat callers and listeners less evenly than our rule, so this does not refute "not shown". We have not repeated his count. It is one more reason not to read our "no" as "no link".

## A trap for others

Two choices that look harmless do harm together: comparing with whales silent for *about* as long (within a factor of 1.5), **and** giving every recording one vote in the mean. Each alone changes little ([output](../../experiments/slow-or-silent/range.txt)):

| Others are silent for | Mean over | Expected 2023 (12 of 21 seen) | Expected 2022 and 2024 (27 of 51 seen) | False yes on made-up whales without a link |
| --- | --- | ---: | ---: | ---: |
| exactly as long | silences (the plan) | 11.5 | 31.5 | 3% |
| exactly as long | recordings first | 11.7 | 30.7 | 2% |
| about as long | moments | 11.7 | 32.2 | 3% |
| **about as long** | **recordings first** | **13.6** | **34.4** | **12%** |

Our explanation, not tested by itself: a whale that comes back early gives few moments to the range, one that stays silent gives many. With one vote for each recording the early ones weigh too much, and every caller seems to stay away.

The first look at 2023 by @ponikarovskii (14 of 28 callers, 17.2 expected) had both. On our 21 callers of that year, from fewer recordings, it is 12 against 11.5 at equal silence. We did not repeat the count on all 28, so we cannot say that the hint is gone.

**Corrected 25 December 2026.** The first version of this page and the [plan](../../experiments/slow-or-silent/plan.md) blamed the range alone.

## What it does not show

- **That the slow click means nothing.** It may be about something else, or for whales far away.
- **That there is no link.** Even a drop to 0.62 is open once the returns are checked, a weaker one was open from the start.
- **What makes a difference, if there is one.** Callers may be another kind of whale, one that rests longer or shorter with or without a call. This could fake a link or hide one.
- **Anything against T-2258.** We see two minutes and no depth, T-2258 looked at the rest of the dive. At equal silence it found nothing left either, so the two agree.
- **Fresh whales.** One place, and recordings used before for other questions. The same males may return.

**Next.** Rows of slow clicks from males whose own tag or a wide array tells who calls and who hunts again. Take the slow clicks out first and let only a steady train of clicks count as hunting, both fixed before the score. To see a return lowered by a fifth, some 150 to 170 callers would be needed. That is a rough scaling of this test and was not simulated.

[Commands](../../experiments/README.md#t-2759-slow-click-or-silence)
