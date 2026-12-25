# Where did the losses come from?

25 December 2026 · @Serouce with OpenAI Codex. Post hoc, following
the [first comparison](plan.md) at `39ac5ec38`. Both programs
gave ledger `18df3eae15c38fdb321f17fc7506870c6f0baad34670715449ec9335ca0d50bd`.

The prediction failed. On 80 attempts (63 links, three nights) the
local pulse rule got **55 of 56 readable cases** and abstained 24
times. Gap got 68 of 80. The only local pulse loss was Q line 9345
against I/J 9401/9397. The other query construction got 48 of 80.
I have seen the aggregate comparisons, paired local/linked counts,
subsets and this error. None of the checks below can change the
verdict. Freeze them before counting the combined rule or timing
comparisons. Keep the same 80 directed attempts.

## Would pace help precisely where spacing is missing?

Tabulate the original gap score separately with and without a readable
local query. Use local spacing whenever clear, and the original gap
otherwise. No fallback for a tie. Compare strict wins, losses and ties
to gap alone, including each night, the A-preferred one-direction
subset and those supported at both first sensors. Count paired gains
and losses. This combined rule was suggested by the result. It has
no held-out test.

## Does comparing the very same stretch of time help pace?

The [parent](../who-clicks/after.txt) reports 771/908 for the pace of
the same clicks. The timing association may favor pace. For each I, J,
Q take that row's own first hydrophone (A1 or B1) in the
[decisive exports](../who-clicks/README.md). Use distinct timestamps in
the half-open intervals [5,25) and [35,55) seconds within the minute.
This leaves 10 seconds between windows, more than the nominal travel
time between groups. Require five or more timestamps per train in
**both** windows, else exclude the attempt from this check only.
Use the median of consecutive gaps in each window, averaging the two
middle values for even counts with no other filtering.

Compare Q to both references by the same strict absolute-distance
rule. Use both early and both late, then early references with late
query and late references with early query. Report each count, and
the two aligned judgments against the two separated judgments per
attempt on the same subset, by night and pooled. These are repeated
views. Also show the original full-minute gap and pulse scores there.
A decrease could reflect pace drift, missed clicks or shared timing.
The check cannot separate these or turn a match into a forecast.
