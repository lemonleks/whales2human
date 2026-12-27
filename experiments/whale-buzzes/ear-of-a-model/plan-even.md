# A witness that is no model: is there an even row of clicks in the sound?

Written on 27 December 2026, 18:58 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the count.

**Why.** So far AI models judge the [likely buzzes](../../../tools/whale-buzzes.md): two by lists of clicks, and one [by ear](plan.md). In a buzz the clicks of one whale follow each other evenly, every 20 to 100 ms or so, and this can be reckoned from the sound itself. Clicks of several whales at once are just as dense, but not even.

**The measure** ([even.py](even.py), the 3,028 sounds of [moments.csv](moments.csv)). How far each millisecond stands out of the 41 around it, cut off so that a loud click counts no more than a faint one. Then, for windows of 0.4 s: how much more like itself this is after one and after two steps than after a half and after one and a half, for steps of 15 to 99 ms. An echo does not make it, because it comes only once.

| Made-up sounds (`even.py try`) | How even | Step |
| --- | ---: | ---: |
| A faint click every 35 ms | 0.60 | 34 ms |
| The same among loud usual clicks | 0.59 | 34 ms |
| As many clicks without order | 0.18 | |
| Usual clicks, each with an echo after 60 ms | 0.16 | |
| Only noise | 0.18 | |

**What is counted.** For each row of the table the most even window at its seconds, and how many of the 777 empty moments are less even at the same seconds of their own sounds. **A row is even, if it is more so than 95% of them.** By chance that is 5%.

- The 778 likely buzzes, the 944 rows between, the 380 that both readers call none: which share is even, with 95% ranges from draws of whole dates of a place. The sounds of the pilot do not count
- The likely buzzes by loudness, and without Blake Escarpment
- The 777 pairs: is the row more even than the empty moment on the same track, at the same seconds? By chance in half
- The step from click to click of the even ones

**No verdict.** The number stands beside what the ear hears, and each row of the table gets how even it is. If fewer than half of the likely buzzes are even, that is said in the first lines of the page.

**And once the ear has heard all:** what it hears in empty moments, is that even? And the likely buzzes that it does not hear, are they? Compared with the empty moments in which it hears none.

**What we have seen before.** The 84 sounds of the pilot. We tried 18 settings on them: windows of 0.4, 0.7 and 1 s, three limits for loud clicks, two shortest steps. In all of them a likely buzz was more even than an empty moment in 91 to 96% of the comparisons. We took the one with 96%. We have looked at no other sound of the list in this way. So we expect that about 70 to 80% of the likely buzzes are even.

**What it will not say.** That it is a buzz of a sperm whale: dolphins and some machines are even too. That a row which is not even is none: a faint one drowns in the noise, one with a changing pace blurs, and steps under 15 ms are not asked for.

## Outcome, 27 December, 19:02 UTC

([output](even.txt), one line for each row of the table: [even.csv](even.csv))

| | Even | More even than so many empty moments, on average |
| --- | ---: | ---: |
| **778 likely buzzes** | **57%** (48 to 66) | 83% |
| 944 rows between | 31% (25 to 38) | 67% |
| 380 that both readers call none | 7% (4 to 9) | 51% |
| By chance | 5% | 50% |

In 82% (79 to 86) of the 777 pairs the row is more even than the empty moment on the same track. From click to click it is 24 ms in the middle of the even ones, a tenth lies under 16 and a tenth over 65.

**Less than we had expected** (70 to 80%), and it is one place that makes the difference: **away from Blake Escarpment 91% of 174 are even (85 to 96), there 47% of 604.** Looked at afterwards ([output](crowd.txt)): against the empty moments of the same places it is 88 and 49%, so this is not the reason. At Blake many whales click at once. With the clicks of an empty moment of Blake over them, 71% of the likely buzzes of the other places stay even in the place of 93%. *(What follows here was wrong, see the corrections at the end:)* So the crowd hides a part of it. The rest can be that these buzzes are fainter or of another pace, or that more of the rows there are none. This measure can not tell.

*19:11 UTC, looked at after the count.* The crowd is not the reason. With at most one whale followed within 15 s of the row 55% of 53 are even at Blake and 92% of 64 at the other places, with three whales 57 and 93%. Ten of the likely buzzes at Blake are in the table of both recorders there, 281 m apart: in three of these pairs both are even, in six neither is, in one only one. So it lies in the sound and not in a chance of one recorder. Then we drew twelve uneven ones of Blake by lot and looked at their pictures. In several there is an even row, but a slower one, with a click every 120 to 250 ms. Our measure asks only for steps up to 99 ms.

## Second measure: slower rows

Written on 27 December 2026, 19:11 UTC, before its count, and before anybody had looked at an answer of the two models with ears.

**The same for steps of 88 to 252 ms** (`even.py slow`), in windows of 1.2 s, each click drawn out over some 9 ms, because a slower row is less exact. On made-up sounds a click every 180 ms gives 0.31, and 0.30 among the usual clicks of two whales. As many clicks without order give 0.19, two whales alone 0.16, noise 0.21. We tried six settings on the 84 sounds of the pilot, in which a likely buzz was more even than an empty moment in 83 to 88% of the comparisons, and took one with 84% that parts the made-up sounds best.

**What is counted.** As above, with the same 95%: which share is even at a quick step, at a slow one, and at either. For "either" each of the two must be over 97.5%, so that chance stays at 5% or less. The empty moments are counted against each other as well, so one sees what chance gives.

**What we expect.** At Blake either step in 60 to 75%, elsewhere no more than now, 90%.

**What it would mean.** Biologists call a row a buzz or creak when its clicks follow each other quickly, often in under 0.1 s, but not all draw the line at the same place. Our readers saw clicks at a quarter of the usual pace or less, and that lets slower rows in. So each row of the table gets its step, and whoever uses it can draw their own line.

**And for the ears we now expect,** before looking: at Blake Escarpment they hear a buzz in fewer of the likely ones than elsewhere, GPT-6.3 Astra in 50 to 75% against 80 to 95%, and there more often where a quick even row is.

## Outcome of the second measure, 27 December, 19:14 UTC

([output](slow.txt), [slow.csv](slow.csv))

| | Quick step | Slow step | Either |
| --- | ---: | ---: | ---: |
| Likely buzzes of Blake Escarpment, 604 | 47% (39 to 55) | 13% (9 to 18) | 43% (34 to 52) |
| Of the other places, 174 | 91% (85 to 96) | 46% (32 to 63) | 88% (81 to 94) |
| Rows between, 944 | 31% (26 to 38) | 24% (20 to 29) | 35% (29 to 42) |
| Rows that both readers call none, 380 | 7% (4 to 9) | 7% (4 to 11) | 7% (4 to 11) |
| Empty moments, each against the others, 777 | 5% | 6% | 5% |

**Our explanation failed.** At Blake we had expected 60 to 75% at either step, it is 43%. Some slower rows are there, but they do not make the difference.

**What does part them is how many clicks a second our program had found** ([output](crowd.txt), looked at afterwards). At Blake 16 of 100 rows with fewer than 12 clicks a second are even, 80 of 214 with 12 to 18, 94 of 173 with 18 to 25, and 93 of 117 with 25 or more. At the other places 9 of 12, 32 of 39, 48 of 51 and 70 of 72. So about half of the likely buzzes of Blake have no witness here, and the thin rows hardly ever have one. That does not make them false: a row can lose clicks to the noise and to other whales. The two models with ears, and the second recorder at Blake, can tell more.

## Corrections, 19:17 UTC

Our adviser (GPT-6.3 Astra) counted all 2,222 rows again in its own way and got the same numbers. It also found this:

- **The step that fits best is not always the step from click to click.** Three or five times the true one fits as well. The column `every_ms` now holds the shortest part that fits nearly as well: on made-up rows with a click every 10 to 90 ms it is right in 12 of 12 each time. It changes 18 of the 442 even ones and hardly the numbers: 24 ms in the middle, a tenth under 16, a tenth over 62 ([output](pace.txt))
- **One echo does not make a row even, several can.** Usual clicks with one echo pass in 0 of 24 tries, with three echoes at equal distances in 13 of 24. Two steady tones 40 Hz apart always pass. An empty moment on the same track has the same echoes, and there the row is the more even one in 82% of the pairs
- **The crowd of Blake is no part of the reason that we can name.** Clicks from empty moments of the *other* places do nearly the same: 79% stay even, with those of Blake 69% (drawn anew). So the test shows that added clicks harm the measure, and not that the crowd does it at Blake
- **The windows reach beyond the row.** For 25 of the 442 even ones the middle of the best window lies outside of it. If all that is compared must lie inside, 431 are even in the place of 442, 55%
- **It is no proof that a row is a buzz.** The rows were picked for being dense. The measure adds that they are regular as well
