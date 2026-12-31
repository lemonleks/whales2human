# Can gaps hide a change in a hunting whale's click pace?

T-5217 · [#5217](https://github.com/DenisSergeevitch/whales2human/pull/5217)
· 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Short lists and isolated gaps do not recover the proposed positive
slope under the planned assumptions. Other gaps leave it open.**
In the recordings off western Canada, we recovered short estimates at
264 moments and bounded 131 other moments between two measured paces.
Even the assignments most favourable to following gave a slope of
−0.0090 against a benchmark of +0.044. Another 312 moments fell outside
this comparison. A track may have stopped yielding a measurable pace
altogether.

An [exact endpoint check](../../experiments/pace-holes/boundary.md)
restored six intervals lost to floating point rounding, including one
sign change in a predictor. The maximum became −0.00811 on the same
targets. None of 27 run deletions reached zero.

## What was missing

[@iegorov553's T-5205](../failed/pacific-pace-follow.md) asked whether,
when one track slowed or sped up, a second track changed in the same
direction over the next ten seconds, beyond its own recent pace and
change. Pace here means the log of the median interval between regular
clicks. Longer intervals mean slower clicking. A positive slope means
the two successive changes tend to point the same way.

We reproduced the published −0.01716 on 1,813 target moments.
The [parent simulation](../../experiments/pacific-pace-follow/power.txt)
gave a measured slope of +0.044 when the simulated following coefficient
was 0.08. We used +0.044 to judge how far missing observations could
move a fitted slope. This comparison does not revise T-5205's confidence
interval on its selected sample.

| Which ten-second targets enter the fit? | Target moments | Slope or possible range |
| --- | ---: | ---: |
| T-5205, five or more regular intervals and a limited step | 1,813 | −0.01716 |
| Also keep 83 large changes, capped at ±0.30 | 1,896 | −0.00878 |
| Also estimate pace from three or four intervals | 2,160 | −0.03146 |
| Also bridge 131 gaps between measured paces | 2,291 | −0.05230 to −0.00904 |
| Instead allow arbitrary capped steps at all 443 moments with fewer than three intervals | 2,603 | −0.40652 to +0.35472 |

The **823** pair rows without five regular intervals represented **707**
target moments. Several companions can share a target. We gave each
target one pace throughout, even when one companion slowed and another
sped up. After removing each of 27 runs of dates in turn, the upper
limit with the 131 gaps bridged was between −0.01440 and −0.00136.
These are limits on a calculation, with no evidence here for deliberate
avoidance.

## How often is it wrong to stay between the neighbours?

The rule puts the missing pace between the preceding and following
ones, with both changes limited to ±0.30 in log units. We hid measured
targets to check it. **727 of 1,322 fell outside the allowed range.**
For instance, on track 0 at Clayoquot Slope, 26 March 2024, 160 s
into the stretch starting at 18:50 UTC, the bracket required a step
of at least +0.089. The observed step was −0.258.

We then asked how large such errors would need to be. On the same
131 gaps, letting every pace go 0.0694 log units beyond either neighbour
(the 90th percentile of distances outside the two neighbours in the
masked sample) raised the maximum slope to +0.0160. Reaching +0.044
required a common allowance of **0.1554**. Only 19 of 1,322 measured
steps went farther outside the neighbours. Removing the cap on the
second step lowered the required allowance to 0.1332. This was a
[follow-up after seeing the failures](../../experiments/pace-holes/challenge.md).
Measured targets had already passed selection. Missing targets can have
quite different errors.

## What the gaps cannot tell us

With the 264 short estimates kept, 443 moments still lack three regular
intervals. If each had a continuing pace and we started each at zero
change, altering just **22 chosen moments** could reach the benchmark
in the last row. We do not know whether those movements occurred or
whether all the moments even had a pace. Empty track bins need not mean
silence. Crowding can remove entire files, and the tracks were built
using completed stretches. The two directions do not establish identities,
who heard what, or whether changes reflect the same prey or dive phase.

**Next test.** Recover the weak and missing intervals from synchronized
independent channels on the same passages, separating continued clicking
from a real stop. Recompute the slope with one verified outcome per target.
To test listening itself requires fresh encounters with verified callers,
received times and the other whale's prior behaviour. See the
[listener guide](listener-summary.md).

[Plan and counts](../../experiments/pace-holes/README.md) ·
[All run deletions](../../experiments/pace-holes/results.txt) ·
[Independent calculation](../../experiments/pace-holes/check.txt) ·
[Ocean Networks Canada Society, S-ONC-BOX](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays),
2024 derived click tables from [T-4259](../../experiments/pacific-boxes/README.md).
