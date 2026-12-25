# Can any point on the image ray still fit six of these times at 1 ms?

25 December 2026 11:48 JST. Exploratory after the tilted-ray search. Same recording, comparisons, prior knowledge, agreements and conflicts as in [plan](plan.md). We already know about the failure to exclude all positions at ±5 ms and about the equivalent rotation off the ray at less than 1 ms. A new distinguishing observation is **curvature at two very different baselines**, 25 m and 100 m above O. These are also the same recorded times used by [the four-time bound](protocol/bound-plan.md). No new sample. A calculation by hand suggested a contradiction at 1 ms, which we check explicitly. Exclusion of the whole ray does not exclude sources off it.

Let r and s denote true direct and surface-image ranges at the deep receiver O. Consider an emitter anywhere from O (excluded) through the image I (included) at some fraction f of the way from O to I. Assume it emits (1−f)s/c after the original signal so it replaces the surface arrival at O. Let j=1/f. Surface alone has j=1. For each receiver p, write x,y for the early and late arrivals at O and u,v for those at p. Write g=y−x, g′=v−u, a=u−x, b=v−y, actual baseline length D, upward projection Z. Use the exact relation in bound-plan.md for general j≥1. Recast it as

    A_p = (b−a) + g Z/h + q g′(a+b) = U Y_p
    Y_p = D² − c² b²
    q = c/(s+r) ∈ [0,800/h],   U = (j−1)/(c(s+r)) ≥ 0.

Retain the same wide stress ranges for each sensor distance, vertical separation, h and c as previously. No straight cable required. For error e at each mark, g0=1797/9766, a0=b0 equals −40/9766 for p=25 or −155/9766 for p=100. For 0≤e≤0.002, g, g′ stay positive and a+b is negative. Set

    L = (0.90×100)² − [1600(|b0_100|+2e)]²
    H = (1.02×25)² − [1400 max(0,|b0_25|−2e)]².

L and H are positive lower and upper bounds for Y100 and Y25 respectively. Then L A25 − H A100 ≤ 0 by the common nonnegative U. For a lower bound on this expression replace Z25 by 0.90×25, Z100 by 1.02×100, g′25 by g0+2e and g′100 by g0−2e, retaining x,y,u,v in all other terms. Because the resulting expression is affine separately in each of the six arrival errors and in 1/h and qh, take the 256 corner values with the same x,y on both receivers. Use exact rational arithmetic and check a second way by collecting linear coefficients in the six error variables. Require strictly positive minimum for exclusion. Give the result at e=0,0.5,1,1.5,2 ms, and the last passing integer microsecond in this range by bisection (verify monotonicity or scan). Positive at 1 ms passes, otherwise keep failure. No general exclusion from an inconclusive bound. Compare e=1 at the other two available receiver pairs via the same formula, using a0_75=−119/9766, p=25,75 or 75,100. A wrong bent geometry, acoustic refraction, other paths and timing errors outside the allowance can defeat the interpretation. The allowance is an assumption, not an instrumentation claim.
