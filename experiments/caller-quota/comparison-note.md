# Compare like errors

T-5216 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory check added after the [first comparison](targets.txt).
Pooling caller labels gives a larger gain than the listed labels on
all six panels. That comparison changes the baseline too. Before
looking at the separate errors, report both absolute log errors
with and without the slope for both models. Use exactly the
[planned](plan.md) six test sets and averaging rules. Compare the
two errors **with** opening tempo directly. Keep both fits on all
the original training rows of each fold but pool across IDN within
type in the second model. Report date-level wins, losses and ties
for the listed labels. A positive gain over its own baseline need
not mean caller labels help.

Also separate the already known decrease from +.071019697 to
+.012208060 into two parts. Keep the original weight of every call,
one divided by ten times the target count on its date. Compare sums
of weighted contributions from the 391 common calls under both
assignments, and sums from the 75 lost versus 75 added. Refit on
all training rows of each assignment. The two changes must add up
to the total change. This describes one outcome-chosen example.
Switching eligibility also changes training information for other
dates, so the decomposition has no causal interpretation.
