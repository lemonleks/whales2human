# One map per encounter

T-4932 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[The preceding check](drift.md) found a permitted map missing
each individual S19A onset pair, and a single constant offset
recovering all of them on each date. Those outcomes are known.
How many pairs must remain within 200 ms **simultaneously** under
one map per date?

Keep the two [transfer datasets and rate rule](drift-plan.md)
unchanged. Score 29 April 2014 and 31 March 2015 separately.
Retain all unique pairs (71 and 173), all train strips at 200 ms,
the 50 ppm bound on changes in offset, and no constraint at zero.
Count exact equality as a hit. No new pairing or estimation of
the true clock. At each date report the minimum over single
admissible maps, whether a majority is guaranteed, and a witness
attaining that minimum. Check the maximum against the published
constant O. Stop if the strips are inconsistent.

For each pair consider two ways to miss, strictly early or strictly
late. Drop individually impossible misses. Connect conflicting
early and late choices, including opposite choices at one onset.
Give both a provable upper bound on simultaneous misses from
disjoint conflicts and a single feasible map achieving it.
Check on small enumerated cases. Interpret any mismatch as an
unresolved bound.

As a sensitivity check, rank distinct train anchors by how often
they attain a lower or upper offset bound at these coda queries.
Count all ties and break rank ties by earlier B time, then A time.
Allow independent changes of up to 1 ms per reading on both tags
for the first one, then the first two anchors. Keep pairing and
all coda queries fixed. Bound the result for every such change
by solving with the perturbed strips relaxed and tightened. If
the bounds differ, also check all endpoint choices and report
any unresolved range. This concerns timing conditional on the
retained pairs. It cannot establish common sources, continuous
recording, real clock errors or behavior.
