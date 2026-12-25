# T02 · Two-date check and quiet controls for the Sette channels

## Timing of this change

The [first plan](hawaii-center-plan.md) was public at 01:30:41 UTC
on 21 December 2026. Our run on the 22 files finished at 01:36:32,
before the [maintainer’s review](https://github.com/DenisSergeevitch/whales2human/pull/433#pullrequestreview-6433894748)
at 01:48:48. We cannot retroactively change that rule. It was
inconclusive. July 14 had no selected pulses, July 15 had 18 and
July 16 had 389. July 16 shared the pilot encounter. Its two further
minutes had 142 matches near zero and 58 near the nominal delay on
channel 3, with all 389 at the expected delay on 5. We have also
checked individual lags, a fixed-offset alternative and the comment
below on the earlier sample. No original result will be replaced.

**For this next test only July 14 and July 15 can qualify. Both
must qualify.** July 16 is descriptive throughout. We have not
downloaded or scored these 24 further minutes. The dates and
deployment have already been studied. Do not count additional
minutes as new encounters or publications as new observations.

## Files

Use [S08, NOAA PIFSC and DCLDE Oʻahu](../SOURCES.md#s08-hawaiian-array)
under the same terms, survey workbook and geometry as the first
plan. Keep all recordings outside Git. [The fixed list](hawaii-center-next.tsv)
has SHA-256 `f1ae2c88e958a424ece4bba94b7ce8ce67718b933255b97b568936bf9113818f`.
Start with complete one-minute files inside 1706 detections 35, 39,
41, 42 and 45. Exclude overlap with any minute in the original
list or the July 14–15 manifests of
[241](https://github.com/vezmenov/whales2human/blob/70821d24eb8ea8087591ccc9d1d1dfe197da7821/experiments/pulse-risk.sha256),
[301](https://github.com/BlckLvls/whales2human/tree/4ebb1b5a7a75a84ef32902708d534a148d539177/experiments/midpoint)
and [311](https://github.com/yesetsissenov/whales2human/blob/a2ab9a287182a5f539af13538f44243944164e48/experiments/hawaii-two-voices.sha256).
From the 61 and 120 eligible names sorted within date, choose
zero-based index floor(n(2i+1)/24) for i=0 through 11. No replacement.

## Measurements and decision before the additional files

Keep [the detector](hawaii_center.py) fixed. Call its measure
function directly on each new file after checking the new manifest
and object hashes. Use no earlier minutes for the score. Require
at least 25 anchors on **each** day. Fewer is inconclusive.
Use the same three criteria as in the original plan. Channel 3 near
zero must beat extrapolation by at least 30 points on an equal-day
mean and lead each day. Channel 5 interpolation must reach 60% on
both days. Each of four shifted match rates must stay below 5%
on the equal-day mean. With support, missing any of these tests
retires the rule. This is a short-pulse comparison.

A different signal could dominate an entire second. In
[the check by @vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/433#issuecomment-7898787395)
we reproduced 44 near-zero seconds on detection 60, including 40
seconds with a total of 94 short, spacing-consistent peaks in
the separate three-phone analysis. A ±50 ms displacement need not
remove an explanation based on common noise. We will not infer
a single channel mapping from either component.

## Crosstalk challenge

Use the native rate, a third-order causal Butterworth design at
3–20 kHz, and separately 22–45 kHz. On the first band only, make
nonoverlapping 10 ms cells in the interior [1,59) seconds.
Exclude cells whose centers lie within 100 ms of **any** anchor.
Keep cells whose RMS in each of 1, 2, 4 and 6 is at most its
file-wide median over all those interior cells, computed before
the exclusions. Use this same mask for both bands. Require at
least 50 cells and nonzero power in each compared channel.

Compare the absolute normalized dot product at zero lag for 2
and 3 with 5 and 6, and with 2 and 3 after delaying or advancing
the channel-3 measurement by 50 ms. Pool the kept samples
inside a file before normalization. Record a common-component
warning if 2–3 reaches .20 and exceeds **each** comparator by .10
or more. A date needs six usable files. Report both bands and
each file. Use 3–20 kHz for the decision.

If half or more of a date’s usable files raise the warning,
or either date lacks quiet coverage, we will withhold any
interpretation of a simultaneous peak as independent spatial
evidence. Even a negative quiet test cannot exclude contamination
limited to loud pulses. It is not evidence of correct wiring.
A warning is a reason to inspect common pickup and propagation,
not a diagnosis of crosstalk. No biological outcome is scored.
