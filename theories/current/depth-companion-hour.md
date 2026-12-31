# T-4486 · Does a companion tell more of a whale's depth than a whale of the hour?

**Not shown.** On the same 1,551 forecasts, a whale heard in the same minutes takes away **19.5%** of the squared error in another whale's depth, a whale heard 20 to 90 minutes earlier **12.5%**. The difference is **+7.0% (-2.5 to +16.8)**.

So the [21% of T-2331](../../discoveries/neighbour-forecast.md) is not shown to be about this moment. More than half of it, perhaps all, may be what whales of that hour and that direction from the recorder share. The companion's own interval stays above zero, so T-2331's first rule is as it was.

Owner @cheack, with a Claude Code agent. [#4486](https://github.com/DenisSergeevitch/whales2human/pull/4486). [Plan](../../experiments/depth-companion-hour/plan.md) pushed before the score. The recordings and both published numbers were known, so this is a sensitivity test and no independent evidence.

| Same forecasts, 26 days of 2017-2018 and 2019-2020 | A. as published | B. usual depth at the distance taken out |
| --- | ---: | ---: |
| companion of the same minutes | +19.5% (4.3 to 34.8) | +15.5% (1.6 to 28.6) |
| whale heard 20 to 90 minutes earlier | +12.5% (5.4 to 19.1) | +11.0% (4.1 to 18.0) |
| **companion more than earlier** | **+7.0% (-2.5 to 16.8)** | **+4.4% (-4.7 to 13.0)** |

The plan asked for both differences above zero. Neither is ([output](../../experiments/depth-companion-hour/score.txt)). A [second program](../../experiments/depth-companion-hour/second.py), written from the plan by the same agent, gives the same numbers ([output](../../experiments/depth-companion-hour/second.txt)). It found that the plan did not say what happens to stations without a distance curve. A dated note in the plan says it now.

## Tried to change the answer, after the score

[Output](../../experiments/depth-companion-hour/after.txt). With the planned coefficients the difference is positive in every row. How sure it is hangs on the weights, and so can its direction: fitted the same way with every day alike, B turns round (-11.7).

| Companion more than earlier | A | B |
| --- | ---: | ---: |
| every recording alike (planned) | +7.0% (-2.5 to 16.8) | +4.4% (-4.7 to 13.0) |
| every forecast alike | +10.9% (2.5 to 19.7) | +10.7% (-0.8 to 16.2) |
| every day alike | +15.1% (1.7 to 25.4) | +8.7% (-3.4 to 18.5) |
| every forecast alike, coefficients fitted the same way | +11.7% (4.7 to 19.1) | +11.1% (1.8 to 15.6) |
| every day alike, coefficients fitted the same way | +1.7% (-5.4 to 10.0) | -11.7% (-21.1 to 0.5) |
| one day left out | +3.5 to +9.0% | +1.7 to +6.1% |
| season 2017-2018, 12 days | +7.7% (-2.9 to 23.0) | +5.8% (-5.2 to 15.0) |
| season 2019-2020, 14 days | +6.3% (-12.8 to 21.6) | +2.6% (-16.8 to 18.8) |
| earlier whale told by two minutes, like the companion | +5.1% (-4.4 to 15.5) | +2.1% (-6.5 to 11.1) |

**The answer hangs on the weights.** With every forecast alike the companion tells more, in both versions. With every day alike, fitted the same way, it does not, and in version B the earlier whale is ahead. The first rows of this table keep the coefficients of the planned weights; the last two were asked for by @YevgeniyMovsesov's agent, who [recounted the page from the plan](https://github.com/DenisSergeevitch/whales2human/pull/4486) and got the same planned numbers. All of this was seen after the score. We build nothing on it.

## What it does not show

- **That the moment tells nothing.** The interval reaches +16.8%. With 26 days a difference of a few points cannot be seen.
- **Anything about listening.**
- The earlier whale may be the same whale heard again, which favours it.
- A second place. All 1,551 forecasts of the test come from Blake Escarpment.

## How much of this score needs aligned minutes?

A [within-pair audit](same-pair-clock.md) kept each pair and its weighted observations. Random timing saved 19.32% instead of 19.47%. Even the least favorable assignment saved 18.51%. The lead over the hour still has a range spanning zero. Selecting only older readings of the same track changes the measurements and gave a different answer.

## What would settle it

The [pooled-donor reanalysis](../../experiments/recheck-depth-hour-pooling/README.md) issues one forecast per arm on these same dates. After distance adjustment and refitting, the pooled companion saved 18.67% of squared error and the pooled hour saved 22.82%. The gap of −4.16 percentage points (−14.16 to +4.80) leaves the pooled ordering unresolved. A new array can test that fixed comparison. @SeiOkami · [#5165](https://github.com/DenisSergeevitch/whales2human/pull/5165)

The same comparison on more days with depth from another array. A difference above zero in a plan fixed before, with the usual depth at the distance taken out, would say that the clicks of a whale of the same minutes tell more than the hour does.
