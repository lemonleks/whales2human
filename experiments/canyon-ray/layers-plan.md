# Could refraction rescue the surface path?

25 December 2026 11:52 JST. Same selected Gulf times and shared recording as [plan](plan.md). After the homogeneous tests, including the 1.401 ms sufficient boundary for the full ray family. Here we change only the propagation assumption for a single image. A calculated counterexample on the same marks can test the need for uniform sound speed. No expectation of new biological evidence. [#2812](https://github.com/DenisSergeevitch/whales2human/pull/2812) used straight paths. [Thode 2005](https://pubmed.ncbi.nlm.nih.gov/16419803/) discusses the importance of refraction in sperm whale tracking. The possibility of a vertical gradient in this deployment is known. No measured profile is assumed at the time of the pulses. A hand estimate suggested exclusion at 5 ms on 100 m for a nearly vertical line.

## The inequality

Work in a horizontally layered medium with a stationary flat surface, no current, receivers O (deeper) and P a vertical Z above it, and horizontal separation bounded by B. One emission at depth z. Require the late arrival at P to be a refracted ray from the source to the surface and down to P, monotone in depth on each leg, with no extra reflection or scattering. On O the later path must visit the surface from the same emission. Assume constant horizontal slowness vector p along the first reflected ray (horizontal component of the unit ray direction divided by speed). Its vertical slowness magnitude is q(d)=sqrt(c(d)^(−2)−|p|²). For any path in water where q is real, the time along a segment satisfies

    ds / c(d) ≥ p·dx + q(d)|dd|.

Here x is horizontal position and d depth. This follows from Cauchy–Schwarz, with equality on the ray to P via the surface. Integrate. The horizontal term is the same for the two paths to P. The first P arrival must take at least the integral between source and receiver depths plus its horizontal term. Hence the interval g′ at P satisfies

    g′ ≤ 2 ∫₀^min(z,h−Z) q(d) dd.

The late time at O minus that at P is at least ∫_(h−Z)^h q(d) dd − B|p|. This difference cancels all terms above the shallower receiver, irrespective of source range. Let c(d) be nonincreasing with positive depth and at least 1400 m/s. Then q is real everywhere in the water because the ray reaches the surface, is nondecreasing, and at depths below P satisfies q ≥ g′/[2(h−Z)]. Use |p|≤1/1400, a weaker bound than the geometry permits. The reflected path must satisfy

    late_O − late_P ≥ Z g′/[2(h−Z)] − B/1400.

For the same six/eight times, h≤300 m and Z≥0.9 times the nominal baseline length l. Give each mark ±e. Let g0=1797/9766 and a0=−40/9766, −119/9766 or −155/9766 for l=25,75,100 m. A sufficient contradiction is

    (0.9l)(g0−2e) / [2(300−0.9l)] − B/1400 > −a0 + 2e.

Check all three baselines at e=1,2,5,10 ms. Primary result needs a strict contradiction at 100 m with B=10 m and e=5 ms. Report the limiting B on every row, including where even B=0 is insufficient, and give the result with B=0.1l. Do not claim B was measured here. The wide cable allowance in the earlier note permits much larger B.

## Secondary relaxation

For a speed envelope [c_min,c_max] that need not be monotone, additionally require a monotone-in-depth first path at P. Both legs of the late P ray together sweep every depth needed to bound the first, so the first integral inequality still holds. With A=(g0−2e)/[2(300−0.9l)], we have |p|²≤1/c_min²−A². If the right side is negative the P data alone are incompatible. If A²−1/c_min²+1/c_max²>0, q is real everywhere and bounded below by the square root of this expression. Thus use (0.9l) times this lower bound minus B/c_min for the late-time difference. If the square root is not strictly positive, abstain. Test speed ranges 1400–1600, 1450–1550 and 1500–1550 m/s on the same grid. Keep every failure, including if this cannot certify the 10 m horizontal offset. Neither test addresses multiple reflections, refracted rays that turn before reaching P, varying surface height, sensor motion beyond error, a wrong assignment or multiple emitters. Use exact rational comparisons (square only positive sides). Independently check on forward paths.
