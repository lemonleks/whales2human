# Reproducing the decisions

## From the FLAC to training marks

The recordings have four channels, 24-bit PCM and 16,000 frames per second. Index frames from zero. The first minute at A starts at file offset zero. The first usable minute at B starts at the integer offset `start` indicated in [recordings](tables/recordings.tsv.gz). It accounts for the coarse 51 s convention. The clock models below absorb remaining travel and timing differences empirically.

1. For each minute use a 0.75 ms moving sum of the four squared first differences. Estimate a separate background median each second on a one-in-eight subsample. A trigger reaches at least 20 dB over this reference. Keep local maxima at least 80 frames apart, away from the first and last 128 frames. Mark rails separately. We use 20 dB here as a dimensionless level relative to local median power.
2. On two Tukey windows of 44 and 80 frames using differences and a 96-frame Hann window on zero-phase 2–7.2 kHz bandpass pressure, find six inter-element correlation maxima with 1/32-sample grid and parabolic refinement. The geometry is in [detect.py](detect.py), including the nominal change of A on 5 November. Fit a plane gradient and normalize the first window direction. Primary training and opposite marks require no clipping, all correlations ≥.65, RMS delay inconsistency ≤.12 sample, apparent speed in 1400–1600 m/s on each support and each direction within 2° of the first estimate. Local triggers may fail these direction checks. A collision is precisely where a single direction may describe the pressure poorly.
3. For each 20 s exclusion keep 96 frames of protection. In the other 40 seconds form groups greedily by the largest 6° cap and one recentering. Retain at least 12 primary marks over three or more distinct 10 s bins per group. On either recorder a lack of two separated directions makes that block ineligible. In the complementary 728 pairs we avoid reading B entirely if no A pair with ≥15° separation exists in any of the nine training windows. A `-` entry records the short circuit. Otherwise use both records, including failed groups and clocks in the block totals.
4. For each candidate A/B group pair, consider time differences within ±2 s. Fit a 30 ms delay mode with a competitor more than 100 ms away. Use ordered one-to-one pairing and a bounded median drift, then line fitting to the inliers. Require 12 inliers within 6 ms, a 12 s span, median absolute residual ≤3 ms, and twice the rival vote. Retain only strict mutual winners by inlier count. Require two such fits separated by 15° at **each** instrument. The predicted offset includes both travel and clock differences. In the final forward test the same models learned from the third minute outside [120,140) are used on [180,206). The tail's pressure-only detector runs on [146,206), taking only its final 26 s with the edge guard. The detector is offline and can use neighboring samples.

## What is compared

The local pressure calculation is [blind.py](blind.py). For each direction use a principal four-sensor response per frequency estimated on the training marks after per-mark normalization. Apply a symmetric Tukey taper of shape 0.5. At each trigger compare all one- and two-direction complex least-squares fits. Fit each on three hydrophones at a time, predicting the fourth. Select the pair with the smallest total squared four-way prediction error. Require it to more than halve the best single-direction error and beat every trained single on every omitted channel. The stricter local label also requires all of

- full-array residual ≤.05 and total omitted-channel error ≤.25 of the original in-band energy
- each recovered corner-pressure contribution carrying 10–90% of the sum of their individual energies
- both carrying at least half their own energy within the common ±32-frame band and having 12-frame energy peaks there no more than 32 frames apart
- trained directions at least 15° apart.

This local decision can be made without the remote held events. Each selected direction must then have a distinct accepted clock and the remote pair must also have ≥15° trained separation. Predict both counterpart arrival times using the two fitted energy peaks. An opposite primary mark must lie within 6° of only one group. Require a time match within 2 ms and uniqueness through 8 ms in that assigned group, using the fitted slope to express residuals in A frames. Require the two remote marks separated by at least 192 frames. The 128-frame rerun retains these temporal gates. One detector counts local triggers, so neither the complete survey nor the 29 is a measure of biological prevalence.

[Candidates](tables/candidates.tsv) contains all strict two-clock nominees. [Counts](tables/counts.tsv.gz) includes local failures as aggregates. [Remote](tables/remote.tsv.gz) lists all primary marks in the needed candidate groups and blocks, including competing marks. For the circular time control shift B forward and A back on opposite sides of the comparison. Sweep every displacement from 10 ms to half a block in absolute value. Count even nonunique time hits, enclosing endpoints outward with rational intervals and counting simultaneous starts before ends. For the anchored variant hold the stronger time, or either one, correct at zero and move only the second by the common shift. Free independent shifts per recording can overfit these events. There is no randomization p-value.

## Audit limits

The summary mode verifies the printed tables against one another and checks geometric implications. The single-file mode verifies only a proposed pressure witness. The pair modes re-extract pressure, directions, temporal opportunities, intermediate counts, strict candidates, opposite lists, partners, nominal steering witnesses and the one-window integer inequalities from the indicated files. Tables for ineligible blocks are checked only for the pairs included in the requested mode. The file roster is an input. The geometry argument assumes a water model and does not rely on a cast from another date. No claim concerns word meaning or intent.

## Numerical conventions for replay

* Work on each full 60 s view as float64. Prepend the first sample
  before differencing. Use the same-length convolution with 12 ones
  (frames −6 to +5). Take SciPy find_peaks at ≥100 times the second's
  median with distance 80. Check clipping at ≥1−2⁻²³ over ±96 frames.
  In a scheduled block require centers at least 96 frames from the
  boundaries. For the later test keep only centers ≥128 frames into
  the new 26 s. Filtering uses the complete view and can share context
  across boundaries. These are offline checks.
* The Tukey shape is .5. The three windows start at −20, −24, −24.
  Use SciPy's fourth-order Butterworth bandpass with forward and reverse
  SOS filtering for the last window. Zero-pad to 128, 256, 256. Evaluate
  the normalized real inverse DFT of the second spectrum times conjugate
  first over ±9 samples. Keep the highest grid correlation and correct
  its lag by the three-point parabola, clipped to half a step, zero at
  the endpoints. Fit six differences by least squares using −16000 times
  coordinate differences. Direction is normalized slowness and apparent
  speed its reciprocal norm. Round the accepted first-window coordinates
  to ten decimals and renormalize.
* Use the [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)
  calibration convention. In zero-based order, channel 2 is the corner.
  Channels 1,3,0 lie on axes x,y,z at distances .488,.490,.499 m on A,
  .487,.488,.504 on B. In degrees (tilt, azimuth) are (18.2,170) on A
  before 5 November and (24.2,178) thereafter, (1.7,125) on B.
  Form u=(sin tilt cos azimuth, sin tilt sin azimuth, cos tilt).
  Multiply row coordinates by the matrix with columns normalized
  y-axis cross u, u cross that first column, and u.
* Choose the earliest seed on a cap tie. Recenter on the normalized
  sum and remove every member even for groups discarded for lack of
  coverage. Test all observed A−B offsets within ±32000 frames as
  left edges of inclusive 480-frame windows. Earliest densest wins.
  Compare to the best count with left edge **more than** 1600 frames
  away. Greedily walk both ordered event lists. Pair in the winning
  window, otherwise advance A for a low difference or B for a high one.
  Require 12 pairs. Fit A−B against B relative to the 30 s mark, median
  slope of all pairs of pairs ≥5 s apart and median intercept. Refit
  by least squares on absolute residuals ≤96 frames (two or more).
  Clip both slopes to ±.0025 before recomputing each intercept, using
  the mean on refit. Recompute inliers on the original ordered pairs
  and median error on all of them. Use the fitted line or its inverse.
* Fit training responses at each DFT bin with the leading left singular
  vector after dividing each training window by its in-band four-channel
  norm. Use the Moore–Penrose inverse on each retained array. Compare
  total squared error divided by total power and, for individual omissions,
  divided by that channel's power. Keep the first minimum in group order.
  Take components at the corner channel, zero other frequencies before
  inverse transform, and locate the first maximum of the same 12-frame
  energy. At 128 retain the same 2–7.2 kHz passband and sample gates.
* Shift controls use the rounded predicted frame ±[32/(rate−10⁻⁹)+10⁻⁶]
  in the opposite block. Rate is 1+slope for a prediction on B and
  1 on A. Clip at block boundaries and add cyclic copies. Require
  ≥192 frames between original partner indices. For the anchored
  control union the allowed intervals per candidate. For the joint
  shift count all matching pairs even if ambiguous. This favors the
  controls. For the pressure certificate project each nominal direction
  onto the four coordinates at 1500 m/s with a negative sign and round
  delays to the nearest thousandth of a frame.
