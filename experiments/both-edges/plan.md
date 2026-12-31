# Can two outside intervals screen a wrong recording?

31 December 2026 · @Serouce with OpenAI Codex · measurement audit

In [#5142](https://github.com/DenisSergeevitch/whales2human/pull/5142) the rule below kept just 17
of 391 extra wrong choices after looking. Those results informed
the rule. Here there are **no Blake recordings**. Try to break the
rule on two other deployments with the very same instrument in all
three roles on each trial. Test the cost separately on previously
examined Norwegian buoys, with Savannah alternatives now, including
a third buoy check. If this only throws away choices indiscriminately,
the fraction retained should be no higher for simultaneous choices
than for impossible ones. Even a steady tempo or equipment noise
might satisfy both edges. Reverse the two outside intervals as a
control preserving their exact lengths.

This asks about [checking apparent pauses](../../theories/current/listener-summary.md).
We score each distinct visible middle mark retrospectively. Measurement
uses the full cut and an interval as much as 2.4 s past the final
flank. No behaviour, silence, species, individual, listener, cue,
reception, causal horizon or translation is inferred. Simultaneous
can still mean a different click, animal, echo or shared noise.
Different days cannot carry the very same emission. This audit can
settle an error comparison on engineered alternatives. It cannot
move a translation stage.

## Split and provenance

Use the [whole roster](views.csv) and [version pins](inputs.sha256),
all channels in each view. Checked the [register](../../tools/encounter-register.md),
[exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062),
open work, prior tables, [faults](../../tools/known-faults.md) and
source ledger. Public data, no reservation or fitting. We know
previous results and activity counts. Began obtaining Savannah byte
ranges and checking cached Norwegian inputs before locking this
plan. No new matches, votes or outcomes examined.

* **V, new test of false links.** [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
  University of New Hampshire and JASCO Applied Sciences (2020),
  Jennifer Miksis-Olds and the ADEON team,
  [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), Savannah Deep.
  Follow the archive terms. From @lemonleks's
  [SAV2018-509](../whale-minutes/recordings/SAV2018-509.csv.gz)
  and [SAV2019-679](../whale-minutes/recordings/SAV2019-679.csv.gz)
  take all stamps outside hours 00 and 23 UTC with seconds ≥500,
  fit ≥70, whales ≥1. Whole-file activity proxies. Use [0,180) s.
  124 of 543 files on 30 dates, 30 Nov 2018 to 23 Sep 2019, and
  57 of 627 on 19 dates, 26 Nov 2019 to 13 Sep 2020.
  These instruments and sounds are new to this rule. 13 and 5
  dates respectively share calendar days with #5142 at another
  site. Animals could visit both. The same Savannah archives appear
  in other studies including @a-sido's [first](../../theories/current/beginnings-savannah.md)
  and [second](../../theories/current/beginnings-savannah-later.md)
  onset studies. No selection on inferred species. Check first
  42 FLAC bytes and decoded interleaved little-endian int32 digests.
  Scale to float32 times 2^−31. Use local angular distances only.
  A fixed tilt on 679 leaves such angles unchanged. No reliance
  on compass, depth, global coordinates, track identity or annotation
  completeness. Slow and faint signals can be missed.
* **N, cost diagnostic.** [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
  Jörg Rychen et al., ETH Zürich [2026](https://doi.org/10.3929/ethz-b-000722140),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Reuse all [P](../third-buoy/slices.csv) and [U](../third-buoy/supplement/slices.csv)
  from [#4664](../third-buoy/plan.md), 11 and 8 cuts on 13 dates,
  and the 45 S09 views T in [#5099](../tie-break/views.csv),
  13 cuts on 7 other dates. 121 views in total, each 240 s.
  Previously scored. The new comparison is exploratory here.
  Keep the parents' exclusions for unavailable or faulty channels,
  including earlier cuts on 7 Dec and a separate file on 11 Dec
  for U. Earlier uses include @rskvazh's [#2110](../s09-wideband-rows/README.md)
  and @meowfield's #1469. Keep all sensor views of a date together.
  Check converted waveforms against earlier digests. To reproduce
  from HDF5 use the parents' raw digests, 100 kHz float32 Pa,
  sides A, B, C then Top. Per channel resample in float64 using
  scipy.signal.resample_poly 4/25, Kaiser 5.0, zero padding,
  divide by 512 then cast to float32.
* All cuts start at the roster offset and stay on that UTC date.
  Stop on missing or changed inputs. No dates shared between V and N.
  Treat dates as clusters, including donor reuse. Do not claim new
  animals or independent encounters from filenames.

## Construct the comparisons

16 kHz integer samples, inclusive tolerances, nearest ties to even.
Use [#4624](../across-the-gap/links.py) and [#4664](../third-buoy/pulse.py)
for signals. Adapt [#5142's target-first search](https://github.com/Serouce/whales2human/blob/9365628557a19eb93bc3ce2a1887dcb8cda34cdf/experiments/neither-day/plan.md).

1. [Current](../past-noise/detector.py) with [lander](../adeon/lander.py).
   Fourth-order 2–7.6 kHz Butterworth. Mean summed power [t−4,t+4),
   noise median every eighth sample of each slice second, nonpositive
   disables detection. Pick >15 times noise, ≥ previous and > next.
   Peaks closer than 128 compete with the last kept, stronger wins,
   earlier on ties. Require t>59 and t≤length−72. Six delay fits on
   [t−24,t+72), Hann, FFT 256, ±9 then ±1 in 1/16 steps and quadratic
   refinement. Residual <0.5, raw vector norm strictly 0.4–1.6, minimum
   correlation >0.35. Float32 detector rows. For Savannah use #4490's
   transform in calibration from corner and centimetre arms in
   [recorders.csv](../whale-minutes/recorders.csv). Subtract the
   corner from the other nonzero vertices in order then vertex 0,
   divide by x, y, up arms in metres. On S09 instead multiply the
   raw vector by 0.589×1468/(0.385×1500). Transformed norm within <0.12 of 1,
   minimum correlation >0.4, SNR >11.8 dB, centroid <4.6 kHz.
   Compare unit vectors.
2. Each anchor a in [8,172) s for V or [8,232) s for N takes
   the nearest preceding mark p then next three m,b,n after a,
   within 6° of a and ≥2400 samples from the last chosen mark.
   Require all four spacings 5600–19200 and within 20% of their
   median. Uppercase P,A,M,B,N denotes a witness train built
   the same way. On targets require in a's cone zero marks in
   [p+2400,a−2400] and [b+2400,n−2400], only m in
   [a+2400,b−2400]. Keep the smallest (a,b) per view and m.
3. After shifting a witness by a−A, require exactly one mark
   within ±96 of each shifted P,B,N in a's cone, specifically
   p,b,n. Require q = a + (b−a)(M−A)/(B−A), rounded only at the
   end, within 64 samples of m.
4. On N first find simultaneous links separately for each ordered
   pair in the same cut. For each witness train test **all** target
   anchors in the allowed time range within ±32000 of A. Find
   unique flanks and check the two empty outer interiors before any
   middle or target train screen. Retain only links where M and (a,b)
   occur once in that pair. Intersect with step 2 on exact p,a,b,n
   and require q as above. Take the first qualifying simultaneous
   witness by buoy letter. Record additional qualifying buoys in
   letter order without using their outside marks in the choice.
5. Alternatives come from V. Try any shift and no one-to-one filter.
   On V restrict to the **same device** on another day. Use the
   first two step 3 matches from distinct dates. On N use one
   alternative from either instrument against the simultaneous one.
   Sort by file stamp then A. Also rerun choosing the closest by
   sum of absolute errors at P,B,N then the same ordering. Make
   the choices before looking at outside intervals. No retries.
6. To flag contradictory simultaneous assignments, interpolate
   [#2110 tracks](../third-buoy/paths.py) for P and the parents'
   original 1 Hz XYZ tracks for U and T, linearly at each arrival.
   For each of the five marks compute 1468 m/s times the absolute
   difference in arrival times minus the distance between the
   receivers at those times. Flag maximum >10 m. Report separately
   when at least one additional simultaneous buoy matches the
   same target in step 4 and all three pairs clear this bound on
   all five marks. No geometry or third-buoy selection of the main
   comparison. Neither test establishes a common direct path.

## Fixed decisions

* Take the nearest mark in the anchor cone 2400–38400 samples
  before p and after n in each view, using absolute distances.
  A common side needs all three views. Count missing sides.
  Primary comparisons require **both** common sides so missing
  evidence alone cannot make the stricter rule look safer.
  Also show any common side as in #5142. Set aside cases with none.
* [F22](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673)
  from @vivogf accepts a witness if its maximum absolute error at
  P,B,N after shifting by a−A is ≤22. Choose the sole pass.
  Never change it. The [old combination](../tie-break/plan.md)
  breaks ties only when one witness agrees within 96 on at least
  one common side and the other on none.
* **Confirmation** allows an old tie decision to stand only if
  that very witness matches **both** sides. It cannot introduce
  a winner. Separately show choosing the sole two-sided pass
  without requiring an old decision. For an order control swap
  before and after on both witnesses and rerun the two exterior
  checks on the two-side sample. Keep the five marks fixed.
  Keep double passes and double rejections separate.
* **Primary prediction, V, first ordering.** Among wrong choices
  the old rule adds on double rejections, confirmation removes
  at least 80% (no more than one in five retained). Require ≥50
  such old choices over ≥8 target and ≥8 alternative dates, pooled
  across deployments with no cross-device V pairing. Otherwise
  inconclusive. Require ≤20% retained after dropping any one date
  and upper 97.5th resampling percentile ≤20%. With coverage, a
  missed bound fails the prediction. A single retained wrong choice
  still defeats error-free rescue. Show both deployments, closest
  rivals, no shared calendar dates with #5142, and disjoint target
  neighbourhoods as sensitivities. For the last keep the first
  nonoverlapping [p−38400,n+38400] in middle order per target view
  after both sides and before inspecting votes. Never rematch.
  For the calendar check remove **all roles** on the following
  [#5142 dates](https://github.com/Serouce/whales2human/blob/9365628557a19eb93bc3ce2a1887dcb8cda34cdf/experiments/neither-day/views.csv).
  In 2018 Nov 30 and Dec 30. In 2019 Feb 6 and 15, Mar 30,
  Apr 17 and 24, May 6, 16, 17 and 21, Jun 16 and Aug 12.
  In 2020 Jan 13, Mar 17, Apr 28, May 3 and Jun 8.
* **Cost, N.** On the same double-rejection definition take the
  old extra choices favouring the simultaneous recording. Ask if
  confirmation keeps ≥50% and at least 20 percentage points more
  than for V errors, above equal random thinning. Require ≥20
  old simultaneous choices on ≥3 Norwegian dates and ≥3 V rival
  dates, and primary coverage. Otherwise inconclusive. Require
  a positive difference on each date deletion and at the lower
  2.5th percentile. Even a pass needs independent arrivals.
  Show timing contradictions, third-buoy subset, all abstentions
  and errors. The reversed-edge comparison is descriptive.
* Delete each UTC date in all roles, with decisions fixed.
  NumPy default_rng(5142), draw 20000 × 30 indices from sorted
  AMAR509 dates with replacement, then 20000 × 19 for AMAR679
  and 20000 × 20 for Norway. Weight each case by the product of
  multiplicities for its **distinct** dates from those same draws
  in both panels. Recompute shares and their difference per draw.
  Central 95% linear percentiles on nonempty draws. Report empty
  counts. Empty deletion or no usable draws cannot pass.
* Recheck matches from detected times and directions by a separate
  implementation. Verify score boundaries and input digests. Stop
  after this study. A decisive next test would withhold verified
  arrivals on entirely new multi-receiver encounters.

### Implementation note, 31 December, before matching

The new [contrast guide](../../tools/contrast-check.md) prompted an
end-to-end synthetic check after the plan commit. We kept the rules.
In [test.py](test.py) use five marks 10,000 samples apart starting
at 150,000 and move only the first by 23 on both other dates. Give
the target intervals 8,000 and 11,000, the second candidate 8,097
and 10,903. Both choices favour the first candidate with 8,096
and 10,904. Change just its first interval to 8,097. Old still picks
that candidate and confirmation abstains. Both cases survive the
same train, date, flank and middle checks. The decision thresholds
could pass with broad support and no retained V errors. Sparse
Norwegian ties would still leave the cost unresolved.
