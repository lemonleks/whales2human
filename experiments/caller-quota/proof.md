# Bounding the effect of caller labels

T-5216 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

The [screen, fitting equations and decision rules](plan.md) apply to
both full repairs. Calculations use integer log values in trillionths
and rational arithmetic. The [T-4410 slope proof](../caller-permutations/joint-proof.md)
and [component implementation](../caller-permutations/components.py)
enclose every held-date slope allowed by the quotas. Recompute these
intervals for each exclusion, rounding endpoints out to millionths.
We retain these unrestricted intervals even when requiring unchanged
eligibility. This can weaken but cannot invalidate the bounds.

## Two fixed lists

Fix one date and type. The number of other-date examples for every
label is invariant. Thus a row can move between labels with the
same eligibility without changing the scored set. If exchanging
across eligibility classes is allowed, *any* row here can qualify or
fail when both classes occur. That gives two distinct restrictions
in [targets.py](targets.py).

1. For unchanged eligibility, permit training subsets only from
   rows whose original status matches that of the assigned label.
2. For always-eligible tests, permit all training subsets. Restrict
   scoring to groups containing only eligible labels.

Verify at most one eligible label per group after each screen. This
fixes the label for each scored row in both calculations. No group
in which two labels qualify is silently reduced to one. The code stops
if this data property fails.

Let T = (X,Y) sum the n training pairs assigned to the scored label
and type. Bound T by the convex hull of all choices. For each training
date, choose its quota of rows, then sum the polygons across dates
as in [T-4410](../caller-permutations/hull-proof.md). A test pair (x,y)
has gain at slope b

    |y − Y/n| − |y − Y/n − b(x − X/n)|.

At fixed T the gain is concave in b. For a given endpoint, cut the
polygon wherever Y = n y for a test row. On each piece the first term
is affine and the second, with its minus sign, concave. The minimum
is at a vertex. Use the same training sums for all tested rows in the
group, rounding gains down to billionths per row at each candidate.
Absolute error **with** tempo is convex at fixed b and convex in b
at fixed T. For its upper bound only the uncut vertices are needed.
Keep exact sums until rounding the upper result upwards. The pooled
model is independent of name assignments. Subtract the exact upper
error from its exact error before rounding the advantage down.

Within each scored date use one common slope endpoint, summing the
group bounds before taking the more adverse endpoint. Average the
dates equally. Treating dates independently is conservative. The
date limits need not all occur together. Tiny examples check these
claims at **276** complete allocations across 60 problems. Of these
84 preserve the listed eligibility. [Direct errors](errors.py) and
[the reversal](adverse.py) recheck the exact fits against T-4910.

## If test calls can change

[linked.py](linked.py) reconstructs the [T-4910 lower bound](../caller-repairs/README.md)
and then strengthens it. For each type, connect dates sharing a label.
Every component with nonzero scores here has exactly one label seen
on multiple dates. Check this before computing. Only that label can
score. Its assignment is a subset S of fixed size on each date.
The remaining labels can fill the unused places. They affect training
slopes, already enclosed independently. For any fixed assignment the
gain is concave in the ten slopes, so try all 1,024 joint combinations
of endpoints. For each such corner take the largest valid lower bound
in each component, add these and minimize over corners. Preserve one
slope per date across types.

**Baseline.** Minimize each date separately on the same polygons.
For any training vertex select the quota of cheapest held rows.
This gives +.000506487. Enumerate all assignments in each movable
component with at most 50,000 choices. On larger ones the following
steps constrain training and test choices together.

**Two dates.** Suppose n rows on one date all carry the repeated
label. Choose k rows from the other. The chosen rows' own test gains
are additive since their training set is fixed. For the reverse fold
write B = sum of selected y values and R = sum of selected (y−b x)
values. The fixed rows contribute a positive sum of absolute values
in B and a negative one in R. If either training count is below two,
that direction contributes zero. With common denominators suppressed,
sort each fixed-row vector t of k y or k (y−b x) respectively. Then

    sum |z−t_i| = max over j=0…n of
        (2j−n) z + sum t_i − 2 sum of the first j values.

For the negative term take the minimum over the negated lines.
For the positive term **any** convex combination of adjacent lines
is a lower support. With each line pair fixed the whole cost is
additive in the chosen rows, so take the k smallest. Search supports
in steps of 1/32768 between adjacent lines by bisection for each
negative piece. Maximize over tried supports, then minimize over
negative pieces. Even a missed best support is safe. The code restores
both test denominators and the factor 1/10 for dates. Small tests
include unscored directions.

**Three dates, 69 rows.** For type 1+1+3, fix the same subset of
the 16 rows on 1 April 2015 when testing that date and training for
both other dates. Check all 560 subsets. Keep separate polygons for
the larger group. This and the preceding steps raise the guarantee
to +.004533305.

**Three dates, 334 rows.** Another component of 1+1+3 has group sizes
64, 150 and 120, with repeated-label counts 52, 150 and 13. Its
contribution was still relaxed across dates. In [joint_dates.py](joint_dates.py)
let U_d sum selected pairs on date d. Its training total T_d must equal
the sum of U_j from the other two dates. For arbitrary two-coordinate
multipliers λ_d, adding

    sum over d of λ_d · (T_d − sum over j ≠ d of U_j)

changes the score by zero. Regroup by date. Add λ_d · T_d to the
date contribution and subtract (sum of other λ_j) · (x,y) from
each selected test row, using gains already divided by ten times
that date's total scored count. Minimize each date separately as in
the baseline. The added terms are affine. This remains a lower bound
on any common assignment. Use [integer multipliers](joint_dates.py)
in trillionths at all eight local slope corners. They can be chosen
after looking at the data. Only their exact verification is required.
The lower bound rises to +.006149078. [Small exhaustive checks](test_linked.py)
test all three steps.

## Searches

[exchange.py](exchange.py) reads [cycles](cycles.txt) of one-based
positions after screening. Each position takes the next listed label,
wrapping around. Validate the quotas and score the same assignment
on both repairs. [swapcheck.py](swapcheck.py) scales training means by
the least common multiple of nonzero training counts and checks all
5,464 unequal-label swaps. Two tie and none reduces the gain.
For the separate [absolute-error reversal](adverse-plan.md) the
same arithmetic updates the error on 283 fixed targets. The search
stops at the first reversal. [Output](adverse.txt) includes cycles
in the same format and two post hoc weighting checks.

Optional numerical proposals use NumPy 2.3.5 and, for the multipliers,
SciPy 1.16.2. These are unnecessary for the bounds or examples.

~~~sh
python -BI -X utf8 exchange.py "$OUT/split.csv" "$OUT/s01.csv" --search
python -BI -X utf8 find_prices.py "$OUT/split.csv"
~~~

[32 starts](starts.txt) use the original labels and 31 shuffles within
groups, seed 4910. Try each pair within each movable group in shuffled
order per pass, keeping decreases above 10⁻¹². Stop after a pass without
improvement or ten passes. There were 660,796 proposals and 8,357
accepted exchanges. Start 2, counting from zero, first attained the
best final score. [Multiplier search](find_prices.py) uses a linear
program on affine upper constraints, adding up to three near-minimizers
per date for up to 120 steps per corner or until a numerical gap below
10⁻¹¹. Restrict coordinates to ±.05. [Prices](prices.txt) compare
excluding and including multipliers on the fixed date. Rounding the
proposals and recomputing exactly makes the proof independent of
numerical convergence or proposal order.

## Independent checks

Another local implementation read the two repairs with fractional
gaps and 90-place decimal logs, reusing the T-3074 link routine.
It checked the listed and adverse fits, reconstructed date groups
from caller overlap, bounded training slopes by explicit label orders
and line envelopes, and constructed training polygons from directional
support points instead of the subset recursion. All six combinations
of sample and fixed list agreed to the printed billionth, as did the
138-change counterexample. For the earlier lower calculation the
check examined grid points around every support-order change, all
560 conditioned subsets and all eight multiplier certificates.
These were independent calculations on the same records. The public
replay above uses the repository's existing projection and polygon
implementations plus exact checks on small examples.
