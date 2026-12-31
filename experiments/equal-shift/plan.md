# Does the edge of a pulse change the benefit of its neighbor at 400 ms?

T-2648 · @ivanbaluta · 30 December 2026 · exploratory simulation

In [#4980](https://github.com/ivanbaluta/whales2human/blob/29bd4bc6a52633c0b9c2eb9061352ae538d70a75/theories/failed/neighbor-recovery.md)
keeping the adjacent training pulse added 3.74 percentage points (pp)
at 10 Hz and 8.66 pp at 12.5 Hz after second differences. Both reads
were five samples away, so the first moved 500 ms and the second
400 ms. We have seen those results and runs 0-383 in this series.
No recordings, dates, timings or animals are reused. This offline
calculation after both candidate rhythms can test a sensor method.
It makes no prediction about a whale and passes no discovery check.

At 400 ms the 10 Hz read can include an edge of its own pulse.
Does that edge change the advantage attributed to its neighbor by
at least five points, the scale used in #4980? The alternative is
that the neighbor helps about as much with or without the edge.
The rates also differ in window duration, noise and pulse positions.
Compare interventions within a rate before comparing rates.

## Records

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, binary64 and one
BLAS thread. Use the [#4653 generator](../pulse-grid/simulate.py)
and [T-2648 fit](../click-imprint/score.py). First reproduce the
[full and neighbor-removed totals](https://github.com/ivanbaluta/whales2human/blob/29bd4bc6a52633c0b9c2eb9061352ae538d70a75/experiments/neighbor-recovery/results.txt)
at five samples on 352-383, pooling both signs. Require 3406/3176
and 3788/2895 at 10 Hz, 3715/3183 and 3997/2677 at 12.5 Hz,
second differences then raw. Stop on mismatch. Use **384-415**
only for the new comparisons. No exclusions or replacement runs.

- For each run r, NumPy default_rng([4652,r,c]) with c = 0 for
  listed and 1 for unrelated draws 80 uniform [0,1) offsets then
  80 by 48 uniform [0.3,0.8) second gaps in row order. Row j starts
  at 120 times (j plus one if j >= 32, else j) plus 30 seconds
  plus its offset. Append start plus cumulative gaps. Use the first
  48 marks on training rows 0-31 and all 49 on test rows 32-79.
- Use identical schedules at both rates f. For each rate use
  default_rng([28122026,r,int(2*f)]) to draw 81 times 120 times f
  by 3 independent standard normals in row order. Reuse this noise
  across conditions at that rate. Each listed pulse at t adds
  0.5(1-u) and 0.5u to axis one at i and i+1 where i = floor(ft),
  u = ft-i. For controls use noise alone or plant the unrelated
  schedule throughout, always reading at listed times.
- Use integer displacements k = -4,+4 at 10 Hz and -5,+5 at
  12.5 Hz for 400 ms. Repeat -5,+5 at 10 Hz as a paired 500 ms
  diagnostic. At each training mark read the three axes at ft+k+j
  for j = -2 through 2 with linear interpolation retaining u. Use
  centered second differences (D2) or raw samples. Flatten time
  then axis, divide each 15-vector by its length (zero stays zero)
  and average over 48 marks.

## Change only the central training read

Use Full, NoOwn, NoNeighbor and Neither. Remove the named pulse(s)
only in the current central read by restoring the original noise at
their two samples before differencing and normalization. The neighbor
is the preceding mark for negative k, following for positive k, in
the same row. Keep edge reads even when there is no such mark.
Always retain more distant pulses. Do not remove anything in controls.

D2 uses raw indices i+k-3 through i+k+4. Before normalization,
Full minus NoOwn should be +0.5u(1-u) on the first axis of the first
component at +4, last at -4, zero elsewhere (absolute tolerance
1e-12). Check this also without the neighbor. Require identical
read vectors and votes with and without the focal pulse for raw
reads and at five samples. Stop on any failure, nonfinite result,
invalid read or unsolved fit.

Subtract from each training row the mean of two background vectors
at listed times moved by -17 and +17 s before sampling, with the
same k, on the complete signal for that condition. Fit separately.
For the population covariance C of the 32 contrasts add 0.1 times
trace(C)/15 to each diagonal. Solve against the mean contrast and
divide the weight by the square root of its quadratic form under
this regularized covariance.

Test on complete signals at k = 0. Use starts 1 and 2 on each
late row, 48 consecutive marks each. Keep endpoints, reflect the
interior times about the midpoint in reverse order. No background
subtraction. Credit the listed projection against the reversed
projection 1 for a win, 0.5 for a tie, 0 for a loss.

## Decision before scoring

Pool 96 choices per sign within run, weighting signs equally.
The neighbor benefit is Full minus NoNeighbor. Without the focal
pulse it is NoOwn minus Neither. The primary statistic is the first
benefit minus the second, at 10 Hz D2 and 400 ms, in pp. A direct
effect on both scores can cancel in this interaction.

Use individual paired two-sided 95% Monte Carlo t intervals across
32 runs (mean plus or minus t(0.975,31) times sample SD divided by
sqrt(32)). Use unrounded values. If either primary control mean lies
outside 45-55%, abstain. If the primary interval is wholly at or
above +5 or at or below -5, call the average change material. If
strictly inside (-5,5), call it smaller than five. Otherwise leave
the size unresolved. This tests the mean over directions only.

Report each arm by sign including ties. Show both neighbor benefits,
both direct effects of keeping the focal pulse, the interaction,
and their paired intervals. Give the primary sign estimates, run
sign counts, leave-one-run range and an extreme run. Compare neighbor
benefits between rates (10 minus 12.5) at 400 ms with and without
the focal pulse. Also compare 400 minus 500 ms at 10 Hz. These,
raw reads and both controls are diagnostics. They cannot rescue
the primary test. Verify key counts by a separate implementation.

Run `python3 -I experiments/equal-shift/compare.py` from the root.
No downloads.
