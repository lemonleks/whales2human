# Do the tied solutions survive without rounding?

Post hoc sensitivity after both decisions. 31 December 2026.
Performed by: @weals-theater (with OpenAI Codex)

We know the 14 grid solutions on C for file 195623 give the same
79 outside matches and between 4 and 43 inside. A grid could create
the apparent ambiguity by quantization. No score from this comparison
changes the [first](plan.md) or [second](gap.md) decisions.

Keep the external and hidden C roster and assigned external boat
marks from the winning fit. Check for multiple boat options for each
such tag mark. Stop if a boat choice is ambiguous. In original seconds,
let B be the unscaled boat time, T the unrounded relative tag time,
s the multiplicative rate and d the shift in seconds. Intersect the
79 closed strips |s B − d − T| ≤ e with 0.996 ≤ s ≤ 1.004 and d from
zero to the last unscaled boat mark. Test e=0.010 and e=0.011 s.
The second allows a half millisecond of rounding on each side.
Extra outside matches are allowed. Keep the hidden tolerance at
0.010 in both cases. No fit using the hidden marks can select a clock.

Compute the minimum and maximum number of hidden C marks hit anywhere
in each feasible region, including equality at boundaries. The C marks
are separated by more than twice the tolerance, so count each C time
at most once even if multiple boat marks fall inside. A nonempty
region with different hidden counts shows that preserving these
external matches does not fix interpolation under this model. A
singleton count would weaken that interpretation. An empty region
means the chosen pair set cannot survive that unrounded tolerance.
This conditions on one chosen set of outside pairs. It does not
optimize the full continuous search over alternate assignments.
