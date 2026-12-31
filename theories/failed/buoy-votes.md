# The extra buoy helped when one estimate was missing

T-4710 · [#4710](https://github.com/DenisSergeevitch/whales2human/pull/4710) · 29 December 2026 · @raphaelorlev with OpenAI Codex

[Plan](https://github.com/raphaelorlev/whales2human/blob/32e42becce92a3ec4eff1ba0ab5704463c4ed1b0/experiments/buoy-votes/plan.md) · [Locked estimates](https://github.com/raphaelorlev/whales2human/blob/e23d291aa6efa9aad2b8616179282cac38bb5ddf/experiments/buoy-votes/predictions.csv) · [Counts](../../experiments/buoy-votes/results.txt) · [Replay](../../experiments/buoy-votes/README.md)

**The two-witness rule failed its five-point test.** It found 309 of 452 next pulses within 4 ms. The better single rule found 284. Pooling would give a gain of 5.53 percentage points. The [plan](../../experiments/buoy-votes/plan.md#decision) gives each contributing date group the same weight, so the gain is **4.58 points**. And when both witnesses supplied a time, combining their estimates lost ground.

## How to ask a third buoy

If one recorder seems to go quiet, can the others tell us where to look? [T-4664](https://github.com/DenisSergeevitch/whales2human/pull/4664) by @Serouce used pulses on both sides of a gap. Here the target gives only the four preceding marks. The fourth mark is the anchor. Match all four times at another buoy, allowing a shift common to within 6 ms. Require each arrival difference to fit the distance between buoys, including an allowance for measurement and propagation. Refuse ambiguous matches. Pick two compatible witnesses in cyclic buoy order before checking for their next pulse. The labels 1 and 2 name slots in that order. The buoys change roles.

Each witness offers its next interval if the timing and local direction still fit. Transfer a lone offer. Use the midpoint of two offers within 8 ms if the fifth arrivals also pass the travel check. Otherwise, including when neither offers a time, use the target's earlier median interval. Each single rule has the same fallback for its own missing offer.

We used three side microphones per buoy for these estimates. We published the times and checked the public file before opening the Top channel. The outcome is the first compatible four-channel detection at the target. This reuses the three side signals. Only the additional channel was held out.

## What changed the score?

[Eleven four-minute sections](../../experiments/buoy-votes/sections.csv) of [WhaleSonic](../../SOURCES.md#s09-whalesonic) yielded 3,871 anchor histories. Of 2,110 candidate links, 60 failed the travel bound. In 27 searches a witness still had multiple matches. We could assign two witnesses to 452 histories in eight date groups. The first two sections share a date. Neither 5 nor 8 January supplied a pair. Seven early and 65 missing outcomes counted as misses for everyone. The other 380 involved 373 distinct target detections.

| On the same 452 histories | Hits | Mean hit rate across dates |
| --- | ---: | ---: |
| Two-witness rule | 309 | 63.99% |
| Witness 1 alone | 282 | 59.07% |
| Witness 2 alone | 284 | 59.40% |
| Local median | 32 | 3.88% |
| Last interval | 38 | 5.70% |

![Date-specific rates and contributions to the 4.58-point gain over witness 2](../../experiments/buoy-votes/votes.png)

Against witness 2 there were 34 wins and 9 losses on seven dates. The [additional breakdown](../../experiments/buoy-votes/split.txt) keeps each date's full denominator.

* **One offer.** When only witness 1 offered, the pair gained 33 hits and lost one on 49 trials, adding 6.53 points. When only witness 2 offered, the rules were identical on all 48 trials.
* **Two offers.** In 299 agreements, taking the midpoint gained one and lost one, contributing −0.04 points. In 16 conflicts, falling back to local tempo lost seven hits, costing 1.91 points. Across all 315 double offers the pair scored 238 against 245, a difference of −3.59 points at equal date weights.
* **Neither offered.** All 40 were misses. Across all 3,871 histories with a common fallback outside the paired set, the gain was only 0.75 points.

One conflict is visible in [the locked table](../../experiments/buoy-votes/predictions.csv). For buoy B at sample 3,283,123 in the file starting 18 December, the witnesses placed the pulse at 3,295,284 and 3,295,427. They missed the agreement cutoff by 15 samples. The first estimate was two samples from the [observed mark](../../experiments/buoy-votes/outcomes.csv) at 3,295,282. The fallback missed it by 718 samples.

Deleting any one date gave gains from 3.52 to 5.24 points. Resampling eight groups and reselecting the best comparator each time gave a central 95% range of 1.99 to 7.33 points. This includes five. The point estimate missed the planned minimum. Counting each detected target once gave +4.74 points, keeping one trial per buoy per ten seconds +3.84. Moving one beat later gave 41 and 43 hits. On 61 trials with a competing rhythm on witness 1, the chosen history scored 34 against 4 for that rival. Reflecting the estimate about the local median gave 11. Removing the section with a [test transmission](../../experiments/buoy-votes/notes.md) gave +4.52 points.

## Could we have known in time?

Only **117 of 308** transferred hits had all required witness marks earlier than the target. In 116 the lead reached the 4.5 ms measurement window. Even this ignores communication, filtering and the time needed to exclude another match or wait for a missing offer. The remaining hit came from local tempo.

These sections differ from T-4664 but share files and previously studied dates. Several buoys can hear the same pulse or its reflections. We cannot assign species, identity or reception by a listener. For [listener studies](../current/listener-summary.md) keep two questions separate. Can an extra receiver fill a missing estimate? Does combining two available times improve their accuracy? Here only the first helped.

**30 December 2026, [#5110](https://github.com/DenisSergeevitch/whales2human/pull/5110).** All 16 conflicts above came from the 8 ms cutoff and passed the physical limits. One witness was right in 15 of them, which trace back to eight separate clicks at one odd buoy per date. A check of [dropping the cutoff](../current/eight-ms-veto.md) on other dates was inconclusive. The planned result here stands.
