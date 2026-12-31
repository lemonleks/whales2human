# Can a common sequence survive the new pairs?

T-5051 · [Plan](plan.md#three-conditional-tests) · [T-3444 model](../emission-schedule/plan.md) · [Code](schedule.py) · [All masks and link omissions](schedule.txt)

**Thirty two-event comparisons have no possible order on each
237-pair list.** They fail even at zero minimum spacing, before
requiring consistency with the other events or fitting latent travel
times. All 30 involve index 13. Omitting any one of the other eight
new pairs leaves 29. This explains the loss of the 10 ms control.

| Input | Pairs | Impossible comparisons at zero | Maximum admissible floor (ms) | Whole links whose omission admits 17.173325 ms |
| --- | ---: | ---: | --- | --- |
| First control | 156 | 0 | At least 25 | Not tested |
| Second original | 226 | 0 | 14.615973 | 2168 and 2169 of 42 |
| Click repair | 228 | 0 | 14.615973 | 2168 and 2169 of 42 |
| Either full split | 237 | 30 | Infeasible | None of 44 |
| Omit 13 | 236 | 0 | 14.615973 | 2168 and 2169 of 43 |
| Omit 14, …, 21 separately | 236 | 29 | Infeasible | None of 44 |
| Omit all nine | 228 | 0 | 14.615973 | 2168 and 2169 of 42 |

The two split clocks were tested separately. With 13 present, dropping
the entire 2164 link restores feasibility at 10 ms but still misses the
17.173325 ms reference. No other single series removal restores even
zero-floor feasibility. Without 13, dropping either of 2168 or 2169
raises the maximum to 27.594566 ms. Every other whole-link omission
leaves the maximum at 14.615973 ms. On the 0.001 ms grid these
ceilings are 27.594 and 14.615 ms. The reference is a comparison
from a previous analysis, without biological calibration.

## Why the upper bounds hold

Use the exact [parent model](../emission-schedule/model.py), sound
speed 1500 m/s, source and receiver speeds up to 10 m/s, 0.5 ms
local error, drift 0.0001 and the S06 pressure maxima over ±1 s
with the original allowances. For each comparison, if a direct
branch permits over 50 ms, it cannot lower the planned grid ceiling.
Otherwise enumerate all 16 joint labels and both orders, admitting
ties for complementary rays. If any tie passes, that comparison
alone cannot cap the floor. Otherwise the largest feasible separation
over all branches bounds every full solution containing the comparison.

A second check of every impossible comparison drops ray consistency
even within a tag. For each order, at the two ends t = T ± E of
each elapsed-time window, use the larger displacement
sqrt(100 t² + 4 Z_i Z_j) on **both** ends, in mm. This simultaneously
gives the smallest possible lower bound and largest possible upper
bound over the ray choices. Round each radical up to a billionth
of a millimetre unit (10⁻⁹ mm), using integer square roots. Round
the lower time down and upper time up to ticks of 10⁻⁶ ms. Intersect
the two receiver intervals and [0,∞). A positive lower-minus-upper
gap for both orders excludes the pair, including a copy.
The largest smaller gap occurs at indices 13 and 14, at least
148.681149 ms with accumulated starts and 148.677097 ms with S01.
This test does not use unobserved path constraints.

## Why the lower bounds hold

Map the [archived schedules](../emission-schedule/schedules.json)
by the two times, assign direct paths on both tags to each added pair
and order emissions by A time. For each positive result verify **all**
integer difference constraints, including both latent paths, using
the original graph and integer potentials. An exact schedule on a
superset restricts to every subset. Trials named in the output give
the witness label, omitted line, floor and count. For the 236 after
omitting 13 the witness also appears as omission of 2164 because
that series contains only one selected pair. No assignment by rank
alone is accepted without verification. The 228 list illustrates
why this matters. Both unadjusted numerical index lists fail, but
the correctly transported schedules pass.

The result concerns this timing relaxation. A positive schedule
need not have a physical trajectory. A contradiction can also
reflect incorrect pairing or a failed propagation assumption.
