# What would distinguish a second source from the surface echo?

[T-5008](https://github.com/DenisSergeevitch/whales2human/pull/5008) · @wargoblin with OpenAI Codex · 29 December 2026 · exploratory

[Reproduce](../../experiments/hawaii-array/README.md) · [Prior exposure and plans](../../experiments/hawaii-array/plan.md) · [Source and selection](../../experiments/hawaii-array/sources.md)

A sensor array can hear a second arrival on **every channel** and
still leave its origin unresolved. A surface echo has the travel
distance of a signal from a mirror point above the water. Rotate that
point around a straight line of receivers. Its distance to every point
on the line stays the same. In the fitted examples this rotation puts
the point underwater at the depth of the original source.

## What was recorded

One minute from [NOAA PIFSC HICEAS 2017, S08](../../SOURCES.md#s08-hawaiian-array)
on 28 October contains an already inspected triple with two candidate
arrivals per pulse on all six channels. This is the same minute as in
[the array checks](hawaii-center.md), with no independent date reserved.
At 500 kHz a single delay per pulse would need errors of at least 230,
221 and 209 µs per separation across the phones. A simple common
delay thus misses a 125 µs tolerance on each pulse.

In [the construction](../../experiments/hawaii-array/six.md), one
stationary source P emits three times. Its flat-surface image and a
distinct submerged Q emitting at those same three instants predict
**identical late times** along the moving line. Early arrivals always
come from P. Seven parameter sets place both branches within 100 µs
of every selected mark. At a range of 1 km, P and Q are 25.16 m apart
and the worst error is at most 63.350 µs. That example permits depth
deviations up to 2 m from logged cluster medians. These parameters
were fitted to the marks. They do not locate an animal.

This is a demanding rival. It needs perfect synchrony, a straight
moving cable and uniform water. The predicted pressure fields need
not coincide. Q could produce a further reflection. The flexible
pressure model admitted all 18 predicted windows, but moving its
third window 1.5 ms later improved 15 fits. On the third pulse two
receivers even change their preferred polarity or peak with the
window. Neither timing nor this control assigns a caller or a path.
The two explanations need not be equally plausible.

## A measurement that could settle the restricted comparison

The [design calculation](../../experiments/hawaii-array/design.md)
concerns a single independently identified late wavefront. Compare its
arrivals on three synchronized receivers on a vertical line. The middle
one lies 20 m below the top. Each receiver is within 10 cm of its
nominal position and each stamp within 100 µs, allowing these errors
under both explanations. The rival can be a direct pulse from **any**
point at or below the surface with its own emission time and any
constant speed from 1450 to 1550 m/s. It need not fit the tow cable.

At a 75 m span both bounds exclude every such rival for all seven
reflection examples. A sharper joint bound also works at 60 m. At
50 m one explicit point at the surface remains possible. These
are predictions. No vertical receivers recorded this event.

With the same nominal top and each fit’s own depth, a [follow-up by @ignatnikitenko](../../experiments/hawaii-array/placement.md) brackets the required span. Three equally spaced receivers suffice at 49.5 m. At 49.4 m a surface rival survives any placement within the segment.

A decisive independent test would use passive recordings with surveyed
positions, synchronized clocks, a measured sound-speed profile and a
component identified across sensors without using the target delays.
Freeze the image predictions from the line before opening the vertical
times. Retain the reflection assignment only if the three stamps fit
its error bounds and exclude the entire direct family. A fit by both
leaves the origin open. A miss by both calls the propagation or
component assumptions into question. Abstain on ambiguous wavefronts,
unverified geometry or unbounded refraction. This cannot rule out two
different pulses, another reflected path or multiple animals.

## Relation to earlier work

[Shared rhythm](shared-rhythm.md) and [the joining guide](joining-summary.md)
need independently identified speakers. [#4058](phantom-echo.md)
and [#4226](phantom-range.md) ask whether other arrivals on 19 July
fit a reflection and range constraints. Here both explanations are
constructed on the same October peaks, with the 5 km cap on both
points. [#4983](https://github.com/DenisSergeevitch/whales2human/pull/4983)
addresses pressure equality in a different ideal waveguide. Its
pressure identity does not transfer to these field measurements.
