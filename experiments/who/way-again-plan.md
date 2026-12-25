# Plan: does the earlier course of a surely different whale foretell a course, on three more recorders?

Written on 2026-12-23, 20:02 UTC. The clicks of the first of these recorders were being searched. No whale was tracked and no pulse spacing measured. Owner @abarsegov, with a Claude Code agent.

## Why

Inside the Gulf of Maine the earlier course of another whale foretold a course in [our test](way-inside.txt), +0.27, but only on the edge: 0.00 to 0.53. @ponikarovskii and we found that another seed or one week less can undo it ([output](way-edge.txt)). Three recorders there had been overlooked ([their first plan](../aeon/again-plan.md)). They can say whether it was luck.

## Every limit, so that the program can be written from this text

1. **Whales, their bearings and drift:** as in [the first plan](../aeon/again-plan.md), points 1 to 3, but the drift z is taken over the whole track of a whale, cut at 3. Whales with a click pace only, as before: `pace.py table`.
2. **Spacing of the pulses:** highest peak of the mean cepstrum between 4.3 and 9.0 ms, if it is 12 times the scatter or more and at least twice the next peak ([`who.py`](who.py)). Otherwise the whale has no spacing and does not count.
3. **Another whale:** spacings more than 0.5 ms apart, and neither whale shows a peak of 4 times the scatter and 15% of its best peak within 0.12 ms of the other's spacing.
4. **Earlier:** another recording of the same recorder that began 0.2 to 1.5 hours before.
5. **Foretold drift** of a whale: the mean of z2 times the cosine of the difference between the two mean bearings, over all other whales of that time.
6. **Likeness:** sum of drift times foretold drift over all foretold whales, divided by the sum of its size. A whale with two strong numbers weighs more.
7. **Interval:** whole weeks of one recorder are drawn, hours since 1 January 2017, 0:00 UTC, divided by 168 and rounded down, 4,000 draws, numpy's default_rng(0), 95%.

Command, once: `python3 way.py score jordan2022 wilkinson2023 basin2021`, the line "another whale's". `way.py` and `who.py` got the names of the new recorders and no other change. On the old six they give the published output.

## Rule

- **Held:** the interval lies above 0.
- **Smaller than we said:** the interval lies below +0.27.
- **Open:** everything else.
- **No verdict:** fewer than 80 foretold whales or ten weeks. We count them before the score, with `way.py count`, which uses no course.

**This may well stay open.** With as many whales as before, an effect as large as before passes in about half of the tries. We ask all the same, since it is the only other sample there is.

**We expect** a positive number and an open verdict.

**Without a vote,** by [`way_after.py`](way_after.py): another whale 12 and 25 degrees away or more, its own earlier course, and the old and new recorders together. The last contains the test that gave rise to this one and is no confirmation.

## What it cannot say

As before: a common course is no contact, and a drift is not a course.
