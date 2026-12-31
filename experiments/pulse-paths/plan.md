# Does the middle pulse arrive from the same direction at two depths?

Exploratory test on reused S09 search clicks · 29 December 2026
Performed by: @weals-theater (with OpenAI Codex)

A series of peaks at τ, 2τ and 3τ could come from a source with
spacing 2τ if each pulse has a surface copy after τ. A flat surface
forces a change in incidence angle. We can bound it at a sufficiently
distant receiver without knowing the array's heading, the animal's
range or which receiver is farther. This tests a simple copy model
for a moving sequence of separate clicks. Neither arm identifies
a whale, establishes the internal pulse interval, tests social codas,
or infers hearing, absence or an answer.

## Prior knowledge and scope

The [S09 archive](../../SOURCES.md#s09-whalesonic) is WhaleSonic,
Rychen et al., ETH Zürich 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[version 1.0](https://www.research-collection.ethz.ch/items/729ee032-b2f7-4dee-b928-ecd369f06270).
The dates below were used for [T-2110](../../theories/current/s09-wideband-hear.md)
and [T-4581](../../theories/current/layered-clock.md) among others.
T-2110 measured single peak correlations and found no clear depth
effect. T-4581 used angles between proposed events and corrected
the 50 cm frame to **38.5 cm between sensors**. Its timing and
position errors are scenarios. [T-3828](https://github.com/DenisSergeevitch/whales2human/pull/3828)'s stereo delay returned at
twice the short gap in two clicks of one Dominica coda and failed
the planned coda test. [T-5018](https://github.com/DenisSergeevitch/whales2human/pull/5018) found that changing one eligible lag
can change the selected interval in a Dominica recording. [T-3412](https://github.com/DenisSergeevitch/whales2human/pull/3412)
measured cross-path consistency on single receivers. [T-3794](https://github.com/DenisSergeevitch/whales2human/pull/3794) showed
a moving bottom echo can imitate such consistency. [T-5032](https://github.com/DenisSergeevitch/whales2human/pull/5032) shows
how four arrival times can admit alternative source counts.
[T-4611](https://github.com/DenisSergeevitch/whales2human/pull/4611) and [T-4997](https://github.com/DenisSergeevitch/whales2human/pull/4997) locate potential sources from echoes. Our test
instead bounds the size of the necessary **change of local delays**
inside the click and looks for it in withheld sounds. We knew
the above reports, including date-level support, before this test.

## Archive and budget

Take the first 60 s of the [T-2110 windows](../s09-wideband-hear-plan.md)
on all three dates with its four buoy files, its short-regime support
and locally verified T-4242 navigation arrays. No other dates, no
extension after a miss. Dates are units for replication of a recording
pattern. Animals, other studies' surveys and earlier exploratory choices
may overlap. There are no untouched dates.

| File in Recordings | Seconds, right endpoint excluded |
| --- | ---: |
| `2023-12-29--17-12-53--01-55-12.hdf5` | 120–180 |
| `2024-01-02--18-17-17--01-06-01.hdf5` | 660–720 |
| `2024-01-11--08-00-48--04-35-27.hdf5` | 600–660 |

Use Rec-A (shallow) and Rec-B (deep), Tetra-Top,A,B,C, at 100 kHz.
Check the release SHA256SUMS against [T-4581](../layered-clock/sources.md)
and the three entries against T-2110. Read only one-second HDF5
chunks and index pages via HTTPS 206, matching byte range, total size
and response length. Cap at 700 MB of successful responses combined,
ignore no failed ranges. Fail closed on missing data, nonfinite samples
or SD below 10⁻⁹ for any channel. Store local SHA-256 of decoded
little-endian float32 per receiver, channel and cut before analyzing.
Use [T-4242's hashed navigation arrays](../buoy-order/plan.md#fixed-sample-and-inputs).
Whole-file hashes are archive references, not verification of unopened
bytes. Before the plan only the file size and HDF5 indexes of Dec 29
were checked locally. Keep pressure, station positions, absolute times
of marks and identities outside Git. Release derived counts, hashes
and code. Credit earlier measurement and tracking studies.

## Assign sequences before measuring pulse spacing

1. Use **only the three side sensors on each buoy**. Filter each
   60 s signal with fourth-order zero-phase Butterworth 2–20 kHz
   (`sosfiltfilt`, double precision). On Tetra-A take disjoint
   50-sample RMS values. Use SciPy `find_peaks` with height
   10^(13/20) times their median and distance 30 blocks.
   Around the first sample of a selected block maximize absolute
   filtered amplitude from −250 through +249 samples. Reject within
   100 ms of a cut edge. For A→B, A→C and B→C take the 101 samples
   centred on that mark on the first sensor and shift the second
   from −28 to +28 samples. Use dot product divided by both norms.
   Require a signed maximum ≥0.55 on each and closure within two
   samples (A→C minus the other two). Take the earliest maximizer
   for every tie. Reject a zero norm.
2. Separately per buoy, in time order, link a mark to the one track
   ending 0.15–2.5 s earlier whose two A-referenced delay means are
   within Euclidean distance four samples. Update by 0.85 old +
   0.15 new. Start a new track if none qualifies. If several do,
   omit the mark. Keep tracks with ≥10 marks, median gap 0.25–2 s,
   and at least half the gaps in 0.20–2.50 s. As a coarse species
   screen require median low to high band power ratio ≥6 dB. Take
   the mean powers at 2–16 and 20–42 kHz inclusive on the unfiltered
   Tetra-A samples [−100,100), symmetric Hann window and 1024-point
   DFT, then 10 log10 of the ratio. Add 10⁻³⁰ to each mean power
   before division. Call them candidate search trains.
   Noise and other species remain possible.
3. Pair marks in different buoys only if the absolute time offset
   is ≤(horizontal separation + 30 m)/1450 m/s + 2 ms. Use each
   recorder's nearest-second navigation at its own mark, ties even.
   Between the same two local tracks keep increasing chains with
   gaps 0.15–2.5 s on both and successive offsets differing by at
   most 3 ms plus 1.5% of the larger gap. Enumerate pairs on a
   chain of at least eight matches by forward and backward longest
   paths. Reject any mark with multiple possible partners including
   other tracks. Retain groups of ≥8 unique pairs per track pair
   after this cut. No estimated pulse spacing or top signal enters
   assignment. A side trigger can itself pick a later arrival.
   This is an acoustic link under motion assumptions. Timing alone
   can follow a wrong beat ([T-4664](https://github.com/DenisSergeevitch/whales2human/pull/4664)). Repeat linkage with the times
   on A shifted by +5 s and −5 s, keeping the original positions
   and intervals. Report coverage for both shifts.

## Predict the middle peaks on withheld clicks

Filter all sensors at 2–20 kHz as above and form their analytic
envelopes with the magnitude of the Hilbert analytic signal.
At each side mark anchor on the largest Top envelope value
within ±40 samples, earliest on ties. Order a linked group by Rec-B time.
On **odd ranks only, Rec-B Top only**, take the interval L = 2τ
from the maximum of the mean normalized envelope autocorrelation
at integer lags 400–900 samples inclusive. Subtract the median
envelope on [−15,−5) ms from the [−1,20) ms window, clip below
zero and normalize the full autocorrelation by lag zero per click.
Use zero curves for zero lag-zero energy.
Use the earliest maximum inside the range that is ≥ its left
neighbor and > its right neighbor. If absent or below 0.10,
abstain for that group. There is no harmonic guard or retuning.
This defines a proposed period to test, independent of the
withheld clicks' late envelopes.

On **even ranks**, both Top sensors separately, search for local
peak maxima (same tie rule) at τ, 2τ, 3τ, 4τ. Use ±0.12 ms for each,
on an integer grid even if τ is between samples. Require height
≥4 times the noise median and ≥0.10 times the anchor and select the
largest qualifying peak. Require anchor ≥8 times its noise median.
For each anchor and chosen peak repeat the signed lag calculation on
all six local sensor pairs in Top,A,B,C order, centred on the Top
peak. Require maxima ≥0.55, integer lags within 28 samples and
every triangle closed to two samples. Include among alternative
lags every lag ≥0.55 and within 0.05 of its pair maximum. For each
local pair of arrivals let W be the largest absolute change of lag
on any of the six edges, maximizing over those alternatives separately.
Treat W ≤2 samples as the same local pattern. Count absent peaks,
missing angles and competition as unresolved. Never replace a failed
assignment by another partner.

* A visible **long** train requires direct, 2τ and 4τ peaks repeating
  the local pattern relative to the anchor at both buoys. Report
  separately a missing middle when both odd windows at both buoys
  have envelope maxima below half the weaker of the two later even
  peak heights within that buoy. This excludes only middle peaks
  above that explicit floor in the tested windows.
* A visible **short** train requires direct, τ, 2τ and 3τ peaks,
  W ≤2 from the anchor to each at both buoys, and W ≤2 from 2τ to
  3τ too. Require the surface exclusion below for both direct→τ
  and 2τ→3τ. The two labels can share an even backbone. Report counts
  with and without the surface exclusion. These are received patterns.
* For a more sensitive diagnostic, count direct, τ and 2τ only,
  with W ≤2 from the anchor to each at both buoys, plus the surface
  exclusion on direct→τ. Report it separately even if 3τ is missing.
* Repeat each visible train test moving all post-anchor windows
  together by +τ/2 and −τ/2. These are checks for nonspecific hits.
  Compare counts **before** geometric exclusions because their power
  depends on the candidate lag. Repeat the complete scoring on the
  two timing shifts, redoing selection, parity and L. For a separate
  check swap odd and even ranks. Give each date's denominators
  including all abstentions.

Also report a continuous comparison before angle and height cuts
to separate low signal from low geometric coverage. Within a
channel, R(x) is the maximum Top envelope in ±0.12 ms of lag x
divided by anchor amplitude, capped at one. Abstain if anchor is
zero. For k = 1, 2, 3, use the local contrast

    C(k) = R(kτ) − [R((k−0.5)τ) + R((k+0.5)τ)]/2.

Report C(2) and [C(1)+C(3)]/2 on matched held-out clicks with
a defined L. Average clicks within track pair, then pairs within
date equally. Use both buoys separately. Separately
score each single buoy's full local tracks of ≥10 marks using
that buoy's own odd clicks for L and even clicks for this contrast.
These contrasts can reflect pulse strength, interference or shared
path structure. They alone cannot reject either mechanism.

## Necessary change for a surface copy

Assume a static flat surface, one homogeneous speed c between
1450 and 1500 m/s, direct arrival followed by one specular surface
copy of the same pulse, and a regular tetrahedron of side e = 0.385 m.
For one buoy write R for direct range to Top, R′ = R + cδ for the
image range, h for Top depth and z for source depth. Then
R′² − R² = 4hz. Direct and image unit vectors u,v from Top
toward their sources obey

```text
||u − v||² = (4z² − (cδ)²)/(RR′)
           = (cδ/h)² [1 − (h² − (cδ)²/4)/(RR′)].
```

Let D be the horizontal separation of the two recorder fixes at
the first arrival of this local pair, less 2 m on each end for
position, motion, time rounding and sensor offset. At least one
Top is at range ≥ r = D/2 from a common source. We need not know
which. On each buoy let H = array_depth_m + 2 m. If r ≤ H on
either buoy abstain. For the farther buoy the chord is at least
(cδ/H) sqrt(1 − H²/r²). A regular tetrahedron projects onto any
unit line with width ≥ e/√2. Its four vertex projections have
variance e²/8 about the centroid, bounded above by width²/4.
For a vertex within e of Top, the excess of exact distance over
its first-order projection lies between 0 and e²/[2(r−e)] by
rationalizing the distance. Differencing the two waves and then
two sensors costs at most e²/(r−e). Allow a further change of
0.02 in unit direction from frame rotation between arrivals.
The following necessary inequality is in seconds. Use observed
Top peak separation minus 0.10 ms floored at zero for δ_min.
For 2τ→3τ use recorder positions at the corresponding 2τ peaks.

```text
(W + 2q)/100000 ≥
    e/√2 × δ_min/H × sqrt(1 − H²/r²)
    − [e²/(r−e) + 0.02e]/1450
```

Here q = 1 sample is allowed per edge per arrival. Reject a simple
copy for this pair only if the inequality fails at **both** buoys
by more than 10⁻⁹ s. Repeat with q = 2, depth and position budgets
5 m, rotation allowance 0.05 and timing allowance 0.20 ms jointly.
These are conditional error budgets, uncalibrated on natural fronts.
Treat Top as fixed within a direct-copy pair. Additional translation
and timing errors have to fit the assumed allowances. The test
cannot rule out diffuse scattering, multiple paths, a hidden
earlier pulse, a tilted or moving surface, refraction, interference,
wrong pulse associations or two distinct emitters.

## Decision and falsification

The primary prediction is at least one group with two or more
short-pattern validation clicks on each of at least two dates.
Before geometric exclusions, require more groups with two or more
short-pattern validation hits overall than under each window or
timing shift. Report the stricter geometry and parity repeat even
on failure. A long-pattern example with the stated missing
middle on two validation clicks on two dates is a separate descriptive
target. A missing middle never establishes a true biological interval.
No dates are replaced. Missing support is inconclusive about biology.

Check the geometric inequality independently by computing exact
point-source distances to the four vertices for direct and image
sources. Use both orientations of a regular tetrahedron (Top up
and Top down), depths 10 and 19 m, horizontal ranges 50, 100, 300
and 1000 m, source depths 5, 20, 100 and 300 m, c = 1450 and
1500 m/s and r = 50 m. No rejection of the true image is allowed.
Check injected visible short and long patterns at L = 5, 7 and 8 ms
on a pair of static arrays 200 m apart, centre depths 10 and 19 m,
source 100 m deep at the horizontal midpoint, c = 1470 m/s. Use
Gaussian-windowed 8 kHz cosines of SD 0.06 ms with relative heights
1, 0.5, 0.7, 0.4 and 0.45 at ranks 0..4, suppress odd ranks for
long, use exact propagation times, identical within-click directions
and no noise. Evaluate the withheld peak and geometric rules at
supplied L and anchors. At least two of three examples per class
must be recovered. Otherwise report the method failure separately.
