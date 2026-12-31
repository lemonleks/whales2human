# Two budgets depend on which dates receive weight

The full eight-date result needs two exchanges to make the gain positive, or seven confirmations of the recorded roles to guarantee a negative gain. **Neither budget is stable under date omission.** Scores and training counts stayed frozen throughout.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired one exchange makes the gain positive, and twelve confirmations are needed to guarantee a negative one. With the joined codas cut apart too it is five and three. The type is the outcome here, so the table without the 77 changed rows decides. There the gain is positive without any exchange (+0.0032), and no number of confirmations makes it negative. Neither budget is stable under date omission on any of these tables.

| Omitted date | Targets removed | Unchanged gain, bits | Minimum swaps | Minimum confirmations |
|---|---:|---:|---:|---:|
| None | 0 | −0.002471 | 2 | 7 |
| 2014-04-16 | 25 | −0.015955 | Impossible | 0 |
| 2014-04-24 | 8 | −0.003713 | 2 | 6 |
| 2015-03-02 | 974 | −0.006958 | 4 | 3 |
| 2015-03-26 | 132 | −0.003576 | 3 | 3 |
| 2015-04-10 | 54 | −0.005057 | 4 | 1 |
| 2016-04-12 | 9 | −0.004019 | 2 | 6 |
| 2016-04-24 | 6 | +0.012716 | 0 | Impossible |
| 2016-05-13 | 1 | +0.006797 | 0 | Impossible |

The last two omissions each leave positive gain without changing any roles. Even confirming every recorded pair cannot force negative gain because the original map remains permitted. Conversely, without 16 April 2014 the largest gain is −0.003383 bits, already negative for every map. Each scored date has equal weight regardless of target count.

The [script](omit.py) enumerates all subsets of the unlocked pairs per scene. It combines independent scene choices over total budgets and checks both extreme lock counts against swap extrema. Direct aggregation of recorded and best scene scores reproduced both endpoints for all nine panels. [Boundaries](omit.csv) give gains just before and at each reachable minimum. No omission creates a new training split or estimates actual annotation errors.

[Plan](omit-plan.md) · [Parent analysis and inputs](../role-envelope/README.md). Run `python3 -IB experiments/id-rolecert/omit.py "$S19A"` from the repository root.
