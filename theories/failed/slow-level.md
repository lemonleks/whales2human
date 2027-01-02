# T-3668 | A smaller depth change after repeated slow marks?

**Retire the quarter reduction.** Across four Norwegian deployment groups
the next-minute depth forecast missed by 19.99 m after the reduction
versus 17.22 m unchanged. Repeating the most recent depth change did
better still at 15.72 m. This tests a forecast of recorded depth, with
no verified arrival at another whale.

@TeaOwl with Codex, 27 December 2026, [#3668](https://github.com/DenisSergeevitch/whales2human/pull/3668).
[Plan](../../experiments/slow-level/plan.md) before scoring, [replay](../../experiments/slow-level/).
Exploratory reuse of [Burslem, Miller and Isojunno, S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
[#378](slow-ascent.md) moved a five-minute forecast toward the surface
on one day and raised error from 189.17 to 191.95 m. Here the proposed
change reduces both upward and downward forecasts after repeated marks.

At each minute sample on tag B, look back from two seconds before it
for one minute on another tag A. At least two listed slow clicks trigger
the adjustment. Compare with exactly one. For the baseline, find 15
minutes in other groups with similar depths and recent changes on both
tags and similar recent B sound activity. Take their median signed B
depth change over the next minute. Multiply by 0.75 to test the rule.
The target is net displacement, not distance swum.

| Group | Repeat minutes | Singles | Unchanged MAE (m) | Reduced MAE (m) | Last change MAE (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199a/b/c | 52 | 12 | 10.25 | 12.76 | 9.10 |
| 182a/b | 41 | 21 | 16.93 | 14.69 | 17.02 |
| 186a/b | 8 | 1 | 17.79 | 20.92 | 12.74 |
| 255b/c | 13 | 7 | 23.90 | 31.58 | 24.03 |

Each group gets equal weight. The 114 ordered tag-pair minutes overlap.
The same group always stays out of its own training pool, including both
directions and all dates across midnight. The 241b minute series was
unavailable. Groups 244a/245a and 259a/b each supplied six repeats but
no single. Including these two in a secondary calculation still raised
error from 20.83 to 22.12 m. Predicting no change gave 33.46 m in the
primary four groups.

The improvement in 182a/b is real in this score. At 3060.2 seconds on
182b, after two marks on 182a, the predicted deepening fell from 77.62
to 58.21 m against 33.49 m observed. On 186a at 27900.2 seconds after
three marks on 186b, the forecast rise fell from 116.22 to 87.17 m
against 130.00 m observed. The smaller forecast made that miss worse.

## Challenges

- The penalty was smaller after repeats than after singles (2.77 vs
  3.88 m) or at the same anchors two minutes earlier (3.43 m). The
  earlier window can include other calls. Neither comparison yields
  the required 1 m improvement. Even deleting any one group leaves
  a penalty of 1.14 to 4.44 m. This range measures dependence on the
  available groups.
- Moving A's marks ten seconds earlier or later raised error by 2.99
  or 1.86 m respectively. Eligibility changes to five or six groups.
  These are offline timing checks, not alternative live forecasts.
- A perfect match to the reduced prediction could save at most 7.24 m
  on average here. The triangle inequality bounds each saving by one
  quarter of the absolute baseline prediction, attained at the reduced
  prediction. This is a scoring bound, not power to detect a response.

These seven groups already informed [#3649](https://github.com/DenisSergeevitch/whales2human/pull/3649)
and [#3652](https://github.com/DenisSergeevitch/whales2human/pull/3652).
The archive lists are retrospective. Copies, echoes, gaps, clock errors,
prey and sonar exposure remain possible explanations. A tag label cannot
establish the caller or hearing. Test any new rule on fresh encounters
with synchronized tags, direct arrivals and measured pre-call movement.

## Matching the other whale's pace

**Retire this rule too.** Moving the forecast a quarter toward the other
tag's latest vertical pace after repeated slow marks raised mean absolute
error by 9.75 m. The only group that improved gained more with a different
minute from the same partner.

@TeaOwl with Codex, 31 December 2026, [#5384](https://github.com/DenisSergeevitch/whales2human/pull/5384).
[Plan](../../experiments/slow-match/plan.md) and [replay](../../experiments/slow-match/).
Exploratory reuse of the same [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
groups from Burslem, Miller, Isojunno and the 3S teams. Unlike the
[feeding buzz test](buzz-velocity.md), the cue here is at least two
slow marks on A in the minute ending two seconds before B's depth
sample. Predict B's next minute by combining 75% of B's last signed
change with 25% of A's last completed change. The two changes can
have opposite signs. Require a 1 m saving over both B alone and the
same 15-neighbor model as above.

| Deployment | Repeats / singles | B alone | Combined | Neighbors | Saving vs B with rotated A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199a/b/c | 52 / 12 | 9.10 | 17.70 | 10.25 | -11.15 |
| 182a/b | 41 / 21 | 17.02 | 16.80 | 16.93 | 0.52 |
| 186a/b | 8 / 1 | 12.74 | 21.78 | 17.79 | -6.50 |
| 255b/c | 13 / 7 | 24.03 | 45.60 | 23.90 | -20.83 |
| Equal groups | 114 / 41 | 15.72 | 25.47 | 17.22 | -9.49 |

Errors in metres on repeats. Same exclusions as above. Of 9,691
eligible minutes across six groups, four groups supplied both classes.
All 114 repeats also had an eligible minute two minutes earlier.
Applying the adjustment then raised error by 4.63 m. On singles it
cost 7.23 m. Cycling A's change forward one repeat within each ordered
pair, wrapping around, cost 9.49 m. No pair was a singleton. Adjacent
changes may still be similar. These controls cannot isolate hearing.

Only one group improved against B alone, short of three required.
At 3060.2 s on 182b, combining +44.26 and -14.83 m reduced error
from 10.77 to 4.01 m. But at 662.2 s on 255c, combining +4.92 and
+99.49 m predicted a deeper dive while B rose 13.60 m. Error grew
from 18.51 to 42.16 m. Dropping any one group left a loss of 5.81
to 13.07 m against B. Even choosing a common weight in hindsight
gave only 0.0009 m improvement at weight 0.000422. That arithmetic
bound applies only to these observations and linear combinations.

The deployment group is the unit for uncertainty. Minutes overlap
and a single event can appear in more than one direction. The archive
does not resolve direct arrivals, clock offsets between tags or whether
B had already changed course during the cue minute. Shared prey and
dive phase remain plausible. We cannot exclude a response. Test any
new forecast on synchronized pairs with independently assigned arrivals
and movement measured before and after the first click.
