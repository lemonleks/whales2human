# Does repeated slow clicking predict matching vertical motion?

@TeaOwl with Codex, exploratory, 2026-12-31. We have seen the outcomes
and errors in [#3668](../../theories/failed/slow-level.md). On those same
Norwegian S2648R deployment groups a move toward zero lost accuracy, but
a move toward the other animal could instead accelerate B or reverse its
direction. [#518](../../theories/failed/buzz-velocity.md) tested feeding
buzzes. Here compare repeated SC starts with a single SC, without ever
coding an unmarked minute as silent.

Use #3668 model.read and sample unchanged, including all coverage and
spacing checks. At a B minute depth t, count A slow marks in [t-62,t-2)
seconds. Two or more trigger. Use the four groups with both classes and
an eligible two-minute lead comparison, keeping all tags, midnight
crossings and both directions together. No fitting. A is the tag with
the marks, B another wearer. Arrival, attribution and hearing are
uncertain. A common dive stage could produce alignment before the cue.

Predict signed depth change in metres over the next minute. Start with
B's last change (the strongest primary comparator in #3668). Move it
one quarter toward A's last completed one-minute change strictly before
t. Also compare to the parent 15-neighbor prediction using both movement
histories and B activity, excluding the whole deployment group. Report
absolute error within group then average groups equally. List individual
errors. Show every group deletion. As an optimistic bound minimize the
same error over all common weights from zero to one using residual roots.
This hindsight calculation cannot choose a replacement forecast.

## What could this study detect?

Require 1 m mean saving as in #3668 over both baselines and improvement
over persistence in at least three groups. Require positive saving over
persistence after every group deletion and greater saving than applying
the same move to singles or two minutes earlier for the repeat cases
(on common support). Also break alignment by cycling A changes one
repeat forward in time within each ordered pair, wrapping at the end.
Require beating that gain too. Report how many rotations are singletons.
Failure retires this forecast. Fewer than four qualifying groups is
inconclusive. Four reused groups allow only 1/16 even for unanimous
independent fair signs, or 1/8 without one. We cannot infer absence
of a behavioral effect. Score only this retrospective forecast.

Replay with Python, NumPy and SciPy and the #3668 hash-checked
[S2648R v1](../../SOURCES.md#s2648r-norwegian-sound-intervals) file.
Run python -I experiments/slow-match/match.py FILE. Check eligibility
and fixed scores by separate arithmetic on the source tables.
