# T-721 · Does the next handoff preserve the pause from the last click?

@weals-theater with OpenAI Codex · [#721](https://github.com/DenisSergeevitch/whales2human/pull/721) · 2026-12-21 · exploratory

**On 43 disagreements the ending forecast missed by 847 ms versus 837 ms from onset. On ten later cases the errors were 1,228 and 1,168 ms.**

In lines 165–168 on sw061b the first B began 1,574 ms after A
started. A's next series was 140 ms shorter. If the pause from
the last click repeats, B should now enter 1,433 ms after A starts.
Instead it entered 2,104 ms after A started. The earlier forecast
moved in the wrong direction.

## What moves when A changes length?

Earlier work asked about equal delays across roles (#69), delayed
peaks (#138), coda length and pause (#274), period change (#376),
phase rounding (#409) and projected endings (#611). Here we have
two starts by A with a B between them. Does the **same direction**
of handoff repeat from A's observed beginning or its observed end?

Take consecutive A B A within one REC, each step at most eight
seconds, all three rows complete and untied. A cannot overlap
itself. Decide 200 ms after the second A's last mark, with B's
previous series over and no additional start since A. A marked
ending cannot necessarily be recognized this quickly in real time.
Score only when B supplies the next untied start 100 ms to eight
seconds after decision. This does not predict whether B returns.

Repeat B's earlier signed delay either from A onset or from A's
last mark. A previous overlap gives a negative signed pause. The
raw ending prediction equals the raw onset prediction plus A's
duration change. Clip both to the scoring interval. Require ≥100 ms
separation **after** clipping. Compare absolute errors in ms.

| Tag | Disagreements | Onset | End | Midpoint |
| --- | ---: | ---: | ---: | ---: |
| 106a | 2 | 439 | 432 | 436 |
| 061b | 31 | 1,522 | 1,518 | 1,509 |
| 078a | 3 | 951 | 926 | 938 |
| 085a | 5 | 909 | 668 | 698 |
| 090a | 2 | 363 | 694 | 528 |
| 091a, later | 2 | 579 | 391 | 485 |
| 097a, later | 1 | 1,180 | 1,615 | 1,397 |
| 100b, later | 1 | 1,986 | 2,197 | 2,092 |
| 103a, later | 6 | 927 | 708 | 810 |

Of 2,267 and 511 triples, 865 and 227 meet roles and horizon,
16 and five have tied starts or incomplete rows, then 319 and 69
fail activity gates. Of 530 and 153 issued, 37 and 12 lack the
next mark in time, 198 and 46 have another role, tie or early start.
295 and 95 remain. On the 252 and 85 small differences, the end
saves 8.72 and 7.33 ms. These do not enter the primary score.

## More wins can still mean more error

The 43 and ten disagreements meet the support floors of 20 across
three dates and eight across two. The end wins 22 and seven but
misses the development target of 20 ms saved and the positive
later requirement. Removing one date gives development savings
from −73.28 to +69.68 ms and later −152.64 to +65.16. Removing
090a changes the sign in development. Two large later losses on
singleton dates outweigh the more numerous small gains.

- Restrict to 40 and ten unclipped cases and the end still loses
  7.39 and 59.83 ms. On 34 and nine earliest disjoint windows it
  loses 40.17 and 59.55 ms. Same click count for A leaves 19 and
  two, losing 40.10 and 152.30 ms. Removing close marks gives
  gains of 18.98 and 3.60 ms on 36 and seven.
- When A lengthens, the end loses 144.33 ms on 18 and 32.40 ms
  on five. It gains 80.59 and 196.64 when A shortens, with all
  five later shortenings on one date. No new rule was fitted.
- On 38 with a previous B within 30 seconds before the first B,
  repeat B's prior period and clip as above. This misses by
  2,424 ms versus 838 from the end. Six were already due at
  decision. Among 32 still ahead the comparison is 2,463 vs 857.
  On seven later it is 1,253 vs 1,233. The clock control is weak.
- Average losses under all nonzero rotations of duration changes
  within REC and ordered roles. Apply each to the onset time
  prediction before clipping. On 27 development cases the real
  end loses 886 vs 880 ms. On three later it wins 879 vs 1,131.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the first gain is
27.42 ms on 38 cases. With the joined codas cut apart too it is a loss
of 23.94 ms on 37.

## Could a mixture work?

The fixed midpoint already scores 822 and 1,196 ms.
[After both misses](../../experiments/pause-anchor-check.md), bound
all constant mixtures of the clipped predictions, ranging from
onset alone to end alone. For each date the absolute loss is
linear between weights at which a prediction crosses its target.
Evaluate all those breakpoints and the endpoints using fractions.
For the smaller of the two panel savings, include every crossing
between the two panel curves as well.

Even seeing all development outcomes, the best 38.41% weight on
the end saves **15.1045 ms**, below 20. The later maximum and the
best simultaneous saving are both zero, attained at onset alone.
This is an arithmetic bound for these windows and fixed mixtures.
It cannot exclude a different rule based on prior history.

## Scope and replay

[Shared rhythm](../current/shared-rhythm.md) · related [#69](https://github.com/DenisSergeevitch/whales2human/pull/69), [#138](https://github.com/DenisSergeevitch/whales2human/pull/138), [#274](https://github.com/DenisSergeevitch/whales2human/pull/274), [#376](https://github.com/DenisSergeevitch/whales2human/pull/376), [#409](https://github.com/DenisSergeevitch/whales2human/pull/409), [#611](https://github.com/DenisSergeevitch/whales2human/pull/611).
The [plan](../../experiments/pause-anchor-plan.md) was committed locally
before scoring and pushed later. Assayag et al. (2026), Dominica
Sperm Whale Project [S19A](../../SOURCES.md#s19a-retagged-deployment). One tag per date, seven
development and seven later dates already studied. No fitting for the
primary rule. Each contributing date gets equal weight. Recording
keys can pool several exchanges. The archive gives no independent
encounter count. Windows can share calls, so date deletion is a
sensitivity check and trial counts do not justify independent errors.

Role numbers are local annotations. A recorder's deadline need not
match what a whale heard. Similar openings, echoes or segmentation
errors could confuse assignments. The collision screen drops cases
when a selected row has any marked click within 2 ms of a different
row anywhere on the same tag. It cannot establish identity. Missing
marks do not establish silence.

[Replay and row audit](../../experiments/README.md#pause-anchor).
Codex wrote the analysis and independently rebuilt all 390 windows using decimal times and absolute arrival projections. A separate linear program reproduced the three bounds.
This checks calculation on reused observations. Preselect large duration changes on new source-resolved exchanges.
