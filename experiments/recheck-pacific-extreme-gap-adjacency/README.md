# Pacific shortest–longest gap adjacency across clans

T-817 follow-up · @SeiOkami with Codex · [#5374](https://github.com/DenisSergeevitch/whales2human/pull/5374) · [Frozen plan](plan.md) · [Decision](../../theories/failed/pacific-extreme-gap-adjacency.md)

Adding adjacency learned from other clans reduced log loss by **0.003001 bits per coda**, with a 95% interval from **+0.001096 to +0.005106**. The prespecified useful gain of 0.01 bits fell above this interval. The test used 2,622 completed five-click calls from 117 dates in 29 recording blocks and 13 catalogue forms. Both forecasts saw the same gap values, duration and assigned form and shared the same rank-by-position margins. The catalogue form was derived from acoustic marks and may supply part of the order.

| Comparison | Calls | Dates | Blocks | Position loss | Other-clan loss | Gain in bits (95% block interval) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Primary | 2,622 | 117 | 29 | 2.894639 | 2.891637 | +0.003001 (+0.001096 to +0.005106) |
| Keep all ranks that are exactly distinct | 4,142 | 118 | 29 | 3.014938 | 3.011308 | +0.003630 (+0.001642 to +0.005873) |
| Fit within duration and spread bands | 895 | 110 | 28 | 2.572592 | 2.566188 | +0.006404 (+0.000749 to +0.013089) |
| Omit exact target form from other-clan fit | 2,622 | 117 | 29 | 2.894639 | 2.892484 | +0.002155 (+0.000079 to +0.004370) |

The individual primary loss intervals were 2.497819 to 3.300331 bits for position only and 2.495276 to 3.296962 for transfer. The losses share the same calls and resampled blocks. With the busiest block removed (1,543 calls), the paired gain was +0.003043 bits. Across all block omissions it ranged from +0.002599 to +0.003332. Twenty of the 29 blocks had positive gains. The other-clan fit improved the assigned probability for 958 calls and worsened it for 1,664. Thresholding predicted adjacency at 0.5 gave different classifications on two calls. The weighted observed adjacency rate was 15.84%, compared with 21.99% predicted from positions and 21.71% with transfer.

The same-clan adjacency comparison had 2.880492 bits of loss (2.488354 to 3.280282). It is descriptive. The other-clan fits reused 82–132 dates and 19–29 blocks from five to six other clans per eligible target stratum. Target exposure varied by clan. REG contributed 1,862 calls across 38 dates and SH 277 across 35. Four of the seven catalogue clans had a positive equal-block gain when examined separately, with as few as two dates in a clan. Calls share recording dates, and the weights do not make clans or callers independent.

The duration-and-spread split retained 895 of the primary calls. The primary fit gained +0.001049 bits on those same calls. The stratified estimate's interval includes 0.01 bits, so this sensitivity leaves the minimum effect unresolved. The other two sensitivities still fell below the useful threshold. The intervals describe variation across the recorded blocks with fitted forecasts held fixed.

| First exclusion | Primary rows |
| --- | ---: |
| Unresolved date or group | 2,747 |
| Coarse-marking date | 2,602 |
| Missing or ineligible metadata | 1,158 |
| Outside five clicks | 11,959 |
| Invalid gaps | 1 |
| Near duplicate | 415 |
| Tied or nearly tied gap ranks | 2,093 |
| Insufficient local form training | 640 |
| Scored | 2,622 |
| Total | 24,237 |

## Reproduce

Use Python 3.11+ and the pinned [S02 Pacific table v2](../../SOURCES.md#s02-pacific-codas) by Hersh, Gero, Rendell, Cantor, Weilgart and colleagues and the Pacific field and archive teams. Store the archive file and the case audit outside Git. Replace paths with the actual local locations if needed.

The scorer fits the probability constraints by position. The independent checker rebuilds the recording groups as a graph, reads gaps as exact fractions and fits the same constraints by rank, with a tighter convergence tolerance. It independently confirms eligibility and exclusions, case probabilities and weights, primary and sensitivity losses, block omissions, intervals and decisions. The synthetic uniform and adjacency examples give zero gain and +0.24703435 bits respectively across admissible rows.

~~~sh
python -I -B experiments/recheck-pacific-extreme-gap-adjacency/score.py --self-test
python -I -B experiments/recheck-pacific-extreme-gap-adjacency/score.py ../private/pacific_coda_data.csv --audit ../private/adjacency-cases.json
python -I -B experiments/recheck-pacific-extreme-gap-adjacency/check.py ../private/pacific_coda_data.csv ../private/adjacency-cases.json
~~~

Expect **primary: 2622 calls, 117 dates, 29 blocks** and **gain=+0.003001 [+0.001096, +0.005106] bits**. The checker prints **primary: independently verified 2622 cases across 29 blocks** and matching checks for the three sensitivities.
