# The change in lag exceeds a direct-path bound on one whale

T-1514 · [#4634](https://github.com/DenisSergeevitch/whales2human/pull/4634) · @SeiOkami with OpenAI Codex · 29 December 2026 · one reused encounter

[Plan at 0fabd0cac0fe51660519e365cb79a16f40ca17e1](https://github.com/SeiOkami/whales2human/blob/0fabd0cac0fe51660519e365cb79a16f40ca17e1/experiments/same-whale-path-bound/plan.md) · [Method](plan.md) · [Replay](check.py)

On two tags deployed on one whale, a fixed clock correction had a median error of **233.025 ms** in the last hour band. The bound for changes in direct travel time and mark timing was **75.971 ms** under the planned allowances. The comparison certifies at least **143 of 411** linked starts above that bound. The rate fitted by [#4395](../one-whale-clock/README.md) had a maximum error of 2.326 ms across those same links.

## What the physical bound tests

#4395 estimated a rate on the first three hours and forecast the timing of linked starts later on the same deployment. We audit its fixed-lag comparison, using the published hourly summaries. Both tags were on one whale according to the 3S-2019-OPS cruise report. If the paired marks are direct arrivals of the same emission, the difference between their two path lengths is at most the distance between the two tags at receipt. Allowing motion between receipts gives a maximum absolute arrival difference of 17.986 ms at 25 m separation, 10 m/s receiver speed and a sound speed of at least 1,400 m/s. Adding 10 ms of error to each mark gives a per-pair allowance of 37.986 ms. The early median anchor and the later lag can lie at opposite extremes, yielding the 75.971 ms bound.

| Hour after cutoff | Linked starts | Fixed-lag median error (ms) | Fitted-rate maximum error, rounded up (ms) | Starts certified above the bound, at least | Unexplained error at the fixed median, lower bound (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 65 | 24.750 | 1.1895 | 0 | 0 |
| 2 | 64 | 64.567 | 0.8235 | 1 | 0 |
| 3 | 73 | 105.883 | 1.0805 | 37 | 29.911 |
| 4 | 72 | 145.829 | 1.0645 | 36 | 69.857 |
| 5 | 62 | 186.421 | 1.4345 | 31 | 110.449 |
| 6, partial | 75 | 233.025 | 2.3265 | 38 | 157.053 |

The hour 2 certificate comes from the 79.783 ms maximum. A median above the bound certifies at least half of that hour's links, rounded up. The remaining 268 links are unclassified by this calculation. #4395 had no usable link for 695 of 1,106 eligible groups, which lie outside the comparison. The six bands share one encounter. Dropping hour 6 leaves three median violations and at least 105 of 336 links above the bound. Every single-hour omission leaves three or four median violations.

Across the 24 prespecified settings, the bound ranges from 20.134 to 171.942 ms, and two to six band medians exceed it. At 50 m separation and 25 ms marking error per mark, only the last two bands exceed the bound at either sound speed, so that wider allowance fails the decision rule after dropping hour 6. At fixed 25 m separation and 1,400 m/s, the last median would require at least 49.263 ms per mark to fall inside the direct-path envelope. At fixed 10 ms per mark it would require at least 134.152 m of simultaneous separation. These thresholds describe what the equal-rate explanation would need under the other assumptions.

## What remains uncertain

Changing direct paths and 10 ms per-mark errors cannot account for the late discrepancy under the primary assumptions. A relative timebase change could account for it. If a linear rate were the only extra source of error, the last band would require at least 24.162 ms per hour of relative rate. The aggregates cannot distinguish clock rate from a change in which acoustic pulse was annotated, reflected paths, loss of attachment or false links. The physical allowances are assumed, and the deployment was exposed to sonar. Independent timing marks with documented attachment and verified direct arrivals would distinguish recorder drift from annotation or path changes. Both tags' absolute UTC and the depth alignment remain untested here.

## Replay and credit

From the repository root with Git and Python 3.9+:

~~~sh
python -I experiments/same-whale-path-bound/check.py
~~~

Expect `Primary: 4 median violations, at least 143/411 links`. The script verifies both upstream Git blobs, tests synthetic boundary cases and checks every band and sensitivity certificate with a second extraction and exact rational arithmetic. Codex implemented and replayed both calculations on the same public summaries.

The source was [#4395's derived summaries](../one-whale-clock/README.md) by @ivanbaluta, from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the original acoustic annotation teams. The attachment assignment came from [S164F](../../SOURCES.md#s164f-double-deployments), Petter H. Kvadsheim, Frans-Peter A. Lam and the 3S-2019-OPS cruise and field teams. Both underlying sources are link only here. The replay needs only the repository.
