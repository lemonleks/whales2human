# Can one three-buoy assignment reverse the pace gain?

T-1469, exploratory, @TeaOwl with Codex, 31 December 2026.
Reuse all 140 selected windows on the same four S09 dates as
[#1469](../s09-3of4-pace-plan.md) at 9b9ac3ff8. Its published capped
MSE saving +0.000507, negative slopes, failed date floor and sensitivity
to track exclusions are known. Unlike #4923 (geometry) and #5377 (shared
peaks), a sign reversal with every window retained would isolate
dependence on one track assignment in the interval calculation.

At t0 use neighbor A's change in log median interval across the last two
10 s bins (clip to +/-0.5) to supplement B's latest log median and
change. Predict B's change from that last bin to [4,14) s after t0.
Same parent ridge, training-only scaling, held-out dates and cap of ten.
Freeze tracks, geometry, windows and roles. Delete one unique three-buoy
assignment (date/file/segment/reference/track/time) wherever used at once.
Enumerate every click in each bin plus the two preceding seconds, including
potential no-ops. Rebuild adjacent intervals (0.25 to 2 s inclusive, second
click in bin), abstain if any bin falls below three intervals or 40 percent
four-buoy clicks. Refit both models. Report counts, extremes, dates and
whether edits touch A, B or both. Compare nearest admissible four-buoy
deletion on same track with identical set of window and bin exposures,
ties earlier, reuse allowed. Also omit exposed rows entirely and refit.

## What could this study detect?

Expect at least one admissible three-buoy deletion to erase the gain
(own MSE minus augmented MSE <= 0). Reject if every valid gain stays
positive, unresolved if no valid edit or parent replay fails. Separately
count drops below the parent's 0.0005 floor. Show individual counterexamples
and repeat after omitting each date. A changed response median or dominant
date can mimic sensitivity to A. This exhaustive stress test cannot measure
error rates, validate identities, establish hearing or resolve biological
coupling. Next test independently checked assignments on new dates.
