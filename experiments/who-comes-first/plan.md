# Plan: do large sperm whales come where small ones have been clicking?

Written on 2026-12-24, 14:05 UTC, before the order in time of large and small whales was looked at in the test recordings. Owner @abarsegov, with a Claude Code agent.

**Why.** Hunting clicks carry for kilometres. A large male that looks for females could simply listen for them. Then small whales should be heard at a place before a large one more often than after it. If both only come for the same food or weather, there is no such order. This asks about the next move of another whale, whether it comes, and compares it with time turned round.

**Tried before.** At the shelf edge of the United States and at the entrance of the Gulf of Maine we compared slow and fast clicking whales in the same way and saw no order (exploration, not published, fast ones 1 to 3 hours after a slow one less before: -0.03, -0.09 to +0.02). Pace is a poor sign of size, and few females go to the Gulf of Maine.

**Recordings.** The recorders of [pace hours apart](../deep-gulf/plan.md): one hydrophone near the bottom at S1, S3, S6, S7 and S9 in the Gulf of Mexico, a file for every hour, [no pause of more than seven hours](hours.csv.gz).

- **Development:** S6, May to September 2018, 33 hours with a large whale. No order seen, -0.08 (-0.38 to +0.28) ([output](development.txt)). It says little.
- **Test:** fourteen deployments, November 2018 to June 2020, 60,374 hours. **Already known from them:** the paces and sizes of these whales, and that whales of one size tend to come in the same hours. **Never looked at:** which of two sizes came first.

**Large and small.** From the time between the pulses of the clicks, read as in the earlier plan. **Large: 4.0 ms or more,** about 10.7 m long by the usual formulas, longer than nearly all females there. **Small: up to 3.4 ms,** about 10 m or less, females and young of both sexes. An hour counts as holding a large (468 hours) or a small whale (2,347) if one clear train of that size is found in its first two minutes.

**Measure.** For every hour with a large whale: the share of the hours 1 to 12 before it that hold a small whale, and the same after it. **Lead** = (before - after) / (before + after), from -1 to +1, 0 without an order. Whole weeks of a recorder are drawn, 4,000 times, 95%. The hour itself is left out, because a loud whale hides a faint one.

| Outcome | Rule | Reading |
| --- | --- | --- |
| Large ones come later | lower end above 0 | they may follow the small ones |
| Small ones come later | upper end below 0 | the other way round |
| Neither | 0 inside | no order. A share of followers is then excluded as far as the table of power allows |

**Power** ([output](power.txt)). Weeks turned round in time at random, so the real order stayed unseen. If 10% of the large whales came 2 to 8 hours after a small one, the test would see it in 54% of tries, at 20% in 99%. With no order it errs in 5%.

**Also planned, no claim about an order:** are small whales more common within 12 hours of a large one than 3 to 10 days away? Ratio with its 95% range.

**Without a vote:** lags of 1 to 3, 1 to 6, 1 to 24, 13 to 24 and 25 to 72 hours, large from 4.4 ms, large ones that click slowly, small up to 3.0 or 3.8 ms, single places. S1, S3 and S7 in summer 2018 when they are read.

**What the result cannot show.** An order is not hearing. Large whales may travel behind groups for other reasons, or react more slowly to the same food. No order does not say that they do not listen: they may have found each other out of reach of the recorder. A size can be read in one of three trains only, and in a crowd some are wrong. Both blur the order and favour neither side.

`python3 first.py count | power | development | score`, a few seconds each.

**Added after the score, 24 December.** The files of S9 from 2 April 2020 on repeat recordings of S7 from 2018 and are left out. `count.txt` and `power.txt` are as published with this plan: `python3 first.py count first`, `power first`. Nothing above was changed.
