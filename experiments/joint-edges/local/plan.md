# Local endpoint evidence, prospective extension of T-5373

2026-12-31. @eugeneasib with OpenAI Codex. Same question and PR,
new factorial test. [Prior protocol](../plan.md) and [frozen parent](https://github.com/eugeneasib/whales2human/tree/1875f1e506e629838ddba31cd10fcfc64819b00f/experiments/joint-edges).
The common-bin J2 lost at least one comparison (minimum −2 percentage
points) and changing frequency together with channel slope enlarged
its deficit by 8 to 11.5 points. L bought more pairs with more false
completions. Those results and the previous H400 tests were known.
All their groups are retired. We share no recordings or encounters.

## Question and prediction

Can each weak endpoint use its own adjacent interior click to retain
both directions at the cost of H400 and L? Expect that short-range
agreement can reject isolated noise maxima while following drift.
The rival is that the lower floor alone accounts for extra calls and
the adjacent bin is too noisy to constrain the correct edge. Compare
M directly against L at exactly the same floor. H400 separately tests
the whole change. Vary the two drift components independently.

## Fixed design

Use the [parent synthetic source](../scenes.py) and [masks](../conditions.py)
from S4955M, @eugeneasib (2026), MIT. PCG64([key+j,i]) for each
stream j from 0 to 9 and each independent zero-based group i.
Keys 53731101 for four implementation groups, 53731201 for 80 development
groups and 53731301 for 400 untouched test groups. No fitting or reader
selection. Development checks whether local evidence changes the decisions
of L and whether the implementation agrees with a scalar reconstruction.
Freeze before testing. No carryover or exclusions.

Generate one synthetic source in a 4096-sample, four-channel window at
16 kHz. Duration 3232 samples (202 ms). Scale clicks 1 and 5 to 0.60.
Even groups have low amplitude, odd high. Retain both families W2 and
P5, both directions, all 20 single deletions, four middle swaps, ends only
and noise alone as in the parent. Share every nuisance draw across the
eight modes in the same group. Stream 9 supplies independent signs for
frequency then slope. Across clicks multiply (−1, −0.5, 0, 0.5, 1) by

* steady, both zero
* freq, signed 300 Hz only
* delay, signed 0.25 sample per adjacent channel only
* joint, the two excursions together.

Add the offsets to the original frequency and interchannel slope without
clipping. Repeat with suffix Burst using the same 1.5-fold noise and six
signed outliers of magnitude 12 per channel as the parent. There is no
second source. Delay means slope between adjacent channels. Shuffle all
240 windows jointly via stream 8. The offline reader sees one complete
window at a time with no generator parameters, clean copy, matching
group or other windows. No animal, behavior, recipient or response claims.

## Readers and tie rules

Copy [H400 and L](../run.py) and the [assignment rules](../plan.md)
at 1875f1e506 unchanged. Nine signed responses use the parent mask,
whitening, 3000/3400/3800 Hz by 0.70/1.00/1.30 samples per channel
in frequency-major order. Strict peak above 2.5 over 20 samples each
side, round to 10 places. H400 uses the three strongest peaks per edge
and absolute floor 4. L uses all peaks in the same bands with edge
floor 3.5. Each includes the relative floor of 0.4 times the median
of five raw strengths including zeros, interior floor 4, rival removal,
swap alternatives, at least four assigned positions and a 0.75 margin
over distinct alternatives. Partial, ambiguous and swap calls abstain.

M changes only the edge strengths in L. For left and right separately
take the interior click at position 2 and 4 respectively before strength
thresholds. If absent, keep the original edge strength. Otherwise select
the largest signed response at that neighbor, rounded in units of 1e-8,
first bin on ties. At the edge take the largest signed response in that
bin or one orthogonal step away on the 3 by 3 grid, no diagonal or wrap.
Average it with the original maximum, rounding to nearest even via
round((raw10 + 100 * response8) / 200) in units of 1e-8. Use this
value both for the floor and for the assignment score. Recompute neither
the interior choice nor the relative floor. Quality is the weaker edge
on a complete report, zero otherwise.

## Scoring and decisions

All 16 mode by family cells count. A pair needs both correct direction
labels and all six signs of interval differences on estimated times.
Abstention stays in every opportunity denominator. For each of M−H400
and M−L separately recompute the minimum pair-rate difference across
16 cells in each draw. Require both lower percentile 95% limits above
zero, no observed growth against either reader in any cell for any of
five deletion slots, swaps, noise or ends alone, and at most 20 unilateral
groups per cell. One breach rejects M. No parameter changes after scoring.
Count gains and losses. A zero observed increase does not imply equivalence.

For engineering acceptance every cell must also have ≥360/400 pairs,
≤8 groups difference in issued counts by direction, ≤4/400 groups with
wrong labels, ≤4/400 each for noise and ends alone, ≤16/800 each deletion
position and swaps, ≥99% correct including signs and ≥95% spans within
eight samples among issued calls, at least one call. Total omissions
use 4000 opportunities per cell. One full synthetic panel tests these
conditions only. Reuse 10,000 common paired draws of whole groups with
replacement within amplitude strata, PCG64(26371401) as in the parent,
even draws then odd. Percentile interval endpoints 2.5 and 97.5.

Secondary diagnostics, no winner selection

* For each contrast, report frequency-only, delay-only and joint changes
  versus steady, also the interaction joint−freq−delay+steady, separately
  per burst condition and family. Keep the four views paired.
* As in the parent, match each pair of readers on the largest attainable
  common number of false full omission calls. Use descending weaker-edge
  quality rounded to eight places, preserving ties, same strict cut on
  complete targets. Conditional intervals, no deployment claim.
* Count new correct pairs with all four edge times within four samples
  and no full call on any of their four matched endpoint deletions.
  Compare to every lost pair. Keep the same group before refusals.
* Rebuild signals and independently check maxima, assignments and quality
  on every check window and the first four shuffled windows per later
  group. Recount every table, threshold and paired contrast separately.

From this directory run python experiment.py with one argument at a time
in order check, dev, test, h400, lower, primary, diagnostics. Save all
test decisions once, summarize both controls before candidate scoring.
Use the environment in the [parent replay](../README.md). No recordings,
field observations or external data enter the scripts.
