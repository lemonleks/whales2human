# Plan: whose earlier course foretells the course of a whale, its own or that of another?

Written on 2026-12-23 after the scores for the [pace](plan.md). Nobody had put a pulse spacing beside a course outside 2022 when this was committed. Owner @abarsegov, with a Claude Code agent.

## Why

Inside the Gulf of Maine whales of one recording tend to swim the same way ([#2233](https://github.com/DenisSergeevitch/whales2human/pull/2233)). @siriusfreak [showed](https://github.com/DenisSergeevitch/whales2human/pull/2233#pullrequestreview-6483641163) that about half of that is there between recordings of one day too: "either the same whale is being re-heard, or a current or situation lasts hours, and the test can't separate them". The spacing of the pulses can separate them.

It is also the question of the project, asked of movement: does another whale tell where this one will swim, beyond what its own past tells?

## Measure

[`way.py`](way.py), in this commit. Whales, spacings, the lag of 12 to 90 minutes and the weights are those of [the pace](plan.md): every foretold whale counts once, whole weeks are drawn.

- **Course:** the drift of the bearing over its error, cut at 3, from the published tracks, as in the tests of the common course. Whales on bearings a and b that swim alike drift by z and about z cos(a - b).
- **Foretold:** the mean of z cos(a - b) over the earlier whales. Likeness is the sum of drift times foretold drift over the sum of its size: +1 always the way foretold, 0 no relation.
- **Two whales: more than 0.5 ms apart, not 0.3.** In 2022 whales 0.3 to 0.5 ms apart were a little too common within 90 minutes. Some may be one whale measured badly, and that would look like a common course.

## Development, 2022, entrance ([output](way-development.txt), [more](way-development-after.txt))

Its own earlier course +0.51 (0.36 to 0.63). Another whale's +0.12 (-0.13 to +0.32). With 0.3 ms it was +0.26 (0.05 to 0.42), which is why we do not trust 0.3. A course is kept for an hour and a half, then the likeness is gone.

## Recordings

| | Whales with their own past | with another whale's | with both |
| --- | --- | --- | --- |
| **Main test:** the six recorders inside the Gulf of [inside-plan.md](inside-plan.md) | 408 | 259 | 177 in 19 weeks |
| Second test: the entrance, 2023 to 2025 | 348 | 401 | 112 in 29 weeks |

**What we know already:** every course, and how alike whales are within and between recordings, all taken together. Not known: anything about courses of recognised whales. We counted the whales above without looking at a course, and mixed the drifts among the whales to learn the noise: +-0.18 for another whale alone and +-0.24 beside the own past inside the Gulf.

## Rules, in this order, for each test by itself, all 95%

1. **Its own earlier course foretells the course:** likeness above 0. If not, no verdict on the rest.
2. **Another whale's earlier course foretells it:** likeness above 0. If it holds inside the Gulf, the common course there outlives one recording and is not one whale heard twice.
3. **Beyond its own past:** share of another whale in a least squares fit with both. Above 0: it adds. Upper end below 0.2: it adds little or nothing. Otherwise open.

**We expect** all three to hold inside the Gulf, as whales there share a course. At the entrance we expect only the first, as no common course was confirmed there. Fewer than 80 whales or ten weeks: no verdict.

**Without a vote,** by [`way_after.py`](way_after.py): two whales from 0.3 and from 1 ms, others 12 and 25 degrees away or more, other lags, each recorder, pairs of one recording that are surely two.

## What it cannot say

- **No contact.** Others that add something may meet the same current, slope or food. That is a shared situation, not a signal.
- A drift is not a course. Whales nearer than others drift faster, and a whale that swims straight at the recorder does not drift.
- North of the recorders is unknown, so we do not know which way they swim.

## Outcome, added after the score

Inside the Gulf: rule 1 held, rule 2 held by a hair (+0.27, from +0.003), rule 3 open. At the entrance all three held, against our expectation. Rule 3 had a hole that we saw only afterwards: a drift is measured so badly that another whale seems to add something even if it does not. The [page](../../discoveries/own-course.md) therefore claims rules 1 and 2 only.

## Three rules that stood only in the code, added on 2026-12-23 after the score

@ponikarovskii wrote a second program from this text alone and had to look them up. Nothing was changed. From the text alone rule 2 gives +0.25 (0.03 to 0.46) and +0.20 (0.04 to 0.35), the same verdicts.

- **A trace of the other's spacing** ([`who.py`](who.py)): a peak within 0.12 ms of it that is at least 4 times the scatter high and at least 15% of the whale's own best peak.
- **The error of a drift** ([`far.py`](../adeon/far.py)): that of a straight line through the bearings of overlapping windows, with its variance doubled because half of each window is shared, with a scatter of at least 0.05 degrees, and at least four windows.
- **A week** begins on Sunday at 0:00 UTC, counted from 1 January 2017. Moved by one to three days the lower end inside the Gulf falls to -0.003 to -0.021.
