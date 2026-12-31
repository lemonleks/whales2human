# Does the next interval help when a fixed delay cannot choose?

30 December 2026 · @Serouce with OpenAI Codex

The [Blake comparison](https://github.com/Serouce/whales2human/blob/e23f902844ebf7b6b1e0d391e61c64c8ce5b2df0/theories/current/beat-context.md)
in [#5087](https://github.com/DenisSergeevitch/whales2human/pull/5087) left 17 ties under
[@vivogf's delay rule](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673).
After looking we saw that an outside interval singled out the
simultaneous recording in 13 of them and only the wrong day in none.
Changing the replacements on those same targets gave 58 and one
in 82 ties. Here **keep every decision the delay rule made**. On
a tie only, let the outside interval decide if exactly one recording
passes. Test that prediction on different recordings and report
when the extra step causes an error.

This is a measurement check for the [listener guide](../../theories/current/listener-summary.md).
A target is fixed. Both rivals have already located the same visible
mark on it. We know one was recorded simultaneously and the other
years or days apart. Agreement with the first can reflect common
noise, echoes, other animals or regular tempo. Even that recording
can be a step out. We therefore check physical contradictions as
well. No source identity, species, hearing, recipient, prior behaviour,
verified pause, causal forecast or translation is assigned. Detection
uses the full excerpt. The outside interval can look 2.4 s beyond
the last flank. Never fill a detector gap on this evidence.

## Split before matching

Use the [complete roster](views.csv). All channels and simultaneous
views stay together. No training or threshold search. We know the
Blake results and the [earlier Norway audit](../../theories/current/third-buoy.md).
Exclude all 13 Norway dates from #4664 and #4968 and all Blake dates
from #4624, #4968 and #5087. The previous GPS counterexample was on
19 December. No shared dates with that work in either role. These are
public, previously catalogued recordings, not a private reservation.
Checked [the exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062),
open work, [register](../../tools/encounter-register.md), [faults](../../tools/known-faults.md)
and source ledgers. Read archive metadata, activity summaries and
earlier results. Started verifying byte ranges and converting sound
before the plan. No new matching or outcomes before locking it.

* **Targets and simultaneous recordings.** [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
  Jörg Rychen and colleagues, ETH Zürich, [2026](https://doi.org/10.3929/ethz-b-000722140),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The official recording overview mentions sperm whales on these
  non-calibration deployments. From 82 files, 46 start outside the
  previous dates. Keep the nine with sperm in the content summary,
  at least two working four-channel buoys and no technical test,
  synchronization or calibration deployment. See the manifest for
  exact choices. On 30 November and 1 December 2023 omit D (loose
  contact), on 1 December C is absent. On 3 December only C is
  complete, exclude the file. On 14 December the first deployment
  lacks D, on 22 December A is absent. Use all remaining buoys.
  Start 60 s in, take 240 s. To include later high activity also
  take second 3660 on 1 December and seconds 660, 1260 on the first
  deployment and 660 on the second on 15 December. These additional
  cuts are deliberate sampling, with no adjacent or midnight overlap.
  All five December 15 cuts count as one day.
* Seven UTC dates, 13 cuts, 45 views and 118 ordered simultaneous
  directions. T01 and T13 overlap @rskvazh's [#2110](../s09-wideband-rows/README.md),
  T05 partly overlaps it, T02 overlaps [array-pace](../array-pace.sha256)
  and 15 December was a development date in other work including
  @meowfield's #1030. Prior bottom hydrophones may hear the same
  events. No claim of independent individuals. Check the archive
  SHA256SUMS.txt and recording_overview.xlsx against the hashes
  `d7287c580b60cfe8e07f210d67327cd11735b0e2ad9eb6a4e5183366ac4fa699`
  and `813576277097ad2489b29be07b93de081e599902fb86f7b4f4fd67e232e7726d`.
  Use [#4664](../third-buoy/plan.md) range decoding with Fletcher32
  and little-endian float32 digests of both pressure and conversion.
  Cross-check the two full overlaps against published slice digests.
* **Two separate challenges.** The earlier Norway wrong-day search
  was sparse. For more hard alternatives the primary test uses
  181 previously unused-by-this-method [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
  recordings across 34 dates in 2020. University of New Hampshire
  and JASCO Applied Sciences (2020), Jennifer Miksis-Olds and the
  ADEON team, NOAA NCEI [archive](https://doi.org/10.25921/0ysj-0c90).
  Use every [BLE2019-705 row](../whale-minutes/recordings/BLE2019-705.csv.gz)
  stamped in 2020 before hour 23 UTC with ≥500 seconds, fit ≥70
  and whales ≥2. Take [0,180) s. These are activity proxies selected
  to supply many trains. Different equipment and tempo may help the
  simultaneous match. The direct same-instrument check uses only
  the same Norwegian witness buoy on another of the seven dates.
  Never pool results. Report different counts even if sparse.
  No target selection by presence of alternatives.
* Archive hashes identify editions. Hash each decoded cut separately,
  including interleaved signed int32 samples for NOAA and the first
  42 bytes of each FLAC header. Do not treat an archive digest as a
  recomputation on every byte. Resolve access errors before scoring.
  No dependence on the Blake baselines, absolute bearings, seafloor
  clocks, track identities or label completeness.

## Rebuild the visible and gap controls

Use the [#4968 plan](../wrong-day/plan.md) for detection and simultaneous
links and [#5087's fixed comparison](https://github.com/Serouce/whales2human/blob/e23f902844ebf7b6b1e0d391e61c64c8ce5b2df0/experiments/beat-context/plan.md)
for the outside check. For S09 take each 100 kHz channel in calibrated
Pa as float64, resample the whole 240 s by scipy.signal.resample_poly
4/25, Kaiser 5, zeros, divide by 512, cast to float32. Order sides A,
B, C then Top. Common time origin, no learned lag. Blake signed int32
becomes float32 times 2^−31. Integer 16 kHz sample times, nearest ties
to even, endpoints inclusive unless marked.

1. [Current](../past-noise/detector.py) with [lander](../adeon/lander.py).
   Fourth-order 2–7.6 kHz Butterworth. Mean summed power [t−4,t+4),
   noise median every eighth sample of each slice second, nonpositive
   disables detection. Pick >15 times noise, ≥ previous and > next.
   Peaks closer than 128 compete with the last kept, stronger wins,
   earlier on ties. Require t>59 and t≤length−72. Six delay fits on
   [t−24,t+72), Hann, FFT 256, ±9 then ±1 in 1/16 steps and quadratic
   refinement. Residual <0.5, raw vector norm strictly 0.4–1.6, minimum
   correlation >0.35. Float32 detector rows. For Blake use #4490's
   transform in calibration from corner and centimetre arms in
   [recorders.csv](../whale-minutes/recorders.csv). Subtract the
   corner from the other nonzero vertices in order then vertex 0,
   divide by x, y, up arms in metres. For S09 scale raw vector by
   0.589×1468/(0.385×1500). Transformed norm within <0.12 of 1,
   minimum correlation >0.4, SNR >11.8 dB, centroid <4.6 kHz.
   Compare unit vectors. Use raw vectors for steering.
2. On each witness W mark A at [8,232) s (Blake [8,172) s) take the
   nearest preceding P then next three M, B, N in the 6° cone about A,
   ≥2400 from the last chosen mark. Four intervals 5600–19200 and
   within 20% of their median. Match each target T anchor a in the
   Norway time range within ±32000 of A. Require exactly one mark in
   the 6° cone of a within ±96 of each of P, B, N shifted by a−A.
   Call those p, b, n. No extra cone mark in [p+2400,a−2400] or
   [b+2400,n−2400]. Keep only links where M and (a,b) each occur
   once among all candidates for that ordered pair of files and
   devices. No selection on the middle at T.
3. Count T marks in that cone in [a+2400,b−2400]. Zero is a gap,
   one a visible control, more an abstention. Predict the time
   q = a + (b−a)(M−A)/(B−A), rounding only at the end. Count a
   visible mark within ±64 of q as timed.
4. On gaps use the fixed four-channel probe from #4624. Align each
   filtered channel j at t − 16000 VERT[j]·v/1500 with linear
   interpolation, mean raw delay fit v at a and b. In ±64 about
   each suggestion pick the earliest maximum of the eight-sample
   mean (x1+x2+x3)²/3. Require ≥4 times the positive median of the
   unsteered eight-sample mean (x1²+x2²+x3²)/3 every eighth sample
   in the prediction's second. In [peak−12,peak+20) require signed
   normalized dots ≥0.35 for each side pair and ≥0.50 for channel
   four against the side sum. Fail a zero norm. Veto any absolute
   scaled raw value ≥0.999 in [peak−32,peak+32).
   The fourth channel never selects the peak but enters the detector.
   Probes can overlap. No silent padding of gaps.

Drop a repeated target (view,a,b) after uniqueness, keeping the first
simultaneous witness by letter. Keep the smallest (a,b) per target
view and middle sample within visible hits and gap hits separately.
Keep overlapping neighbourhoods in the main results.

## The locked choice

For every retained middle search the appropriate rival pool from
scratch. Preserve p,a,b,n **exactly** and the same cone and uniqueness
of each matching mark around those flanks, but allow any anchor shift
and no one-to-one rule for replacements. Require q within 64 samples
of the same ordinary mark. For a gap require q that close to the
accepted simultaneous peak and the **same** accepted peak in its
own waveform search. Select the first qualifying replacement by
view in the roster then A, before testing exterior intervals or
dropping missing sides. For sensitivity also select the smallest
sum of absolute timing errors at P,B,N after shifting A to a, first
on ties. These adversarial choices cannot give natural error rates.

* F22 takes each witness independently. Shift by a−A. Its error
  is the maximum absolute difference at P,B,N from p,b,n. Pass
  if ≤22 samples (1.375 ms). Choose the only passing witness.
  Two passes and two rejections are separate kinds of ties.
* E takes the nearest mark in the same 6° cone around A or a,
  2,400 to 38,400 samples before P or p and after N or n. Use
  unsigned distances to those endpoints. On each side require a
  mark in all three recordings. Abstain for both checks in the
  comparison when no side is common. E passes each witness if on
  any common side its interval differs from the target's by ≤96.
  Choose it only if the other fails. For controls add −1,920 or
  +1,920 to both witness intervals before testing on the same sides.
* **Combined** uses F22 first, E only on F22 ties. An E tie on
  those cases leaves the case unresolved. Also compare always
  choosing the lower F22 error (exact equality abstains). This
  simpler rule already agrees with every non-tie of F22.
* A physical check independent of the measured rhythm uses
  [#4664's bound](../third-buoy/separation.py). Interpolate the
  two original 1 Hz XYZ tracks linearly at each mark time. For
  P,A,M,B,N versus p,a,m,b,n take the maximum of 1,468 m/s times
  the absolute time difference minus buoy distance at reception.
  For gaps use the selected peak for m. Flag any positive excess
  and especially >10 m for position, clock and propagation margin.
  This nominal straight path check can contradict a simultaneous
  assignment. Passing it does not prove that assignment. Missing
  track data never imply a pass. Report restriction to ≤10 m.
  Do not filter the primary panel or use this information to select
  a winner.

## Decisions

Primary group is **visible, 2020 rivals, first replacement, common
side**. Report all stages, sample loss and overlap. Count +1 for
selecting the simultaneous witness, −1 for the other date and 0
for abstaining. Average over all comparable cases. Show the change
from F22 and its breakdown over ties, with both kinds of unresolved
tie included. This measures ranking, not how many single links
one should accept.

Require ≥25 F22 ties over ≥3 target dates and ≥3 rival dates with
≥2 different target buoys. Below that, inconclusive. A useful
combined rule must earn ≥20 net selections per 100 ties (at least
one per five reviews), beat the stronger shifted control by ≥10
per 100 ties and have strictly positive net gain after dropping
each target or rival date, with positive lower resampling endpoint.
Otherwise fail the prediction given coverage. Apply the same rule
separately to the same-buoy transfer. No claim that combining beats
smaller error unless it also gains ≥5 per 100 ties over that choice,
stays positive on every deletion and clears zero in resampling.
Report all counterexamples to automatic rescue by count and give
specific cases when available.

For each pool keep the matches fixed and remove each UTC date in
both roles. Resample all seven sorted target dates with replacement
20,000 times. Use the same multiplicities for both roles in Norway,
independent draws over all 34 sorted dates for the 2020 pool.
NumPy default_rng(5087) anew per pool, draw a 20000 by 7 array
of indices then the 20000 by 34 array when applicable. Weight each
case by the product of its two date counts. Report central 95%
linear percentiles on draws with ties and count empty draws.
Missing deletion or all empty draws cannot support a claim. Show
date breakdown, effects of keeping only the first disjoint
[p−38400,n+38400] neighbourhood in order of middle per target view,
both delay tie types, the closest replacement, gaps and physical
checks as descriptive analyses. These sensitivity ranges cannot
resolve returning animals or other shared environmental effects.

Recheck the key choices from source-derived marks using a separate
implementation of matching and scoring, verify input digests and
check synthetic boundary cases. Keep all rules unchanged and stop
after this one comparison even on failure.
