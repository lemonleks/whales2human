# Between widely separated train anchors

29 December 2026 · T-4932 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory extension after [the four notes by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4932#pullrequestreview-6548596429).
All T-4932 outcomes are known. The nearest accepted A marks bracket W9
by about 11,128 s before it and 6,481 s after it. Back-of-the-envelope
extrapolation from the late side suggests that changing the rate could
remove [the affine exclusion](geometry.md#does-drift-restore-the-photo-projection)
of the **whole** photo projection. Individual listed marks may still
be too late. The following tests use no unexamined date.

## Vary the rate without a jump

Keep [all data and pairing rules](plan.md), [the locator strips](supplement-plan.md),
all 432 distinct train mark pairs (A reading t, B reading x), W9 = [a,b],
the three original B marks with 3832+x in W9, and the central-family
pressure lower bound L. Work in seconds. Require |f(x)−t| ≤ 0.2
on each paired **nominal recorded** mark. Compare the previous affine
family to all continuous f(x)=x+c(x) with c(0) in [3823,3839] and

    |c(y)−c(x)| ≤ e |y−x|,   e = 50/1,000,000.

This permits changes of rate between observations. A 200 ms strip
constrains how a locator fits recorded lags. It is neither a measured
clock error nor a bound on sound travel, a missing segment or detection.

Treat c(0) and each paired mark as lower and upper constraints at its
B reading. At each query x take the maximum lower endpoint minus
e times distance and minimum upper endpoint plus e times distance.
Verify both functions obey every constraint and exhibit the same
function over all anchors for any claimed counterexample. Use exact
input comparisons. Stop on inconsistent strips. For each result give
the least e permitting contact, using the most restrictive strip,
checking both sides at equality and distinguishing strict exclusion
from equality. If the critical e exceeds 50 ppm, a threshold using the
old pressure L outside that family is only algebraic and supplies no
physical guarantee there.

* Does any such f map any part of [a−3832,b−3832] into W9?
  Repeat expanding both intervals at both ends by 0.001 s.
  Report the maximum possible overlap in A seconds if attainable,
  otherwise a rigorous bound. Compare the nominal and guarded margins
  to the fixed-rate and affine controls. Failure of disjointness
  requires a feasible witness. An age gap between train anchors
  by itself is insufficient.
* Keep the original three photo-selected marks, without reselecting
  under f. For each B reading x, the **necessary** A-near test is
  f(x+0.001)−(a−0.001) ≥ L. The B-near test is
  f(x−0.001)−(b+0.001) ≤ −L. Repeat for marks selected at 3833.84
  with 0.2 s padding. Count possibilities separately. These tests
  do not require a 200 ms physical lag cap.

## Transfer diagnostics on two more used dates

For 29 April 2014 and 31 March 2015 take the 398 and 406 unique
train matches from the [primary control](plan.md#observed-timing-controls),
no W masks on those dates. Use every distinct paired mark with the
same 0.2 s strips and local 50 ppm limit. Retain no initial offset
constraint there. Report mark count, elapsed span and largest gap
between successive B anchors. Use the original 71 and 173 S19A coda
pairs found by unique interval patterns **without** an onset gate.
At each listed B onset x report distance to the nearest train anchor
and whether it is bracketed. Separate interpolation and extrapolation.
Test whether every permitted map, some or none place that onset within
0.2 s of its paired A onset t. Use the same decisions after shifting
the A target by −1.84 s and +1.84 s as decoys. Report whether f=x+O
works on the real marks. Count each pair only once per scenario.
No locator is fitted to these coda outcomes.

The other dates check transfer of a timing rule on existing pairs,
without assuming the March 2 pressure geometry or a competing photo
offset there. A gap between anchors does not demonstrate a physical
interruption of recording. No source identity, recipient, path,
true clock, movement response or independent replication inferred.
