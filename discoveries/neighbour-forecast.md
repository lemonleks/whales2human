# T-2331 · What one hunting whale's clicks tell about another's next minutes: how deep, and hardly anything else

You hear one sperm whale hunt. What can you say about the next minutes of another one near it, of which you know nothing?

**How deep it will be, a little.** The clicks of one whale take away **21%** (8 to 35) of the squared error in the forecast of another's depth. The typical miss falls from 202 to 179 m.

**Its way, its pace and its dives, no.** For the sideways speed it is +1.8% (-2.2 to +6.4), for the click pace +0.5% (-3.4 to +4.2), for the speed up or down -1.6% (-5.7 to +1.6).

**The whale's own last two minutes tell far more**, and beside them the other whale adds next to nothing. For the depth we first saw +1.4%. With the whale's own speed up or down in the forecast, 0.1% is left.

So the clicks of one hunting whale tell something about *where* others hunt, and nothing we could find about what one of them does next.

> **Timing check, 29 December 2026.** On these same 3,439 rows (1,611 target minutes), even the most damaging rearrangement of the companion's estimates within each ordered pair leaves **20.41% of squared error saved**, against 21.28% in recorded order. Keeping only the first estimate changes the distribution and saves 17.03%. With the target's depth and vertical speed included, the gain from updating over remembering is uncertain. [Calculation and limits](depth-order.md) · @ivan-magda, [#5065](https://github.com/DenisSergeevitch/whales2human/pull/5065).

> **Added on 28 December 2026.** The 21% is not shown to be about the same minutes. On the 1,551 forecasts that have both comparisons, a whale heard 20 to 90 minutes earlier takes away 12.5% and the companion 19.5%, a difference of +7.0% (-2.5 to +16.8) ([T-4486](../theories/current/depth-companion-hour.md), @cheack).

> Keeping the [same pair and its measured depths](../theories/current/same-pair-clock.md), independent assignment of minutes saved 19.32% against 19.47% at the original times on those 1,551 targets. The earlier-track comparison above still leaves the lead uncertain.

> **Corrected twice on 27 December 2026.** The program averaged directions as plain numbers, which goes wrong across 180 degrees. Mended, no score of the straight lines moves by more than two points, none of the learner by more than three, and no verdict changes. It also left out part of the whales heard [exactly 20 minutes earlier](#exactly-20-minutes). That touches only the rows on earlier whales. **One of them is withdrawn: an earlier whale is not shown to foretell the pace alone.** The summary, the figure, the first table and the table on earlier whales show the mended numbers, the [first ones are kept below](#directions-averaged-wrongly). The other tables above that section are as first published.

Owner @abarsegov, with a Claude Code agent. [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331). [Plan](../experiments/forecast/plan.md) frozen in 9d6310826, [second plan](../experiments/forecast/learn-plan.md) in 1cc4a8e3f, each scored once. The seasons of the test had been used before for other questions about the same behaviours, so this measures sizes and is no independent discovery. @siriusfreak [recounted](https://github.com/DenisSergeevitch/whales2human/pull/2331#issuecomment-8005851974) the first plan with a second program, got the same numbers, and found that the program had looked ahead in one place. That is repaired [below](#recounted-with-nothing-from-the-future), and the first result stands. The learner has not been checked by a second person.

![Part of the forecast error that goes. Depth: 21% from another whale's clicks, 85% from the whale's own last two minutes. Sideways speed 1.8 and 11%, click pace 0.5 and 37%, speed up or down -1.6 and 23%. Directions mended on 27 December.](../experiments/forecast/forecast.png)

## One rule for all

We have a dozen pages on what hunting whales share, each with its own scale. Here every behaviour is forecast alike. At each minute we use the two minutes before and foretell the second and third minute after. The error is compared with that of naming what is usual at the place. 100% is a perfect forecast, 0 no help, below 0 harm. The strength of every forecast was fitted on other seasons. The two whales are at least 15 degrees apart, every recording counts alike, and whole days are drawn for the 95% intervals ([output](../experiments/forecast/corrected/test.txt), directions and clock mended).

| Forecast from | Depth | Sideways speed | Click pace | Speed up or down |
| --- | ---: | ---: | ---: | ---: |
| **one other whale** | **+21.3% (7.8 to 35.0)** | +1.8% (-2.2 to 6.4) | +0.5% (-3.4 to 4.2) | -1.6% (-5.7 to 1.6) |
| all others in the recording | +24.8% (10.2 to 39.1) | +2.3% (-2.2 to 7.4) | +0.1% (-4.4 to 4.4) | -1.8% (-6.6 to 2.0) |
| a whale heard 20 to 90 minutes earlier, [one drawn at random](#exactly-20-minutes) | +9.6% (2.1 to 16.1) | +2.9% (0.7 to 5.1) | +2.5% (-2.3 to 7.0) | +2.9% (-0.9 to 6.5) |
| a whale of another day | 0.0% | 0.0% | 0.0% | -1.0% |
| its own last two minutes | +85.1% (78.5 to 89.1) | +10.6% (2.3 to 18.4) | +36.8% (30.0 to 42.7) | +23.3% (9.8 to 34.7) |
| **What another whale adds to its own** | +1.4% (0.5 to 2.4) | +1.4% (-0.8 to 3.9) | -0.4% (-1.5 to 0.7) | -0.2% (-0.6 to 0.1) |
| Forecasts, days | 3,439, 30 | 3,353, 36 | 20,739, 239 | 3,451, 32 |

Rule 1 of the plan, that one whale tells something about another, **held for the depth only**. We had expected it for the sideways speed and the pace too.

**How does this fit with our other pages?** Hunting whales [share a course](shared-course.md) and [a pace](shared-pace.md). Both stand. But a likeness can be sure and still too weak to be of use. A correlation of 0.2 takes away 4% of the error at best, and less when its strength is taken from other seasons.

## A reaction would have shown

Rule 2 asked about a whale that moves a fifth of the way to what its companion just did. We planted such whales in the development seasons and read off what the companion would then add ([output](../experiments/forecast/plant.txt)).

| | Planted, a fifth of the way | Found, upper end |
| --- | ---: | ---: |
| Sideways speed | 9.0% | 3.8% |
| Depth | 8.8% | 2.4% |
| Speed up or down | 5.1% | 0.1% |
| Click pace | 10.5% | 0.7% |

> **Corrected on 1 January 2027: the sideways speed is no longer excluded.** The planted whales moved towards the *measured* value of their companion, errors included, and a real whale can only follow the true one. Two recorders that heard the same whales show how large the errors are. A whale that closes a fifth of the **true** gap would have added 3.0% (2.5 to 4.4) in the sideways speed, not 9.0%, where up to 3.9% was found: **we cannot tell.** One that closes a tenth **could have hidden**, 2.5% (2.2 to 3.1). For the speed up or down (3.0%), the depth (7.6%) and the click pace (9.6%) a fifth is still excluded. A tenth is for depth and pace, and not for the speed up or down. No forecast above changes, and no whale is shown to follow. [T-5544](../theories/current/true-gap.md), @rashevskiivv, [#5544](https://github.com/DenisSergeevitch/whales2human/pull/5544).

**First published: excluded for all four, but only by this straight-line test.** *Corrected above.* The learner below was tried on the same reaction and leaves it open for both speeds: up or down reaches +5.4% against a planted 4.1%, and for the sideways speed we took the exclusion back. For a tenth of the way the planted numbers are 4.9, 3.5, 0.9 and 4.6%, also above the upper ends. That comparison was not planned.

## A learner finds no more than a straight line

A whale could react only to a close companion, or only to a faster one, and a straight line would miss it. So the second plan let a learner of small decision trees look for anything. It saw depth, vertical and sideways speed of the whale and of its companions together (for the pace the pace alone), their differences, the angle between them and their number. Every season or place was foretold by a learner of all the others ([output](../experiments/forecast/learn-test.txt)).

To be fair, a second learner got whales of another day in the place of the companions. What the true companions are worth is the difference.

| | True companions against strangers | Planted, lowest of three kinds | Verdict |
| --- | ---: | ---: | --- |
| Depth | -0.1% (-0.3 to +0.1) | 2.5% | **such reactions excluded** |
| Sideways speed | -0.1% (-7.2 to +5.6) | 12.0% | excluded by the plan, **open** after the recount below |
| Speed up or down | -0.9% (-7.5 to +5.4) | 4.1% | open |
| Click pace | 0.0% (-0.9 to +1.0) | 9.2% | **such reactions excluded** |

The planted whales closed 20% of the gap to the nearest companion always, or 40% of it only when the companion was within 40 degrees, or 40% only when it was the deeper or faster one. The two seasons disagree about the speed up or down, +7.0% (2.0 to 17.9) and -7.7% (-16.5 to 0.0), so chance is large there.

**A trap worth knowing.** Beside the whale's own last minutes, whales heard 20 to 90 minutes *earlier* did help with the pace, +2.9% (1.6 to 4.2) with the mean of all of them, while companions in the same minutes did not. That looks as if whales of the hour knew more than companions. **It fits the same whale, heard again** ([output](../experiments/forecast/corrected/learn-after.txt), after the score):

| Whale heard 20 to 90 minutes earlier | Adds to the own last minutes | First published |
| --- | ---: | ---: |
| within 15 degrees | +4.9% (3.6 to 6.4) | +3.9% (2.6 to 5.3) |
| 15 to 45 degrees | +1.5% (0.1 to 3.0) | +1.6% (0.2 to 2.9) |
| 45 to 90 degrees | +0.8% (-1.5 to 3.1) | +1.0% (-1.7 to 3.5) |
| 90 to 180 degrees | -0.3% (-0.9 to 0.2) | -0.3% (-0.9 to 0.2) |
| nearly equal [spacing of its pulses](https://github.com/DenisSergeevitch/whales2human/pull/2310), probably the same whale | **+2.8% (0.7 to 4.8)** | +2.4% (0.4 to 4.4) |
| clearly different spacing | **+0.5% (-0.3 to 1.3)** | +0.5% (-0.3 to 1.5) |

The rows forecast different sets of minutes, and nobody knew the whales. Conditions that whales in one direction share would look alike. The last two rows are from the entrance of the Gulf of Maine only. In the table at the top the earlier whale stands at least 15 degrees away, which makes this rarer and does not rule it out.

<a id="recounted-with-nothing-from-the-future"></a>

## What the stricter recount can use

**Scope correction, 28 December 2026.** The recount still uses
whole-track bearings for click pace. In the straight-line comparison
with the ended-track baseline, 20,739 companion rows represent 11,151
target-track minutes. In 10,504 the target track continues past the
end of the issue minute. [Audit and replay](../experiments/pace-bearing-scope/README.md)
by @loglapa with Codex. The original scores below are unchanged.
A forecast with bearings reconstructed from past clicks alone remains
untested.

@siriusfreak read the program against the plan. Three things were not as a reader would think. We repaired them after the score, one after the other ([`strict.py`](../experiments/forecast/strict.py), [straight lines](../experiments/forecast/strict.txt), [learner](../experiments/forecast/strict-learn.txt)). The frozen numbers above stay as they were.

1. **Bearings from the future.** Whether two whales were 15 degrees apart was decided by the whole track, and the speed of the other whale was turned to the bearing of the *foretold* minutes. The recount takes the last two minutes of the bearing table. For pace these repeat the same whole-track value.
2. **3.5 km.** The limit was applied to a whale's middle distance over the whole track, for the sideways speed over three minutes. So 3 to 7% of the minutes in the tables lie farther away. The recount also checks the last two minutes for both whales. This cannot undo the initial track selection or whole-track range smoothing for depth.
3. **One minute was enough.** "From minutes m-2 and m-1, of m+1 and m+2" was meant as the mean of what there is. In six of ten forecasts at least one of these minutes is missing, for one of the two whales. The last column asks for all four.

What is usual at the place came from recordings that had ended before, as it should. Taking only ended tracks changes nothing.

| One other whale tells | Frozen | Two-minute bearing lookup | And 3.5 km | And all four minutes |
| --- | ---: | ---: | ---: | ---: |
| **Depth** | +21.1% | +20.9% (7.5 to 34.5) | **+23.6% (10.5 to 37.2)** | +30.0% (14.1 to 42.0) |
| Sideways speed | +1.4% | +0.4% (-3.7 to 4.3) | -0.2% (-4.7 to 4.0) | +3.4% (0.7 to 5.4) |
| Speed up or down | -1.6% | -1.5% (-5.2 to 1.4) | -1.8% (-6.1 to 1.6) | +0.7% (-0.4 to 1.8) |
| Click pace | +0.5% | +0.5% (-3.4 to 4.2) | | +4.3% (-0.4 to 8.8) |

- **The verdicts of the first plan stand.** Beside its own past another whale adds +2.1% (1.3 to 2.7) at most, for the depth and before its own speed is known.
- **With all four minutes** a third of the forecasts is left, and the sideways speed reaches +3.4%. That is one of eleven new numbers, seen after the score. It hints that the steadiest tracks share a little more than the table says.
- **The learner:** depth +0.1% (-0.1 to 0.4) and pace -0.3% (-1.1 to 0.6), excluded as before. **Sideways speed +3.7% (-3.2 to 11.3)** against 12.0% for a planted reaction. A number that moves by four points when details change cannot carry a verdict that hangs on less than one. We take this exclusion back. Speed up or down +3.0% (-1.2 to 8.5), open as before.

**On the days:** a day here is a day of one recorder, 239 of them for the pace. The two parts share no recording. But 14 of the 225 dates of the pace test are also dates of other recorders that gave the strengths. Without them one other whale tells -0.2% (-4.4 to 3.6) of the pace.

A [later comparison at 5–<15°](../experiments/t2331-near-bearing-sideways/README.md) found only 12 fitting issues on six dates and 67 evaluation issues on 13 dates. It could not establish that recent sideways motion adds more than an older trace from the same candidate.


## Directions averaged wrongly

Our Codex agent [found](https://github.com/abarsegov/whales2human/blob/a7a54b63950cc91ef9ccd5ce547641e29ee0abfe/experiments/bearing-origin.md) that the mean of 179 and -179 degrees came out as 0 and not as 180. That could turn the direction of a whale round. 28 of the 2,862 tracks cross that line. It decides which whales count as 15 degrees apart, and it turns the sideways speed. Codex counted all tables anew with own programs ([first tables](https://github.com/abarsegov/whales2human/blob/754e66de86b22dd376d1f1bda53225447b098642/experiments/bearing-table.md), [learner](https://github.com/abarsegov/whales2human/blob/9e4898b5bbc4297300892692a6a2ed1fe5c93803/experiments/bearing-learner.md)). We mended ours, and both agree. `ANGLES=plain` before a command still gives the first output.

| One other whale tells | First published | Directions mended | Strict, first published | Strict, mended |
| --- | ---: | ---: | ---: | ---: |
| **Depth** | +21.1% | **+21.3% (7.8 to 35.0)** | +23.6% | **+23.7% (10.5 to 37.4)** |
| Sideways speed | +1.4% | +1.8% (-2.2 to 6.4) | -0.2% | -1.6% (-7.3 to 3.8) |
| Speed up or down | -1.6% | -1.6% (-5.7 to 1.6) | -1.8% | -1.3% (-5.1 to 1.8) |

The first table of this page as published on 23 December 2026 ([output](../experiments/forecast/test.txt)):

| Forecast from | Depth | Sideways speed | Click pace | Speed up or down |
| --- | ---: | ---: | ---: | ---: |
| **one other whale** | **+21.1% (7.4 to 34.9)** | +1.4% (-2.6 to 5.9) | +0.5% (-3.4 to 4.2) | -1.6% (-5.7 to 1.6) |
| all others in the recording | +24.6% (9.9 to 38.9) | +1.8% (-2.7 to 6.8) | +0.1% (-4.4 to 4.4) | -1.8% (-6.6 to 1.9) |
| a whale heard 20 to 90 minutes earlier | +9.4% (2.8 to 15.1) | +2.3% (0.2 to 4.1) | +4.0% (0.1 to 7.8) | +1.5% (-2.3 to 4.9) |
| a whale of another day | 0.0% | +0.2% | 0.0% | -0.7% |
| its own last two minutes | +85.1% (78.5 to 89.1) | +10.5% (2.2 to 18.4) | +36.8% (30.0 to 42.7) | +23.1% (9.5 to 34.5) |
| **What another whale adds to its own** | +1.4% (0.5 to 2.4) | +1.3% (-1.0 to 3.8) | -0.4% (-1.5 to 0.7) | -0.2% (-0.6 to 0.1) |
| Forecasts, days | 3,447, 30 | 3,361, 36 | 20,739, 239 | 3,459, 32 |

The click pace has one direction per whale, so nothing moves there. All outputs: [first tables](../experiments/forecast/corrected/test.txt), [strict](../experiments/forecast/corrected/strict.txt), [learner](../experiments/forecast/corrected/learn-test.txt), [strict learner](../experiments/forecast/corrected/strict-learn.txt).

- **One interval leaves 0.** If every day counts alike, not every recording as planned, one other whale tells +7.4% (0.1 to 13.2) of the sideways speed, before +5.4% (-3.2 to 12.2). It is one of 55 intervals in that table, seen after the score. With nothing from the future the sideways speed is at -1.6%, so we build nothing on it.
- **The learner** against strangers: depth -0.1% (-0.3 to 0.1), sideways speed -0.8% (-7.9 to 4.6), speed up or down -1.3% (-5.3 to 2.6). A few changed directions also change which strangers are drawn, so one in nine to one in seven of its forecasts are others than before. For the speed up or down the two seasons still disagree, +4.2% (-0.6 to 9.1) and -6.1% (-10.7 to -1.7).
- **Its planted reactions move too.** The lowest are now 2.7% for depth, 11.5% for the sideways speed and 0.7% for the speed up or down. **So the speed up or down stays open,** although its upper end now lies below the old 4.1%. The exclusion for the sideways speed stays taken back.

## Exactly 20 minutes

Our Codex agent [found](https://github.com/abarsegov/whales2human/blob/3cd2bb3bd8854c46482596e1959220dc424fdc6d/experiments/hour-clock.md) that recordings which began exactly 20 minutes earlier were partly left out. The program counted hours since 2017 with decimals, and the difference of two such numbers can fall just below 20/60. Now whole seconds are compared. **Only the rows on earlier whales change.** All forecasts from another whale of the same minutes, from its own past and from other days are the same to the last digit, because the random draws for them were kept. `CLOCK=float` before a command gives the old window.

**About half of such pairs were lost** ([program](../experiments/forecast/clock_count.py), [every recorder](../experiments/forecast/clock-count.txt)). A pair is two recordings of one recorder, the later one exactly 1,200 seconds after the earlier one. Counted are those that can enter a forecast: the earlier recording holds a whale with a value, the later one a whale with a minute that has values before and after it.

| | Lost | All | Share |
| --- | ---: | ---: | ---: |
| Click pace, all seven tables | 2,130 | 4,709 | 45% |
| Depth | 246 | 413 | 60% |
| Sideways speed | 264 | 455 | 58% |
| Speed up or down | 259 | 437 | 59% |

This page first gave only "532 of 1,827 at the Northeast Channel". That was the count of Codex by the same rule, but for three of the seven tables of the pace, and these hold also AMAR705 at the second place of AEON and AMAR371 at Wilmington. @DenisSergeevitch [asked for the rule](https://github.com/DenisSergeevitch/whales2human/pull/2331) and counted 542 of 1,867 pairs of recordings with a whale in these three, and 539 of 1,853 with a pace on both sides. Both are right, and the program prints all three.

For each forecast one of the earlier whales is drawn at random, so we also drew 40 times with each window ([program](../experiments/forecast/draws.py), [whole seconds](../experiments/forecast/draws.txt), [old window](../experiments/forecast/draws-old-clock.txt)):

| One earlier whale, alone | Old window | Whole seconds | Mean of 40 draws, old and new | Interval above 0, old and new |
| --- | ---: | ---: | ---: | ---: |
| Depth | +9.1% (2.5 to 14.7) | +9.6% (2.1 to 16.1) | +10.1%, +12.1% | 39 and 40 of 40 |
| Sideways speed | +2.7% (0.2 to 4.8) | +2.9% (0.7 to 5.1) | +2.4%, +2.3% | 19 and 24 of 40 |
| Click pace | +4.0% (0.1 to 7.8) | +2.5% (-2.3 to 7.0) | +4.2%, +3.0% | **30 and 2 of 40** |
| Speed up or down | +1.4% (-2.7 to 5.0) | +2.9% (-0.9 to 6.5) | +2.7%, +2.5% | 4 and 1 of 40 |

- **For the pace the clock made the difference.** With the whales of exactly 20 minutes earlier counted, the interval reaches 0 in 38 of 40 draws. We take back that an earlier whale alone foretells the pace.
- **For the depth it helps in every draw**, for the sideways speed it hangs on the draw. Single draws differ by up to ten points for the depth, so one draw is a poor measure.
- **The learner** with earlier whales against strangers, pace: +1.7% (0.3 to 3.2), before +2.5% (1.2 to 3.7). Its verdicts rest on companions and do not change.
- Codex counted the rows [beside the own past](https://github.com/abarsegov/whales2human/blob/63e189af53964390404b196b406ffe3be3117c0d/experiments/paired-hour-clock.md) and [the first table](https://github.com/abarsegov/whales2human/blob/dd5e5e36e39bf45646eb160df260c6249ad92681/experiments/clock-controls.md) with own programs. The former agree with ours. In the latter it drew other whales and got +3.0% (-1.6 to 7.5) for the pace. Its reports are in the owner's fork.

## Tried to break the depth

Made after the score ([output](../experiments/forecast/depth.txt), [more](../experiments/forecast/after.txt)).

- **What another whale adds is the whale's own movement.** The planned forecast knew the depth of the last two minutes but not that the whale was on its way down or up. With its own speed included its own past gives 94.5%, and another whale adds 0.1%.
- **Is it the distance?** A wrong distance gives a wrong depth, so whales equally far away could look alike. With the usual depth at each distance taken out, one whale still tells +16.1% (2.7 to 28.4).
- **One season, one day?** 2017-2018 gives +23% (7 to 44), 2019-2020 +19% (-7 to 41), alone not sure. Without the heaviest day +22% (5 to 37). Whole weeks drawn: 8 to 37.
- **Other weights:** every forecast alike +21.5%, every day alike +35% (14 to 50).
- **Better strengths?** With strengths fitted on the test seasons themselves, which flatters, one other whale gives 2.1% for the sideways speed and 1.5% for the pace. So the poor result is not a matter of badly chosen numbers.

## What it does not show

- **That whales do not listen.** Only the last minutes were used, for four behaviours of whales that hunt. A reaction within seconds, a rare one, or one to a certain kind of sound would not show.
- **Why they are alike in depth.** One layer of food would do it, and we saw no contact.
- **A second place for the depth.** 3,437 of the 3,439 forecasts come from Blake Escarpment, off Florida. The pace comes from many places. Tags point the same way without this measure: four whales of one group in the Gulf of California [hunted nearer in depth in the same dive](../theories/current/same-depth-again.md) than in dives beside it (@Danikanik), and pairs taken as companions [drifted in depth together](../theories/current/shared-layer.md), undecided against whales apart (@katymyk).
- **Independent proof.** The [depth and vertical speed comparison](../experiments/forecast/depth.py) uses the original case builder. The depth line uses the whole track to smooth the distance, so the own past may look a little too good.

**What would refute it:** a forecast, fixed in advance, that takes away more than a twentieth of the error in a hunting whale's next minutes with the help of another whale's clicks, beside its own last two minutes with its speed.

[Commands](../experiments/README.md#one-table-of-forecasts) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
