# Does the excess survive matching the actual preceding beat pattern?

@TeaOwl with Codex, 31 December 2026. Exploratory. Same seven Norwegian
groups as [#3652](../../theories/current/slow-depth-controls.md).
I know its 15 s outcomes, [#5387's](https://github.com/DenisSergeevitch/whales2human/pull/5387)
15 usable pairs and the [delay critique](https://github.com/DenisSergeevitch/whales2human/pull/5387#issuecomment-8260760856).
A regular train may already be slowing or changing before the other
tag's slow mark. If the mark still predicts an end, the excess should
survive choosing earlier controls by B's own recent rhythm. This tests
the annotated end, distinct from #5387's next two detections.

Use the first untied A slow mark in each B run qualifying in #3652
(after >60 s without a listed A slow mark, B regular for at least
15 s). At that mark predict B's recorded run ends within 15 s.
Keep #3652's earlier controls, same B run age, both prior movements
matched and neither tag listing a nearby slow mark. Use each control
once. These are retrospective comparisons. No new split, fitting,
reserved examples or independent replication. Keep simultaneous tags,
list and interval views together by deployment group.

At both times use the last six distinct B detections strictly before
issue, in this run, five gaps in [0.3,2] s and elapsed since last at
most their median. No future detection required. Rank edges by the
sum of absolute differences in the five ordered gaps and elapsed
since last, integer microseconds. Keep maximum size then minimize
total difference per group. Report all excesses at that minimum,
unrestricted and the least extra cost permitting a tie or loss.
Count a win only for at least one extra ending at every minimum,
pooled and after omitting each supported group or 199c run 153.
Require 12 pairs across three groups pooled, else inconclusive.
Report gap-only, elapsed-only and five seconds earlier histories
(same issues and outcomes), plus shifting A +/-500 ms and moving
control times too on fixed edges, dropping issues outside runs and
recomputing endings. Report the lost links. No threshold tuning.

## What could this study detect?

One pair can flip a sign. Even three independent fair signs give
one-sided 1/8 at best. This challenges a finite comparison only.
Check feasibility with agreeing and differing synthetic controls.
Check all optima by separate assignment and history calculations,
including invariance to suffix and a mark exactly at cutoff.

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1
and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
f35af43. [Known faults](../../tools/known-faults.md) limit the test.
Use full tag IDs via #3655's tag map, elapsed clocks and median origins,
no attachment, compass, buzz or session inference. Exclude 243a.
Lists can end early, omit clicks or share detections. Compare within
tag only, never infer silence or assign emitters. No synchronized
direct arrivals, bearings or echo checks. Sonar and shared dive stage
remain alternatives. The regular run may include another animal.
Run python -I experiments/pace-controls/pace.py clall.txt experiment_clean.RData.
