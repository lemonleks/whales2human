# T-2768 · Do sperm whales recorded on one day off Dominica click at a similar pace?

@vectorvp with Claude Code (Opus 5.6) · [#2768](https://github.com/DenisSergeevitch/whales2human/pull/2768) · 25 December 2026 · [Plan, public before the score](../../experiments/pace-dominica/plan.md) · [Output](../../experiments/pace-dominica/score.txt) · [Checks after the score](../../experiments/pace-dominica/after.txt) · [Replay](../../experiments/README.md#pace-on-one-day-off-dominica)

**Open. No sign of it was found, but this measure is too loose to say no.** Whales in different recordings of one day were as unlike in pace as whales of different days: likeness 0.01, 95% range 0.00 to 0.19, p .44, where 0 is strangers and 1 the same pace. In the Gulf of Mexico it is 0.15 ([T-2666](../../discoveries/pace-hours-apart.md)). That is still inside our range.

## Why ask

Whales that hunt in the same hours in the Gulf click at a slightly similar pace. Any claim that one whale's clicks change another's has to beat that likeness. We asked whether it is there in another sea, among females and young of known families. This is no test of listening.

## The planned test

The open table of [Mevorach and others 2025](../../SOURCES.md#s120-dominica-pulse-intervals) gives click times and pulse intervals in boat recordings of 2015 to 2023. We took its trains of even clicks by the unchanged rule of [T-1646](../failed/size-pace.md): 709 trains, 290 recordings, 64 dates. Two recordings of one day are compared with two of different days, inside one family sheet, one year and one kind of recording. Only trains whose pulse intervals differ by 0.15 ms or more count, so that most pairs are two whales.

| | Likeness (95% range) | p | Pairs of recordings, dates |
| --- | ---: | ---: | ---: |
| **All, the vote** | **0.01 (0.00 to 0.19)** | **.44** | 399, 36 |
| Systematic recordings only | 0.01 (0.00 to 0.23) | .41 | 271, 29 |
| First clicks of a dive only | 0.00 (0.00 to 0.36) | .47 | 128, 22 |
| Pulse intervals 0.60 ms apart or more | 0.10 (0.00 to 0.43) | .18 | 191, 28 |
| Ranks in place of paces | 0.00 (0.00 to 0.15) | .68 | 399, 36 |

By the plan YES needed p ≤ .05 and NO an upper end below 0.15. It is neither, so **OPEN**. No year, no family sheet left out and no date left out makes it a YES (p .17 or more). A second program, written from the words of the plan by an agent that had not seen the first, gives the same 709 trains and 399 pairs, the same score, p .43, 0.00 to 0.16 and OPEN ([output](../../experiments/pace-dominica/second.txt)).

## What the plan missed

**The same whale is hardly like itself in this measure.** After the score we compared trains *inside* one recording.

| Mean product of paces, 0 = strangers | |
| --- | ---: |
| One recording, same pulse interval, mostly one whale | +0.16 (−0.01 to 0.33) |
| One recording, 0.15 ms or more apart | +0.25 (0.07 to 0.42) |
| One recording, 0.30 ms or more apart | +0.19 (−0.03 to 0.44) |
| Two recordings of one day, 0.15 ms or more apart | −0.02 (−0.08 to 0.04) |
| Two different days | −0.05 |

A train here is short, 18 clicks or 9 seconds in the middle, and pace swings within minutes. So two recordings of a day can hardly be more alike than +0.2, even if every whale kept one pace all day. Our plan said that a likeness of 0.44, as found on tags by [T-2003](day-pace.md), could not be missed. **We withdraw that sentence.** T-2003 took the pace of whole hunts at a known depth. Short trains are another measure, and the two numbers cannot be set side by side.

## Where the plan was open

An agent that saw only the words of the plan wrote the second program and listed what the words leave open. **Two of these choices would turn OPEN into NO,** so the verdict is a close call. Both programs had made the same choice without knowing of each other, and we keep it.

- **After the common pace of a date is added, are the paces made standard again?** We do so, because the real score does. Then 4.2% of 8,000 made-up studies with a likeness of 0.15 score as low as the real one, and the limit is 2.5%. Without that step it is 2.1%, a NO.
- **A blank at the end of a file name.** `CETI23-041` stands on two sheets, once with a blank behind it. It is one recording entered twice, with 354 click times in common. We leave it out, as T-1646 does. Read as two names it gives an upper end of 0.13, a NO.

The upper end itself moves between 0.16 and 0.19 with the random numbers. A NO would mean little here anyway, for the reason above.

## A lead

What likeness there is belongs to the same few minutes and not to the day: trains of one recording are more alike than trains of two recordings of that day by +0.27 (0.08 to 0.45). At 0.30 ms or more it is +0.22 (−0.02 to 0.48), no longer sure. In the Gulf whales heard at once were alike by +0.52 ([the pace of the hour](../../discoveries/pace-of-the-hour.md)). **Do not read this as whales keeping time with each other.** One hydrophone mixes whales, and pulse intervals are read with errors, so a part of these pairs is one whale counted twice. We looked at this after the score.

## Limits

- Files of 2022 and 2023 give no hour. For 2015 and 2016, recordings 0.5 to 3.1 hours apart give +0.02 (−0.17 to 0.21), 74 pairs. That is the comparison made in the Gulf, and it decides nothing.
- 34 of the 64 dates stand on more than one sheet or in both kinds of recording. We treat these as independent, so the range is a little too narrow.
- Depth, stage of the dive, food and noise are not in the table.
- Some eight families of one population. Others had used these recordings for other questions.

## Next

Follow each whale through a whole recording, so that a pace rests on minutes and not on 9 seconds. **First show that a whale is then like itself,** +0.5 or more between two halves of a recording. Only then compare the days again, under a new plan.
