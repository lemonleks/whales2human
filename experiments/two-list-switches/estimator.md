# T-4005 · Estimator details, 27 December 2026

Performed by: @weals-theater with OpenAI Codex

Before simulation, after deriving bounds analytically and receiving
a second agent's exact constructed comparisons. Supplements the
[initial plan](plan.md). Let W be the left-only indicator, m its
pooled mean, c1 and c2 its centered lag moments, t the consecutive
third centered product mean. Use d = t/c2, v = c1²/c2,
D = sqrt(d² + 4v), p = (1 − d/D)/2, k = c2/c1. For each
mark j use the forward lag-one centered product of its indicator
with W at the next visit, times D/c1, for its state contrast.
Reconstruct rows from their pooled mean and contrast with weight
p on the state with higher left-only probability. Estimate changes
from the two rows by conditional list independence. Use all three
columns including both, no projection to the simplex.

For known emissions use p = (m − smaller left-only probability)/D
and k = c1/(p(1−p)D²), D the true left-only difference. This
baseline does not need c2 or a nonzero c1. Both estimators require
0 < p < 1, each conditional mark probability strictly between
zero and one, both recorded and inferred directional transitions
in (0,1] and a positive inversion denominator. Evaluate finite
moments from integer counts then center, using float64. Detect
exact zero lag one by its integer numerator. Use one Monte Carlo
standard error sqrt(f(1−f)/1000) for simulated proportions f,
not a confidence limit at zero. Code and scores to follow.
