# Can two explicit local configurations require different searches?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory follow-up to the [primary plan](plan.md) after the
first calculation. The pressure lower bound for window 9 was
145.881 ms, short of 200 ms. Five of 16 required windows and four
of 16 others cleared 200 ms. The three S429C marks selected by the
photo offset were each incompatible with a B-near source at the
fixed train offset, none under the wider central family. We also
know that 333 unique March train starts in 12 bins pass the
200 ms comparison, with some on either side of window 9.
No geometry below, pressure check on the matched trains or
affine feasible set was computed before writing this note.

## Local constructions

Keep the primary inputs, clock and error definitions. At C=3833.84 s,
q=1 with zero movement-clock displacement, take the original W
expanded by 2.1 s on each side, translated to B by subtracting C.
Require the same valid pressure support from floor to ceiling
indices. At each tag intersect the allowed depth intervals of all
these samples with [1 m, infinity). For this stress test start
with ±5 m total depth error. Repeat with the primary ±20 m envelope.
A larger error is an assumption about reported depth. No specific
hydrodynamic error is inferred at rest. An empty intersection
makes the constant-depth construction unavailable.

If both are nonempty take the nearest two constant depths, using
the smallest common value in an overlap. Hold each tag still over
the local time interval. Use straight paths at 1,500 m/s. Place
the source 20 m from its nearby tag along the segment toward the
other. Try horizontal tag separations D of 50 and 500 m with
exactly the same depths. At vertical difference Z the difference
in arrival times, remote minus local, is

    d = (sqrt(D² + Z²) − 40 m) / (1,500 m/s).

For each D require 0 < d ≤ 2 s. Specify an emission time putting
the A arrival at the right endpoint and the source near A. Repeat
at the left endpoint with the source near B. Verify all three
instants remain within recorded support. These are separate possible
events. Compare directly at 0.2 s by squaring positive distances.
Also ask if the result persists for independent ±1 ms uncertainty
at both arrivals, with d ≤ 0.198 s and d > 0.202 s for the two
examples. An example on each side of the same threshold at the
same allowed depths would prove nonidentification from those
pressures in this model. Otherwise report which part failed.
Apply first to window 9, then tabulate all 32. No feasibility
claim for a whole day, for animal anatomy, or for the joint
239-event reconstruction.

## What do the common trains actually constrain?

Use the 333 uniquely paired S429C trains in the central March
search, without changing eligibility. For each of their nine
paired marks t on A and x on B, retrieve local p over the mark
±0.001 s and 5 s clock allowance on its own tag. Use the
[primary](plan.md) validity, outward rounding and 20 m plus
motion guard. Compute the same lower bound L using those two
ranges. At C=3833.84, q=1 a near-A origin remains possible by
this necessary check if C+x−t+0.002 ≥ L. A near-B origin requires
C+x−t−0.002 ≤ −L. Count trains passing for all nine in one
direction, the other, either or neither. Report incomplete trains
separately. Do not assert a nearby emitter even with a pass.
A contradiction means the alignment, nearby source, path and
measurement assumptions cannot all hold for those marks.

As a separate check on locator robustness, keep **all** these
matched mark pairs and find every affine map C + q x satisfying
absolute residual ≤0.2 s to their recorded A times with C in
[3823,3839] and q within 50 ppm of one. Use the nominal recorded
times as in the primary timing screen. Check the constant map
first. Intersect closed linear half planes exactly and evaluate
the extremes of C + q x on their vertices. For the three B marks
selected earlier, apply the primary interval exclusions with
those extrema at x ±0.001 s and the central family's pressure
bound. Count how many remain compatible with each nearby source,
and whether the entire original photo projection of window 9
is disjoint from the unpadded projection under **every** such map.
If the feasible polygon is empty, abstain. A timing fit to the
observed pairs is a locator convention. It can contain propagation
differences, and imposes no measured bound on the hardware clock.
No individual S429C times or depth rows are to be published.
