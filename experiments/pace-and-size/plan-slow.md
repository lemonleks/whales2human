# Plan · A rule that finds the males

Written on 27 December 2026, 05:46 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the rule was asked of the whales below.

## Why

The [usual time between clicks](README.md) does not find males: they are often as fast as females. But 38 females are hardly ever slow. **So not the usual pace should count, but whether slow clicks occur at all, and in a steady row.** A single long gap can be a click that the recorder missed. A row of three that are alike is hardly one.

## The rule

**An hour of clicks, 600 or more. All gaps from 0.3 to 2.5 s. A slow row: three or more gaps one after the other, each 0.8 s or more and within a fifth of the one before. If one gap in twenty or more stands in a slow row, a grown male clicks there.**

It was found by looking at the 17 grown males and 38 females of [test 6](plan-tags.md). There were many others: rows of 3, 4, 6 and 8, from 0.7, 0.8 and 0.9 s, limits from 5 to 10%, the slowest window, the share of slow gaps. We took this one because it stays the same when clicks are lost by chance. On these 55 it says male in 91% (82 to 97) of the hours of the males and 5% (1 to 12) of those of the females. With 30% of the clicks taken away it is 82 and 2 ([program](slow.py), [output](slow-known.txt)). **That proves nothing: a rule fits the whales that it was made on.**

## The test

Whales of the same tables ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) that had no part in it:

1. **32 males off Norway** that met sonar at some time while they wore the tag. Does the rule say male in more than three quarters of their hours? Lower end above 75%: yes. Upper end below 75%: no
2. **22 small whales** of unknown sex, 15 off the Azores and seven in the Gulf of Mexico, all under 11 m by their pulses. Does it say male in fewer than one hour of five? Upper end below 20%: yes. Lower end above 20%: no

Each whale one vote, 95% by drawing days whole. Beside it the class of the most common window of five minutes, as the method in use gives it.

Without a vote: eight whales of the Mediterranean, the others of unknown sex, shorter males, 10, 20 and 30% of the clicks taken away, pieces of half an hour and of two hours.

**What we know already:** the shares of single slow windows for these 22 ([tags.csv](tags.csv)), at most 13%, and for the 32 only the mean, 24%, and the spread, 3 to 83%. Rows of gaps or hours we have not looked at in any of them.

**We expect** 1 yes (88%), 2 cannot be told (12%, off the Azores some are slower than off Dominica).

**It is counted once.** SHA-256 of slow.py `ef540dbcefca607f6880a16024302f5b3c19e6f5b13bfe92f72dbbf9c2ab3429`, of tags.py `97efabbee1a8ec4812d0bc419e9e2d09ea12c998ee66257919a9b135f7232e08`, inputs as in test 6.

## What it cannot say

- Tags hear every click of one whale. A recorder on the floor misses some, and hears several whales at once. Whether the rule holds there has to be asked there, of whales whose length is known by their pulses
- The 32 males are from the same place as nine of the 17. That it holds in another sea is not shown by them
- A small whale may be a young male. Then the rule is not wrong to call it a male, and here it counts as wrong

**After the count, 27 December, 05:55 UTC:** the list sw19_243a is a copy of sw19_241a, and sw19_248a sat on the same whale as sw19_248b ([known here](../buzz-marks/README.md) before, we had missed it). So 32 should read 30. Five of the 54 new tags are from days of the 55. [again.py](again.py) counts without them. Found by our adviser.

**After the count, 27 December, 06:12 UTC:** one of the 32 lists is a copy of another (`sw19_243a`), and two tags sat on a male that had another tag as well: `sw19_248a`, and `sw19_253c`, whose other tag is one of the 17 this rule was made on ([Wensveen and others 2025](https://doi.org/10.1016/j.marpolbul.2025.117742), table 1). 29 are left, 27 of them from days of their own: 86% (74 to 95). Found by our adviser. [again.py](again.py) counts it.
