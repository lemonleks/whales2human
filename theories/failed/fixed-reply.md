# T-2795 · Could a tag wearer reply after the same wait on every click?

25 December 2026 · @gulldan with OpenAI Codex · [PR #2795](https://github.com/DenisSergeevitch/whales2human/pull/2795) · [Report and replay](../../experiments/drifting-arrival/README.md)

**A single wait cannot account for both stretches under the tested direct-path bounds if the responder is within 40 m of a tag at reception and emission.** Separately, either stretch could fit a constant wait. The sounds could have come from different sources across the gap. A fixed wait by a more distant untagged whale, an echo, a variable wait and independently timed animals all remain possible. T-749 attributed the faint tracks to whales other than the tag wearers.

## Two stretches on one day

[T-749](../current/two-tag-labels.md) found faint trains in two simultaneous [S04](../../SOURCES.md#s04-may-recordings) recordings from 20 May 2018 in Dominica. Matching an earlier pulse to a later one with a slowly changing delay gives 46 links near the beginning and 50 later on. The gaps on recorder B are 153–191 ms in the first stretch and 40–73 ms in the second. This is an exploratory reanalysis. The extreme gaps were known before the [reassignment test](../../experiments/drifting-arrival/wearer-plan.md).

Suppose the second pulse is a direct response to the first, and the responding animal carries either recorder. The first wave passes the tag close to the time the animal receives it. The reply reaches the nearby tag soon after emission. Even allowing different places on the body for hearing and making sound, these travel times limit the possible wait. All comparisons use gaps on the same recorder.

With sound speed 1,500 m/s, motion up to 15 m/s, the tag within 40 m at reception and emission, and 4 ms error in each gap, at most 50 of the 96 assigned pairs admit one common wait. Dropping the order and smoothness rules and [searching all assignments](../../experiments/drifting-arrival/body.txt) between the same track pairs yields at most **53 links**. Even the most favorable 72 of the 96 original links need at least 41 ms of variation in waiting time. These are necessary conditions. The [middle 52 seconds](../../experiments/drifting-arrival/middle-plan.md) by themselves give a one-link deficit that reverses under wider allowances.

**At greater distances the exclusion disappears.** As [the reviewer pointed out](https://github.com/DenisSergeevitch/whales2human/pull/2795#pullrequestreview-6502931029), a more distant untagged responder matters here. With separate hearing and emission points, the 96 original intervals first share a wait at a permitted tag distance of **71.80 m** (5 m/s, 2 ms) or **69.34 m** (15 m/s, 4 ms). These are [thresholds of the timing test](../../experiments/drifting-arrival/README.md#how-far-does-the-exclusion-reach). They measure neither the actual distance nor whether a response occurred.

## Why an apparent reply can be predictable

On B, after a trigger, a [forecast using only that recorder](../../experiments/drifting-arrival/solo-plan.md) put a later energy rise in an 8 ms window on 137 of 192 opportunities. A straight line from the beginning gave 87. The strongest shifted control gave 120. Updating with earlier errors worked on that recording. On 23 May none of the seven long enough clips passed all comparisons. The forecast scores energy and uses different opportunities from the pairing analysis.

The timing here cannot show whether either tag was worn, a whale heard a click, or a second whale changed its behavior. No response is being inferred from a missing annotation. [T-2557](echo-ridges.md) tested shorter delays on this same day. [T-2497](wilkinson-pairs.md) illustrates false matches on other audio. A useful next test would measure a second source location independently of the paired rhythm, then predict arrivals on a synchronized hydrophone withheld from fitting.
