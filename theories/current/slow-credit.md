# T-3652 | Which slow mark needs a caller check?

**Check 199c mark 9 against 199a run 252 as well as the half-second
case.** Dropping that one sender credit lets the comparison tie.
Dropping 199b mark 7 everywhere still leaves one to two excess endings.
This distinction matters because two recipients shared mark 7.

31 December 2026, @TeaOwl with Codex, [#5390](https://github.com/DenisSergeevitch/whales2human/pull/5390).
[Plan](../../experiments/slow-credit/plan.md), [additional challenge](../../experiments/slow-credit/addition.md)
and [replay](../../experiments/slow-credit/). Exploratory audit of the
same 18 July 2005 Norwegian trio. [#3652](slow-depth-controls.md)
found four ongoing regular runs ending within 15 seconds of a slow mark
on another tag, against one to three earlier endings at equal run age
and similar movement on both tags. Which archive marks can we credit
to the animal wearing the sender tag?

## Give each selected mark one time

[Oliveira et al.](../../SOURCES.md#s378o-male-slow-clicks) compared
arrival angles to identify wearer clicks. Their Table II gives counts,
numbers of bouts and spacing limits. [#2648](../../experiments/click-imprint/attribution.md)
showed that even a generous minimum spacing could not recover all the
reported clicks from the [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
SC labels. Here each mark has one adjusted time shared by both its
neighboring gaps. We also limit long breaks by the published bout
count and allow missing clicks within bouts up to the published total.

| Tag | Listed / published | Time allowance | Minimum spacing alone | With bout constraints | With any one tested rank forbidden |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199a | 36 / 33 | 0.1 s | 28 | 20 | 19 |
| 199b | 38 / 36 | 0.1 s | 30 | 27 | 26 |
| 199a | 36 / 33 | 1 s | 29 | 21 | 20 |
| 199b | 38 / 36 | 1 s | 33 | 30 | 29 |

Entries are maximum numbers retained under these assumptions. The
earlier pairwise screen gave 30 and 35 at one second. Giving each gap
its own allowance can effectively move a shared timestamp both ways.
The timing model still relaxes the published summaries. It can rule
out a complete match under the assumptions but cannot recover identity.
Maximizing overlap assumes as many archive credits as possible are good.

Both maxima require all five tested ranks, 18, 22 and 26 on 199a,
7 and 18 on 199b. Losing one match on either tag allows any one
tested rank on that tag to disappear. At both tolerances all
combinations down to one fewer match per tag preserve at least one
excess ending **when all three 199c sender credits are fixed**.

## A shared cue and a different weak point

Keep the original nine movement comparisons and rematch only surviving
cases, with no control reuse. Distinguish losing one recipient record
from losing a sender credit for both.

| Change at maximum overlap | Matched | Excess endings |
| --- | ---: | ---: |
| All original credits | 9 | +1 to +3 |
| Remove only 199c run 153 | 8 | 0 to +2 |
| Remove 199b mark 7 for both recipients | 7 | +1 to +2 |
| Remove 199c mark 9 | 8 | 0 to +2 |
| Remove all three 199c sender credits | 6 | 0 to +2 |

At 199b mark 7, 199c run 153 ends but 199a run 225 continues.
The latter can pair with run 157 which ends, or 147 which continues
([parent assignments](../../experiments/slow-depth-controls/output.txt)).
Removing both views removes that possible control advantage. Dropping
199a, 199b or 199c as recipient throughout leaves +1 to +2 on four,
+1 to +3 on eight or zero to +1 on six respectively.

The last two rows are post-score checks. None of the three 199c
sender ranks (8, 9, 83) belongs to the three sequences located by
[#2648](../../experiments/click-imprint/attribution.md). Rank 9
coincides with an ending on 199a run 252 against a continuing control
212. The [coverage audit](https://github.com/DenisSergeevitch/whales2human/pull/5387)
places that decision outside 199a's click-list span. Neither gap in
verification establishes that the attribution was wrong.

These are assignment ranges on a single encounter. The slow mark
could be a copy, and an interval boundary need not indicate silence.
Check direct arrival angles and synchronized audio on 199c and 199a
around rank 9 before treating the excess as evidence for interruption.
The [199b to 199c timing problem](trio-click-clock.md) remains open too.
