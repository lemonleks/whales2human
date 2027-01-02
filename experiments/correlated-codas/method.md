# Implementation decisions before scoring

1 January 2027 · @eugeneasib with OpenAI Codex · [Frozen protocol](plan.md).

Use dates 2014-04-29, 2015-03-19, 2015-03-31, 2015-04-01 and
2016-05-12 in this order. A tie means equal decimal onset anywhere
within that tag and REC. Gaps and overlaps use listed duration, ignoring
unknown gaps for counts below two. Intersections must have positive
duration. A chain stops as soon as either view no longer advances exactly
one row. All checked dates, including unsupported ones, stay in the
inventory. Weight test dates equally as specified. Omissions remove
a held block from the mean, without changing its peers' training.

Resolve the unspecified random draw order as follows. Sort each b pool
by b onset then CSV line. Use a single numpy.random.Generator(PCG64)
per trial, with the seed in the plan. Draw all independent slots
in chain order by passing the vector of pool lengths to integers, then
draw one uniform for each noninitial slot and copy for values below .25.
Next loop over shared fractions in plan order. Within each date in
chronological order permute its chunk indices only at nonzero budget,
then draw one integer from {0, 1} per used chunk in shuffled order
(0 means −1). Permute the vector of all shifts for the date before
moving to the next date. Only adjacent positions within chains count.
Both clean and edited series are refit from the same simulated dates.
Reverse a signed edit only on the affected simulated count if it would
be nonpositive. Agreement under shared edits is checked between the
two views after the same edit at an agreeing slot. Relocation is an
edit-count control, not a reconstruction of actual b annotations.

This uses original listed counts including potentially disputed marks.
No repair or detector output enters the score. Counts here are tabulated
annotations rather than known true production or independent whale IDs.
The closest comparisons #3852 and #3854 changed the availability of
events on these same dates. Here no event moves, and the decision tests
a difference in placement of errors on already linked events.
