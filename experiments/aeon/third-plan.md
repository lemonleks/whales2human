# Plan: a third look inside the Gulf of Maine, for the common course and the shared pace

Written on 2026-12-23, 21:24 UTC, while the first 45 seconds of each hour of these recorders were being searched for clicks. No whale in them had been tracked, no direction and no pace was known. Owner @abarsegov, with a Claude Code agent.

## Why

Two samples disagree. The common course inside the Gulf was +0.37 (0.24 to 0.56) at first and then [+0.24 (-0.08 to +0.41), not confirmed](again-test.txt). The shared pace was +0.24 (-0.08 to +0.46) at first and then [+0.40 (0.25 to 0.52), held](again-pace-test.txt). A third sample can say which of the two repeats.

## Recordings

NOAA, AEON, four hydrophones on the sea floor, 16 kHz ([S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)). An earlier look read a few seconds of about one file in 24 to see whether whales are there. Nothing else was read.

| Recorder | From, to | Files | Share of the sampled files with 30 clicks or more |
| --- | --- | ---: | ---: |
| AEON5 AMAR378, Wilkinson Basin | July 2021 to January 2022 | 12,387 | 33 of 517 |
| AEON4 AMAR509, Jordan Basin | February to August 2021 | 13,727 | 11 of 573 |

**Not independent in one respect:** AEON4 AMAR679 and AEON3 AMAR495 ran in the same months as AEON5 AMAR378 at other places. The first had 219 whales together with two others and gave 22 pairs on two days, the second had three whales. Large males may come back in other years.

## What is scored

Everything as in [again-plan.md](again-plan.md) and [again-pace-plan.md](again-pace-plan.md): hours, clicks, whales, pairs, weights, weeks, seeds, strangers. The programs are not changed. Both recorders together, each line once.

1. **Common course:** `python3 again.py score third-tracks.csv.gz`, first line.
2. **Shared pace:** `python3 inner.py third-tracks.csv.gz third-pace.csv`, the line "2. shared pace, number of whales taken out" of all recorders together.

**Rule for each:**

- **Held:** the 95% interval over weeks lies above 0, and whales of other days reach the score in at most 2.5% of the draws.
- **No verdict:** fewer than ten weeks with a pair.
- **Not confirmed:** everything else. If the interval also ends below +0.30, the value of all recorders so far, we say that it is smaller here than we thought.

**What we will say about the Gulf.** A question that has held in two of three samples counts as held twice. One that held once in three is not a finding for us any more, whatever the three together give, and the title of its page will say so.

**Can it be seen?** With weeks drawn from all recorders heard so far, +0.30 passes in 68% of tries with 8 weeks, 71% with 12 and 75% with 20 ([output](third-power.txt), [program](third_power.py)). A few heavy weeks carry most of the weight, so more weeks help little. If there is no common course it passes in 3 to 8%, more than the 2.5% it should. The second condition is there for that.

**We expect** the pace to hold and the course to be a coin toss.

**Without a vote:** second and third sample together, all samples together, each recorder alone, pairs 25 degrees apart or more, without the heaviest week, every pair, day and week alike. The change of a known male from alone to in company ([company-plan.md](https://github.com/abarsegov/whales2human/blob/claude/company-pace/experiments/who/company-plan.md)) in this sample alone.

## What it cannot say

That whales follow or hear each other. A current, a slope or food would give a common course and a common pace too.
