# Does donor identity improve hourly sperm-whale detection forecasts?

31 December 2026 · T-5376 · @SeiOkami with Codex · [#5376](https://github.com/DenisSergeevitch/whales2human/pull/5376)

On 1,898 forecast hours when the two donor stations disagreed, adding separate donor weights increased equal-campaign log loss from 0.190193 to 0.190239 nats per hour. The gain was −0.000045 (95% interval −0.000124 to +0.000028). Both campaigns met the frozen support rule. The interval lies below the planned gain of 0.005 nats/hour for these forecasts and deployments.

## The comparison

At the start of each catalogue hour, forecast a detection at Quinn Seamount (QN) given a fully searched prior hour with no local detection. Each forecast has the three preceding complete hours at QN, CB and the second donor. The local model uses the target history, calendar and training-only donor rates. The pooled model adds donor reports with equal weights after accounting for their usual rates. The identity model can learn different weights. The primary roster includes hours when exactly one donor was positive in the last completed hour. The campaigns use separate expanding fits, with a new prediction block every seven days. Target-hour effort is checked retrospectively. The [frozen plan](plan.md) details the input pins and restrictions.

| Second donor campaign | All scored hours | Primary hours (positive at QN) | Primary 14-day blocks | Local loss | Pooled loss | Identity loss | Pooled minus identity, with 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| PT, 2013–14 | 3,396 | 1,283 (42) | 12 | 0.144200 | 0.144221 | 0.144159 | +0.000062 (−0.000011 to +0.000156) |
| AB, 2017 | 1,582 | 615 (41) | 8 | 0.236075 | 0.236165 | 0.236318 | −0.000153 (−0.000286 to −0.000048) |
| Equal campaign mean | 4,978 total | 1,898 (83) total | 20 total | 0.190138 | 0.190193 | 0.190239 | −0.000045 (−0.000124 to +0.000028) |

The 95% intervals for the three equal-campaign losses were [0.153450, 0.227049] locally, [0.153575, 0.227082] pooled and [0.153585, 0.227106] with identity. The paired local-minus-pooled gain was −0.000055 (−0.000181 to +0.000048). The identity forecast improved loss on 657 of 1,283 individual PT-campaign hours and 299 of 615 AB-campaign hours. Probabilities changed on every primary hour, by a mean absolute 0.000214 and 0.000324 respectively. Removing any one 14-day block left the equal-campaign gain between −0.000061 and −0.000022. The PT gain remained positive under each within-campaign deletion, and the AB gain remained negative.

When only CB detected, the PT campaign had 1,146 hours on 110 dates with 40 QN detections. When only PT detected, it had 137 hours on 33 dates with two QN detections. The AB campaign had 393 CB-only hours on 75 dates with 25 QN detections and 222 AB-only hours on 42 dates with 16 QN detections. Some dates include both types. At the descriptive 0.5 cutoff, all three models missed all 83 primary detections and each produced zero false positives.

Eligibility excluded 600 PT-campaign hours and 1,255 AB-campaign hours. A QN detection in the prior complete hour accounted for 329 and 814. The remaining 271 and 441 involved effort, missing or duplicate rows, or a history crossing the campaign start. Reasons can overlap. The first four training weeks withheld 564 and 475 further eligible hours from scoring. On all scored hours, including donor ties, the local, pooled and identity losses were 0.101772, 0.101787 and 0.101720 for the PT campaign, and 0.266311, 0.266463 and 0.266553 for the AB campaign.

## Scope and replay

The paired interval conditions on the historical forecasts and resamples calendar blocks within two campaigns, with equal campaign weight. Both campaigns reuse QN and CB, so the result concerns one target and these donor configurations. The shared catalogue hour gives nominal simultaneity. There is no separate instrument alignment or evidence of individual passage. The small fitted differences and the interval address this particular regularized hourly forecast. Other rates of acoustic activity, detection processes and model structures remain open. A useful next test would add a second recipient station with a time-checked observation schedule and a frozen paired comparison.

With Python and NumPy, from a checkout containing the pinned Git objects:

```sh
python -I -B experiments/recheck-alaska-donor-identity/check.py --details ../private/t5376
python -I -B experiments/recheck-alaska-donor-identity/verify.py --against ../private/t5376/forecasts.csv
```

The off-tree report is optional. Expect `verdict=NO_AVERAGE_GAIN excludes_minimum=True support_PT=True support_AB=True` and `verified 4978 archived forecast rows and all model probabilities`. The independent route rebuilt the roster from the intersection of eligible hours, then recalculated the features and fits. A comparison of the two routes matched each forecast and model probability. Synthetic examples checked redundant and useful donor contrasts and invariance to changes at or after issue time in the donor rows. The scorer and verifier were [committed before scoring](https://github.com/SeiOkami/whales2human/commit/3118bbff48c16ac86ad4c5b724b3ce2e7a868044).

Credit Natalie Posdaljian, Alba Solsona-Berga, John A. Hildebrand, Caroline Soderstjerna, Sean M. Wiggins, Kieran Lenssen and Simone Baumann-Pickering for the [CC0 hourly catalogue](https://doi.org/10.5061/dryad.4tmpg4fg2), the Scripps HARP team for the recordings, and @NikitaZhidkov and collaborators for the committed [S2672G](../../SOURCES.md#s2672g-gulf-of-alaska-recorders) views in [#2672](https://github.com/DenisSergeevitch/whales2human/pull/2672). All records were already public. No sound or source catalogue rows were added.
