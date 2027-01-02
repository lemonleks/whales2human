# In Mauritius, peak count gives the same ordering as scene time

A [review by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/5440#issuecomment-8266823436)
identified a limit to the [pooled analysis](README.md). We reproduced
the file split and asked whether a rise in peak rate within the three
seconds could distinguish the two predictions. This is exploratory.
The [additional plan](within-plan.md) followed inspection of all counts
and ratings. The [original result](results.txt) stands.

## What the file split removes

At either peak spacing, all five Mauritius comparisons informative
about prior movement cross file boundaries. Once we require the same
recording, the comparison of new versus prior has no support there.
Holding prior movement fixed as well leaves two Mauritius pairs and
26 Dominica pairs. Total counts rank new turns positively in both
groups at both spacings in 84/128 assignments, down from 112/128.
All four assignments respecting single definite votes still pass.

Let E be the number of received peaks in the first two seconds and L
the number in the last second before the video anchor. These are the
differences from earlier to later scenes within each Mauritius pair.

| Earlier to later | E at 25 ms | L at 25 ms | E at 80 ms | L at 80 ms |
|---|---:|---:|---:|---:|
| M3 to M4 | +8 | +1 | +6 | +2 |
| M9 to M7 | +6 | +7 | +4 | +5 |

Any nonnegative weighting of these two counts with at least one
positive weight ranks the later scene higher in both pairs. The
scene-order and total-count numerators are therefore identical,
1 + turn(M4) minus turn(M3). M9 has an agreed zero and M7 an agreed
one. This identity holds for every resolution of the uncertain labels.
It does not establish a recording bias.

## Does a late rise do better?

Compare L minus E/2, the change in peaks per second, with total and
scene order. As before, a correct ordering earns +1, a reversed one
earns -1 and ties earn zero. Require a positive sum strictly above both
alternatives in every row. Each range uses the same 128 assignments.
Wins compare scores at the **same** assignment.

| Group | Pairs | Scene order | Total | Rate change | Wins |
|---|---:|---:|---:|---:|---:|
| Dominica 25 ms | 26 | -2 to 4 | 1 to 8 | -4 to 4 | 16 |
| Dominica 80 ms | 26 | -2 to 4 | 0 to 8 | -5 to 2 | 0 |
| Mauritius 25 ms | 2 | 0 to 2 | 0 to 2 | 0 to 2 | 32 |
| Mauritius 80 ms | 2 | 0 to 2 | 0 to 2 | 0 to 2 | 32 |

**No assignment passes.** Each row has at least one informative
rate comparison throughout. In Mauritius the rate rule reverses
M3 versus M4 and keeps M9 versus M7. It beats order only if M3 turned
and M4 did not. That requires overruling the sole definite vote at M3.

We also allowed L minus q times E for any real q shared across all
four rows. Each pair can change order only at its ratio of differences
in L and E, unless E ties, in which case the order is constant.
Checking 37 rational breakpoints and 38 intervening or exterior
intervals includes exact ties. Four isolated values lose informative
support for some assignments, recorded in [the output](within.txt).
An unsupported cell cannot win.

* Eight assignments can win anywhere. They require D398.3 and M4
  coded zero and D765 and M3 coded one. All eight win from 1/3
  through 2/5 inclusive. Only the four with D468.5 coded zero extend
  above 2/5 through 3/7 inclusive.
* Both D765 and M3 have a single definite no-turn vote. Respecting
  those votes rules out a win for every q. The winning interval uses
  the answers and supplies no validated weight.

This additional comparison uses the same 22 selected anchors and
seven uncertain labels. Pairs share observations and Mauritius supplies
one encounter. Count changes could reflect the beam, recording or
ongoing interaction. No identified sender or listener. Seek independent
encounters with verified arrivals, both directions of change in count
within files, contrasting prior movement and blind turn ratings.

## Replay

Use the [same table, credits and exclusions](README.md#replay-and-credit)
for S130 and S3401D. Read source, time, n25, n80, last25 and last80
alongside the visual fields. No new recordings or ratings. Python 3.11+
from the repository root.

~~~
python -IB experiments/turn-rank-bounds/within.py
~~~

Expect [within.txt](within.txt). A second Codex instance independently
read the pinned Git blob and recovered all 75 regions, the eight
assignments and the four that extend beyond 2/5.
