# Could the two rhythms share a direct arrival and its surface copy?

31 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory publication plan.
All eight peaks, bounds, counterexamples and failed partner checks were seen
before this first public commit. There is one selected recording on one
previously studied day, no reserved split or statistical replication.
A calculation is available after the full clip. No forecast of a recipient,
caller identity, hearing, response horizon or movement is made.

Use the [caller-label guide](../../theories/current/caller-label-summary.md)
and [shared rhythm](../../theories/current/shared-rhythm.md).
[T-5353](../../theories/current/tag-clock.md) compared these two rows
with an external list. That check was sensitive to the time model.
Here no other recorder's times enter. [T-5315](../../theories/current/missing-direct.md)
examined a different clip and broader timing paths. We test a specific
flat surface, including the motion of the two hydrophones.

## Observation and decision

Take **all** eight fixed peaks from the [published rows](../tag-clock/plan.md)
for [S07](../../SOURCES.md#s07-wham-clips) 1378.wav, Dominica, 2 March
2015, sw15_061b, 120 kHz, stereo signed 16-bit. [Hashes](inputs.sha256).
Chronological zero-based frames, with H then L in each close pair:

    48386   51617    103106  104455    155869  158344    206869  212190

Verify local maxima of the sum of squared backward differences on both
channels, 61 frames centered on the pick, strictly above the left neighbor
and at least the right. Estimate signed lag of channel two relative to one
by maximizing the normalized dot product at integer shifts −15…15. Use
121 centered samples of backward differences and separately 241 centered
samples filtered by the symmetric 241-tap Hann-windowed ideal 4–30 kHz
bandpass. Its coefficient at j = −120…120 is
`(sin(πj/2)−sin(πj/15))/(πj) × (1+cos(πj/120))/2`, limit 13/30.
Require both unique interior peaks above .8 and interpolate each with the
three-point parabola. Take the interval spanning both lags, round outward
to a millionth of a microsecond and add one such unit at each end.
Stop on input or measurement failure.

For each of 28 pairs test a common point emission, direct first and one
specular return from the horizontal surface. Use homogeneous still water
and speed c ≥ C = 1400 m/s. Receiver midpoint speed ≤V = 10 m/s,
individual phones ≤W = 15 m/s. Midpoint and apertures at depths 240–275 m.
Time errors ≤4 ms to the mean of the two phone arrivals. Each physical lag
plus one arbitrary common offset lies within 2 µs beyond its interval.
Aperture length ≤B = .050 m, absolute vertical unit component ≤.182, full
baseline vector change ≤D = .001 m within each close pair at its true
mean times. Rigid spacing and a unit direction chord ≤.020 suffice.
A maximum length and small direction change alone proved insufficient
in the first local reading. Include the variable-spacing example below.

* Reject on timing if the frame gap minus 966 exceeds 120000 × 550/1390.
  This grants three extra frames on either end to reach midpoint times.
* Otherwise let T be the observed gap in seconds plus .008, A=B/(C−W),
  P=CA and k=.591. Put
  `M=D+B[k((C+V)T+2P)+VT+D/2]/240`.
  Verify M/(C−W) < A. Reject when the distance between measured intervals
  exceeds `4 + 10^6 (M+2WA)/(C+W)` in µs. Also report the original looser
  cap `10^6 [D+B((k((C+V)T+2P)+VT+P)/240+2W/(C−W))]/C`.
  Show the residual where the refined test loses strictness and the effect
  of ±2.5 µs instead. One survivor defeats the complete exclusion.
  Passing a necessary condition cannot prove a return.

## If one moving source emitted eight times

Add a source speed ≤10 m/s, a direct distance ≥6 m at selected direct
midpoint receptions, and vector changes ≤.0075 m between any picks in
adjacent pairs. Require direct and surface paths on extended trajectories.
Timing to each notional midpoint now has e=483 frames of slack.
Ask if every scheduled counterpart could find more than 31/3234 of
its selected packet's energy anywhere within e frames. Give any noise
full credit, allow peak reuse and give gates touching a file margin
unlimited support. This threshold followed inspection. Report a bound
on **recorded difference energy** only. The rival can retain arbitrary
attenuation or cancellation.

Use equivalent lengths scaled by C/c, R=141/139, r=10R and p=.026 m.
For two selections separated by g frames set T=(g+2e)/120000,
L=(r+V)T+2p and
`Z=(interval distance in µs−4) C/(10^6 B)−2W/(C−W)−D/B`.
For a common route with Z>0 the smaller midpoint range cannot exceed
p+L/Z. Use D=.001 within each close pair and .0075 for adjacent H/L
crossings. Exclude two direct or two reflected selections within each
pair, then two reflected selections across opposite labels in adjacent
pairs. If either check fails, abstain. This leaves two assignments.

For frame 51617 enclose its direct-to-surface delay in [4500,47491] frames
by the lower bound (240Z−3L)/(C+V+3r) seconds on the first pair and the
depth ceiling. On the other picks allow all delays compatible with the
following relaxed propagation. Use these post-selected contradiction
subsets after classifying the complete eight:

* H direct: 51617 S, 155869 D.
* H reflected: 51617 D, 103106 S, 104455 D, 155869 S, 206869 S.

Let q be the offset from selected frame f to the hidden time, positive
toward the partner (subtract for S, add for D). Start with [4500−e,47491+e].
Intersect with the offset intervals given by all integer centers with
energy ≥floor(selected ×31/3234)+1, each widened by e. Give the same
credit through frame 31+e and from N−32−e onward. Use λ=.970.
The coefficients are (a,b)=(λ,1) for S, (1,λ) for D. To move from a
retained interval [x,y] to the next pick f′ with coefficients (u,v),
put h=(1−λ)(f′−f) and project to
`[(a x−(b+v)e−h)/u, (b y+(a+u)e+h)/v]` rounded out to whole frames.
Verify emission order at each step, including the latest possible hidden
S before a following measured S. Merge touching intervals. A nonempty
final set in either chain defeats this certificate.

## Fitted alternatives and pressure checks

Use [S06](../../SOURCES.md#s06-depth-and-posture) sw15_061bprh10.mat at
10 Hz and [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV line 167
including header for the conditional origin TsTo−.5 = 7155.1178 s.
Interpolate depth linearly with index zero at time zero. Check extrema
over the selected span widened by 1.009 s plus one frame either side.
Use the second tag axis as a proxy. At each tick average A and M over
11 centered samples, take down as negative normalized acceleration,
north as normalized magnetic field perpendicular to down, east as north
cross down. Interpolate the three second components and normalize again.
This proxy cannot calibrate phone spacing or sub-frame lag errors.

1. Midpoint (0,0,depth), phone separation .045 m along that axis. Use
   one stationary point (−260 cos 69°,−260 sin 69°,256) m, speed 1500 m/s,
   zero bias, H direct and L reflected. Solve for each emission giving
   the measured mean time, then both arrivals of both routes. Check
   physical delays against the intervals and motion assumptions. This is
   an existence example fitted to the picks. It makes no amplitude fit.
2. At each predicted partner mean search ±600 frames. Require the whole
   gate and 3600 frames on either side inside the clip. Test both the
   strongest energy and any local maximum. Require energy ≥2000 and ≥10
   times the local ±3600-frame median floored at one, all samples in
   ±180 frames below 32767 in absolute value, both lag correlations ≥.8
   with unique interior peaks (±5 shifts here), predicted lag at most
   4 µs beyond their interval. Compare to all common shifts ±30…100 ms
   at integer ms on equal coverage. Also test radii 120, 300, 1200, 2400.
   A hit supports the measured counterpart under this screen only.
3. Drop vector stability. Use a horizontal array of variable length, a
   source 1000 m away at c=1400 and desired lags at the midpoints of the
   two estimates. Treat the first seven as direct and last as surface.
   Solve for spacings in [0,.05] m, with a common source depth in [50,190] m
   chosen to make the last pair share emission time. Hold each spacing over
   ±.1 ms around the pick and interpolate linearly between. Check the two
   moving-phone equations directly. This tests a missing assumption.
