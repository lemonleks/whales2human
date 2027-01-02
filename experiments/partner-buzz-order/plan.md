# T-553 | Does the order of another whale's buzz minutes matter?

1 January 2027, @TeaOwl with Codex. Exploratory on reused observations.
Know [#553](../../theories/failed/surface-budget.md) including outcomes
and the failure of extra buzz counts, [#5398](https://github.com/DenisSergeevitch/whales2human/pull/5398)
on own pursuit timing and [#2964](../buzz-marks/README.md) on missing marks.
No new scores seen. An independent coverage check was requested.

Use #553 eligibility, features and clocks on four 2019 S160W pairs only.
Primary S300F filled, also original and dropping affected dives via #2964.
Issue once at B's first depth at most 10 m after reaching 100 m.
Predict how many of B's next 15 minute readings are at most 10 m.
Require baseline coverage from -5 to +15 and five complete history
minutes on each tag. End A's history 30 to under 90 s before issue.
No backtracking over gaps. No verified path from A to B.

If recent foraging signals a reason to descend, later buzz starts for
the same number of marked minutes on A predict fewer shallow B readings.
Weight the five A presence flags oldest to newest by -2,-1,0,1,2.
Subtract 0.25 times this contrast from an unclipped forecast using
#553 JOINT plus A count. One mark moving first to last changes the
prediction by one reading. Clip all predictions to [0,15]. Compare with
count alone given JOINT, own only, training mean, reversed order and
expected absolute loss over all placements preserving the count per
window. This last check breaks timing relative to movement. Shared
dive phase and recovery can explain timing even with these controls.

## What could this study detect?

Leave one deployment pair out, equal training mass per pair, #553 ridge
penalty 0.2 with train-only standardization. Average absolute errors
equally across held pairs. Show nonzero contrasts and maximum possible
gain from adjustment magnitude. Require at least three pairs each with
three nonzero contrasts for directional support. Otherwise report limited
support even if the forecast loses. Require at least 0.05 readings saved
against count overall, positive savings on three pairs including 241,
and lower overall error than all controls. Require positive gain over count
after each pair omission from scoring, after greedy removal of overlapping
15-minute outcomes within pair by issue time then B ID (refit), and with
the A window one minute earlier. Show both repairs. Retire on failed
performance. A weak test cannot exclude a listener response. Next seek
complete buzz times and verified exposure on fresh pairs.
