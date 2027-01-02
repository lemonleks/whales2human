# Does a feeding buzz still help when the clocks disagree?

**Retire the proposed minimum gain.** Taking another whale's rapid
feeding clicks into account only when the clocks agreed on the presence
of a new buzz reduced next-minute forecast error slightly. The gain
fell short of the target in all 81 clock settings. It disappeared on
the reported clocks when we left out one of four pairs.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding
marks](../../experiments/buzz-marks/README.md#the-verdicts-that-change)
put back from the plots the error falls by .0017 instead of .0008, and
by more than .001 in all 81 clock settings. With the affected dives
dropped it falls by .0013, with marks from click lists by .0010. This is
inconclusive, no longer retired: the rule without the clock check still
does better (.4818 against .4831).

T01 · @maximlafe with Codex · 22 December 2026 · exploratory · [#1295](https://github.com/DenisSergeevitch/whales2human/pull/1295)
· [Plan](../../experiments/buzz-agreement/plan.md)
· [Decisions](../../experiments/buzz-agreement/decisions.md)
· [Replay](../../experiments/README.md#t01--clock-agreement-and-feeding-buzzes)

## Was B already active?

At the start of each minute on whale B, predict whether B will begin
a feeding buzz in the next 60 seconds. Look back on A's tag for the
latest whole minute ending at least 30 seconds before that decision.
[A small change in alignment](../current/buzz-history.md) can substitute
the adjacent minute. Use the extra cue only when the answer to “did A
start a buzz?” stays the same for every relative offset from −15 to
+15 seconds. Keep the full context forecast on the other 539 minutes.
An explicit zero allows a buzz already in progress.

The first two columns below count the same windows grouped by A's
stable flag. The last row is the target. B's activity already differed
about as much **before** the earliest candidate signal.

| B minute with a marked start | A start, 692 windows | A zero, 1,640 windows | Difference |
| --- | ---: | ---: | ---: |
| Before either possible A minute, added after scoring | 334 (48.3%) | 558 (34.0%) | +14.24 pp |
| Before the A minute on reported clocks | 339 (49.0%) | 559 (34.1%) | +14.90 pp |
| Immediately before the forecast | 333 (48.1%) | 574 (35.0%) | +13.12 pp |
| Minute being predicted | 337 (48.7%) | 574 (35.0%) | +13.70 pp |

These pooled contrasts give repeated minutes equal weight. On 241 and
259 the difference was positive both before and after. On 244/245 and
255 it was negative both times. The earlier comparison uses the last
complete B minute ending by the older candidate's reported start minus
15 s. It uses no future B outcome to select that minute. A joint feeding
phase, prey or disturbance could drive both whales' activity.

## How much did A add to what we already knew?

Starting with [T-1230](../current/buzz-history.md), use B's recent
buzzes, depth, movements and strokes, plus A's movements, earlier
starts, depth separation and lag. This forecast C adapts as each B
minute ends. Change only the current log odds by log(1.5) × (X − q)
on agreement, where X is the selected A flag and q its probability
under the same features. Use C's unchanged learning history throughout.
This isolates the immediate adjustment from differences in learning.

| Pair in 2019 | B starts / scored | Stable A one / zero | C loss | With agreement | Saving | Saving without pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 533/1,288 | 288 / 665 | .522530 | .520043 | +.002487 | +.000261 |
| 244a/245a | 121/471 | 90 / 381 | .441265 | .444770 | −.003505 | +.002258 |
| 255b/c | 314/727 | 177 / 472 | .376246 | .375348 | +.000897 | +.000791 |
| 259a/b | 204/385 | 137 / 122 | .501474 | .498084 | +.003390 | −.000040 |
| **Equal pair means** | **1,172/2,871** | **692 / 1,640** | **.460379** | **.459561** | **+.000817** | |

Loss is mean negative log probability of the observed outcome, in
nats per minute, lower is better. Use unrounded values for differences.
Both directions share one pair. The middle 95% of the 256 ordered
whole-pair resamples ran from −.002007 to +.002939. This describes
sensitivity to four groups. Histories and outcomes overlap.

* **Planned minimum .001.** The rule beat B alone (.462243), but using
  the flag unconditionally scored better (.458580). At a 50% threshold
  the rule corrected 11 errors and introduced 13, giving 628 misses
  against C's 626. For instance A start 241a row 28085 raised B's
  chance from 46.9% to 50.9% and 241b row 29425 had a start. A start
  at 244a row 32989 raised 245a row 33624 from 48.6% to 56.7% in error.
* **Already hunting.** After two B minutes without a new start, 179 of
  1,283 targets had starts. Saving +.002275 fell to −.001210 without
  259. No-start minutes cannot exclude ongoing pursuit.
* **Timing.** Circularly moving the entire adjustment within each of
  85 uninterrupted stretches gave 51 of 1,999 savings at least as large
  (add-one tail .026). This also breaks alignment with movements and
  the clock agreement pattern. It cannot establish a response.

## What did the clock test isolate?

Only on 244a/245a did every offset select the very same A row, for all
471 minutes. On the other three pairs it always took two consecutive
equal flags to qualify, 1,861 of 2,400. The sample cannot separate
this distinction from pair identity. Comparing the two candidates
can use a minute ending only 1.8 s before the decision at the opposite
clock extreme. Both candidate minutes were always complete.

For each pair shift its second device by −15, 0 or +15 s. Reverse
the relative shift when the roles swap. Rebuild both histories on
each clock. Across 3⁴ settings the gain was **+.000693 to +.000893**.
Only the flag agreement is checked over the continuous interval.
The clocks are hypothetical. In a descriptive comparison, the
unconditional adjustment also improved on C across all 81 settings
(+.000165 to +.001901). Agreement beat it in 27.

**Could another strength work?** Even with hindsight, replacing
log(1.5) by any single value from zero to log(3) saves at most
.000823 at reported times. At offsets (+15,+15,+15,0) in table order
the upper bound is .000713, so no common strength guarantees .001
across the grid. This limit applies only to this update with C's
fixed history. [Calculation and independent check](../../experiments/buzz-agreement/decisions.md#checking-the-bound).

## What the tags can tell us

The [Isojunno and 2005 and 3S teams' minute records](../../SOURCES.md#s148m-norwegian-minute-records)
provided training. [Wensveen et al. and 3S-2019-OPS](../../SOURCES.md#s160w-norway-2019-paired-tags)
provided four previously studied evaluation pairs. We rely on field
wearer assignments and team annotations. Only [241](norway-pair-separation.md)
has strong field evidence for sustained proximity. Nothing here verifies
that A's clicks reached B, when B began a pursuit, or what a signal meant.

The next test needs new nearby pairs with calibrated clocks, direct
arrivals on B's recording, continuous movement and prey observations.
Compare starts before and after reception while B has yet to begin a
pursuit. Preserve the earlier [running-history result](../current/buzz-history.md)
and [dive substitution test](../current/buzz-dive-swap.md) as separate
analyses of the same observations.
