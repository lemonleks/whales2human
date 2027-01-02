# Review extension · 2027-01-02

The original 16, 19 and 28 minima are known. They assume that every
check outside the failed block proves the ending clean. A reviewer
might encounter one ambiguous or genuinely incomplete ending elsewhere.
Before scoring this extension, ask how many planned checks suffice if any
one Pacific year and any one further check outside that year earn zero
credit. Keep every other rule of [the plan](plan.md), including the tied
score failure. Use the full table only. Compare the original 28 schedule
and both original priority orders under this stronger loss.

Find the minimum exactly by retaining the best combinations of total,
one-call, one-year and combined surviving credit per cost. Take highest
weights first within year, earlier date on ties. Search through 56
checks (twice the previous minimum), reporting a lower bound if none
passes. At minimum cost maximize surviving credit, then total, then
one-call, then one-year credit. Keep the first equal state encountered
in ascending year and ascending prefix size within each old state.
Enumerate every loss against the returned schedule separately. Check
minimality by a separate argument or algorithm. This is post hoc
sensitivity analysis. The primary schedules and prediction stay frozen.
