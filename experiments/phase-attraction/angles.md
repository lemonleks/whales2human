# Can any preferred phase make the planted change visible?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Additional sensitivity check after seeing the [primary results](plan.md).
At 1,048 marks M raised error by 0.093%. On 292 disjoint windows
the eight planted phase changes all missed the 2% gain. On ideal
waves they all gave at least 88%. An isolated second harmonic
needed magnitude .252286 even at its best angle. The attraction
model has second harmonic magnitude at most .25 in units of X
under uniform initial phases. These observations leave a gap.
The model also changes other terms, the measured phases need
not be uniform and our four preferred phases could miss a peak.
The following search has yet to be run. Keep the initial verdict.

Hold the 292 cases fixed. For the **full** change from continuation
on real backgrounds use the exact scaled target verified by the
pitch refits. Refit H and M on every change. Can any preferred
phase reach 2% gain at d=.5, at d=.8, or anywhere in 0≤d<1?

Seek an explicit witness reaching 2%, or an upper bound below 2%,
on each domain. Also bracket the largest gain to within 0.05
percentage points. Treat d=1 as a limiting boundary only. Use the
following argument so a failed search on a grid alone cannot
establish a negative answer.

- Write d=sin α, 0≤α≤π/2. Verify that within a rectangle with
  half widths a and p in α and φ, each scaled outcome changes
  from its centre value by at most q times √2 a + q times p,
  where q=A/(1+A). Check the endpoints by continuity.
- At a candidate gain g express loss(M) − (1−g) loss(H) as a
  Hermitian quadratic form on the vector of scaled outcomes.
  The held-out residuals are linear maps even when training
  values change. Bound the cross term and remaining quadratic
  term using the outcome bounds, and require loss(H)>0 throughout.
- Bisect rectangles that still could beat the best witness by
  the target tolerance or change the 2% decision. Start with
  φ in [0,2π]. Use a numerical cushion of 1e−9 on contrast and
  H lower bounds. Stop after at most 1,000,000 tested rectangles
  per domain. If still undecided, report that limit. This is
  a deterministic check in floating point, without an interval
  guarantee on machine rounding. Verify witness scores by direct
  pitch changes and refitting to 1e−9.

Even complete failure concerns only the 2% margin with this
attenuation, estimator, support and amplitude scaling. Neither
the movement model nor any behavioural rate would be ruled out.
