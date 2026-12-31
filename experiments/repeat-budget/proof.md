# Why a second forecast limits the expected number of repeats

T-5047 · [Plan](plan.md) · [Result](README.md)

## One request

All statements condition on the first history. Keep T-3462's independent
return indicators, raw CDFs F,G and conditional rank distributions. Put
w = F(15), c = G(15), d = w+c−wc. A single law K with uniform margins
pairs the two ranks when both return. K may be singular and either role
may win ties. A starter's conditional delay has the same distribution
whether or not the other starts.

Given W returns, write u for its rank and r for its delay. Write E for
a new eligible W decision after r+1, with r in (0,9] and no C through
r+1. E may include further selection by the history up to that decision.
Further W arrivals are allowed. **No later support condition enters E.**
The last C age ℓ at the first decision must satisfy
0.010 ≤ ℓ+r ≤ 15. We relax other selection restrictions when bounding E.

If the second issue is a full-history forecast of the same retained
stream with the unchanged C clock, then through the first deadline
the C distribution is the first marginal aged past r+1. C's active
roles simply age in the absence of C, expired roles have rate zero and
the newcomer rate is the same. W's forecast need not stay the same.
The model here takes the aged first curve exactly. As a numerical check,
the independently recomputed second integrated C hazards agree within
10⁻⁹ on every recorded trigger in both implementations.

Let p(u) be the conditional probability of E given W starts at rank u,
divided by 1−G(r+1). At that first rank, the probability C does not
return by 15 is 1−c. On E the second forecast gives that event
probability (1−c)/(1−G(r+1)). Hence p ≤ 1 since c < 1.
For every interval J of C ranks above G(r+1)/c, the analogous
probabilities are c Kᵤ(J) and c |J|/(1−G(r+1)), where Kᵤ is the
conditional C rank law. Thus

    Kᵤ(J) ≥ p(u)|J|,      Pr(E) = w ∫ (1−G(r+1)) p(u) du.

These are almost-everywhere inequalities, obtained by integrating over
first W ranks and the eligible histories. They need no atom at an exact
observed continuous time. If a losing delay is discarded, or if the new
forecast averages over less information, this restriction need not hold.

## Integer coefficients for the outer problem

Use n equal bins on each axis. M = n times the joint cell mass is
doubly stochastic. For each W row i, find the earliest full C column j
above the maximum cutoff on the potentially eligible part. Integration
of the inequality over that W interval gives

    n ∫ᵢ p(u) du ≤ Dᵢⱼ = min(1, n min_{k≥j} Mᵢₖ).

Zero-based j=n means no full column, so Dᵢₙ=1. Multiply by the largest
possible w(1−G(r+1)) on the part and allow the entire row even where
eligibility cuts it. Sum over all histories to obtain Q. Then the
repeat objective is at most the sum of QᵢⱼDᵢⱼ divided by n. Allowing
any nondecreasing D with 0 ≤ D ≤ 1 and D ≤ nM on the actual columns
gives the same maximum because Q is nonnegative.

For the static version, count w(1−c) for W alone and wc on every
joint cell that can have Y > X+1, restricted to W rows intersecting
eligibility. This gives a coefficient matrix V. The objective is
bounded by the sum of VᵢⱼMᵢⱼ divided by n. This relaxation allows
timing opportunities, without requiring second eligibility or a
coherent observed sequence.

Each resolved first case contributes c(1−w)/d to the C-win chance,
plus wc/d times the joint share with C first. For each arm collect
cellwise lower and negative upper counts in A. Count only cells
strictly below the lower edge of G(r)/c as sure C wins, and allow
all cells touching or below the upper edge as possible. This gives
four inequalities A·M ≤ n b. Here b contains the two observed C
counts and their negatives, each increased by 10⁻⁶ times that arm's
resolved count. The constraints allow different within-cell choices
for every history.

[Integer construction](cells.py) takes the supplied binary64 rates
and edges as exact multiples of 2⁻¹⁹², checked individually. Integrated
hazards are exact in units of 2⁻³⁸⁴. To enclose a CDF, scale its hazard
in [0,10000] down by 2¹⁶. Evaluate exp(−x) to degree 18 at fixed scale
10³², then square sixteen times. Here x < 0.153. The first omitted
term is below 10⁻³². Each term truncation costs less than one unit
plus at most 0.153 times the preceding term error. The accumulated
initial error including input truncation is below 50 units. Each
squaring at most doubles the error and adds one unit. Thus one unit at
10¹⁴ comfortably covers the numerical error. Use floor minus one and
floor plus two on this scale, clipped to [0,1].

For an inner rank edge, substitute outward w endpoints in
−log(1−i w/n). Evaluate the rational complement and its natural log
at 60 Decimal digits. The complement is at least 1/512. Even a
10⁻⁵⁸ absolute input error amplified 512 times plus log rounding is
below 10⁻⁵⁴. Use floor minus one and floor plus two at scale 10³⁰
before converting to hazard units. Binary search left or right of any
flat part, then round time outward. [Tests](tests.py) check CDFs
against Decimal exp and inverse edges against constant-rate examples.
Round each probability contribution out to multiples of 10⁻⁹ before
summing. All coefficient arrays are safe in signed 64-bit integers
(fewer than 900 histories, counts of order 10¹² in these units).
The dual sums use unrestricted Python integers.

## Checking every dual bound

[The program](solve.py) proposes prices by a linear program. It writes
M as a nonnegative residual plus D/n and uses nonnegative increments
of D, each row summing to at most one. Differencing adjacent column
equations keeps the problem sparse. The verification needs no solver
optimality guarantee.

Choose any nonnegative prices λ on the four inequalities and any column
prices v. For the static case put R = V−λA−v, subtracting v from every
row. For repeats start from zero in place of V. Charge row i its
maximum R entry uᵢ. This gives, before division by n, the upper bound

    n λ·b + sum(v) + sum(u)

for the static objective. For repeats the residual matrix M−D/n now
has nonpositive coefficients. For each row add

    Qᵢₙ + max(0, max_k sum_{j≥k} [Qᵢⱼ + (Rᵢⱼ−uᵢ)/n]).

Indeed each permitted D row is a mixture of suffix steps including
the all-zero choice. The expression checks every possible suffix.
Round λ to multiples of 10⁻⁸ and column prices to multiples of
10⁻¹⁷, evaluate in integers, round the suffix contribution upward,
sum and divide by n, rounding up to 10⁻⁹. The solver objective is
only a cross-check. [Small direct programs](tests.py) use explicit
M and D constraints without differencing or suffix variables.

The static constructions are separate numerical checks. The original
uses [T-3462's published law](../race-ranks/pairing.json). For the other
panels use its [assignment method](../race-ranks/refine.py) on 128 bins,
fitting the first reader only. Both readers independently recount C wins
using C's density. For opportunities integrate W's density against the
surviving fraction of the paired C bin at r+1, plus no C return. Split
at all rate and rank changes, with C changes shifted one second earlier.
Orders 6 and 10 must agree within 10⁻⁹ per calculation. The independent
case also agrees with direct exponential integration using the sum of
the local W and shifted C rates. No numerical witness is used to round
down the exclusion bound.
