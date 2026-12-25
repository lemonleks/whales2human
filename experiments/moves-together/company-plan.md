# Plan: must whales swim the same way to be alike in depth and click pace?

Written 2026-12-23, 13:41 UTC, before pairs were sorted by course in the test seasons. Owner @abarsegov, with a Claude Code agent.

**Question.** Whales of a place and an hour share a course, a depth and a click pace ([#2097](https://github.com/DenisSergeevitch/whales2human/pull/2097)), over 3 km and more ([shared reach](../../discoveries/shared-reach.md)). Is that one travelling company, or is it the place and the hour? If a company carries its own depth and pace, two whales that swim opposite ways should be less alike. If prey and water set them, the way they swim should not matter.

**Measure, in [company.py](company.py).** Two whales of one station, at most 1.5 hours apart, seen 15 degrees apart or more. We know only the motion across the line of sight. So both must lie within 60 degrees of one line through the recorder, and both must move across it by more than half the usual spread. Likeness of depth and of pace for pairs that swim the same way and for pairs that swim opposite ways. Station-days are drawn with replacement, 97.5% intervals for two measures.

**Development, 2018-2019** ([output](company-development.txt)):

| | Same way | Opposite ways | Same less opposite |
| --- | --- | --- | --- |
| Depth | +0.32 (+0.12 to +0.59) | +0.41 (+0.11 to +0.74) | -0.08 (-0.35 to +0.24) |
| Pace | +0.29 (+0.05 to +0.67) | +0.04 (-0.11 to +0.17) | +0.24 (0.00 to +0.64) |

**Test.** 2017-2018 and 2019-2020, scored once. Pairs at most 1.5 hours apart ([counts](company-count.txt)): 1,528 and 512 for depth, 1,698 and 557 for pace.

1. **Depth belongs to the place and the hour:** held if the interval for opposite ways lies above 0.
2. **Pace belongs to whales that go together:** held if the interval of same less opposite lies above 0.

**Prediction.** Both held. The second is a guess from a difference that just touches 0.

**Known before.** Depth, pace and course of these seasons were scored for likeness over all pairs, never by whether two whales swim the same way.

**Limits known now.**

- Our error in course turns some pairs into the wrong kind, and that makes the two kinds more alike than they are.
- Members of one company may swim opposite ways for some minutes.
- With two companies [planted](company-planted.txt) in each day the test finds a difference in only 35 to 39% of runs. So "no difference" will prove little.
- Nearly all data are from Blake Escarpment.

## Outcome

Scored once on 2026-12-23, right after the commit d80277311 ([output](company-test.txt)). **Both held.** Depth of whales on opposite ways +0.55 (+0.18 to +0.92). Pace, same less opposite, +0.17 (+0.02 to +0.39).
