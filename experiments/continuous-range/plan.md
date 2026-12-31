# Does one path through both calls force the whales closer?

T-297 · @ormeilu with OpenAI Codex · 27 December 2026 · exploratory plan

On the same dm091 encounter as [#3693](https://github.com/DenisSergeevitch/whales2human/pull/3693) and [#3715](https://github.com/DenisSergeevitch/whales2human/pull/3715), [@abarsegov's joined compass calculation](https://github.com/DenisSergeevitch/whales2human/pull/3715#issuecomment-8109282371) found no fit in block 1 and two already inward projections of b in block 7 at fixed courses and speeds, but **a decrease in actual slant range forced by all speed-bounded paths, with no fit moving only a horizontally**, would distinguish necessary joint movement from a caller closing on a passive companion.

We know those outcomes, [#3004](../recheck-reciprocal-range/README.md) and the [original range correction](../../theories/current/pair-range.md). We have not calculated these bounds. Change the question from projection on a fixed axis to separation of two moving tags. Relax compass travel to bounded horizontal speed, and require one affine relative clock per block, even through the gap. This is a measurement audit for the [listener question](../../theories/current/listener-summary.md).

## Fixed sample

Use the published [sets at 489cc7b](https://github.com/ormeilu/whales2human/blob/489cc7bed829233691b451d3b7e0de359390fca2/experiments/inward-heading/check.py) as locators. The only two blocks with two measured same-caller windows are below. Header is line 1 in [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. aab40e2, codas.csv. Lists give lines on sw091a, with b line equal to a plus the stated offset. A is credited tag a, B presumed listener b. Each list starts at its anchor and includes all published supported repeats within 20 s.

| Block | First | Second | Offset |
| --- | --- | --- | --- |
| 1 | 2609 2610 2611 2612 | 2616 2621 | 91 |
| 7 | 2687 2689 2691 2693 2695 | 2697 2699 | 70 |

No other lines qualify. Of nine anchors, 2629, 2664 and 2673 lack repeats and 2659 and 2665 lack a second measured anchor in their block. Inherit exclusive labels, overlap exclusion and pulse support from the [parent selection](https://github.com/ormeilu/whales2human/blob/489cc7bed829233691b451d3b7e0de359390fca2/experiments/inward-heading/plan.md), without reselecting. Check focal flags 1/0. Shared or masked clicks, missed direct paths, miscredit and changing reflection or source offsets could invalidate the model. [#747](../../theories/current/pair-voice.md) supports pulse differences here, not identity or hearing. No inference from gaps.

Use DSWP recordings of 1 April 2015 only, including [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 sw15_091aprh10.mat and sw15_091bprh10.mat. Verify all three [hashes](../inputs.sha256). S01 and all retaggings, files and windows share one spent date. No fitting across dates, holdout or reservation. No new independent distance record identified in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Forecast and clocks

At +2 s from each marked first arrival predict decreasing slant range over +2 to +7 s. Compare with the prior change −5 to 0 s, and measure first to last marked lag in each block as a longer control. Never use later repeats to issue the prediction. The anchors themselves are retrospective. At each mark and each endpoint use local TsTo plus the specified seconds on each tag. Take mean p over ten ticks ending at floor(10 times local seconds), inclusive. Assume zero extra filter delay, no inter-tag travel correction to sensor ticks. Require finite pressure across the span within one [stay](../nose-axis/stays.csv) per tag, from inclusive to exclusive, after initial second and without crossing [a's skip at 6432 s](../../theories/failed/next-click.md). No S429C or heading. Stop on any error.

In metres let z be absolute difference of those depths, h horizontal separation, R = hypot(h,z). Use elapsed seconds t on a throughout each block. Let y be 1500 times the change in (b minus a) arrival lag in seconds from the first mark. Under quasi-static direct propagation with fixed path bias, require at every mark

    |R − (R0 + y + c + d t)| ≤ E

where h0 = 10 m at the first anchor only, E = 1.5 m (1 ms per lag), c in [−E,E] absorbs first error, d in [−0.075,0.075] m/s (50 ppm). Use one c,d across all marks of both windows. These are assumptions from [#3715](https://github.com/DenisSergeevitch/whales2human/pull/3715), with a single rate instead of variable drift.

## Paths and bounds

Compare independent h ≥ 0 at each time with |Δh| ≤ V Δt continuously, V = 1 m/s (0.5 per tag). This condition suffices horizontally. Put the tags on a line at ±h/2 and interpolate h linearly between knots. For A alone use V = 0.5, b horizontally fixed and a at −h. Both retain observed depth, so only horizontal motion is assigned. No acceleration or compass constraint. Also check V = 0 (constant horizontal gap), V = 1 with h0 = 30 m, zero drift and doubled E separately.

Divide each clock parameter interval into 200 equal cells (one if fixed). For a continuous outer bound use cell centres with E enlarged by the sum of both half widths weighted by 1 and t, plus 1e−8 m. For witnesses use centres with E reduced by 1e−8 m. At each mark reject upper range below z, invert each range endpoint r to sqrt(max(r,z)² − z²), pin h0, and leave unmeasured knots free. Intersect each interval with all others extended by V times absolute time separation. Empty means incompatible for that cell. Otherwise the lower and upper envelopes are each feasible paths.

For each endpoint pair take extrema of final R minus initial R over these tightened intervals and the same speed constraint. To minimize choose the largest start x allowed for each end y, x = min(upper start, y + V Δt). Check end limits, the switch and y = V Δt times final z divided by (initial z minus final z) if denominator positive and inside. Reverse time and negate for maximum. Without speeds the unmeasured endpoints remain unbounded. Pool extrema over clocks. These marginal bounds use the entire block. To exhibit simultaneous opposite outcomes, pin all knots except both +7 endpoints at midpoints of tightened intervals for one witness clock. Try both lower and both upper reachable +7 values under these pins, verifying both paths. Report the clock maximizing the smallest of four signed margins. Failure to find such a pair does not rule it out.

## What could this study detect?

Count forced decreases among four windows. Require a witness and strictly negative outer upper bound (margin 1e−6 m), analogously for opening. Opposing witnesses disprove identification. Empty outer set contradicts assumptions, never a sign. Otherwise abstain. A listener lead needs both blocks compatible, more forced decreases after than before even dropping either block, and exclusion of A-only horizontal closure in the winning cases. One date gives best one-sided sign probability 1/2 and none without it. No test of absent response or progress claim. Independently check witness paths from source rows, pressure and lag residuals. Run python3 -I experiments/continuous-range/score.py DATA with NumPy and SciPy.
