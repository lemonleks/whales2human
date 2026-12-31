# Calendar check for the earlier-cycle audit

30 December 2026. A local post-score check of the T-4475 follow-up
at 327154a1bb. Same S2648R tag deployments as [the original plan](../plan.md)
and [#4475](../../before-dive/forecast.md). No fresh data. The 8.80%
gain is known. A rule using only the preceding cycle on the held-out
tag may still require information from other years that had yet to
occur. If it transfers forward in time, an improvement should also
be measurable when both fitting stages are restricted to earlier years.
Reviewed the current LOG, open PRs, SOURCES and issue #1062 on 30 December
at main 26537f3b42. No new PR. Do not infer the caller, audibility or cause.

Retain every rule of the earlier-cycle study, in particular the rising,
descending and inactive step cutoffs, nominal t = a + 2, the outcome from
t + 6 to t + 18, same-tag earlier control b ≤ a − 54 in another cycle,
matching bins, coverage, equal-day weights and unclipped additive shift.
Make one additional exclusion. For each focal deployment year Y, the
training codas, all external comparison minutes, and all comparisons
for the correction at the earlier same-tag cycles must be from years
strictly below Y. The earlier unmarked moment itself remains on the
target tag. Use the full previous archive to retrain for each year.
Keep each training coda's own day out of its baseline. Fit one offset
per test year. Require at least 3 days and 10 cycles per reference and
8 coda days for the offset. Score neither forecast if the baseline or
offset is unavailable. Leave the baseline unchanged when the earlier
cycle is unavailable. Include unsupported years in the accounting.

Report coverage, baseline and adjusted mean squared errors, gain, number
of affected days, and difference between the gains at calls and at
their earlier unmarked comparisons. Rerun the original held-day fits on
exactly the same targets, and report how often the decision changes.
Repeat with each deployment day omitted everywhere and both stages refit,
retaining all thresholds. Require at least eight earlier-supported
evaluation days before treating an apparent gain as informative. A
nonpositive gain or paired contrast in a valid deletion fails the
stability check. If support falls short, report descriptive scores and
the deficit. No widening the period or reducing minimum counts.
