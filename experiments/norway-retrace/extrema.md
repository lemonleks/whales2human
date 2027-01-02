# How much of the reversal depends on minute sampling?

The [original estimate](../../theories/current/norway-retrace.md)
used minute starts. Requiring travel through each minute's recorded
extremes preserves the two signs **if each route is as short as
possible**. The summaries alone leave the order of extrema open.
Changing that order can reverse either sign in this model.

This [additional plan](extrema-plan.md) followed [@abarsegov's
199c check](https://github.com/DenisSergeevitch/whales2human/pull/5443#issuecomment-8267220899).
That analysis suggests a nonlinear scale difference could account
for much of the disagreement in listed and minute depths. The original
depth screen measures agreement on the published scales. It cannot
diagnose a clock error. We kept the clocks and the same 30 comparisons,
using only S2648R for travel.

| Next minus current contrast, m | Pairs | Minute starts | Shortest paths | Range over orders |
|---|---:|---:|---:|---:|
| Equal groups | 30 | +7.673 | +9.596 | -91.734 to +116.045 |
| Before first flag | 27 | -2.922 | -1.697 | -86.759 to +80.060 |
| 199c rows 304 and 307 alone | 1 | +118.379 | +128.301 | -180.934 to +521.300 |
| Without this comparison | 29 | -2.192 | -1.008 | -82.450 to +78.883 |

All required minutes passed the endpoint checks. Removing a whole
group gives shortest-path scores from -1.697 to +13.521 m. These are
sensitivity checks on one reused sample. The original support gate
still fails. No new evidence of a response.

## Derivation

For first and last depths x and y, range R = maximum minus minimum,
the two routes visiting both extrema in opposite orders have lengths
2R minus or plus |y-x|. Add the bridge from y to the next first
depth. Use straight legs, allowing revisits when an endpoint is itself
an extreme. Shorter travel cannot visit both extrema. Sum three
minutes and subtract the absolute endpoint change, then halve to get
retracing. A lower bound for a period need not bound a difference.

For each tag and minute, first sum its signed coefficients over
**all** uses. A longer route adds twice |y-x| times this coefficient
to the score. Choosing longer routes only for negative coefficients
minimizes the score, and only for positive coefficients maximizes it.
This preserves the duplicate weight on the shared reversal and cancels
opposing uses. The table gives attainable endpoints under these rules,
not a claim that every intermediate value occurs. No extra travel
is needed to change either sign. In the output positive_mass is the
sum of positive coefficients, and erase_m is the additional allowance
per minute needed to reach zero after the adverse order choice.

## Restricting the alternatives

After seeing the wide ranges we allowed a longer route only if
neither endpoint equals an extreme and travel including the bridge
stays within the largest shortest travel already required in that
panel (106.621 m per minute). In the full contrast 119 of 179 distinct
minutes qualify. The range is -41.793 to +50.560 m. From the shortest
assignment, switching two minutes suffices to lose the positive sign.
Before the flag, 107 of 158 qualify, the range is -53.411 to +36.413 m
and one switch suffices. Sorting the adverse contributions largest
first gives the minimum number of switches.

This cap describes total travel. It imposes no instantaneous speed,
sample timing or mean-depth constraint. These possible routes may
conflict with higher-rate observations. They show what the four depth
summaries leave unresolved. Recovering actual travel needs those
higher-rate measurements.

## Replay

Use the [same inputs and credits](README.md#inputs-and-replay),
adding depth_last, depth_min and depth_max from the same S2648R
minute rows. No new source, calibration or rematching.

~~~
python -IB experiments/norway-retrace/extrema.py clall.txt experiment_clean.RData
~~~

Expect [extrema.txt](extrema.txt). A separate Codex instance
reconstructed the matches and confirmed the shortest scores, group
omissions and unrestricted order bounds. The restricted check was
added afterwards.
