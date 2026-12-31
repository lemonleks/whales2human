# How much of a second recording would a missing start require?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

## Decision before scoring

The [T-4557 coverage check](https://github.com/weals-theater/whales2human/blob/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/experiments/hidden-boundary/audio.md)
found no complete waveform for any of the 16 gaps required by the
239-insertion reconstruction on 2 March 2015. Could a narrow search
on the other tag check one of these gaps? The distinguishing observation
is a vertical separation requiring a larger difference in arrival times
than a search with **0.2 seconds of padding** can admit, even with the
correct clock. This tolerance comes from the [T-3074 linking
rule](../../tools/coda-pairs.md#how-the-pairs-were-found). That rule
was developed for listed pairs. It makes no promise about these gaps.

**Primary test.** For gap 9, the shortest necessary window, predict
that the conservative lower bound L below exceeds 0.2 s under the
central clock family. A smaller or equal value leaves the test
unresolved. Report L for all 16 and the other 16 windows, including
the count over 0.2 s in each set. Missing or faulty support means
abstain, never zero. Pressure alone cannot supply an upper bound
on propagation time or certify coverage.

**Separate observed check.** Can the difference between the two
published clock choices be detected on candidate shared click trains
on these same tags and on two other previously studied tag pairs? Can it
also be detected on independently selected coda patterns on those
other dates? The decision rule is below. A failed control prevents
recommending the favored projection as a locator. Even a pass cannot
identify a hardware clock, speaker, listener or response.

Exploratory. All three dates and views are reused. The two
[clock](../../experiments/next_click.py) [estimates](../wearer-clock-anchors/plan.md)
are known to differ by 1.84 s, longer than window 9 (1.4731 s).
A previous local inventory found three S429C marks on the second
tag in its unpadded 3,832 s projection, no marks there on the first
tag, and no complete clip. The T-429 shared-train peaks, T-3054 failed
coda recovery, [T-3751](https://github.com/DenisSergeevitch/whales2human/pull/3751)
surface versus deep search result and [#4378](../missing-copy-clock/plan.md)
clock sweep on another date are known. Before this plan we checked file
availability and hashes. We have not read pressures for the target
windows or scored these controls.

## Inputs and units

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, Dominica Sperm Whale Project (DSWP).
  Original CSV SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Take sw061b, sort by exact decimal TsTo. Exclude all ties and
  nonbinary or missing Focal. Break at each exclusion or REC change.
  Require 1,266 retained starts. Number the consecutive pairs (t,u)
  within runs with 10 < u−t ≤ 20 s from 1 to 32 in time order.
  W = [u−10,t+10] on the first tag A. The [original analysis](https://github.com/weals-theater/whales2human/blob/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/experiments/hidden-boundary/README.md)
  requires ranks 2, 5, 8, 9, 12, 13, 16, 18, 19, 20, 21, 22, 23,
  24, 29 and 30. Freeze the original roster. No split-row additions.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Marques and the original tag teams including DSWP, clall.txt
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
  Take sorted distinct sss seconds per tag. S429C and S19A have
  unclear separate data terms. No source rows, absolute click
  times, coordinates or audio in the results.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.,
  DSWP, Mendeley v2, CC BY 4.0. Use p at fs = 10 Hz on
  sw15_061b (A) and sw15_061c (B) at the
  [T-531 pins](../last-ascent.sha256). Index zero means zero
  seconds. All pressure measurements below use only this pair.
  Use [S1821W](../../SOURCES.md#s1821w-wear-estimates) estimates
  inset 60 s, hence [60,26678] on A and [60,21683] on B. Require all
  requested samples inside these strips, finite and free of
  [listed faults](../../tools/s06.py). Do not use pitch, heading
  or other posture estimates.

## What time can the second tag show?

Assume physical seconds on A. Map local B seconds x to C + q x
on A. Assume the acoustic table on each tag and S429C have that
tag's same origin and rate, with no skips. Otherwise withhold clock
transfer. Treat ±0.001 s on each local mark as a model allowance.
Pressure may differ from that local clock by up to 5 s at every
arrival. This allowance is applied separately on each tag. The
[061b movement test](../flank-clock/README.md) did not establish
that offset. The clock model is conditional.

The primary family takes C in [3823,3839] s, the central interval
from the [T-4327 photo comparison](../../theories/failed/photo-offsets.md),
and q in [0.99995,1.00005], a 50 ppm sensitivity range as in
[T-3435](../common-tag-clock/plan.md). We enlarge the constant
photo scenario with drift. These are scenario limits, with no
confidence interpretation. Repeat with q=1 and C fixed to 3832
from T-3054 and to 3833.84 from T-429 separately. Also report
the weakest bound across the three disconnected intact photo
intervals [3675,3691], [3823,3839], [3971,3987] with drift. Any
unsupported interval makes that combined result unavailable.
Alternative photo modes and shifts after deleting a dive leave the
unrestricted calendar alignment open. A shared click records
clock difference **plus path delay**. It does not collapse this set.

## Necessary delay under a nearby source

Test a first arrival from a source at emission within R = 20 m of
one tag, either A or B. No identity is inferred from Focal. The
alternative of a third, unconstrained source gives no positive
pressure-only delay bound. Take a receiver speed limit V = 15 m/s
and propagation speeds from 1,450 to 1,600 m/s in the fixed frame.
The lower speed and receiver limit follow the
[March pressure check](../../theories/current/march-trio-audio.md).
The upper speed, R and all error envelopes here are design
assumptions. Require an unobstructed local first path that arrives
at least as early as propagation at the lower speed to the moving
receiver. Reflections, an undetected direct path on the local tag,
or an invalid speed limit can defeat this model.

1. Expand W to [a,b] by 0.001 s per end on A. For an arrival
   difference of magnitude at most H = 2 s, the B reception lies
   inside [(a−H−Cmax)/qmax, (b+H−Cmin)/qmin] for positive numerators.
   Otherwise abstain. Expand each tag's own interval by 5 s for
   pressure timing. Take samples from floor(10 × lower) to
   ceil(10 × upper), inclusive. Round p outwards to the enclosing
   millimetres. Expand each depth range per side by 20 m (assumed
   5 m calibration and conversion, 15 m dynamic error) plus
   0.1 × 1.00005 × V m for motion between samples. Let Z be the
   distance between the resulting two depth intervals, zero for
   overlap. This allows movement between the two arrival times.
2. Local travel time is at most h = R/(1450−V). At local reception
   the receiver is at most R+Vh from the emission point. Remote
   travel distance is therefore at least max(0,Z−R−Vh), even
   with unknown horizontal motion. Bound remote minus local arrival by
   L = min(H, max(0,Z−R−Vh)/1600 − h). For an absolute difference
   above H the remote tag must be later because h < H. Thus
   the same lower bound applies without imposing a two-second
   upper limit on propagation. With L ≤ 0 make no ordering claim.
3. When L > 0, an A-near source arriving at the **right** edge of
   W on A must reach B at least L later. For a B-near source at
   the **left** edge on A, B must receive at least L earlier.
   For any one clock that allows both scenarios, covering both in
   a single B interval requires at least (width(W)+2L)/qmax local
   seconds. This is conditional on the search being required to
   include both endpoints and roles. There is no claim that both
   worlds occur or that this width is sufficient. Report the same
   tests with R=50 m, V=15 m/s, 50 m depth error per tag, ±10 s
   pressure timing and the central family with drift.
4. For gap 9 only, keep the three previously counted B marks
   selected by x+3832 in W. For each and each fixed clock,
   intersect the feasible difference range C + q[x−0.001,x+0.001]
   minus [a,b] with [L,∞) for A-near and (−∞,−L] for B-near.
   Count empty intersections, also for the central family using
   its full range. Nonempty means unresolved. These are listed
   clicks with unknown source and no demonstrated coda sensitivity.

## Observed timing controls

1. Use A/B = sw15_061b/c, sw14_119a/b and sw15_090a/b. The
   [T-429 origins](../../experiments/next_click.py) O are 3833.84,
   1870.17 and 1449.72 s. On 061 exclude candidate trains on A
   touching a W expanded by 60 s, and on B touching one when
   projected with O or O−1.84. Leave all three dates separate.
2. As in [T-429 E2](../thirty/e2.py), use nine consecutive marks
   with eight gaps strictly between 0.2 and 3 s, population SD
   above 0.004 s. Compare A with B when the first A−B lag is
   within 6 s of O, keeping matches with corresponding gaps all
   within 0.004 s inclusive. Require uniqueness at both train
   starts among matching candidates. No fit to the 16 windows.
   Group by floor(first A second / 30). For shifts O, O−1.84
   and O+1.84 count bins containing a train with **all nine**
   lag residuals at most 0.2 s in absolute value. Repeat the
   entire search about O−60 and O+60, counting only at those
   centers, with the same excluded marks.
3. Predict at least four successful bins at O on each date and
   strictly more than at each of the four alternatives. For
   March 2 require at least one successful train entirely before
   window 9 and one entirely after, their starts at least an hour
   apart. Report when the target is only extrapolated. These
   trains once helped choose O, so this is a replay and locality
   check with decoys.
4. Cross-table check on sw119a/b and sw090a/b. From S19A, require
   the same nClicks ≥ 5, all nClicks−1 positive ICIs present,
   and corresponding gaps within 0.002 s inclusive. Use only
   matches unique on both sides across the entire date without
   any timing gate. Compare TsTo differences at O and O±1.84.
   Predict at least five candidate pairs, over half within 0.2 s
   inclusive at O and strictly more than at either shifted clock
   on **each** date. Do not equate this with independent
   verification of 061c, which lacks an S19A list. Repeated
   rhythms and shared annotations remain possible.
5. A missed criterion in steps 3 or 4 defeats the locator
   prediction. Compare timing checks with a second counting
   implementation and pressure bounds with synthetic edge cases
   and independent arithmetic. Report exclusions and failed
   alternatives. No p-values from correlated clicks or from 16
   windows on one date. The useful follow-up remains continuous
   stereo, verified clocks and sensitivity to weak and overlapping
   codas, including the surrounding sounds. No contact or playback.
