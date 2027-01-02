# Why two end calculations cover every admissible distance

Write q for minus the emission time, y = 2R cos α and U = R².
Use the units of [T-5048](../two-inner-arrivals/exact.md). Each distance
bound is positive since q ≥ 10L−w and even the earliest possible mark
is above −654 samples. Put

    Bᵢ±(q,y) = (q+mᵢ±w)² − xᵢ² − xᵢ y.

At fixed q,y the allowed U run from max(y²/4, maxᵢ Bᵢ−) through
minᵢ Bᵢ+. For now impose only q ≥ 10L−w, postponing the floor on U.
A nonempty interval requires and suffices that every lower bound be
below every upper bound, allowing equality. Comparing B terms cancels
q². Comparing y²/4 to Bᵢ+ is equivalent to |xᵢ+y/2| ≤ q+mᵢ+w.
Thus y lies between the maximum lower line l(q) and minimum upper
line h(q). Comparing those lines gives a closed interval of q with
possibly no right end. This is the first T-5048 elimination.

All B terms decrease weakly with y. At a given q the largest U uses
y=l(q). For the smallest U minimize the maximum of y²/4 and max Bᵢ−.
Both terms fall weakly for negative y. On the positive side the last
crossing of the parabola with an individual Bᵢ− occurs at

    y* = 2 maxᵢ (q+mᵢ−w−xᵢ).

It is positive because x₀=m₀=0. Up to y* a B term dominates, and
above y* the parabola dominates. Clip y* to [l(q),h(q)]. This gives
the lower endpoint implemented in [ranges.py](ranges.py).

Both extrema increase with q. For each affine segment y=aq+b,
the B derivative is 2(q+mᵢ±w)−xᵢa. The code checks positivity at
the leftmost allowed q using the smallest mark and the largest
possible xᵢa for every line, including configurations with a channel
removed. When y* binds, the value is its increasing square divided
by four. When the lower line exceeds y*, the parabola dominates.
A line of nonpositive slope there would need b ≥ 2(10L−2w), which
the code rules out. All changes of active line are continuous.

There are no gaps in the projection. The admissible (q,y) region
is convex. Over each point, U fills an interval with continuous
endpoints, so the region with U added is connected. Its projection
is an interval. Read the minimum at the first q, maximum at the
last q, or infinity if q is unbounded since U ≥ (q−w)². Finally
intersect with U ≥ (10L)². The inherited strict timing test requires
a nonempty strict line interval with positive range slack at its
right limit. A boundary-only case remains separate.
