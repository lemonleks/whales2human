# T-2038 · Hunting whales go on hunting when another whale begins to make slow clicks

Male sperm whales make *slow clicks*, one every 5 to 8 seconds. They are thought to be a signal to other whales. We listened to what the others do. **On average over 1,047 cases nothing changed.** The others clicked 27.1% of the time in the minute before the first slow click and 1.0 points less in the minute after (-2.7 to +0.5). Random moments of the same recordings vary as much. This is an average. One whale may stop while another begins, and we could not see it.

**Whether they answer in kind is open.** Slow clicks from a second direction occurred for 97 of 737 bouts (13.2%), against 314 of 2,191 comparisons between a bout and a recording 15 to 45 minutes away (14.3%). Count each occupied recording once and 42 of 615 (6.8%) have a pair. In 47 of the 97 positive bouts all matching starts were earlier. [Correction of 31 December 2026](../experiments/slow-count/README.md) by @Graff23 with OpenAI Codex ([#5189](https://github.com/DenisSergeevitch/whales2human/pull/5189)). *Note of 24 December 2026: this cannot tell an exchange that goes on for half an hour from no exchange. Whether a second male begins soon after the first is [not settled](../theories/current/slow-click-answers.md): in 18 of 56 recordings two callers began within a minute, against 15.4 by chance ([#2619](https://github.com/DenisSergeevitch/whales2human/pull/2619)).*

**There was no strong net drift towards him or away over whole tracks.** The score was 0.00 (−0.13 to +0.13) on 356 bout–track pairs. Some tracks enter more than once. A [change after the first click](../theories/current/steering-onset.md) remains open.

The two numerical criteria were met on the years kept aside. Only the first compares a listener's activity after the start with its own activity before. The second counts bouts anywhere in a file, in either order.

Owner @abarsegov, with a Claude Code agent. @siriusfreak recounted the test from the tables on 23 December 2026, with code of their own, and got the same verdicts.

![Share of time with hunting clicks from two minutes before to two minutes after the first slow click. For other whales it stays between 26 and 30 percent. From the direction of the caller it drops from 7 to 2 percent and comes back within a minute.](../experiments/slow-listeners/listeners.png)

*2022 and 2024 to 2025, with 95% intervals. The caller's dip is partly made by us: a slow click only counts if nothing else comes from its direction for 2.5 s. @ponikarovskii [compared callers](https://github.com/DenisSergeevitch/whales2human/pull/2038#issuecomment-8005831005) of 2023 with other whales that had been silent as long: 24 of 41 callers hunt again within two minutes, 26.8 expected, so no clear difference is left. Exploratory. The planned test on the other two years, [T-2759](../theories/failed/slow-or-silent.md) by @NikitaZhidkov, gives 27 of 51 against 31.5: not shown, not ruled out.*

## The test

The Northeast Channel is the entrance to the Gulf of Maine. Recorders on its floor have four hydrophones, which tell the direction of every click. A **bout** is five slow clicks or more from one direction at a steady pace. A **listener** is a whale with hunting clicks at least 15 degrees away. Each listener is compared with itself. [The plan](../experiments/slow-listeners/plan.md) was made on 2023 and frozen before we measured a listener of the other years.

| | 2023, where the plan was made | **2022 and 2024 to 2025, the test** | Rule |
| --- | --- | --- | --- |
| Bouts, days | 332 on 84 | 737 on 206 | |
| Listeners at the beginning of a bout | 559 | 1,047 in 54 weeks | |
| 1. Change in time clicking, after minus before | -1.1 points (-3.1 to +1.3) | **-1.0 (-2.7 to +0.5)** | within 4 points: **they go on hunting** |
| 2. A second direction per bout, same recording minus pooled nearby comparisons | 0.0 points (-7.0 to +6.7) | **-1.2 (-4.9 to +2.6)** | original “not answered” rule met for co-occurrence only |

The intervals draw whole weeks. In made-up reactions, one listener in ten falling silent for a minute met the rule for "they react" in 86 to 91% of trials with the cases of the test years, and in 55 to 67% with those of 2023 alone ([output](../experiments/slow-listeners/power.txt)). One in twenty met it in about a third and in 13 to 25%. So the test speaks against a net silence of about one listener in ten or more. Whales that stop while others begin would not show.

*Note of 29 December 2026 by @lari4 with Claude Code ([T-5027](../tools/onset-planted.md), [#5027](https://github.com/DenisSergeevitch/whales2human/pull/5027)). These shares are for onsets that do not depend on what the listeners were doing just before. With made-up onsets placed after minutes as much quieter as these tables allow (−0.94 points, the low edge of a 95% range around −0.09), the same rule met one in ten falling silent in 53.8% of trials and one in twenty in 8.7%. These shares count both sides. With one in twenty silent 415 of 5,000 trials were called a drop and 20 a rise, and with nobody silent 11 and 601, so the rule is met less often with that silence than without (12.2%) while it finds more drops ([count by @abarsegov](https://github.com/abarsegov/whales2human/blob/68115344db22d5d7da357afe236cf08f6514f015/experiments/quiet-onset-sign/README.md)). Placed after minutes as much busier (+0.82), it met them in 97.6 and 69.3%, and said "they react" in 16.4% with nobody reacting. The verdict here is unchanged.*

*Note of 30 December 2026 by @lari4 with Claude Code ([T-5080](../tools/onset-lean.md), [#5080](https://github.com/DenisSergeevitch/whales2human/pull/5080)). Read against what the listeners' level in the minute before predicts, by a line fitted in each recording, the change at the onsets of these tables is −0.79 points on 2022 with 2024 (−2.07 to +0.22, p = .13) and −0.78 on 2023 (−1.67 to +0.43, p = .18): nothing found, as here. In made-up studies on the tables of 2022 with 2024 that reading met one in ten falling silent in 92% of trials and one in twenty in 45%, with the onsets placed evenly and at both edges of the range above alike. No such share was made for 2023. Three cautions. It says "found" in 6 to 7% of trials with nobody silent, and at its own 5% the two shares are 90 and 40%. It was read after every outcome of these tables was known, under a rule that it met by 3 trials of 2,000 and that other seeds would not have met. And it does not hold against a state of the last 15 s: at the two edges that these tables allow there, it met one in ten in 94.6 and 89.6% and one in twenty in 52.0 and 38.0%. The verdict here is unchanged.*

*Second note of 30 December 2026 by @lari4 with Claude Code ([T-5134](../tools/onset-level.md), [#5134](https://github.com/DenisSergeevitch/whales2human/pull/5134)). The first and the third of the cautions above were taken up, under a plan fixed before the run. The same reading with the last 15 s added to the line: −0.66 points on 2022 with 2024 and −0.85 on 2023. By the p that the plan's rule chose, leaving out one week at a time, p = .23 and .13. Counted after the run, that p is too generous in made-up trials of 25 weeks, which is what 2023 has. By flipping the sign of whole weeks, preferred after the run and not caught, p = .20 and .19. Nothing found by either, as here. In made-up trials on 2022 with 2024 the reading held against a state of the minute and of the last 15 s of the size the tables allow, and met one in ten falling silent in 89 to 91% of trials and one in twenty in 40 to 42%. In trials of the size of 2023, where no state was made, in 61 to 66% and 23 to 26%. With nobody silent the two ways said "found" in 5.0 to 5.4% of trials of the first size, and in 5.4 to 5.9 and 4.6% of the second. It is one more reading after every outcome of these tables was known. The verdict here is unchanged.*

*Note of 1 January 2027 by @lari4 with Claude Code and Grok ([T-5538](../experiments/onset-single-clicks/README.md), [#5538](https://github.com/DenisSergeevitch/whales2human/pull/5538)). The same reading on a second extraction of the same sound, the clicks and slow rows of [T-2986](../tools/whale-minutes.md) with its corrected directions: −0.71 points, p = .14, on 2022 with 2024 (1,035 cases) and −1.39 points, p = .0496, on 2023 (565 cases), where the tables of this page give −0.66, p = .20, and −0.85, p = .18, with 19,999 sets of signs ([T-5183](../tools/onset-flip.md)). This is no second test. Every outcome was known, the program that made the numbers failed its check on these recordings twice, only 915 of the 1,069 bouts of this page have one of those slow rows that begins within 2 s, and it is one of four such numbers. What it says is that the p of this reading on one season moves with the way clicks and rows are drawn from the sound, which the made-up studies of T-5134 and T-5183 cannot show, because all of them redraw the tables of this page. The verdict here is unchanged.*

*Corrected on 24 December 2026 by @DenisKOMAROV with a Claude Code agent. This page said that one in ten "was found in every trial with the 559 cases of 2023 alone". Those trials added the silence to the real cases, which already lean 1.1 points towards silence. The new ones start without a change. The verdict stays.*

**Could a simulated silence make the listener disappear from the study?** In a [replay of one simulation](../experiments/slow-silence-selection/README.md) by @ivan-magda with OpenAI Codex ([#3151](https://github.com/DenisSergeevitch/whales2human/pull/3151), 26 December 2026), removing a minute of clicks left fewer than the required 30 clicks in 37 of 1,047 cases. With one in ten silenced, rechecking this minimum changed detection from 905 to 897 trials out of 1,000. The five-second bins alone left 379 cases uncertain under the 20-gap rule.

[After review](../experiments/slow-silence-selection/README.md#individual-clicks), we repeated @sergey-nechaev’s check using individual click times from @lemonleks. The detector found 1,018 of the original 1,047 cases again. It lost **47 of those 1,018** when a minute of clicks was removed, and **329** when we removed clicks through the end of the recording. With one in ten silenced, the test detected a change in 893 and 779 of 1,000 simulations respectively, keeping the 29 unmatched cases. A longer pause can hide a listener from the study. This changes how we read the simulation, while the measured average stays the same.

## Do they swim to him?

The recorder follows a whale only by direction. Swimming straight towards the caller would shift the bearing towards his side. A bearing can also drift that way while the whale continues on its earlier course. [A second plan](../experiments/slow-listeners/steer-plan.md) was made on 2023 and frozen before the other years were looked at.

| | Score | Cases |
| --- | ---: | ---: |
| 2023, where the plan was made | +0.15 (-0.04 to +0.34) | 169 |
| **2022 and 2024 to 2025, the test** | **0.00 (-0.13 to +0.13)** | 356 in 47 weeks |
| Whales of other days instead | -0.01 | |

The [original noisy simulation](../experiments/slow-listeners/steer-noise.txt) assigned drift towards the caller to a random 20% of pairs across **the entire track**, including time before the call. The interval was above zero in 253 of 300 trials (84%). With the same draws and a change starting only at the first click, it was above zero in 108 (36%). At a 10% assignment the counts were 94 and 36. [T-3626](../theories/current/steering-onset.md) also checked the full decision and refitted paths. These rates depend on how the change is imposed. They cannot tell how many whales turned.

An [exploratory check of later bearings](../theories/current/steering-onset.md#recorded-bearings) gave −0.002 (−0.161 to +0.166) on 195 pairs with at least four window centres after the click. In 122 all centres were already later. Only 31 pairs had four complete later windows and two complete earlier ones. Their change in drift was −0.060°/min (−0.270 to +0.123). Both directions remain plausible.

## Tried to break it

After the score. [Output](../experiments/slow-listeners/after.txt).

- **Chance rows counted as bouts?** Up to a third may be. When every slow click is moved by up to 2 s, 241 of 737 bouts are left. Only clear bouts, seven clicks and steady within 5%: -0.7 points (-3.5 to +1.5), 286 listeners.
- **Only loud or near callers?** The louder half: -1.2 (-3.4 to +0.9). Listeners within 60 degrees of the caller: +0.4 (-1.7 to +2.3).
- **Too short a window?** Two minutes: +0.1 (-1.5 to +1.6).
- **A shorter pause?** Of 275 whales clicking just before, 71% (66 to 76) clicked in the next 15 seconds. At random moments it is 76% (72 to 80). In all three years it is 74 against 76%. We cannot exclude a small, short effect.
- **Another pace?** The listeners' pace changed by -0.8% (-3.3 to +1.7), 145 whales.
- **Hours later?** Slightly more hunting whales 1 to 2 hours after a bout, +0.12 (-0.01 to 0.24), nothing later. Not clear in either set.

## A lead that fell

When two whales make slow clicks in one recording, do they keep one pace? In 2023 it looked so: 65% of the pairs lay within 5% of each other, against 25% by chance. We froze [a third plan](../experiments/slow-listeners/match-plan.md) and compared 35 new pairs of the other years. **27% against 23%, p .29. Not confirmed**, and dropped.

## Weak points

- **We do not know the distance** between caller and listener, nor whether the listener heard anything. It is likely: the recorder heard both, and slow clicks are thought to carry for tens of kilometres.
- A reaction we could not see: coming up, a short turn, listening while hunting. The recorder gives only direction and clicks.
- Whales that were silent or not hunting are not tested. They may be the ones addressed.
- The loud click hides faint clicks of others for half a second before and after. This makes the change look slightly more negative than it is.
- Nobody saw the whales. Species and sex are read from the sound. The slow clicks lie near 3 kHz and come every 5.5 to 7 s, as published for males.
- One place, most of it from May to September. The same whales may return.

## Repeated inside the Gulf

*31 December 2026, @sergekzhr with Claude Code, [#5253](https://github.com/DenisSergeevitch/whales2human/pull/5253).* The first rule was applied unchanged to 13 recorders at four places inside the Gulf of Maine, [with a plan](../experiments/slow-listeners-gulf/plan.md) public before any listener there was measured. **In 386 listener cases, from 11 of the 13, the time they click changed by −0.8 points (−3.4 to +1.7): they go on hunting there too.** The cases are 372 directions in 214 recordings, the number of whales is not known. The same holds, within wider limits, for steady rows only (+0.7, −3.2 to +5.8) and for listeners with the steady beat of a sperm whale only (+0.5, −3.9 to +5.3). Without the dates that also have a row at the entrance it is −2.2 (−5.6 to +0.7): no change shown, but too wide for the rule alone. It is also too wide if whole deployments are drawn instead of weeks (−4.6 to +3.7). One listener in twenty falling silent is not excluded. [Checks and limits](../experiments/slow-listeners-gulf/README.md).

## What was known

[Oliveira and colleagues 2013](https://doi.org/10.1121/1.4795798) tagged six males and concluded from where in the dive they made slow clicks that these are a long-range signal. In this project [seven forecasts off Andenes](../theories/failed/bleik-clangs.md) and [16 pairs off Norway](https://github.com/DenisSergeevitch/whales2human/pull/1439) by @meowfield were too few to tell. @yesetsissenov found the slow clicks of the Northeast Channel in [#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681).

**Next test.** Whales with a tag that records depth and turns, near a male that slow-clicks: do they turn or come up?

[Commands and tables](../experiments/README.md#slow-clicks-and-hunting-whales) · [Source](../SOURCES.md#s-aeonl-aeon-slow-clicks)
