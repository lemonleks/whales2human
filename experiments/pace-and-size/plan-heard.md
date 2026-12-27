# Plan · The rule of slow rows on the sea floor

Written on 27 December 2026, 05:49 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before slow rows were counted in any of these recordings.

## Why

[The rule](plan-slow.md) was made on whales that wore a recorder. There every click is heard and all are from one whale. **It is of use only if it works for a recorder on the sea floor,** which misses clicks and hears whales from afar. We have thousands of whales there whose length we have read from the pulses of their clicks ([stations.md](stations.md)).

## The whales

Every whale of our tables that was followed in one recording of six to eleven minutes, with 100 gaps or more from 0.3 to 2.5 s and a length read strictly from the pulses ([after.py](after.py)). **Small:** under 11 m (4.2 ms). **Large:** 12.5 m or longer (5.4 ms), longer than any female. Those between do not count.

**The rule is not changed:** a gap in twenty or more stands in a row of three or more gaps, each 0.8 s or more and within a fifth of the one before ([slow.py](slow.py)). Only that it is asked of the minutes of one recording and not of an hour. Beside it the usual gap, the fullest step of 0.1 s, as in the method in use.

## The test

Each day of a recorder has one vote: the share of its whales that the rule calls male. 95% by drawing days.

1. **Blake Escarpment, 868 m, small whales.** Does the rule call fewer than one in five male? Upper end below 20%: yes. Lower end above 20%: no
2. **Entrance of the Gulf of Maine, 244 m, large whales,** the males that the usual gap takes for a social group. Does the rule find more than twice as many as the usual gap does (0.8 s or more)? The difference between its share and twice the other, lower end above zero: yes. Upper end below zero: no

Without a vote: all other places, small and large.

**What we know already:** the middle gap of each of these whales. At the entrance 0.55 s in the middle, 14% of the visits at 0.8 s or more. Slow rows we have not looked at, nor at the gaps one by one.

**We expect** 1 cannot be told (15%, lost clicks make slow rows), 2 yes (35% against 14%).

**It is counted once.** SHA-256 of slow-heard.py `124b2a2d9d2048b0a9c8461a484aa1f09b3ee118fe9b982f3eca93e30d0cdb0f`, of slow.py `ef540dbcefca607f6880a16024302f5b3c19e6f5b13bfe92f72dbbf9c2ab3429`.

## What it cannot say

- Length is not sex. A small male off Florida is small
- These are whales with clear pulses, about half of those that we follow, and they are followed by their direction. With one hydrophone the clicks of several whales mix

**Corrected before the count, 05:52 UTC:** 12.5 m is the length of the longest females in print ([stations.md](stations.md)), so “longer than any female” above should read “as long as the longest females”. The test is not changed. Found by our adviser.

**After the count, 27 December, 06:02 UTC:** the program joined a length and a whale if they lay within 3 degrees, and 198 of 6,373 pairs were not of one bearing. [heard-again.py](heard-again.py) takes only exact ones. No number of the verdict moves by more than a point. Found by our adviser.
