# What can depth establish about a missing arrival?

T-4932 · [Original question and scores](README.md) · [Plan](plan.md) ·
[Follow-up](supplement-plan.md)

## What the clocks mean

Use A seconds as physical time and let B seconds x map to C + q x.
This assumes stable rates, matching acoustic origins across tables
on each instrument and no missing clock segments. With travel times
p to A and r to B for one emission, the recorded difference is

    t_A − x = C + (q−1)x + p − r

before mark error. A peak in this difference may mix hardware offset,
drift and unequal paths. Even perfect agreement on one train need not
locate a new source correctly.

The [photo comparison](../../theories/failed/photo-offsets.md)
supports multiple offsets under its own fitting rule. The central
scenario enlarges [3823, 3839] s by allowing q within 50 ppm of
one as in [T-3435](../common-tag-clock/plan.md). For the three-mode
test also take [3675, 3691] and [3971, 3987] s separately and retain
the weakest bound. Other offsets appear when a dive is removed.
No range here is a confidence set.

The two S06 p vectors have 350,694 and 242,212 values at 10 Hz.
Use index i at i/10 local seconds, with no calendar time inferred.
Use only the estimated wear intervals inset to [60, 26678] s on A
and [60, 21683] s on B. These omit the [listed initial fault](../../tools/s06.py)
on 061b. There is no listed pressure fault in these strips. Checking
the length, rate and finite samples cannot validate the time origin.
The [061b motion analysis](../flank-clock/README.md) did not establish
the audio offset. Allow 5 s on each motion clock separately. An
alignment error outside this allowance can invalidate the bounds.
For instance [T-4599](../gap-order-depth/transfer.md#what-does-the-last-click-measurement-miss)
reports an 11.23 s skip on a **different** instrument, 091a.
We never use that tag, or the click table's z values, as a clock.

## Necessary delay

Let Δ be remote arrival minus local arrival in A seconds. Assume the
emitter is within R = 20 m of one recorder at emission, speed of each
recorder at most V = 15 m/s, propagation in [1450,1600] m/s in this
frame, and a local direct first path. Assume the start corresponds
to that first reception on A. If the near tag fails to detect the
first path, its first *listed* click need not meet this bound.

For the branch |Δ| ≤ H = 2 s, take W expanded by 1 ms on either end
to [a,b] for the A reception. The B reception lies in

    [(a−H−Cmax)/qmax, (b+H−Cmin)/qmin].

All lower numerators are positive here. Expand each reception
interval by its own motion timing allowance. Take p from the floor
to the ceiling sample, inclusive. Round the minimum down and maximum
up to millimetres, then expand both sides of each range by 20 m and
0.1 × 1.00005 × V = 1.500075 m. The first allowance is 5 m for
calibration and conversion plus 15 m for dynamic error. The second
permits motion over one sample at the largest rate. Take Z as the
distance between the two resulting intervals, zero on overlap.
These depths refer to **their respective reception times**, so
motion during the difference is already allowed in Z.

The source need not travel with the tag after emission. At time h
after emission, the local tag can be at most R+Vh from the emission
point. For h = R/(1450−V), a direct wave at the minimum speed can
already reach it. Thus local travel time is at most h. At local
reception the receiver is still within R+Vh of the emission point.
The receivers' positions at their two receptions are at least Z
apart even with unknown horizontal movement. The triangle inequality
puts the remote receiver at least Z−R−Vh from the emission point at
remote reception. Propagation to that point takes at least

    max(0, Z−R−Vh)/1600 seconds.

For |Δ| > H the remote arrival must be later because local travel
cannot exceed h < H and propagation times are nonnegative. Hence
both branches obey

    Δ ≥ L = min(H, max(0, Z−R−Vh)/1600 − h).

H limits the computable lower bound. It places no upper limit on
travel time. A nonpositive L gives no ordering. The same argument
applies to the larger error and R = 50 m stress.

For a given B mark x, take the possible range of C + q(x ± 0.001)
minus [a,b]. A source near A requires the upper endpoint to reach L.
A source near B requires the lower endpoint to be at most −L.
Passing either check leaves the mark unresolved. In particular,
the criterion cannot exclude an unrelated source far from both.

## Why both edges matter

Let W run from l to u. For one fixed clock, an A-near event at
u on A must arrive on B at or after (u+L−C)/q. A B-near event at
l on A must arrive on B at or before (l−L−C)/q. When **both** are
admissible and L is positive, any one continuous B search interval
required to cover both possibilities must span at least

    (u−l+2L)/qmax.

These are physical arrivals at exact A endpoints. The earlier 1 ms
expansion already guards pressure lookup. If only recorded endpoints
are specified and both A arrivals and both B marks may err inward
by 1 ms each, a weaker bound on recorded B span is
(u−l−0.002+2L)/qmax − 0.002. For window 9 the exact central L is
1339774199/9184000000 seconds, giving at least 1.764774 s and
1.760774 s respectively, rounded down. No insertion at either edge
has been established. A uniform upper guarantee over both roles
would need maximum path differences and the entire clock range.

## Two local examples

After the main score we recorded a separate [local plan](supplement-plan.md).
Its SHA-256 on LF text was
`a346e37b525faf3e7dcd536b4bada4a5d630d5fe2b0242442d41625375fca9fb`
before calculating these examples and the two checks below.
There was no public timestamp for the follow-up before scoring.
All three are exploratory.

Fix C = 3833.84 s and q = 1. Choose zero motion-clock displacement.
From W expanded by 2.1 s per side take every sample from floor
through ceiling on each tag, translating to B by subtracting C.
On each tag intersect all intervals [p−5,p+5] m with depths ≥1 m.
If both intersections are nonempty, choose the nearest two depths.
Use the lowest common depth if the intervals overlap. Keep both
tags stationary locally. With vertical difference z and horizontal
separation D, inter-tag distance is s = sqrt(D²+z²). Place the
source on the segment, 20 m from the near tag. For straight paths
at 1500 m/s the local time is h₀ = 20/1500 s and the difference
d = (s−40)/1500 s.

| Source near | Emission in A seconds | A arrival | B arrival translated into A seconds |
| --- | ---: | ---: | ---: |
| A | u−h₀ | u | u+d |
| B | l−d−h₀ | l | l−d |

Each row is a separate hypothetical event. The opposite role
at either of the other endpoints uses the same formula with u
and l interchanged. All eligible examples have 0 < d ≤ 2 s,
so all instants fall within the checked interval since d+h₀ < 2.1 s.

For window 9 this construction works even with the 5 m depth
allowance. Keeping those depths fixed, D = 50 m gives
190,426 ≤ d < 190,427 microseconds, while D = 500 m gives
369,729 ≤ d < 369,730 microseconds. With 200 ms of padding around
the exact clock projection the first case fits both endpoints
and both roles. The second misses both outer arrivals. Even 1 ms
of independent error on each arrival cannot change either decision.
The calculation uses the exact comparisons s² ≤ 337² and s² > 343²
in square metres for this guard.

| Error per tag | Required eligible / opposite decisions | Other eligible / opposite decisions |
| --- | ---: | ---: |
| 5 m | 11 / 6 | 6 / 2 |
| 20 m | 16 / 11 | 16 / 11 |

Counts were unchanged without the 2 ms guard. Empty depth
intersections only defeat this stationary construction. The
examples exhibit ambiguity within a local measurement model.
They do not assert these animals held station, a particular anatomy
or orientation, or a globally consistent trajectory for the day.
Errors can vary per sample within the envelope. These are separate
examples for each window, with no simultaneous reconstruction of
239 events.

## Can the nominal train setting survive the depth check?

For each of the 432 unique mark pairs in the 333 March matches,
take both local ±1 ms reception intervals from the marks directly
and apply the primary depth allowances. Under C = 3833.84 s, q = 1
write e = C+x−t. The inequalities are e+0.002 ≥ L for a source near
A and e−0.002 ≤ −L for a source near B. Require the same role to
survive all nine marks. Every train has pressure support. Of the
333, 188 admit either role by these necessary checks and 145 admit
only B. None requires A alone or fails both directions. The clocks
therefore survive this particular challenge. The same marks could
come from another animal or a reflection. No source assignment
follows, and a common physical trajectory has not been fitted.

## Does drift restore the photo projection?

For the 432 distinct pairs (t,x), intersect the central (C,q)
rectangle with the closed strips |C+q x−t| ≤ 0.2 in seconds. Use
nominal marks as in the timing control. The nominal train setting
satisfies all the strips. The intersection has nine vertices.
Linear extrema on these vertices suffice to test all the locators.
Even the earliest B instant in the 3832 s projection of window 9
maps strictly after the end of W. Taking x±1 ms at each of the three
marks and reapplying the central L still excludes a B-near arrival
for all three. No A-near case is excluded.

[An independent calculation](verify.py) needs only the earliest and
latest B anchors. Call them x₀ and x₁ with corresponding A readings
t₀ and t₁. All candidate B times in the photo projection, including
1 ms at either end, lie strictly between them. For any affine map f
satisfying just these two strips,

    f(x) ≥ t₀ + (x−x₀)(t₁−t₀)/(x₁−x₀) − 0.2.

The right side is increasing and already exceeds the right edge
of W plus 1 ms at the leftmost tested B instant. This establishes
disjointness even allowing these endpoint errors. The premise is
agreement with recorded lags. No argument here separates the true
clock from paths, excludes a clock jump, or verifies continuous
recording between matched marks.
