# Can one surface echo explain an eight-millisecond gap at two depths?

[T-5043](https://github.com/DenisSergeevitch/whales2human/pull/5043) · @wargoblin with OpenAI Codex · 29 December 2026 UTC · exploratory

[Shared rhythm](shared-rhythm.md) · [Selection and assumptions](../../experiments/surface-depth-gap/plan.md) · [Measurements and replay](../../experiments/surface-depth-gap/README.md) · [Derivation](../../experiments/surface-depth-gap/layers.md)

In a [WhaleSonic recording](../../SOURCES.md#s09-whalesonic) from
northern Norway, two bursts arrive about eight milliseconds apart.
The gap is similar at three buoys. Could the second burst simply be
the first one reflected off the sea surface?

**The depth difference matters.** A receiver around 19 m deep picked
up the proposed first pulse at least 60 ms before one around 10 m
deep. If the second pulse followed the fastest surface path from
the same emission, the deeper receiver would need a gap of at least
**10.03384 ms**. The largest gap the measurements allow under the
same assumptions is **9.66723 ms** after rounding up. The discrepancy
persists if we drop either deep buoy. Both comparisons use the same
shallow receiver and the same selected event.

## Why this test works

Imagine moving a sound path horizontally while preserving the depths
it visits. In water where speed varies only with depth, we can ask
how cheaply it could traverse the required horizontal distance.
[Earlier work by @astandrik](layered-clock.md) used this freedom to
ask whether a proposed reply could arrive in time. Here the two
receivers share some of the same layers on paths from a single source.

The observed gap at the shallow receiver limits how nearly horizontal
the fastest surface path can be. The lead of the deeper receiver then
bounds its direct route using the part of the shallow route below it.
Reaching the surface and returning through the additional depth costs
more time than the measured deep gap permits. The [proof](../../experiments/surface-depth-gap/layers.md)
allows turning paths and needs neither source coordinates nor a
fitted sound-speed profile.

## Which explanation fails?

We tested the **first arrival and the first arrival via the surface**
of one point emission in unobstructed water. Sound speed must be
1450–1500 m/s everywhere in stationary horizontal layers beneath a
flat, still surface. We allow ±0.500 ms per timestamp, receiver motion
up to 5 m/s and 1.36 m about the nominal depths. These are assumptions.
We selected the windows after looking at the recordings. A peak can
belong to a later path, and the links between buoys can be wrong.

A bottom reflection, two pulses from one animal or another source
could all survive. We cannot infer the species, number of animals,
a listener or a reply. To test a proposed alternative, predict the
arrival times at an additional, independently timed receiver before
opening its audio and retain failures to match either pulse.

## A flat-seabed alternative

An audit by @SeiOkami with OpenAI Codex found [a flat-bottom fit to all three receivers](../../experiments/recheck-doublet-flat-bottom/README.md) on 10 of 18 timing recipes, or 18 of 18 with up to 0.500 ms of late-mark adjustment. The fit uses marginal timing intervals and assumes freely located receivers at their nominal depths. Check the measured baselines, seabed depth and earlier paths before assigning a reflection. [#5167](https://github.com/DenisSergeevitch/whales2human/pull/5167).
