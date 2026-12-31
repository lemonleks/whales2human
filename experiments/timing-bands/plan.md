# Can a single timing step separate the two groups in file 27?

T-2648 · @ivanbaluta · 30 December 2026 · exploratory timing audit

[The review of #4620](https://github.com/DenisSergeevitch/whales2human/pull/4620#pullrequestreview-6550969130)
reports 46 of 101 boat marks within 3 ms of a line and 25 more
21-38 ms before it. We have seen those counts, the 30 and 15 ms
scores, the original clock fit and uneven quarter coverage. The review
also reports a distinct whole-record check. Here we use only the 260
windows of the [later search](../boat-2015/README.md#a-match-23-minutes-into-a-dive).
No observations are reserved. This is the same 31 March 2015 encounter
as file 29 and the [clock comparison](../../theories/current/tag-names.md).
We cannot test a listener prediction, assign either caller or advance
the progress bar. We can check the temporal order of the residuals.

## Rebuild the timing comparison

Use the pinned inputs and [selection](../boat-2015/plan.md) in
[check.py](../boat-2015/check.py). Use the [matcher's](../five-dives/match.py)
SHA-256 checks including LF normalization for the two tables.

- [S120](../../SOURCES.md#s120-dominica-pulse-intervals), Mevorach et al.,
  Project CETI and DSWP, workbook 547f93d. Pool finite nonnegative
  arrival seconds E for A=2015 and B starting with 1 by stripped name
  D across sheets. File 27 of 46 in filename time then name order,
  [first clicks only](../../theories/current/ipiclock.md), through
  180 s from its first mark inclusive. Stop on a #4620 date,
  midnight or shared-gap flag, a changed date or a count other than 101.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Marques and field teams, clall.txt via f35af43. Use the ten 2015
  tags in #4620, [S06 dive bounds](../labels-use/dives.csv) and
  [S1821W wear limits](../behaviour-labels/deployments.csv).
  Keep dives reaching 200 m starting during wear. Start windows at
  0, 600, 1200, 1800 and 2400 s into the dive. End before 600 s
  later, removal or dive end, whichever comes first. Keep 078c
  only through 16346.25 s inclusive. Require 58, 57, 57, 57 and 31
  windows. Target 090c, start 12980 s, delay 1200 s.
- Sort unique seconds on each side, round to ms ties to even for
  thinning, keep first then each at least 150 ms from last kept.
  Require 20 marks spanning 20 s. Use the original seconds of these
  indices. Subtract the first boat mark and each tag window start.
  The nominal camera correction cancels. Never select a rival by date.

For integer k from -80 to 80 scale boat times by 1 + k/20000.
Fit any shift in [0,600] s. For each tolerance (30, 15, 3 ms)
maximize hits separately, also with reversed gaps (last minus
reversed times). Count inclusive endpoints with 1e-10 s numerical
slack. A mark has at most one partner. Among best fits prefer
smallest |k|, smaller k, then the midpoint of the earliest interval
of shifts giving that count. Compare the target with the strongest
other forward window, including windows of the same dive, and the
best reversal anywhere. If the target does not beat both at 3 ms,
abstain on the step test. This is a recount of a selected match.
Do not apply the original 60% link criterion to a 3 ms band.

## One step or interleaving?

Use only the 3 ms fit to define the line. Residual is tag time minus
fitted boat time. Count core [-3,3] ms, earlier [-38,-21] and later
[21,38] separately because the review does not define the sign.
Compare the core with the more populated side (earlier on a tie).
Report both and the marks outside. The side bands are disjoint and
cannot share partners under this thinning. Require at least ten in
each selected group. Keep only their labels, in boat order.

A single persistent shift predicts at most one transition apart from
occasional mismatches. Count changes of label, then minimize errors
over every split between labels, including the ends, in either
direction. Compare with always predicting the larger class. Call
one step compatible if it removes at least 90% of that error, leaving
at most one error per ten minority marks. This is a descriptive
allowance for contamination. Report the counts even if it fails.
Repeat across all best 3 ms scales and shifts, checking endpoints
and interiors where any label changes. Abstain on a robust verdict
if the decision changes or either group becomes too small.

As diagnostics give core and both side counts by equal elapsed-time
quarters (left closed, final endpoint included), on the best other
window and on the best reversed fit. Refit leaving out each quarter
of the boat marks in turn, keeping the original origin and target.
Score the held-out marks without changing the fitted line. Report
the fits even if they transfer poorly. These are dependent sensitivity
checks on one 84 s recording, not independent trials. Repeated changes
could also reflect propagation, annotation choices, multiple timing
errors or accidental matches. We have no waveforms to tell them apart.

Run `python3 -I experiments/timing-bands/bands.py "$D"` as in the
[original replay](../boat-2015/README.md#replay) using Python 3.12
and NumPy 2.2.6. Check the key counts by a second implementation.
