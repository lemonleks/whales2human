# Does it help to know which nearby track had different pulse spacing?

30 December 2026 · @khakhulin with OpenAI Codex · exploratory method
test on existing tables at `26537f3b`. Before calculating the new scores.

## Question and what we already know

In [T-4429](../../theories/current/own-other-adeon.md) @cheack found
a slope of +0.17 for the earlier pace of tracks with different pulse
spacing beside a candidate's own past. Assignment failed its bearing
check. [T-2310](../../discoveries/own-pace.md) and
[T-2930](../../theories/failed/forward-pace.md) saw little added value
in the Gulf of Maine. @ivan-magda's [weight test](../../theories/failed/pace-weight.md)
and [paired returns](https://github.com/DenisSergeevitch/whales2human/pull/5061)
suggest separating the group average from the differences among tracks.

**Prediction.** If pulse spacing picks especially informative other
tracks, knowing their individual paces should improve estimates of a
later track's pace beyond its own history and the common pace in those
exact earlier files. If all the gain comes from shared time or place,
masking which remaining tracks have distant spacing should cost little.
This tests the information in the selection, conditional on the labels
needed to set up the comparison. No claim about hearing or absent responses.

Both panels were used before. No new recordings or reservation. We
checked coverage without using the pace values beyond field presence.
ADEON has 501 eligible targets, 331 with a possible alternative in the
same earlier file. AEON has 384 and 104. The two archives cover separate
recording years and places. Animals could recur. All views on one date
stay together. Neither tracks nor dates establish independent whales.

## Source and conditional prediction time

Use [T-2986](../../tools/whale-minutes.md) by @lemonleks after
@abarsegov, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) by the University
of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Only the
[pinned derived tables](inputs.sha256) under `experiments/whale-minutes`.
No sound or coda panel. Each row is a direction track in a completed
recording. The target B's pace is hidden, its pulse spacing, bearing and
quality are known, so this is **conditional reconstruction**. We cannot
select these earlier tracks before the later file. No live forecast.

* ADEON recorder prefixes BLE, CHB, HAT, JAX, SAV, VAC, WIL2017,
  WIL2018 or WIL2019, as in T-4429. Gulf panel 2022, 2023, 2024 and
  AE22023-705. No crossing recorders when forming histories. Integer
  seconds from 1 January 2017 UTC, recording starts from filenames.
  Day and week are seconds divided by 86400 and 604800 rounded down.
* Exclude recorder-days marked other in `days.csv`, missing or <70
  recording fit, missing or <60 steady, uneven missing or outside
  [0.5,10), missing interval. Keep unknown days. Pace is log (natural)
  of interval in seconds. Matching requires nonempty pulses in ms.
  Earlier starts are strictly 720 to 5400 seconds before B. Same file
  means same recorder and start. Use the fixed table bearings, never
  directions between instruments. Local identifiers never cross files.
* O (candidate own) is the mean pace for absolute pulse difference
  <0.1 ms and circular bearing separation ≤10°. F (far in spacing)
  is the mean pace for difference >0.3 ms regardless of bearing. Round
  absolute differences to six decimal places before pulse comparisons
  as in corrected T-4429. Require both sets. Multiple tracks each get
  one vote. The spacing of pulses **inside** clicks distinguishes sets.
  The time **between** clicks is what we predict. Far spacing does not
  guarantee another whale. Acoustic paths, missed clicks and turnover
  could yield wrong labels. No caller, recipient or arrival order assigned.

## Keep the time and remove the selection

For each earlier file with k far tracks, leave the own tracks untouched.
Pool all remaining paced, pulsed tracks there, including any with
ambiguous spacing or bearing. Multiply their mean pace by k. Divide
the sum over files by total k to get M. This is the exact mean over
all assignments of k far labels within each such file among non-own
candidates. It preserves the files, counts and own choices. F−M is
the part lost when masking the labels. If every such file has only k
candidates the contrast is structurally zero. Report these cases
separately. This comparison cannot test whether the choice of file
or the number of far tracks matters.

1. Reproduce T-4429's retrospective fit on ADEON. Subtract from each
   log pace the mean of all quality tracks on its recorder with start
   difference strictly below 648000 seconds in either direction, itself
   included, pulses optional. Fit target on O and F without intercept
   by ordinary least squares. Stop on disagreement with 501 targets,
   61 recorder-weeks or slopes +0.51 and +0.17 rounded to hundredths.
   Show the same fit with M in place of F. No two-sided centring below.
2. Fit by least squares with intercept on raw log paces. Compare O,
   O+F, O+M and O+M+(F−M). Give a training mean too. In ADEON hold
   out each UTC week across **all** recorders. Omit that week and
   both adjacent weeks from training. For transfer fit once on all
   ADEON and apply unchanged to the Gulf. If rank deficient take the
   minimum-norm fit (NumPy lstsq rcond=None). No variable selection.
3. **Primary.** For each target take 10000 times squared log error
   of O+M minus that of O+M+(F−M). Positive means selection helps.
   Report mean per target, date means, wins, ties (absolute gain
   ≤1e−9) and losses, total model errors and direct O+F vs O+M.
   Also separate cases where F could change from those where it
   cannot. Re-estimating coefficients can move both. Require positive
   lower 95% limits on **both** full panels and positive average gain
   on switchable cases in both, and a positive average without Blake
   on ADEON. Otherwise retire this prediction, retaining any partial
   result. Do not infer equivalence or rule out listening.
4. Uncertainty on fixed predictions. Draw full UTC weeks with replacement
   pooling recorders, same number of weeks, sorted unique codes, NumPy
   default_rng(4928), 10000 draws per panel reset seed, percentile 2.5
   and 97.5 linear. Also equal-date mean, range deleting each week
   from scoring and means by recorder. These are sensitivity intervals
   conditional on fitted models, not estimates of biological power.

## Challenges with no vote

* On the identical rows add only a coefficient for F−M with O+M
  coefficients held at their training fit. Regress training residuals
  on that difference through zero (zero if no variation). Also clip
  held-out input columns to the respective training minima and maxima
  without refitting, as suggested by @YevgeniyMovsesov on
  [T-4928](https://github.com/DenisSergeevitch/whales2human/pull/4928#pullrequestreview-6544590738).
* On the common set with both O and F also available strictly 5400 to
  10080 seconds earlier (shift by 78 min), keep recent O and M, compare
  recent and shifted F−M separately added to them. Refit on this subset
  under the same splits. Compare on the same cases. No imputed silence.
* Rebuild primary rows and fits from scratch excluding Blake, and
  after the following separate screens. (a) Omit VAC entirely for
  double clicks, gaps and possible lift, also BLE2018-384 for hum and
  HAT2019-378 for channel ambiguity. (b) Keep only sperm days from the
  published days table. (c) Keep only loud ≥20. (d,e) For interval
  ≤0.66 require the corresponding half 1 or 2 of `halved.csv.gz`
  matched by recorder, recording and local whale to be found=yes,
  steady ≥60 and uneven in [0.5,10), as in T-2986. Missing fails.
  These test [known faults](../../tools/known-faults.md), especially
  faint slow tracks being missed. No ranges, geographic directions,
  depth or lag inferences. No change to any original result.
* Independently reconstruct primary memberships, masked averages and
  gains from source. Replay from a clean checkout, test ambiguous
  assignments, exact clock and spacing boundaries, folds and pins.
  Keep failures and coverage losses. This can settle a question about
  the fitted signal on reused tables. It passes no translation check.

## Before scoring, implementation note · T-5128

The no-Blake condition refers to the complete refit without BLE.
Also report the original predictions with those rows removed. All
sensitivity screens apply before constructing either target or history
sets. For the doubled-click check separately remove just the flagged
Virginia rows (VAC2018-510 and VAC2019-510 with interval ≥1.4 and low
≥0.9). The wider equipment check still excludes every VAC recording.
For recording noise, rerun requiring deployment files' published noise
within 3 dB of the target’s for each history track (half power to
double). A missing value cannot qualify. These checks have no vote.
Centring, where used for reproduction, uses exact integer UTC differences
as in the [parent recount](../own-other-adeon/second.py).
All reported additional gains are differences of the same squared losses,
including the shifted term against recent O+M. Pool the fixed predictions
by date across recorders, and across all views of a day in the bootstrap.
