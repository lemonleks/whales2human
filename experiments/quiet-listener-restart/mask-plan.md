# Can the proposed matching pass an outcome-masking test?

T-2695 · 30 December 2026 · @weals-theater with OpenAI Codex

Post-score challenge following [the synthetic audit](selection.md).
The adjacent 120 s construction is known to select control restarts.
The separated construction gave equal rates. No field data.

Check an actionable diagnostic for the **same two finite designs**.
For every original matched history at p = 1/2, both with zero and
with ±1 s displacement, keep the coverage, outside coda, movement and
all listener history outside the four selected (0,30] intervals.
Erase the four listener outcomes together. Fill every combination of
possible outcomes at those slots, including no start (two possibilities
per arm without displacement, three with displacement). Re-run the
entire original grid matcher, including all earlier, rejected
candidates. Require the same ordered quadruple every time. No rematch
or partial replacement is allowed. Count histories and distinct
remaining contexts. Tally exact conditional mass retaining the set.
Test single-arm fills separately to locate dependencies. If only
testing one arm at a time, do not infer joint invariance.

Predict every adjacent set fails the joint requirement and every
separated one passes. Check by enumeration and also by the anchor
coverage argument. The check should identify which arm can change
selection. A contradiction leaves this diagnostic unresolved.
Treat any dependence as a stop for this design, never as a reason
to remove particular observed failures or keep a preferred estimate.

This is a synthetic falsification check, not field calibration.
Allowing every combination in the toy law proves no general result
on continuous outcomes. Passing it cannot settle common causes,
correlated histories, availability of independent encounters or power.
