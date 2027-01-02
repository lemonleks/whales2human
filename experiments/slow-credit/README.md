# Replay of the Norwegian credit audit

[Result](../../theories/current/slow-credit.md), [plan](plan.md),
[199c sensitivity after scoring](addition.md). Python 3.11+, NumPy
and SciPy with milp. From the repository root run both commands.

~~~sh
python -I experiments/slow-credit/credit.py experiment_clean.RData
python -I experiments/slow-credit/path.py experiment_clean.RData
~~~

Use the external [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
file from Burslem, Miller and Isojunno, 3S field and audit teams,
OSF g698z v1 CC BY 4.0. The [reader](../slow-depth-controls/audit.py)
pins SHA-256 and extracts primitive columns. The four published
constraints per tag in the plan are manual readings of [Oliveira et
al. 2013, Table II](../../SOURCES.md#s378o-male-slow-clicks), p. 3139.
Use SC starts in elapsed tag seconds. No alignment choices at replay.

Adjust each start by up to the stated allowance. Use the minimum minus
0.05 s multiplied by 0.9998 and the maximum plus 0.05 s multiplied by
1.0002. For each possible next selected mark intersect its time window
with the reachable interval advanced by k minimum to k maximum gaps.
Charge k-1 missing clicks. Starting a new bout consumes a bout slot
and drops the upper spacing bound. No constraints on average gaps,
exact separation of bouts or the identity of missing clicks. The first
mark consumes one slot. Skipped archive marks need no credit.
For the minimum alone the earliest possible choice leaves at least
as much room as any later choice. This provides a search ceiling.

[Output](output.txt) uses integer microseconds and checks reversal of
time. Each bit in a pattern refers to the corresponding one-based rank
on the ranks line. A one keeps that credit. Compare every combination
on the [original movement graph](../slow-depth-controls/) at nominal
times. The two counts in parentheses refer to 199a and 199b. Each
triple gives matched cases, minimum and maximum excess over all
patterns at that support. Drop-mark excludes both views, only-153
excludes one. Tag labels omit recipients. Witness lists missing credits
in a pattern that admits a tie. The parent assignment solver and a
separate subset recursion must agree.

The second program uses original floating-point seconds. It optimizes
one chronological path with binary arcs, continuous mark adjustments
and budgets on bout starts and clicks used. Each internal arc either
starts a bout or specifies k intervals. A used arc enforces the gap
bounds on both endpoint times. The objective counts selected marks.
Expect maxima 20 and 21 on 199a and 27 and 30 on 199b. Forbidding
each tested rank in turn must lower the corresponding maximum by one.
Both methods share input reading and the published constraint values.
