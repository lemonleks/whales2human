# A timing contradiction on two receivers

Use static receivers O and P. O is at depth h, P is shallower by Z, and D is their Euclidean separation. Assume homogeneous water with speed c, a plane surface, straight direct propagation and a first pulse from a submerged point A at depth z. Its surface image is I. Let r=|A−O| and s=|I−O|. At O the two observed arrivals have a gap g. Both models below give s=r+cg.

* M is a surface return. Its virtual source is I.
* B is a specified alternative. An emitter at O+(I−O)/3 sends a second pulse 2s/(3c) after the first emission. This can mimic the first model on a very small aperture. It does not represent all possible emitters.

Set j=1 for M, j=3 for B. Both have later range |O+(I−O)/j−P|=s/j+cb, where b is the second arrival at P minus the second at O. Let a be the analogous first-arrival difference and g′=g+b−a the gap at P. For w=P−O the exact identities are

    2rca + c²a² = D² − 2w·(A−O)
    2scb + j c²b² = jD² − 2w·(I−O)
    (s+r)cg = 4hz
    w·(I−A) = 2zZ.

Subtract the first from the second and divide by c. Substituting for z gives

    0 = (s+r)K + c g′(a+b) + (j−1)(c b²−D²/c),
    K = b−a+gZ/h.

The triangle from O through A to the mirror of O has length s+r≥2h. Whenever K>0 a necessary condition is

    F_j = 2h(b−a) + 2gZ + c g′(a+b) + (j−1)(c b²−D²/c) ≤ 0.

Each term in F has units of metre seconds. A positive lower bound on F over all allowed times and receiver geometries excludes the assignment. Failure to exclude does not validate it.

The special case of equal observed intervals gives a=b=d. For a perfectly vertical cable with D=Z,

    F_1 = 2g(Z+cd)
    F_3 = 2(Z+cd)(g−Z/c+d).

Thus if d>−Z/c, exact unchanged spacing excludes M. With g>Z/c−d it also excludes B. At 100 m, 1500 m/s and d=−155/9766 s the latter threshold is about 82.54 ms. The measured interval was 184.01 ms. This shorthand alone does not handle uncertainty.

## All four times may move

Write x,y for arrivals at O and u,v for those at P in seconds. Each may vary independently within ±e of the recorded sample. Then g=y−x, g′=v−u, a=u−x and b=v−y. Vary h over 250–300 m, c over 1400–1600 m/s, allow Z≥0.90p and D≤1.02p where p=75 or 100 m. These are stress cases, not measured error bounds. Require g_meas>2e and

    g′_meas − 2e − (1−0.90p/300)(g_meas+2e) > 0

to establish K>0 throughout. Lower Z to 0.90p. Replace −(j−1)D²/c by −(j−1)(1.02p)²/1400. Both operations can only lower F. The resulting expression in metres times seconds is

    2h(v−y−u+x) + 1.8p(y−x)
      + c[(v−u)(u+v−x−y)+(j−1)(v−y)²]
      − (j−1)(1.02p)²/1400.

Minimize over the box. It is affine in each of h,c,x and concave in u, so it suffices to take their respective endpoints. The (v,y) Hessian divided by c is [[2j,−(2j−1)], [−(2j−1),2(j−1)]], whose determinant is −1. The minimum must therefore lie on one of four edges. On each edge take the values l,m,r at its ends and midpoint. Both endpoints must be positive. With A=l+r−2m and B=r−l, the interpolating quadratic on [−1,1] is A t²/2 + B t/2 + m. If A>0 and |B|≤2A also require 8Am>B². Each sign comparison in [witness.py](witness.py) is integer exact after scaling time by 9766×1,000,000 and clearing denominators. This matches a separate floating implementation using clipped edge vertices on 15,615 event, baseline and tolerance combinations.

## How far the exclusion goes

| Baseline | Largest tested e excluding M | Largest tested e excluding B |
| --- | ---: | ---: |
| 75 m | 8,609 μs | 5,351 μs |
| 100 m | 12,265 μs | 5,853 μs |

These are whole-microsecond limits of this sufficient bound on the selected example. The 5 ms condition is close to the 75 m boundary. It has not been calibrated on these marks. At 10 ms both hypotheses are no longer excluded on both receivers. An alternative with no such contradiction is a point 5 m deep, 940 m horizontally from O, sending twice 1797/9766 s apart. At nominal vertical depths and 1500 m/s, the differences of predicted minus measured arrival delays at 25, 75 and 100 m are −0.307, +0.188 and +0.698 ms, respectively. This is a constructed fit after seeing the times, not a localization.

Receiver motion, non-planar or refracted paths, misaligned instruments or choosing different lobes can invalidate the assumptions. Two unrelated calls, the same emitter firing twice, delayed hardware or another path can produce comparable timing. Either pulse might still have its own separate reflection. Nothing here identifies an animal.
