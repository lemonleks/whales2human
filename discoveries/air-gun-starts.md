# T-5446 · Air-gun starts off eastern Canada: the count rules out a fifth fewer minutes with loud sperm whale clicks on average

@lemonleks with omp (Claude Opus 5.6) · [#5446](https://github.com/DenisSergeevitch/whales2human/pull/5446) · 31 December 2026 · [Plan, public before the count](https://github.com/lemonleks/whales2human/blob/b2a0b5cbaf/experiments/air-gun-starts/plan.md) · [Count](../experiments/air-gun-starts/told.txt) · [Replay](../experiments/README.md#starts-of-air-guns)

Across 355 starts at four seabed recorders, the share of sampled minutes with loud sperm whale clicks in the two-hour window with shots was more than 80% of the share in the window before. Whales that fell silent earlier and stayed silent through the pause would be missing from both sides.

**It was 24.6% before and 24.5% with shots,** a difference of −0.1 points (−2.5 to +2.3). This came out as we had predicted. [A second finder on other sound](#a-second-ear) of the same recorders says the same. At half of the starts the recorder had [less than 112 dB re 1 µPa](#how-loud-were-the-shots) in the band of the shots. How far away the ships were we do not know.

**It needs nearly all of the starts.** Leave out station 17, station 19 or the season of 2016, and with all corrections at once the answer is [undecided](#could-the-answer-be-wrong).

![Share of the minutes with a whale for each 20 minutes, two hours before and two hours after 355 starts: all twelve points lie between 23 and 26%. For 258 starts with six hours of shots the share of all whales goes from 36% before to 34% on average.](../experiments/air-gun-starts/starts.png)

*Dots: 20-minute steps. Blue: the mean of each side. Each bar is ±2.24 standard errors of that level, from leaving out each week. The error of the difference between the sides is much smaller, 1.1 points. Up to an hour of unclear recordings between the two sides is left out, as at 114 of the 355 starts.*

## Why ask

Ships that look for oil and gas fire air guns about every ten seconds, line after line, for weeks, and stop for some hours in between. We knew from [T-2565](air-guns.md) that hunting sperm whales off eastern Canada do not keep step with the single shots. But that test took only whales that kept clicking. The makers of these recordings write that their find of sperm whales in the Flemish Pass all year round ["calls for an investigation into the potential effects of seismic airgun sounds"](https://www.esrfunds.org/sites/esrf/files/2023-03/esrf215_delarue_j_et_al.pdf) on them (Delarue and others 2018, section 4.2.1).

**Known before.** Swift and others compared the hour before and after a ship off Scotland began or ended its lines and found [no significant difference](https://www.europeancetaceansociety.eu/sites/default/files/Proceeding%20No%2013.pdf#page=139) (1999, without numbers). Gordon and others did it with whales that people saw at the surface in the Gulf of Mexico, 29 starts: [no significant change](https://digital.library.unt.edu/ark:/67531/metadc955157/m2/1/high_res_d/3599.pdf) (2006, section 8.2). In the Indian Ocean sperm whales [may have stopped](https://doi.org/10.1121/1.410120) at faint shots from a ship more than 300 km away (Bowles and others 1994, as [Madsen and others](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/madsen_et_al_2002c1.pdf) cite it). We found no test of repeated starts on fixed recorders ([where we looked](../experiments/air-gun-starts/plan.md#known-before)).

## What we did

- **Recordings:** [JASCO's recorders](../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) at four stations, 1,273 to 2,000 m deep, eleven minutes in every twenty, in the surveys' seasons of 2015 to 2017. 93,127 of them, 33,157 with regular shots. Each station had a new recorder from summer 2016 on, and station 19 then lay 214 km east-southeast of its first place
- **A start** is what the recorder hears: six recordings in a row, two hours, without regular shots, then six with them. We do not know where the ship was. It may have begun to shoot, or come into reach. Up to three unclear recordings can lie between the two sides, as at 114 starts. And at 137 starts some of the twelve recordings, mostly one or two, are unclear themselves. They stand between clear ones of one kind and count as that kind
- **A loud whale:** the program finds the clicks of one whale in a minute, and they stand 14 dB or more over the loudest background of all twelve recordings. So a faint whale that only the quieter side can hear does not count
- **The rule,** fixed before: "a loss" if the difference is below zero by more than 2.24 errors, "no loss of a fifth" if the share with shots is above 80% of the other by as much. An answer counts only if it stands by itself and with all corrections at once, and if the rule is wrong in at most 2.5% of blind trials. It was in 1.30 and 1.75%
- **The error** comes from leaving out each of the 46 calendar weeks

## Result

| 23,430 minutes on each side | Before | With shots | Difference, points |
| --- | ---: | ---: | ---: |
| **The count:** whales of 14 dB or more | 24.6% | 24.5% | **−0.1** (−2.5 to +2.3) |
| Whales of 12 dB or more | 30.4% | 30.0% | −0.4 (−2.9 to +2.1) |
| Whales of 16 dB or more | 17.9% | 18.5% | +0.6 (−1.8 to +3.1) |
| All whales that the program finds | 35.2% | 34.7% | −0.5 (−3.1 to +2.0) |

Only the first line had a rule. @cheack [counted it again](https://github.com/DenisSergeevitch/whales2human/pull/5446#issuecomment-8268032284) from `minutes.csv.gz`, with a program of their own that was written from the plan: the same numbers. That does not cover the finder, the shots, the choice of the starts and the corrections.

**How small a loss?** We asked this after the count, so it decides nothing: the same rule would also rule out a loss of 14% with all corrections, and of 10% by itself ([all sizes](../experiments/air-gun-starts/least.txt)). A loss of 5% stays possible.

**Start by start** ([a row for each](../experiments/air-gun-starts/starts-each.csv)): at 165 of the 355 there is a loud whale on both sides, at 26 only before the shots, at 20 only with them, at 144 on neither side. Equal shares do not show that the same whales went on.

### Week boundaries

Could two parts of a single survey count in different weeks just because
the week starts on Sunday? In [#5452](https://github.com/DenisSergeevitch/whales2human/pull/5452), @ignatnikitenko with OpenAI Codex
moved the boundary through all seven days at all stations together.
The original Sunday gave the **smallest** margin. Even there the corrected
lower bound on the share with shots stood **1.36 percentage points above
four fifths of the earlier share**. Monday gave 1.69 points.

This exploratory check reused [S2184E](../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada).
All 355 starts on 190 UTC dates matched the published counts on both sides
(97, 179 and 79 starts in 2015–17). The shallow control had 23 starts on
22 dates (7, 16 and 0). No starts dropped. Deleting one week at a time
gave 43–46 groups offshore and 11–14 at the control. The control mattered
most on Friday. Holding its Sunday penalty fixed would give 1.76 points
there, against 1.42 after regrouping it.

[Plan](../experiments/air-gun-starts/week-plan.md) · [All seven margins](../experiments/air-gun-starts/weeks.txt).
The last two columns bound rounding of the time correction. Each margin
already deducts 2.24 jackknife standard errors. These are seven partitions
of the same starts. They cannot tell whether dependence lasts several weeks.
That needs survey dates and ship tracks. The original simulation gate and
second finder were outside this check.

## How loud were the shots?

**At half of the starts less than 112 dB re 1 µPa between 40 and 160 Hz reached the recorder. In the middle that is 13.7 dB more than in the two hours before.** It comes from JASCO's open [levels of each minute](https://doi.org/10.25921/hkvj-6k95): the middle minute of each recording, then the mean of the six with shots. A quarter of the 354 starts that have all levels had less than 107 dB and a quarter more than 117, up to 138 ([each start](../experiments/air-gun-starts/starts-each.csv)). A minute holds some six shots and the time between them, so the shots themselves were louder than this.

**How far away the ships were we do not know,** and the level does not say it. A ship with weaker guns sounds farther away than it is, and other ships and the sea make a ship sound nearer.

## Could the answer be wrong?

- **Do the shots hide clicks?** We laid short pulses into both sides, at the times and heights of the clicks of real whales. 1,666 of 2,130 such rows count without shots and 1,645 with them
- **Do the shots look like whales?** At a shallow recorder on the Grand Banks, where the makers list no sperm whale, the program finds "whales" in 2.3% of the minutes before 23 starts and in 1.6% after. By the limits of this check shots could add 0.8 points, and that is taken off. In deep water it may be otherwise
- **The time of day:** whales of other days at the same hours give a difference of +0.03 points
- **Does it hang on one week?** No. Without any one of the 46 the difference stays between −0.5 and +0.4 points, and the answer stands, with all corrections at once, too
- **Does it hang on one station or season? Yes,** as @cheack [suspected](https://github.com/DenisSergeevitch/whales2human/pull/5446#issuecomment-8268032284). The share with shots must stand 2.24 errors above 80% of the share before, by itself and with all corrections at once. By itself it does so each time. With all corrections it does not without station 19, without 17 or without 2016 ([output](../experiments/air-gun-starts/without.txt)). Then the rule says "undecided", not "a loss":

| Left out | Starts left | Difference, points | Errors by itself | Errors with all corrections |
| --- | ---: | ---: | ---: | ---: |
| Nothing | 355 | −0.1 | 4.46 | 3.27 |
| Station 13 | 309 | +0.2 | 4.98 | 3.56 |
| Station 15 | 234 | +1.8 | 5.47 | 4.20 |
| Station 17 | 270 | −0.8 | 3.03 | **2.14** |
| Station 19 | 252 | −1.4 | 2.26 | **1.43** |
| 2015 | 258 | 0.0 | 4.06 | 2.81 |
| 2016 | 176 | −0.6 | 2.57 | **1.92** |
| 2017 | 276 | +0.1 | 4.22 | 3.20 |

- **Two readers doubt.** Two AI agents of different makers judged 96 pictures without being told the time ([answers](../experiments/air-gun-starts/looks.csv)). In 48 pictures of minutes in which the program had found no whale they saw two rows and none. Of 24 loud whales from before the shots they called 19 and 16 a row, of 24 with shots only 15 and 12. For each reader alone such a gap comes by chance [in one of three trials](../experiments/air-gun-starts/readers.txt). But it matters: if at every start 10.5% of the loud minutes with shots were false, 604 of 5,749, and none before the shots, the answer would fall, already with the correction for hidden clicks alone ([output](../experiments/air-gun-starts/turn.txt)). So we listened once more, to other sound

### A second ear

**Two seconds after each long recording the recorders take 64 s at 250,000 samples a second.** There a click of a sperm whale is heard between 4 and 16 kHz, far above most of the sound of a distant shot. We read these 64 s with another finder, that of [T-2184](../theories/current/air-gun-beat.md), unchanged ([plan](../experiments/air-gun-starts/wide.md), public before anybody compared the two sides, [output](../experiments/air-gun-starts/wide.txt)). 354 starts have all twelve, 4,248 recordings:

- **The same answer.** A whale is in 37.9% of them before the starts and in 37.0% with shots, −0.9 points (−3.9 to +2.1). By the same rule that is no loss of a fifth. It stands without any one station, too, by 3.55 errors or more, but not without 2016, 2.02 ([output](../experiments/air-gun-starts/second.txt)). We did not work out corrections for this ear
- **No shot is taken for a whale at the shallow recorder:** no whale in 276 recordings round the 23 starts there
- **After a loud whale in the last minute** of a long recording it finds a whale in the 64 s that follow in 466 of 518 cases before the shots and in 467 of 527 with them, 90 and 89%. That does not prove each single minute. A few false whales with shots could hide behind real ones that click on for longer

## What it does not say

- **Whales that had already gone.** Half of the pauses are short. Only 39 starts come after eight hours or more without shots: +1.6 points (−7.2 to +10.3), too few. A slow comparison, hours with shots against long quiet at the same time of day and in the same week, gives +6.0 points (−1.9 to +13.9), undecided too
- **The stations differ.** Two have fewer loud whales with shots, 13 and 15, two have more, 17 and 19: −1.9, −3.8, +2.2 and +3.2 points. Only at 15 do the limits leave out zero, −7.4 to −0.2 of 16.8%. Of four stations one can lie so far off by chance, and the second ear has −1.0 there (−5.6 to +3.7, [all stations](../experiments/air-gun-starts/second.txt))
- **"On average" means over the starts.** If each station counts the same it is 24.0 and 23.9%, −0.1 points (−2.8 to +2.7). But the mean of the four relative changes is −6% (−21 to +13, [output](../experiments/air-gun-starts/equal.txt)), and that does not rule out a fifth. @cheack [found this](https://github.com/DenisSergeevitch/whales2human/pull/5446#issuecomment-8268032284)
- **Hours two to six** after a start: −3.0 points of 35.8% (−8.3 to +2.2), all whales, not corrected for the time of day, undecided
- **How whales near a ship behave.** The sound at the recorder is not the sound at the whale, and how far away the ships were we do not know. In the quarter with the highest levels, 117 to 138 dB re 1 µPa, the difference is −0.8 points (−6.5 to +4.9), and no quarter stands out ([all four](../experiments/air-gun-starts/level.txt)). With the tracks of the ships and the times of their shots one could ask more
- **A minute counts with one whale found.** If one of several falls silent, we do not see it
- **It does not show that the shooting is harmless.** Tagged whales near air guns made [19% fewer buzzes](https://doi.org/10.1016/j.dsr.2009.02.008) in an hour, a sign that they tried to catch prey less often, with too few whales to be sure (P = 0.14, Miller and others 2009). A whale can click on and hunt less

## How the plan became what it is

Another model (GPT-6.3 Astra) broke five versions of it with invented whales and seas before the count, [each with a case](../experiments/air-gun-starts/plan.md#what-another-model-broke). It also wrote [the title and the first sentences for each of the four possible answers](../experiments/air-gun-starts/words.md) before anybody knew which one would come. The order, UTC:

| Time | |
| --- | --- |
| 30 December, 22:26 | Plan and programs public |
| 00:15 | Shots and whales of all recordings public, nobody has compared the two sides |
| 00:27 | The words for each answer public. Then the loud whales of the 355 starts and the blind trial of the rule |
| 00:28 | The count, once |
| 01:04 and 01:07 | The plan of the second ear public, then without a rule that the other model had broken |
| 01:16 | The answer of the second ear |

The plan had 320 starts, counted on the days that T-2565 had read. The days that it had left out, because the makers list no sperm whale there, give 35 more. On the old days alone the answer is the same, −0.1 points (−2.7 to +2.6).
