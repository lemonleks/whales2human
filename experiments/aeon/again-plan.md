# Plan: do whales swim the same way at three more recorders inside the Gulf of Maine?

Written on 2026-12-23, 19:51 UTC, while the first clicks of these recorders were being searched. No whale in them had been tracked and no direction was known. Owner @abarsegov, with a Claude Code agent.

## Why

Inside the Gulf whales of one recording tended to swim the same way, +0.37 (0.24 to 0.56) ([#2233](https://github.com/DenisSergeevitch/whales2human/pull/2233)). That was one frozen test. Two thirds of its pairs came from eleven days in Jordan Basin, and at the [entrance of the Gulf](../../discoveries/shared-pace-north.md) it was not confirmed. A second test on three other recorders found 22 pairs and gave no verdict. We then wrote that nothing was left. **That was wrong:** four recorders are stored as WAV, and our list asked for FLAC.

## Recordings

NOAA, AEON, four hydrophones on the sea floor, 16 kHz, nine minutes three times an hour ([S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)).

| Recorder | From, to | Hours | Hours with 30 clicks or more in 45 s |
| --- | --- | ---: | ---: |
| AEON4 AMAR504 | January to December 2022 | 8,041 | 465 |
| AEON5-WIB AMAR696, Wilkinson Basin | December 2022 to December 2023 | 8,965 | about 400, still counted |
| AEON3 AMAR495 | July 2021 to January 2022 | 4,169 | still counted |

**Not independent in one respect:** AEON5-WIB AMAR696 ran at the same time as Jordan Basin in 2023, some 100 km away. The same large males may have been heard at both. Days and recordings are new, whales may not be.

## Every limit, so that the program can be written from this text

1. **Hours:** the first 45 s of the first file of each hour. Kept if there are 30 clicks or more with a middle centroid below 4.4 kHz. All files of a kept hour are searched.
2. **Clicks and directions:** [`scan.py`](../adeon/scan.py) and [`lander.py`](../adeon/lander.py) without a change. The shape of the array is fitted from the loud clicks of each recorder. If fewer than 80% of them lie on it, [`flat.py`](flat.py) takes its place, as before.
3. **A whale** ([`far.py`](../adeon/far.py)): windows of 60 s every 30 s. In a window a beam of 3 degrees to either side with 12 clicks below 4.6 kHz, of which 10 intervals are steady: 0.35 to 2 s long and within a fifth of the one before. Windows are joined if the bearing moves by less than 3 degrees and at most one window is missing. Five windows or more make a whale.
4. **A pair:** two whales of one recording that overlap by 120 s or more, with at least 4 windows each in the overlap, 12 degrees apart or more on average.
5. **Drift z of a whale:** slope of a straight line through its bearings in the overlap, divided by its error, cut at 3. The variance of the error is doubled because windows overlap by half, and the scatter is taken as 0.05 degrees at least.
6. **Score:** c is the cosine of the angle between the mean bearings of the two. Whales that swim the same way have z1 and c z2 of one sign. **Likeness = sum of c z1 z2 over all pairs, divided by the sum of its size.** +1 always the same way, 0 no relation, -1 always opposite. So a pair with two strong drifts weighs more.
7. **Interval:** whole weeks are drawn, Monday 0:00 UTC to Sunday, all recorders together in one week, 4,000 draws, numpy's default_rng(0), 2.5 and 97.5%.
8. **Strangers:** in every pair one of the two, chosen at random, is replaced by a whale of the same recorder, three days away or more, within 20 degrees of its bearing. 2,000 times, same seed. (In #2233 the stranger could come from another AEON recorder. With the stricter choice the old result is the same, [output](again-development.txt).)

## Rule

All three recorders together, scored once by [`again.py`](again.py) of this commit.

- **Held:** the interval lies above 0, and strangers reach the score in at most 2.5% of the draws.
- **No verdict:** fewer than ten weeks with a pair.
- **Not confirmed:** everything else.

**Can it be seen?** If the likeness is as large as before, weeks drawn from the old recordings give an interval above 0 in 82% of tries with 8 weeks, 90% with 10, 95% with 12 and 97% with 15. The first find is often too large, so the true chance is lower.

**We expect** it to hold, with a smaller number than +0.37.

**Without a vote:** each recorder alone, pairs 25 degrees apart or more, either side of 90 degrees, without the heaviest week, every week, day and pair alike.

## Afterwards, second question

Whether the course of a *surely different* whale foretells 12 to 90 minutes later held inside the Gulf only on the edge ([#2311](https://github.com/DenisSergeevitch/whales2human/pull/2311)). It gets its own plan before any pulse spacing of these recorders is set beside a course.

## What it cannot say

A common course is no contact. A current, a slope or food would do the same. The drift of a bearing says nothing of a whale that swims straight at the recorder.
