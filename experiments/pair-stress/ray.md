# Which conclusions survive the nine new pairs?

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

**Keeping index 13 makes the direct-coverage relaxation impossible
even with every counterpart missing.** The other two tests still
reject their respective primary models on the second exchange,
with stronger numerical bounds. Omitting 13 alone restores all
three original primary numbers under both split clocks. This is an
outcome-selected diagnostic. The catalogue alone cannot tell us
which pairing, timing or physical assumption to change.

[Plan](plan.md#which-two-tag-exclusions-depend-on-the-nine-newly-selected-pairs)
· [Direct coverage](ray_direct.txt) · [Fixed ray](ray_curve.txt)
· [Moving source](ray_speed.txt)

## One date, three different questions

These are two excerpts of 31 March 2015. Use the [shared selector](panels.py)
and [T-5049](https://github.com/DenisSergeevitch/whales2human/pull/5049).
The 228 pairs from click repair have unique correspondences on both
clocks. The other nine pairs have zero-based indices 13–21 in each
full list. Keep those indices fixed before any mask. A mask drops
both readings from the tests, leaving the annotation pools intact.
The primary settings are 0.5 ms on each reading, 5 m/s for the
stationary-source screens and a free clock rate for the moving source.

| Selection | Pairs / series | T-3387 missing tag arrivals | T-3389 pair deletions, speed / with curvature | Series deletions, speed / with curvature | T-3437 m/s, zero / one loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| First exchange | 156 / 34 | 0 | 3 / 3 | 1 / 1 | 11.045 / 5.362 |
| Second original | 226 / 42 | 8 | 8 / 10 | 3 / 4 | 36.173 / 20.591 |
| Click repair | 228 / 42 | 8 | 8 / 10 | 3 / 4 | 36.173 / 20.591 |
| Full accumulated | 237 / 44 | Infeasible | 9 / 11 | 4 / 5 | 40.494 / 24.913 |
| Full S01 | 237 / 44 | Infeasible | 9 / 11 | 4 / 5 | 40.493 / 24.913 |
| Omit 13, either | 236 / 43 | 8 | 8 / 10 | 3 / 4 | 36.173 / 20.591 |
| Omit 14, either | 236 / 44 | Infeasible | 9 / 11 | 4 / 5 | 40.062 / 24.481 |

Omitting any one index 15–21 gives the full-list primary scores for
that clock. Omitting 13 plus any one of 14–21 leaves 235 pairs in
43 series and the same primary scores as omitting 13 alone. Omitting
all nine leaves 228 in 42 series and restores the click-repair scores.
All 41 selections were evaluated separately. Equality of reported
speeds here refers to rounding to 0.001 m/s.

## T-3387. Could all direct counterparts have been marked?

[Replay](ray_direct.py) · [Parent model and pressure rule](../direct-coverage/plan.md)

Use only p and fs from the two hash-checked [S06](../../SOURCES.md#s06-depth-and-posture)
files. At each selected arrival take the physical interval from the
two bracketing pressures, with the original 1 m allowance and motion
bound. At a fixed speed V, for a possible increment [l,h] on one
tag the scaled emission interval is [1500l−V|l|,1500h+V|h|]. Require
the two tag intervals to intersect for each pair of emissions.

Even granting the full physical intervals, indices **0 and 13**
contradict each other at both speeds, independently checked by the
two interval formulas. There are 119 such contradictions at 5 m/s
and 84 at 10 m/s on each full list. Removing any one of 14–21 leaves
118 and 83. The same obstruction defeats all mark-availability and
widening options. The output gives a conflicting pair and the count
in parentheses. No finite missing-arrival count applies there.

On every second-exchange selection without 13, the minima at 5 m/s
are **8, 8, 3, 3** in order of all marks, other retained marks
unavailable, own interval widened 1 ms earlier, and both changes.
At 10 m/s they are **5, 5, 2, 2**. The first exchange gives
**0, 3, 0, 0** at either speed. For every finite score the original
branching search gives a simultaneous choice of intervals. A separate
overlap calculation checks every pair. Disjoint pairs admitting no
two free choices match the cost, proving minimality. A tag arrival
costs one on each receiver separately. This relaxation cannot identify
a missed call or guarantee a physical trajectory.

## T-3389. How many departures from a fixed ray?

[Replay](ray_curve.py) · [Inequalities and integration](../ray-curvature/curvature-method.md)

For 5 and 10 m/s use acceleration limits 2 and 10 m/s² respectively,
and require 500 m minimum range only for curvature. Two exact methods
compare every pair and strictly ordered triple. The second uses twice
the midpoint as time and integrates the derivative difference
min(K T s, 2L) from s = 0 to 1 for span T, with the parent's L and K.
An initial factor of two on the acceleration term in this cross-check
failed the first control. Correcting K to (a + V²/1000)/(750 − V/2)
gave identical conflict sets throughout. No threshold changed.

Restrict conflicting pairs and triples **before** collapsing by
surviving series. Remove supersets. Exact branching hits a chosen
edge at one of its vertices and takes the least cost over those
branches. When the number of distinct two-edge neighbours exceeds
the cost attained by taking the suspect vertex, refusing that vertex
would cost more. Check each solution on the full unpruned family.

In every setting and panel retaining 13, **every** minimum includes
13 in the pair analysis, or its series in the series analysis. Each
of the four deletion numbers rises by one compared with the corresponding
click-repair control. The asterisks in the output mark this necessity.
At least two fixed-ray pair departures remain necessary on every
second-exchange selection, even at 10 m/s and 1 ms without curvature.
These are exact deletion numbers for necessary conditions. A survivor
need not realize an actual ray.

## T-3437. Can a moving source and free matching rescue the lists?

[Replay](ray_speed.py) · [Envelope and construction](../clock-free-ray/envelope.md)

Erase links after masking. Sort each list independently, with A as
the time reference. The physical rate q converts B to A. Allow either
no further loss or one arbitrary omission per list followed by order
matching. For each retained rank pair with increments x,y and
w = 2µ, maximize (x−w)/(y+w) and (y−w)/(x+w) separately to obtain
P,Q. The exact squared bound is max(1,PQ) at free rate and
max(1,P,Q)² at unit rate.

For each rank pair r < s the increment changes only when an omitted
index crosses r or s. Split the omission grid into rectangles at these
breaks. The two maxima over a subset of rank pairs give a lower bound
throughout each rectangle. Check the best unresolved corner on all
increments, add its extremal rank pairs to the subset, and repeat until
no cell can improve either exact bound or its deletion tie-break.
No deletion takes precedence, then increasing A and B deletion ranks.
A separate integer test checks both maxima against every increment
on each selected list. Both lists have disjoint error boxes even at
1 ms. The parent envelope therefore gives strict contacts and its
one-dimensional construction attains these bounds in the model.

At 0.5 ms on both full lists the best single loss with free q removes
sorted rank 127 from each list, retaining a 24.913 m/s requirement.
With q = 1 the speeds become 36.063 and 36.062 m/s respectively.
At 1 ms the best loss removes sorted rank 13 from each list, giving
6.569 m/s with free q and 7.999 with q = 1. Thus the 10 m/s exclusion
after one loss is sensitive to the timing budget. Sorted omission
ranks and the pre-mask linked indices are distinct conventions.

## Offline replay

Prepare D as for [the shared selector](panels.py) with the original
[T-3387 inputs and credits](../direct-coverage/README.md#inputs) plus
S01 and the pinned transport script. Preserve the repository paths in
D for tools/coda_pairs.py, experiments/s19a-rows and the original
direct-coverage, ray-curvature and clock-free-ray experiment folders.
Use Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 with assertions enabled.

```sh
set -eo pipefail
E=experiments/pair-stress
for name in ray_direct ray_curve ray_speed
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

Expect empty diffs. Runtime here was about 71, 79 and 33 seconds
respectively. For exact squared bounds and their limiting rank pairs,
append `--details` to the speed command without the diff. With
`--grid` the parent full-grid calculation also checks both 237-pair
primary limits and omissions. The free-rate squared bounds are
407589306250/356872281809 and 81517861250/71374593471 for accumulated
and S01 starts respectively. Tests include
120 direct-coverage enumerations, 400 small hypergraphs, exact boundary
and order checks, 200 perturbed curves and 80 small complete omission
grids compared with the rectangle search. No timing or pairing result
identifies a caller, a listener or a response. The same records supply
all variants and no unused date remains.
