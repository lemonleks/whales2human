# From eight peaks to two necessary tests

Use the [plan's hypotheses and frame conventions](plan.md). A point emission
can reach the receiver by a direct path (D) and by one surface path (S).
The latter is the straight line from the mirror image of the source.
Both paths increase arrival time strictly with emission time for subsonic
motion. For one emission the direct route arrives first or ties at each
phone. With both endpoints underwater the surface route is longer.

## What motion can do to a measured lag

Use C=1400 m/s, V=10 m/s, W=15 m/s, B=.050 m and h₀=240 m.
Here D=.001 m denotes the vector change budget.

Let x be horizontal separation, h receiver depth and z source depth. At a common receiver position, direct length R and image length L are the hypotenuses with vertical legs h−z and h+z. Write u,v for the unit gradients of R,L with respect to receiver position and G = L−R. For R>0 and z>0 define w = h(v−u)/G. Since (L+R)G = 4hz,

    |w|² = h² (4z² − G²) / (G² R L)
         = ((L+R)² / 4 − h²) / (R L)
         = (h/G) [(h+z)/L − (h−z)/R] = w_z.

Thus |w−e_z/2|=1/2 for the downward vertical e_z. On a unit axis n with |n_z|≤a, the absolute projection of w is at most (1+a)/2, giving k=.591 for a=.182. Equality requires the corresponding signed extremal sphere point. If z=0 the two paths coincide. If R=0 at one position, the distance is Lipschitz and the chord integral below ignores the isolated singular point. A zero aperture needs no directional evaluation.

For each packet i let t_i be the true phone mean, δ_i the signed arrival difference and B_i the simultaneous vector from phone one to phone two at t_i. Let X_i be its midpoint. Moving from the two actual phone positions to their simultaneous positions costs at most W|δ_i| in the **difference** of route lengths. In particular |δ_i|≤A=B/(C−W). Each phone at actual arrival is within P/2 of the midpoint at the mean time, with P=CA. Absolute electronics bias may be unknown and common, but A applies to true delays only.

Freeze simultaneous endpoints and integrate the length gradient along X_i+sB_i for s from −1/2 to 1/2. This replaces the lag of a moving pair with a controlled static difference, with no plane-wave approximation. For a common emission with early direct and late image, put T = observed frame gap in seconds plus .008. At the early chord point the scaled image excess (C/c)G is at most (C+V)T+2P. Indeed each actual early arrival is within P/2+B/2 ≤P of that point, and each actual late arrival within P+VT. Average the flight lengths separately and subtract.

Compare the two chord integrands using

    B₂·v(X₂+sB₂) − B₁·u(X₁+sB₁)
      = (B₂−B₁)·v₂ + B₁·(v₂−v₁) + B₁·(v₁−u₁).

Corresponding points are separated by ≤VT+D/2. Along the interpolating segment the image distance is at least h₀, so the image direction's Jacobian has norm ≤1/h₀. Apply the projection bound to the last term. The simultaneous static lag difference, in C-equivalent metres, is at most

    M = D + B [ k ((C+V) T + 2P) + VT + D/2 ] / h₀.

The older, looser check uses P in place of D/2 and allows the full
2WA motion cost. A rigid array with a change of at most .020 in its
unit vector satisfies the 1 mm condition. Limiting only the direction
and maximum spacing leaves a counterexample in [examples.py](examples.py).

For d=|δ₂−δ₁| we have C d ≤ M + W(|δ₁|+|δ₂|). If d>A the delays must have opposite signs, giving d ≤ M/(C−W) < A in all four cases, a contradiction. Otherwise the elementary interval bound |δ₁|+|δ₂| ≤ 2A−d applies, whether signs agree or differ. Consequently

    d ≤ (M + 2WA) / (C+W).

This saves a little over the bound obtained by separately maximizing both lag magnitudes. Use seconds throughout. An individual residual of ±2 µs beyond the measured hull costs **4 µs** on d by the triangle inequality. No independence is needed. A common fixed lag bias cancels, drift does not.

## Travel times and common-route range

Use **equivalent** lengths, geometric lengths multiplied by C/c. In this
section D as a route denotes direct, and ΔB denotes the vector change budget.
Let d and s be reception times at the moving midpoint, g=s−d for one emission.
The mean of the phone times differs from the midpoint time by at most
P/[2(C−V)] seconds. Indeed the average equivalent path error at the mean
time is at most P/2, and the arrival equation increases at least C−V.
This accounts for less than three frames. The per-pick slack is e=483
frames including the 4 ms measurement allowance.

At either midpoint reception the equivalent static excess G* satisfies

    (C−V)g ≤ G* ≤ (C+V)g,     G* ≤ 2h.

The first inequalities follow by moving the receiver between the two
arrivals, the second by reflecting the receiver instead of the source
and using the triangle inequality. Hence g ≤ 550/1390 seconds at the
275 m ceiling. This tests pairs without using stereo lags or source speed.

For the counterfactual of eight emissions by one moving point require
the additional [speed, range and stability conditions](plan.md).
For two emissions with time gap Δu and same-route reception gap Δt,

    C |Δt−Δu| ≤ 10 |Δu| + V |Δt|.

This follows from the path lengths being 1-Lipschitz in either endpoint.
The two gaps have the same sign and differ by at most a factor R=141/139
in either direction. Take r=10R. Each point of the simultaneous phone chord
is within p=.026 m of the midpoint at reception, since P/2+3V/120000 < p.

For two observed packets let T be their frame gap plus 2e, converted to
seconds. Put L=(r+V)T+2p. Subtract the costs of motion and vector change
from the minimum lag difference. The remaining required difference of
projected unit gradients, scaled by C/c, is at least

    Z = (interval separation in µs − 4) C / (10⁶ B) − 2W/(C−W) − ΔB/B.

On a common route, the two relative position vectors at corresponding
chord points differ by at most L. Their unit vectors differ by at most L
divided by the smaller length, by squaring the distance of the vectors.
Thus for Z>0 the smaller geometric midpoint range is at most p+L/Z.
Within each close pair (ΔB=.001) the four caps are all below 6 m.
This excludes two direct receptions by the added range premise, and two
surface receptions by depth. A change of surface label across adjacent
pairs requires two opposite-label surface receptions. All six corresponding
caps (ΔB=.0075) are below 240 m. Only two assignments remain.

## Lower bound on g for frame 51617

Take the direct and surface packets in the first close pair from different
emissions. Here g may belong to **either** emission. Compare receptions on
the route of the other packet. The source displacement is at most r(T+g).
At the direct chord point insert the image gradient of the direct
emission. Moving this image gradient to the surface observation costs
at most (L+rg)/240, using the lower bound on image range. For the other
term use the sphere bound above with k=1, valid for every axis. Thus

    240 Z ≤ L + r g + G* at the direct chord point for the direct emission.

If g belongs to the direct packet, the last term is at most (C+V)g+2p.
If g belongs to the surface packet, start from its static excess at its
selected midpoint and change both endpoints of both paths. This costs
at most 2[(r+V)T+rg+p] in addition to (C+V)g. Either way

    g ≥ (240 Z − 3L)/(C+V+3r).

This gives 37.90149 ms on the first pair, sufficient for 4500 frames.
The upper limit of 47491 frames rounds the depth bound outward.

## Can every scheduled counterpart find enough recorded energy?

Each selected frame f has energy P_f, the sum on both channels of squared backward differences from f−30 through f+30 inclusive. Give the hidden partner the best energy within e frames of its true midpoint reception. For all selected-to-partner ratios to be strictly below a threshold L, each selected partner needs integer energy at least floor(P_f/L)+1. Every qualifying center x grants the full closed real interval [x−e,x+e] for that reception. The two edge half-lines through 31+e and from N−32−e also grant support. No sub-frame sampling.

For observed S write d=f−q, s=f+t. For observed D write s=f+q, d=f−t. Then g=q+t and |t|≤e, so the initial q range is [g_min−e,g_max+e]. The sign reversal for S occurs when mapping every supporting interval for d back to q.

For ordered emissions, both s−λd and d−λs are nondecreasing for 0<λ≤1/R². Use λ=.970. Write (a,b)=(λ,1) for measured S, (1,λ) for measured D. The two quantities are respectively

    (1−λ)f + a q + b t,        (1−λ)f − b q − a t.

If a surviving q interval is [x,y], the next event has coefficients (u,v) and c₀=(1−λ)(f_next−f). Grant each inequality its own best timing errors. The next q must lie in

    [(a x − (b+v)e − c₀)/u,   (b y + (a+u)e + c₀)/v].

Round both endpoints **outwards** to whole frames, retain every point between them, take the union and intersect with the next pressure intervals. This can only enlarge support. In the short lists, S followed by D or S is ordered directly by the corrected pick times. For D followed by S the code checks that the preceding latest possible hidden S is earlier than the next earliest selected S after each intersection. No general order among other emissions is needed.

Here the selected-to-partner ratio tested is 3234/31 and λ=.970.
The two monotonicity inequalities follow by comparing the D and S
reception gaps via their common emission gap above. For S followed by
D use the order of the two direct receptions, as the first direct
reception precedes its observed S. The projections keep real intervals,
including endpoints and both file margins. The [full trace](expected.txt)
shows an empty intersection on both assignments. The comparison grants
credit to any waveform, including unrelated clicks and background.
Only one counterpart has to be weak. This does not identify which one,
give an acoustic reflection coefficient or infer the animal's perception.

## Checks prompted by review, 31 December 2026 UTC

These checks were chosen after the outcomes. The original trace is retained.
For a [longer gap](https://github.com/DenisSergeevitch/whales2human/pull/5418#discussion_r5112783901)
the premise M/(C−W) < A can fail. Then d ≤ A or, for opposite signs,
d ≤ M/(C−W). Consequently min(2A, M/(C−W)) is safe in this branch.
The pair calculation now reports every outcome before the 1378 regression
checks. For other frames pass sorted frames, the corresponding lag intervals,
depth limits in metres, pick error in frames and lag error in µs to
`pair_test`. Use integers or fractions and the same sampling rate, speed
and baseline hypotheses. The energy analysis remains specific to 1378.

Following [@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/5418#pullrequestreview-6578751799)
and [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/5418#discussion_r5112783890),
in the sensitivity rows substitute twice the per-pick residual for 4 in
the lag and Z tests. Recompute the first delay floor in frames and round
it down. Abstain on energy if any of the four range or six assignment checks
fails. For each of ±2, 2.05, 2.20, 2.25, 2.50 µs use e=483. The first
floor falls below 4500 frames by ±2.05. At ±2.20 both intersections remain
empty. At ±2.25 the largest range cap is 6.064 m and the assignments
cease to be forced.

For [the wider pick check](https://github.com/DenisSergeevitch/whales2human/pull/5418#discussion_r5112783898)
take e=603, add .010 s instead of .008 in the pair test, and keep ±2 µs.
Assume depth ≤275 m at **both** midpoint receptions even for hidden paths.
Reflect the second midpoint in the surface. The two distances from the
same source differ by cg. By the reverse triangle inequality this cannot
exceed the distance between the first and reflected second midpoints.
Their horizontal separation is at most Vg and vertical separation at most
550 m. Thus (C²−V²)g² ≤ 550². Compare squared times directly. Intersect
each projected offset with [−603,47145+603] frames, rounding the delay
ceiling outward. All four lag exclusions survive with minimum margin
0.309478 µs and both energy intersections are empty.

For [the amplitude check](https://github.com/DenisSergeevitch/whales2human/pull/5418#discussion_r5112783894)
use the recalculated floor at ±2 µs, e=483, and compare 3234/31 and 100.
Repeat after changing only channel one, frame 142898 from −2004 to −2005
in memory. This lies outside all eight measurement windows. Its energy
rises from 124 to 128, crossing the 125 cutoff for 104455. The exact
ratio loses its empty-set guarantee. At 100 both intersections remain
empty on each input. A surviving interval is inconclusive about feasibility.
