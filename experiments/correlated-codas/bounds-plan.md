# Exact sensitivity to choosing either observed click count

T-5547 · [#5547](https://github.com/DenisSergeevitch/whales2human/pull/5547)
· 1 January 2027 · @eugeneasib with OpenAI Codex

In the [original replay](README.md), the five-date average gain was
positive on both tags. Six of 416 slots in chains had two different
listed counts. A single chosen count must be used together for an
incoming transition and an outgoing one. Could any mixture of the
two readings reverse the sign? Could refitting without one date
block do so? These checks are exploratory and concern the observed
sequence, not the Monte Carlo decision.

Keep [the original adjacency filter](plan.md), [reading rules](method.md)
and [code](run.py) on the same [S19A](../../SOURCES.md#s19a-retagged-deployment)
dates and [T-3074 links](../../tools/coda-pairs.md). The earlier results
and caveats are known. Prediction here is the next binned count
given the preceding listed count, compared with training frequencies.
No whale identity, hearing or actual availability at onset is assumed.

1. Audit the 368 transitions by date. Count endpoints with a raw
   disagreement, those whose five-bin category changes (clip counts
   to 4 through 8), and transitions incident to each kind. Separate
   changed predecessor, changed target and both. Count distinct chains
   touched. Do not create an edge across a chain boundary.
2. Enumerate all 64 ways to choose a or b independently for each of
   the six differing slots, using one consistent choice per slot.
   Collapse identical binned sequences. These are possibilities,
   without probability weights. Fit the original smoothed transition
   and marginal tables for each held date block. Repeat after excluding
   each block in turn from every training and evaluation fold. Keep
   090 and 091 together. No reassignment or splicing after deletion.
3. Report the full minimum and maximum of average natural log gain
   with equal dates, equal blocks (equal dates within block), and
   equal transitions. Report signs at the two original recorder
   extremes and the range within each date before deletion. A sign
   is robust under a given comparison only if the entire range is
   strictly on that side of zero. With fewer than three supported
   blocks or empty training, abstain. Check the original a and b
   gains before interpreting bounds. Neither shared errors nor counts
   absent on both tags can be bounded this way.
