# Could the forecast see a change put there on purpose?

The [plan](plan.md#what-could-this-study-detect) keeps the first
eligible issue per date and then the next at least 23 s after
the last retained one. This leaves **292** cases. Even the prior
pitch segments are disjoint from the other outcomes. The change to
the future pitch in each case leaves every retained predictor alone.
Keep the histories and movement screens fixed, and train again with
the altered outcomes. Each calculation below concerns only the 2%
gain condition with these backgrounds, without drawing new animals,
calls or noise.

## An isolated second harmonic

Write y for scaled outcomes, X for the extra column and H and M
for the two predictors. All centering, scaling and weights for a
given fold are fixed or linear in the outcomes. Thus the two
vectors of held-out residuals for y+bX are

~~~text
u_H + b v_H,      u_M + b v_M
~~~

where u and v are the residuals obtained from y and X separately.
Let angle brackets mean the weighted inner product, conjugating
the first argument. Use the weights from [the plan](plan.md#observations).

~~~text
c = ⟨u_M,u_M⟩ − .98 ⟨u_H,u_H⟩
a = ⟨v_M,v_M⟩ − .98 ⟨v_H,v_H⟩
g = ⟨u_M,v_M⟩ − .98 ⟨u_H,v_H⟩

loss(M) − .98 loss(H) = c + 2 Re(b g) + a |b|² .
~~~

H loss is at least 2.07648 for every complex b by completing
its square. At r=|b| the best contrast is c−2r|g|+ar² and
the worst is c+2r|g|+ar². Here c=.06710973, 2|g|=.12298453
and a=−.56690393. Each parabola has one positive root.
**Some angle** reaches 2% for r≥.25228607 and **every angle**
for r≥.46922676, up to rounding. Refits at the prescribed 24
points plus both extrema at each radius agreed within 1e−12.

The [attraction law](model.md) gives r<.25 under uniform initial
phases. It also changes other terms and actual phases can be
uneven. The calculation for one isolated term does not settle
the sensitivity to the whole model.

## Changing the measured wave

Add the wave with coefficient w−z to the measured future pitch,
so ordinary continuation of z would become w. Refit the line,
cosine and sine from seconds 1 through 7, end excluded. This
gives y+(w−z)/(1+A) exactly because the change lies in the
fitted basis. For the additive comparison take w=ρ z+C with
C from [the model](model.md#an-exact-alternative). This comparison
has uniform attenuation. Allowing attenuation to depend on the
starting phase can reproduce the proposed reset exactly.

In ideal columns the future consists of just the wave w at
the selected frequency. Histories, fitting and splits are the
same. Gains in percent, positive when M has smaller error.

| d | Preferred phase | Reset on measured | Additive on measured | Ideal reset | Ideal additive |
| ---: | ---: | ---: | ---: | ---: | ---: |
| .5 | 0 | 0.024 | −1.234 | 89.56 | −2.03 |
| .5 | π/2 | 0.418 | −1.233 | 88.85 | −2.12 |
| .5 | π | −0.964 | −1.232 | 89.50 | −2.18 |
| .5 | 3π/2 | −1.342 | −1.233 | 89.04 | −2.09 |
| .8 | 0 | 0.762 | −1.238 | 91.16 | −1.98 |
| .8 | π/2 | 1.288 | −1.237 | 90.87 | −2.13 |
| .8 | π | −0.555 | −1.235 | 90.98 | −2.22 |
| .8 | 3π/2 | −1.034 | −1.237 | 90.92 | −2.08 |

Without intervention the gain was −1.221%. All four .5 changes
missed the margin on measured backgrounds. Under the original
decision this ends any interpretation of a weak forecast as
a sensitive test at this scale.

## Could another strength or angle do better?

The [follow-up](angles.md) asked about the whole domain, after the
table above was known. For 0≤d<1 and any shared preferred phase the
supremum gain on these windows lies between **1.8389% and 1.8890%**.
One witness uses d=.999999706 and φ=.814544 radians, rounded.
The upper bound includes the limit d=1. It comes from inequalities
on regions of parameter space, with ordinary floating point
arithmetic. It is not a confidence bound.

Here is the calculation implemented in [angles.py](angles.py).

1. Set d=sin α with 0≤α≤π/2. The phase displacement is
   δ=arcsin(sin α sin(φ−θ)). Each partial derivative has absolute
   value ≤1. For example in α the squared numerator is
   cos²α sin²(φ−θ) ≤ 1−sin²α sin²(φ−θ), the squared denominator.
   The same follows in φ by interchanging the sine factors.
   For ρ exp(iδ) the derivative in α has magnitude ≤√2 because
   |ρ′|≤1, ρ≤1 and amplitude and phase directions are orthogonal.
   In φ the bound is 1. Extend by continuity at boundary points.
   On a rectangle of half widths a,p, the change h from the
   centre's outcome therefore satisfies |h_i|≤q_i R with
   R=√2 a+p and q_i=A_i/(1+A_i).
2. Fit once for each basis vector of outcomes, forming residual
   maps B_H and B_M. With W the diagonal scoring weights, write
   Q_H=B_H* W B_H and likewise for M, star denoting conjugate
   transpose. For target gain g put Q=Q_M−(1−g)Q_H. With centre
   outcome y a lower bound for the contrast anywhere inside is

   ~~~text
   y* Q y − 2R qᵀ |Q y| − R² qᵀ |Q| q ,
   ~~~

   by expanding (y+h)* Q (y+h) and taking entrywise absolute
   values. For H alone omit the last term since Q_H is positive
   semidefinite.
3. Start with the full domain or the indicated fixed d.
   Keep the best interior gain so far. Try to rule out that
   gain plus .0005, capping the target at .02 while the best is
   below .02. Both targets can only rise. Drop a rectangle when
   the two lower bounds exceed 1e−9. Otherwise bisect the side
   contributing more to R, φ on ties. Process breadth first in
   batches of 512. A discarded rectangle cannot improve the
   revised bound later because H loss is positive throughout.
   The full domain needed 99,619 rectangles. Direct changes of
   pitch and independent linear solves verified every final
   witness to 1e−9. The 1e−9 cushions are numerical safeguards,
   without a formal guarantee on machine rounding.

## Which records matter?

The [omissions](influence.md) were specified after the full-set
bound. We recompute all folds after each removal. Columns for
planted gains show the **best witnessed gain** in percent, rounded
down to .001 percentage points. Add .051 percentage points to
obtain a conservative upper endpoint allowing for display rounding.
All 21 searches finished within the budget in the plan.

| Group left out | Windows | Unchanged gain % | Best at d=.5 | Best at d=.8 | Best over all d |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 292 | −1.221 | 0.529 | 1.407 | 1.838 |
| 106 | 288 | 0.003 | 1.736 | 2.497 | 2.830 |
| 114/100/133 | 263 | −1.678 | −0.015 | 0.838 | 1.424 |
| 119/091/097 | 266 | −1.010 | 1.141 | 2.137 | 2.708 |
| 061 | 182 | −1.575 | 0.290 | 1.206 | 1.662 |
| 078/085/090 | 189 | −2.522 | 1.665 | 3.620 | 4.717 |
| 103 | 272 | −1.755 | −0.022 | 0.843 | 1.308 |

**The bound depends on the records.** At d=.5 no omission reaches
2%. At d=.8 three of six omissions allow it, including removing
106 with just four windows. Each grouping received equal weight.
Dropping 078/085/090 takes baseline error from 2.0834 to 1.0971.
The fixed-set calculation says little about new encounters,
different noise levels or a different way of scoring movement.
