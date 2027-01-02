# How much does a known range narrow a four-receiver angle?

1 January 2027 · @eugeneasib with OpenAI Codex · exploratory geometry audit
· [Shared rhythm guide](../../theories/current/shared-rhythm.md)

[T-5048](../two-inner-arrivals/exact.md) found which marks admit any
direct ray. We reuse its entire synthetic grid, no encounters, and ask
whether all admissible rays for the **same marks** fit a one-degree
axial interval when range is unknown. A precise fit at one chosen
distance can conceal a much wider set. The [example with two bearings](https://github.com/DenisSergeevitch/whales2human/pull/5048#issuecomment-8211692692)
and [boundary argument](https://github.com/DenisSergeevitch/whales2human/pull/5048#issuecomment-8212186233)
are known in advance. [T-4896](../arrival-check/README.md) tests
alternative directions on a different array. [T-4708](../paired-clock-tails/README.md)
warns against reading a measured error distribution into a timing box.

## Model and inventory

Use only the nominal [S2634G geometry and rate](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays),
Ying-Tsong Lin, WHOI, BOEM and NOAA NCEI (2023), and the
[S5048A synthetic inputs](../../SOURCES.md#s5048a) by @eugeneasib.
Receiver coordinates along a straight axis are 0, 25, 75 and 100 m
relative to the first. Assume four working synchronized channels,
9,766 samples/s, homogeneous water at 1,500 m/s, one point pulse on a
direct path, no motion, drift, filtering delays, missed onsets or echoes.
[Known faults](../../tools/known-faults.csv) exclude application to the
damaged 2018 Slope channel at 250 m. No coordinates from the swapped
latitude/longitude fields are used.

At the last mark only, take angle α in [0°,180°] from the **negative**
axis at receiver zero. Range R is to that receiver. Use travel distances
in samples with L = 9766/15 for the aperture, x = 0,L/4,3L/4,L. Put
c = cos α. Arrival at x is

    λ + sqrt(R² + 2Rx c + x²) − R.

Subtract the first integer mark from all four, giving m = (0,k,j,n).
True arrivals are within independent closed ±w boxes in samples, with
unknown λ in [−w,w]. Primary w = 1/2. Stress w = 3/5 permits another
±0.1 sample of channel error. No random error law. Global time shifts
cancel. The proposed side is the sign of c, relative to the first
receiver. Any interval touching zero abstains. Rotation around the line
remains unrestricted. There is no behavioral forecast, listener,
identified emitter, coverage inference or held-out group. No recording,
date, deployment, learned parameter or reservation enters.

## Frozen denominator and contrast

Repeat [T-5048's grid](../two-inner-arrivals/plan.md) for each w.
For every integer n from −652 to 652 take k and j from −515 to 515.
Keep a mark at a = 1/4 or 3/4 if its w-box intersects the marginal
range of that arrival. Start endpoint times u,v at −w,n−w and raise
the earlier as little as needed for |v−u| ≤ L. The minimum at 10L is

    u + sqrt((1−a)R² + a(R+v−u)² − a(1−a)L²) − R.

For the supremum start at w,n+w and lower the later as little as needed
to satisfy the same bound. Use u+a(v−u), attained only if |v−u|=L.
Take the Cartesian product. Filter by existence of one common source at
a **finite** R ≥ 10L with each timing error strictly smaller than w.
Retain equality-only cases separately. Reproduce the earlier 19,859
closed and 19,847 strict cases at w=1/2, including the twelve exclusions
from common rounding, and 24,945 at w=3/5. Stop on disagreement.

For each strict case, report the smallest **closed envelope** of all
angles consistent with the closed boxes. Include limiting directions at
infinite range only as limits of finite fits. This is conservative for
any single rounding convention. Compare these readings on the same marks.

* All four channels, R ≥ 10L (1 km). Primary prediction is at least
  90% of these triples with width at most 1° and at least ten percentage
  points more than the endpoint-only fraction. Both targets must hold.
  These are engineering targets for reducing a set of possible angles,
  chosen before scoring. A one-degree full span corresponds to about
  17.45 m across a circle of radius 1 km.
* Only the two endpoints, same R ≥ 10L and timing bounds. Also remove
  only the 75 m channel. Do not deduplicate when fewer channels are
  used. Each comparator gets exactly the original four-mark cases.
* R known exactly at 10L. Count infeasible triples separately. Compare
  the two- and four-channel envelopes and the free-range four-channel
  width on this common subset. Repeat the fixed-range counts at 20L
  and 100L. No assuming a distant plane wave for the primary test.
* Repeat the four-channel comparison at w = 3/5 on the original strict
  triples, then on its own strict grid. Report sign decisions, crossings
  of 90°, unbounded ranges and failures. Give results for each sign of
  n including zero, and remove each sign group in turn. No probabilistic
  intervals or interpretation of grid fractions as field frequencies.

## Computation and checks

Use exact rational elimination to project admissible emission times
and squared ranges. At each limiting range intersect **all** pairwise
delay constraints m[j]−m[i]±2w. Each delay increases with c and
decreases with R, so use the smallest feasible range for minimum c
and the largest for maximum c. Prove these steps, including the
common-phase requirement. Bracket cosines by rational square roots
within 10⁻¹⁸. Use degrees for display. Resolve 1° by comparing the
cosine of the span to cos(π/180) with outward bounds. An unresolved
comparison counts as a miss, including for the gain lower bound where
an unresolved baseline counts as a potential hit. Report such cases.

Check the published tuple (0,163,488,651) also with R=10L and λ=0.1
fixed. List all twelve equality-only marks and their exact ranges and
angles. Separately shift the 75 m mark by −1 and +1 sample on every
primary strict triple. Recompute closed feasibility, retaining the
original denominator and both shifts separately. A surviving shift
shows possible misassignment. It gives no false-alarm probability.

Replay the 8,040 constructions of T-5048 at R/L = 10,11,20,100,
true endpoint difference iL/100 for integers −100…100, first arrival
t/10 for t=0…9, rounding half up before subtracting the first mark.
Any exclusion of the true angle or range fails the method. Check
extreme ranges independently by reversing the elimination and
reconstruct finite directions from original travel times. Include
agreement and disagreement examples for endpoint and full constraints.
Keep the twelve previously reviewed cases separate from new results.

From repository root use Python 3.12 standard library only.

```sh
python3 -IB experiments/two-inner-arrivals/exact.py
python3 -IB experiments/location-bounds/run.py
python3 -IB experiments/location-bounds/verify.py
```

Codex will implement the calculation and checks. No independent field
claim could follow. The next test requires known positions, intact
calibrated receivers and independent direct-path assignments.
