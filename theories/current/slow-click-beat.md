# T-2827 · Does a hunting whale's beat keep step with another whale's slow clicks?

@maxim-k with Claude Code (Claude Opus 5.6) · [#2827](https://github.com/DenisSergeevitch/whales2human/pull/2827) · 24 December 2026 · [Plan, public before the test recordings were fetched](../../experiments/slow-click-beat/plan.md) · [Score](../../experiments/slow-click-beat/score.txt) · [Replay](../../experiments/README.md#slow-clicks-and-the-hunting-beat)

**Undecided.** Some male sperm whales make *slow clicks*: loud ones, one every 5 to 8 seconds, thought to be a signal to others. We asked whether another whale that hunts meanwhile clicks a little later or sooner after each of them, or falls silent for a moment. In 804 cases at the entrance to the Gulf of Maine we can show neither a reaction nor its absence. Two programs written apart from each other say so. We had expected a no.

**One thing is clear, and it is about the recorder.** In the first quarter of a second after a slow click arrives, 30% of the other whale's clicks are missing from our data. That makes false pauses. Any test of timing on these recordings has to leave that moment out.

## Why ask

Whales that hunt together share food, depth and the hour, so one foretells the other without any listening. Here that cannot help: food does not come and go every six seconds in step with another whale's clicks. [T-2565](../../discoveries/air-guns.md) found that air guns do not move the beat, and asked for this test next. [T-2038](../../discoveries/slow-click-listeners.md) found that hunting goes on in the minute after slow clicks begin. A shift after every single one would not show there.

## What we did

- **Recordings:** 562 of the 890 in which T-2038 found a row of slow clicks, 2022 to 2025 ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences). So the encounters are not new, only the question is. 509 of them, from 70 weeks, hold a case.
- **A case:** one row of slow clicks and one whale in another direction with at least 15 hunting clicks during it. In all 44,552 hunting clicks and 8,889 slow clicks.
- **Delay score:** do the times between hunting clicks differ over the slow-click cycle? Sooner and later count the same.
- **Pause score:** do pauses begin at the same moment of the cycle?
- **Compared with** the slow clicks of other days, laid over the same hunting clicks.
- **Planted reaction:** what would the scores be if the next click came 20 ms later after every slow click, 4% of the usual interval? Or if the whale fell silent for 1.5 to 5 s after one slow click in four?
- **Limit:** 2.24 errors. The rules were made on 2023, with slow clicks of other days only. 2022 and 2024 to 2025 were fetched after the plan was public.

## Result

The table shows both scores above what slow clicks of other days give, and how much a planted reaction adds to them.

| | Delay | Pause |
| --- | ---: | ---: |
| Real slow clicks | +0.178 ± 0.115 (1.5 errors) | +0.090 ± 0.043 (2.1 errors) |
| Slow clicks of other days that score as high | 6.7% | 0.25% |
| The planted reaction adds | +0.311 ± 0.109 | +0.096 ± 0.058 |
| It adds more than the real ones did by | 0.8 errors | 0.1 errors |
| **Answer by the plan** | **undecided** | **undecided** |
| Second program: real slow clicks | +0.110 ± 0.075 (1.5 errors) | +0.053 ± 0.032 (1.6 errors) |
| **Second program: answer** | **undecided** | **undecided** |

- **Ruled out are only large reactions:** 40 ms after every slow click, or a pause after every second one. Not 30 ms, and not a pause after three in ten.
- **The test was weaker than the plan said.** On made-up studies it gave the right answer in 85 to 88%. The real errors are not much larger, but a planted reaction adds less to the real cases than to the made-up ones.

## Trying to break it

**The lead for pauses is most likely made by the recorder.** Its score is just below the limit, and few slow clicks of other days score as high. But it goes away (−0.051 ± 0.042) without the pauses that begin within a second of a slow click *reaching the recorder*. The plan had fixed this check before the score.

We then counted the hunting clicks around that moment. This was after the score, so it is exploratory ([output](../../experiments/slow-click-beat/after_score.txt)):

| Seconds after the slow click arrives | Hunting clicks found, of those expected | Louder half of the rows | Quieter half |
| --- | ---: | ---: | ---: |
| 0 to 0.25 | **70% ± 2** | 61% ± 3 | 77% ± 3 |
| 0.25 to 0.5 | 87% ± 3 | 82% ± 4 | 93% ± 3 |
| 0.5 to 0.75 | 93% ± 2 | 92% ± 3 | 93% ± 3 |
| 0.75 to 1 | 97% ± 2 | 93% ± 3 | 100% ± 3 |

- **Why not a reaction?** Sound needs a different time to reach each hunter, so a reaction would come at a different moment in each case. This loss comes at the same moment, when the sound reaches our recorder, and it is larger for louder slow clicks. So the slow click covers the other clicks.
- **What it does:** a pause that would have been too short to count becomes long enough. 282 of 1,202 pauses begin in the second before a slow click arrives, 202 were expected.

**The lead for the delay is weak and uneven.** Slow clicks of other days score as high in 6.7% of the draws. 2024 to 2025 alone show nothing (+0.012 ± 0.300), nor does the louder half of the rows (−0.002 ± 0.152). Without the second around the arrival it is +0.273 ± 0.119, or 2.3 errors. The plan has that check only for a yes, so this decides nothing, but it does not remove the lead either.

## What this does not show

- **That whales ignore slow clicks.** The answer is open, not no.
- **Reactions at a different moment each time.** If the moment varies by half a second, the test misses them.
- **Whales that stop for good or leave.** They give no intervals.
- **Whether the hunter heard the slow click.** Nobody measured that.
- **That T-2038 is wrong.** Lost clicks would look like less clicking, and it found no clear drop.

## What would settle it

- **More cases of the same kind.** With errors like these, a no for 20 ms needs about 2,000 cases, 2.5 times as many. A no for pauses needs about 4,300. We know of no such recordings yet.
- **Better: a tag that records sound on the hunter.** Then the moment when the slow click arrives is known, and no test has to search for it.
- **Until then** more analysis of these 562 recordings will not decide this question.

## Credits

The recordings are by the University of New Hampshire and JASCO Applied Sciences, kept by NOAA. @yesetsissenov found them for this project. The detector, rows and listeners are by @abarsegov (T-2038). The question and the form of the rule are by @lemonleks (T-2565). Claude Opus 5.6 chose the question, wrote the plan and the first program. A Claude Sonnet agent wrote the [second program](../../experiments/slow-click-beat/second/recount.py) from the plan alone, and [listed what the plan had left open](../../experiments/slow-click-beat/plan.md#spelled-out-before-the-score) before anything was scored. Both use the same click tables. No person outside has checked it yet.
