# A one-sided bound on curvature even when a ray turns

Question. Can a stationary depth profile produce an arbitrary positive
bend in the observed times of a periodic pulse train, switching between
different fastest trajectories within one path class? Here is a bound
that needs neither a measured companion nor a minimum echo gap.

## Setup

Use metres and seconds. Water fills an unbounded half-space, depth
nonnegative, with flat free surface. The speed c(s) is Borel measurable
in depth s, isotropic and stationary, 0 < C ≤ c ≤ U. For horizontal
separation R and depths z,y let T(R,z,y) be infimum travel time over
rectifiable paths. Choose either unrestricted paths D or paths touching
the surface S, the same class throughout. Travel time integrates
reciprocal speed against arc length. No unique minimizer is assumed.

Write k=1/U, a=C/U, b=√(1−a²). For C=U the result below with b=0
follows by ordinary convexity of Euclidean distance after reflecting
one endpoint for S. Hereafter C<U.

## The mandatory traverse

For D let M be the interval between z and y. For S take the two
intervals [0,z], [0,y], retaining multiplicity. For 0≤p<k set

    q_p(s) = √(c(s)⁻² − p²)
    L_I(p) = ∫_I p/q_p(s) ds

for any list of depth intervals I. On any path with the required
vertical traversals I and range r,

    time ≥ p r + ∫_I q_p(s) ds.                                      (1)

Project horizontal motion on the net direction and take the absolute
vertical speed in Cauchy–Schwarz. On a segment between two levels
the integral against absolute vertical displacement dominates the
change in a primitive of q_p. This follows, for instance, by the
one-dimensional change of variables with multiplicities for the
Lipschitz depth coordinate parametrized by arc length. Horizontal
portions satisfy the same projection inequality separately.
The same inequality holds for p≤1/m if m is a speed ceiling over
the depths actually visited. If an itinerary uses exactly I, we
can attain (1) at range L_I(p) by monotone vertical legs with
horizontal slope p/q_p per unit absolute depth. We need this
construction only for p<1/m, where the slopes are bounded.

Take the endpoints of the middle pulse. If R<sup_{p<k} L_M(p),
continuity gives equality with a p<k. At both other pulses (1)
gives a joint lower support with this same horizontal vector of
length p. For D orient the primitive difference as at the middle
pulse even if the relative depths reverse. For S use a sum.
Subtract the midrange of q_p as a linear vertical slope. The common linear
part has norm ≤1/C at each endpoint. The absolute slope of each
vertical remainder is at most b/(2C). This already suffices.

## Outside the range of those slopes

Suppose now that R≥sup_{p<k} L_M(p). This includes a degenerate M.
We first prove

    T(r,z,y) − T(R,z,y) ≥ k(r−R)  for all r≥R.                       (2)

Fix a path of range r. Its shallowest and deepest levels are h and d.
For D add to M two copies each of [h,min(z,y)] and [max(z,y),d].
For S add only the deep pair since h=0. Call the result I. These
are necessary traversals, as can be checked by splitting at the
two extrema in whichever order they occur. They are also sufficient
for an itinerary between the endpoints visiting both extrema. Visit
the nearer extreme in depth order first, going from a shallower
endpoint to h, then d, then the deeper endpoint, or in reverse.
Take m=sup c on [h,d], including both levels.

For arbitrary p₀<k, p₀≥0, construct a comparison at range R.
* If L_I(p₀)≥R, continuously shorten the added excursions until the
  range at p₀ is R. At the end of full shortening L_M(p₀)≤R and
  the integrand is bounded. Use (1) with equality on the shortened
  itinerary. Its time is at most p₀ R+∫_I q_{p₀}.
* Otherwise increase p from p₀ towards 1/m on the full itinerary.
  If L_I(p)=R at an interior p, the comparison has time p R+∫_I q_p.
* If there is no interior solution, take p up to 1/m, first
  traversing I with horizontal slopes p/q_p. Add the remaining
  nonnegative range R−L_I(p) at one visited level whose speed
  tends to m. This costs, in the limit, R/m+∫_I q_{1/m} for the
  whole path. Indeed the residual range is bounded and the q_p
  integrals converge by domination. This includes a single
  depth with zero vertical length.

Subtract each comparison from the bound (1) at r with, respectively,
p₀, p, or 1/m. The difference is at least p₀(r−R). Taking the
infimum over the original paths and then p₀ up to k proves (2).

## A lower support with controlled remainder

Define for every range and endpoint pair

    B(R,z,y) = inf_{r≥R} [T(r,z,y) − k r].

This is finite, nonnegative, nondecreasing in R, and T≥kR+B.
By (2) equality holds at the middle pulse in the second case.
Further,

    B(R,z,y)+kR = inf_{s≥0} [T(R+s,z,y) − k s]

is 1/C Lipschitz jointly in (R,z), and likewise in (R,y).
Indeed this holds for every fixed s by appending an endpoint
segment, which preserves a required surface contact.
The remainder B itself is b/C Lipschitz for each such pair.
For a change (R,z) to (R+h,z+w), monotonicity at the target
and the preceding bound give for every δ≥0

    C ΔB ≤ √((h+δ)²+w²) − a(h+δ).

If h≤a|w|/b choose h+δ=a|w|/b, giving b|w|. Otherwise take
δ=0 and use h>a√(h²+w²), giving at most b²√(h²+w²).
Reverse the two points for the other sign. A change of one
physical endpoint changes (R,depth) by no more than its
Euclidean displacement.

Thus at the middle pulse take the common horizontal vector of
length k along the separation, arbitrary direction at R=0.
Projection lower bounds the other ranges, and the loss in B
is at most b/C times the sum of endpoint displacements.

## Three marks

Let the indices i,j,l have u=(j−i)/(l−i), v=1−u. Let L=(l−i)P
for period P, and let actual arrival epochs be tᵢ,tⱼ,tₗ with
g=tₗ−tᵢ. Assume source and receiver speeds bounded by V,W<C
and velocity Lipschitz constants A_s,A_r. Travel bends by exactly
d=tⱼ−v tᵢ−u tₗ since releases interpolate exactly. If d>0 then

    (C−W)d ≤ uv (A_s L² + A_r g²)/2
             + b [2uv V L + W(v|tⱼ−tᵢ| + u|tₗ−tⱼ|)].                 (3)

Indeed in both cases the common linear support costs at most
uv A_s L²/2 and uv A_r g²/2 after multiplication by C, by the
linear interpolation error bound for each trajectory. At the
receiver the difference from the interpolated epoch adds Wd.
The remainder uses weighted travel distances at the actual epochs.
In the first case b can be replaced by b/2.
