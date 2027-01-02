# T-2096 Is a one-call rotation a forecast from an earlier coda?

31 December 2026, @TeaOwl with Codex. Exploratory audit. I know
the earlier speed forecasts, individual nominal errors and clock
bounds. On 114 in [#5424](https://github.com/DenisSergeevitch/whales2human/pull/5424)
moving shortening labels forward one call beat the actual labels
at every clock. That rotation wraps the last call onto the first
and can jump across bouts. A delayed coordination signal should
survive using just a genuine preceding repeat and work on the
other dates. If equally good predictions use a future repeat,
shared movement or local label structure could explain it.

## Freeze before scoring

Use the two existing rosters as data, no code from open PRs.
[Camera roster](https://github.com/TeaOwl/whales2human/blob/efe3bc6b91a7234d53e4533c240a31af7516708e/experiments/speed-transfer/result.txt)
on 114 and 100 (106 has no coverage), and the [paired roster](https://github.com/TeaOwl/whales2human/blob/bc520b42e0dbeea0c8d7915a150e23213ea645d0/experiments/speed-mixture/result.txt)
on 078, 090 and 091 from [#2096](../paired-speed-change-plan.md).
Five scored dates previously studied. No training. Keep both
directions together within date. Use the same pins, pressure
windows, roles and screens as those studies, reconstruct the
paired predecessors, verify all nominal case errors and rotary
means. Distinguish camera-mapped ends from local nonwearer marks.
No evidence of a verified direct path, source identity or hearing.

At one second after the companion's marked or mapped coda end
floor to 10 Hz. Forecast its next five-second downward speed as
its current speed plus one quarter of its latest five-second
speed change. Speeds use trailing five-sample depth medians.
When triggered, substitute the average of the two speed changes
in that correction, taking caller speed through its marked end.
Shorter means a five-click span down over 4 ms from its latest
eligible predecessor within 60 seconds in the same direction.

Sort by issue within companion, ties by companion line for linked
calls and exact issue before rounding for mapped calls. The new
trigger uses the previous scored call's shorter flag only when
that call is exactly the predecessor used to classify the current
repeat. Otherwise keep own movement. Never wrap. Show how much
of the cyclic contrast comes from invalid transitions. Compare
current, cyclic and own on all cases. Expect the new trigger to
beat current and own on 114 over all clocks and on the remaining
dates averaged equally at nominal clocks, including each date
omission. Otherwise reject this transferable delay forecast.

## What could this study detect?

This tests a forecast versus rotations, not absence of response.
Average absolute errors within bursts of issues under five seconds
apart per companion, then date, then dates equally. Keep bursts
fixed in subsets. Recompute bursts across all camera offsets per
date as in #5424, covering exact boundaries and open intervals.
Also compare previous and next flags only on interiors with valid
links both ways at nominal timing. Next is a retrospective control.
Require earlier to beat later on average for a direction claim.
Print date support, omissions, individual costs, and one case per
burst. Verify by independent scalar accounting and synthetic
broken links. Seek new localized pairs with measured delays.

Run python -IB experiments/repeat-lag/score.py DATA S06_EXTRA PAIRED CAMERA.
## Clarification before calculating delayed scores

A separate Codex reader proposed two controls. Also compare with
current labels restricted to the same valid links, falling back to
own change elsewhere, so abstention cannot masquerade as delay.
Partition the cyclic gain by valid transitions, jumps and wraps.
Verify the previous pair by both CSV lines on paired dates.
Count informative interior rows where previous and next differ.
For the next-label control also report the subset with the next
end on the companion clock strictly after this issue. Keep the
original interior comparison. No scores were seen for these tests.
