# From matched starts to an interval for true switching

T-4005 · [Main question](../../theories/current/two-list-switches.md) ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4005)

Performed by: @weals-theater with OpenAI Codex. Constructed examples.
Read the [first plan](plan.md), the [estimator rules](estimator.md)
and the exploratory [calibration comparison](calibration.md).
No observational inputs or trained models.

[Finite information bound](precision/README.md), follow-up to
@crimeacs. At 50,000 retained marks no estimator can be within .10
with probability .80 on both specified laws with the same pair
table. The additional sample-size bounds concern independent
calibration, separate from the retained series. All earlier
pointwise simulations stand.

An [additional audit design](adjacency.md) after these results asks
which single question to answer about a recorded gap. Run
`python3 -I experiments/two-list-switches/adjacency.py` separately.

## Replay

From the repository root, Python 3.12.14, NumPy 2.3.5 for the last
three commands. No downloads. The full simulation draws 12,000 lists
in batches of 1,000 and keeps one length at a time.

```sh
python3 -I experiments/two-list-switches/solve.py
python3 -I experiments/two-list-switches/check.py
python3 -I experiments/two-list-switches/finite.py
python3 -I experiments/two-list-switches/audit.py
```

The [expected output](results.txt) includes all 24 comparisons. The
[solver](solve.py) uses fractions and exact comparisons of square
roots, converting witnesses to floating point for the forward checks.
[Check](check.py) centers arrays directly and builds an asymmetric
three-mark law from an independent matrix sum. [Simulation](finite.py)
uses the original orientation when generating states and calls the
higher left-only state 1 when fitting. [Audit](audit.py) replays the
first cell through 50,000 marks. The two states in that example have
equal frequencies, so exchanging their names has no effect on the score.

## What triples identify

Work in the stationary stream of retained events. Write A and B
for the two off-diagonal entries (0 to 1, 1 to 0) of the retained
transition matrix Q. Let k = 1 − A − B, p = A/(A+B), v = p(1−p).
For now suppose k is nonzero. Write e0 and e1 for the two
conditional distributions of the three marks at a retained event.
The rank and emission conditions are the two-state case of
[Gassiat, Cleynen and Robin](https://arxiv.org/abs/1306.4657).
Here is a direct inversion to expose its weak points.

Choose a mark indicator W with nonzero lag-one covariance and name
the states so its contrast D is positive. With Z the binary state,
the conditional mean of centered W is D(Z−p). The conditional mean of
a centered neighbour's state given Z is k(Z−p) on either side since
a stationary two-state chain is reversible. Past and future are
independent given Z. Thus the lag-one and lag-two covariances c1,c2
and third central product t over consecutive marks satisfy

```text
c1 = v D² k       c2 = v D² k²       t = v (1−2p) D³ k²
k = c2/c1         d = t/c2           D = sqrt(d² + 4 c1²/c2)
p = (1−d/D)/2     A = p(1−k)         B = (1−p)(1−k).
```

For any mark j the contrast is D times the covariance of its
indicator with W one step later divided by c1. Subtract p times
the contrast from the pooled mean to get row 0, then add the
contrast for row 1. Additional labels can be included by splitting
each mark, if generated independently across visits given states
and marks. Sum back over labels before computing detection odds.
For an arbitrary proposed triple law also check admissibility and
reconstruct every cell. Matching triples alone cannot validate
higher orders. The solver's exact recovery test uses rational D
for the three constructed laws only.

**Pairs can miss it.** At p = 1/2 take the rows and k = −1/5
from the first example in the plan. Double both rows' differences
from their mean to obtain (5/8,1/8,1/4) and (1/8,5/8,1/4), and
divide k by four. The mean and the entire lag-one matrix of
covariances, v k times the outer product of contrasts, are unchanged.
Every ordered pair has the same probability. Lag two differs. Under
independent detection the true change fractions are 2/3 and 8/15.
With identical conditional rows all the marks are iid regardless
of Q. With k = 0 there is no serial information to separate the
rows. An estimated zero in one indicator is weaker still.

## Undoing omissions

Let P be the true transition matrix with off-diagonal entries a,b.
Let r0,r1 be the probabilities of being seen by either observer.
Write Rdiag = diag(r0,r1), M = I − Rdiag. A step can end in
a recorded mark, or be missed and restart the same calculation.
Since both r's are positive, the missed tail vanishes.

```text
Q = P Rdiag + P M Q
P = Q (Rdiag + M Q)^(-1)
x = A r0          y = B r1         s = x+y          h = k+s
a = x/h           b = y/h          lambda = 1−a−b = k/h
C = 2ab/(a+b) = 2xy/[s(k+s)].
```

The determinant in the inverse is h. It is positive for a
generating model, since taking determinants gives k = det(P) h
and also k = det(P) r0 r1 / det(I−P M), with det(I−P M) positive.
Equivalently Rdiag + M Q = (I−M P)^(-1) Rdiag. Feasibility requires
x and y each at least −k so that both true probabilities are at
most one. Conversely those two inequalities imply h > 0 and give
a valid P by substitution. Thus the second eigenvalue's sign is
preserved under this observation scheme. A negative sign alone
does not establish strict alternation. That needs x = y = −k.

For a conditional row (l,r,u) the four probabilities are r_i l,
r_i r, r_i u and 1−r_i. Write theta for the cross-product ratio
of both times neither to the two single detections. As in the
sensitivity analysis of [Sun et al.](https://doi.org/10.1093/jssam/smac031)
bound dependence instead of silently setting it to zero.

```text
r_i = u / (u + theta l r),     1/G <= theta <= G.
```

Independence fixes theta = 1. Otherwise multiply the two resulting
retention intervals by A and B respectively and intersect each
with [−k, infinity). Both must be nonempty. Each point in the
rectangle gives explicit detectors via those four probabilities
and a stationary true chain with mass b/(a+b) on 0. After retention
this mass becomes B/(A+B), so the entire stationary law of **ordered
marks**, at every length, is unchanged.

## Sharp ranges

The eigenvalue is monotone in s. For C the sign of the derivative
with respect to x at fixed y is the sign of y(y+k) − x². Thus a
minimum occurs at a corner and an edge maximum may occur at the
square root. Interchange x and y for the other edges. No interior
extremum is needed because scaling both coordinates changes C
strictly monotonically along a ray when k is nonzero. At a stationary
edge point C = 2/(1+sqrt(1+k/y))² with y fixed. The second example
at G = 2 has maximum 0.242669636 on an edge. Checking only the
corners would be wrong.

An exact pooled retained fraction R requires

```text
R = (A+B) r0 r1 / s
1/x + 1/y = H = (A+B)/(A B R).
```

Intersect the reciprocal x interval with H minus the reciprocal y
interval. If empty the observations contradict this calibration.
Otherwise write z = 1/x. Then s = 1/z + 1/(H−z), minimized nearest
H/2 and maximized at an endpoint. Now C = 2/[H(k+s)], so these
same points suffice for both ranges. Continuity on each connected
feasible set gives every intermediate value of each quantity.
The two marginal ranges cannot in general be combined arbitrarily.

In the first example at G = 4, R = 1/2, taking r0 = r1 = 1/2
gives a = b = 3/4. At the other end take r0 = 8/9, r1 = 8/23
(or swap them). These solve the same reciprocal constraint and
give C = 207/374. The gap 147/748 exceeds .10. With no R constraint
r0 = r1 = 1/3 gives strict alternation. For the third recorded law
even G = 1 with no R fails, since x = 7/15 < 1/2. No tested G
rescues R = 1/2 for this law.

## Checks and limits

All 65 candidate checks including ties passed. We sum the paths
with 0 through 250 misses and check both rows to absolute error
10^−10, the stationary retained weights, pooled retention and
all 27 triple probabilities. A second Codex agent independently
derived the bounds, conditioning on true stationary occupancy
when R is fixed. All 24 endpoint comparisons or exclusions agreed.
This checks the analysis on the same constructed cases.

The recorded transition probability .6 with the original rows gave
1, 2 and 21 estimates within .10 of truth per 1,000 lists from
shortest to longest. With known rows the counts were 116, 376 and
896. At 50,000, halving the contrast reduced those counts to 3 and
304. Near k = 0, the unknown-row calculation can accept convincing
but badly wrong values. At k = 0 truth in the generating model
is .5 and remains unidentified from these marks. See all abstentions,
MC standard errors and absolute errors among survivors in the
[output](results.txt). Monte Carlo errors describe list replication,
not precision on any field survey.

After seeing the calibration advantage we varied audit size. Only
1,600 per state reached 800 hits here. A 10% contamination of both
rows causes persistent bias and 25% makes the population fit infeasible.
The audit assumes verified retained states, representative exposure
and independent sampling. No audit size here is a general requirement.

[Source ledger](../../SOURCES.md) · The mathematical antecedents
above are cited for identification of a hidden Markov model and for
bounding list dependence. The transition target, constructions and
code here use no third-party datasets.
