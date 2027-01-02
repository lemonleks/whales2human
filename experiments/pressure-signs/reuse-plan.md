# Why did 13 return comparisons change?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Written after the [first diagnosis](result.txt). One interval on
119b accounts for both sign changes. With padding, 13 candidate
vectors in 13 of its 14 races changed. Excluding all 13 races left
just one on that date. No counts of distinct contributing waits,
target status or scores after removing whole waits have been seen.

## Check a specific path through the model

In the [T-760 design](../hydrotime-plan.md) the same long wait
can supply alternatives at many shorter elapsed times. Do at most
two distinct waits account for all 13 changes? Map each altered
candidate to the ending line of its wait (the line of the next
start). Count distinct waits and how many times they served as the
actual target versus as alternatives. Repeat with only the two
flagged samples repaired and no padding. No line identifiers need
to be distributed.

As a sensitivity check, remove all such **whole waits** identified
by the padded repair. In every original race remove these candidates.
Drop the race if it lost its true target or has no surviving
alternative. Retain all other original choices and their histories
with no new alternatives. Refit as in the [original diagnostic
plan](plan.md). Confirm that raw and repaired predictors now agree.
Compare support, H1 and the three other conditional gains. Also
give all four gains on the original, repaired and race-excluded
panels, and H3 slopes on these versions. Equal-date averaging can
give a single remaining race the weight of a whole date. Show
H1 with the whole 119b date removed both from fitting and evaluation.

This is a post-score influence check. It cannot replace either
primary prediction or establish independence of waits.
