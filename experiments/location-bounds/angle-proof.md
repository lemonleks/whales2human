# Which axial angles survive all six differences?

At fixed R and c let D(x) = √(R² + 2Rx c + x²). A common phase λ
must lie in each interval mᵢ−D(xᵢ)+R ± w. Closed intervals on a line
have a common point exactly when every pair intersects. Hence require
D(y)−D(x) in mⱼ−mᵢ ± 2w for every receiver pair x<y, including
pairs that omit receiver zero. Clip these intervals to ±(y−x).

Each delay strictly increases with c. Its derivative is R times the
difference between y/D(y) and x/D(x), positive because t/D(t) has
positive derivative R(R+t c)/D(t)³. At fixed c, the range derivative
of D(t) is (R+t c)/D(t). This decreases with t, with derivative
−Rt(1−c²)/D(t)³. Therefore each delay decreases weakly with range.

For delay d put k=d/(y−x), a=(x+y)/2 and S=(D(y)+D(x))/2.
Subtracting the squares gives Rc+a=kS. Substituting D(x)=S−d/2
gives (S−ak)²=R²−xy(1−k²). The positive root applies since
R≥10L. Thus

    c = k √(1 − xy(1−k²)/R²) − a(1−k²)/R.

The formula includes d=0 and the axial endpoints. Each inverted limit
increases weakly with range. Take the maximum of all lower limits and
the minimum of all upper limits. By the [range proof](range-proof.md)
the feasible ranges form an interval. Both bounds are continuous on
it. Consequently the smallest c uses the nearest feasible range,
the largest c the farthest. At infinity take c=k as a limit only.
The axis angle decreases with c, so the angle endpoints reverse.

[angles.py](angles.py) brackets each square root after multiplication
by 10²⁴ via an integer square root of the floored squared quantity.
The two signed terms together span at most two units on this grid.
Only display values use floating-point arccosine. An interval whose
outer bounds contain zero cannot certify an axial side.
