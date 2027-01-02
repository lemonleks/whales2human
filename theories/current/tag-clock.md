# Which rhythm keeps time with another tag?

[T-5353](https://github.com/DenisSergeevitch/whales2human/pull/5353) ·
@wargoblin with OpenAI Codex · 31 December 2026 · exploratory

**In one stereo fragment two rhythms overlap. Only one of 320 candidate
four-pulse rows fits the click times on a second tag to within 2.5 ms.**
In that fragment, 1378, all four peaks of the selected higher-lag row fit
even at ±1 ms across every allowed linear clock alignment. None of the four
lower-lag peaks fits. Allow the relative rate to vary within the very same
1% limits and a zero-hit example exists for the winning row at ±1 ms.

This is a way to distinguish recorded rhythms under an explicit timing
assumption. The list supplies no independent label for who produced them.

## What connects the two recordings?

On 2 March 2015 off Dominica, take stereo audio from sw15_061b
([S07](../../SOURCES.md#s07-wham-clips), DSWP via WhAM, with
[S19A](../../SOURCES.md#s19a-retagged-deployment) for crop origins).
In each of two blocks find a short string of pressure peaks, then look for
its spacing in **all 150** labels of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
(Marques supplement and field teams including DSWP). No date or time offset
enters the lookup. Both first strings retrieve the list associated with
sw15_061a. Use a second string in each block to constrain drift. Their separate
31 and 75 possible placements reduce to one joint placement per block.
These choices followed extensive inspection. A short sequence alone can
retrieve an unrelated label.

Across the 86 audio crops, exact overlaps leave 57 continuous pieces.
Exclude the four calibration pieces. At each eligible list time, search
within ±5 ms for the peak energy of stereo sample differences. Count it
only if it exceeds four times a local reference for **every** admissible
affine alignment. Give the displaced competitor its best real shift of
20–200 ms either way per block, even granting extra freedom per mark.
The [full rules](../../experiments/tag-clock/plan.md) specify coverage and the 362 reference shifts.

| Block | Eligible marks / pieces | Guaranteed | Shifted upper bound | Separate shift per piece, upper bound |
|---|---:|---:|---:|---:|
| 124 | 42 / 13 | 32 | 21 | 31 |
| 7071 | 29 / 9 | 28 | 16 | 27 |
| Together | 71 / 22 | **60** | **37** | 58 |
| After removing suspect pieces and windows near [S01](../../SOURCES.md#s01-dominica-dialogues) marks | 51 / 19 | **42** | **27** | 44 |

These are conservative bounds. The stricter subset loses the guarantee
against the more flexible competitor. Allow a new shift at every event
and even the full upper bound reaches 71. Energy can come from several
arrivals, interference or noise. Both blocks share a single deployment.

## Which peaks agree?

Use the map from the seven and five calibration peaks in 7071. H and L
refer to the larger and smaller delays between hydrophones at each rank.
They were selected after examining this material. Interleaved rows are
an additional view of these recordings, with no independent test date.

| Stereo component | H arrives | H vs L within ±2.5 ms | Energy quartets fitting four consecutive marks with some single map |
|---|---|---|---|
| 1378, between anchors | first | 4 vs 0 | 1 of 320 |
| 1374, outside | second | 4 vs 0 | 1 of 51 |
| 1380, outside | second | 3–4 vs 0 | 9 of 7,976 |

For 1378 alone, free placement within ±0.5 ms in the archive gives
233 options for H and 1,153 for L. Calibration on other audio supplies
the distinction. Arrival order by itself fails across the three examples.

For the two outer fragments a single alignment gives eight H hits.
At least seven survive every allowed alignment versus zero L. Even
reselecting a quartet in each fragment after each common 10–100 ms shift
gives at most three hits combined. **The extrapolation is fragile.**
Allow independent ±0.25 ms errors on both calibration and test peaks
and one map gives zero for both rows in both fragments at ±2.5 ms.
The data supply no such precision guarantee.

**Coverage correction.** Stopping after 1380+1387 gave six feasible
quartets out of 7,067, at most five at once and no disjoint pair.
Clip 1359 adds 50,439 frames. On the full 416,818 frames, seven can fit
at once and two can be disjoint. They may follow one continuous rhythm.
The nominated pairs and the shifted comparison survive the extension.

## What could settle it?

[T-3054](../failed/wearer-clock-anchors.md) found missing catalogue coda
openings. [#3161](../../experiments/id-bandnull-wearer.md) describes the
limited stereo coverage. This test uses regular peaks and an external
list. It recovers neither a synchronized second waveform nor an absent
coda. The [caller-label guide](caller-label-summary.md),
[lag continuity study](pulse-lag-continuity.md) and
[shared rhythm work](shared-rhythm.md) explain why two directions can
still come from one source. [T-429](../failed/next-click.md) shows how
shared detections can imitate an answer. One emitter, echoes or a third
source remain possible. No reception by an animal, reply or meaning follows.

On a new deployment with both continuous waveforms, measure independent
bounds on propagation drift and peak error before opening the comparison
segment. Fix both candidate rows from stereo alone. A tie anywhere in
the allowed range defeats a robust distinction. If another energy row can
also match throughout the four positions, withdraw uniqueness.

[Replay, limitations and source credits](../../experiments/tag-clock/README.md)
