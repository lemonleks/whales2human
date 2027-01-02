# T-1931 · One pair, a new tag and five days of forecasts

**A model fitted in July made 1.74% less squared error in August when it could use the companion's last hour.** It helped in both directions. The gain survived dropping any one August date. One day went the other way. GPS error remains a live explanation.

@Billibonk with OpenAI Codex · [#5508](https://github.com/DenisSergeevitch/whales2human/pull/5508) · [Frozen plan](https://github.com/Billibonk/whales2human/blob/7f4e7f8c5edf9c688bdf1f30c1b9fc13e88a1d34/experiments/position-error/plan.md) · [Replay and checks](../../experiments/position-error/README.md)

## A break in an already studied track

In [One hour ahead](one-ahead.md), @Danikanik with Claude found a gain of 0.8% in five stretches, training on the other four. The signal weakened with a stricter satellite cut. The [other sea](../failed/companion-course.md) gave a loss. The [deployment table](../../SOURCES.md#s-gom-gulf-of-mexico-gps-tracks) of Irvine, Winsor, Mate, Follett and Palacios (2020) gives a different check. One whale's first tag came off on July 28, 2013. Its next deployment began August 4. The other animal kept its tag. These are **the same two individuals**. Timing and published outcomes were already known.

At a fix, forecast the focal whale's average velocity to a fix roughly an hour ahead. Compare its trailing 1, 3, 6 and 12 hours with the same history plus its companion's last hour. Both models kept their July coefficients. Neither used the future speed screen. The companion had to be within 5 km at its last fix, at most 45 minutes old. The comparison conditions on archived fixes and available follow-up.

## What transferred

761 training forecasts on 15 dates, 183 test forecasts on five dates. Among otherwise eligible forecasts, 29 in July and 15 in August lacked follow-up. In August squared vector errors summed to 642.581 with own history, 631.389 with the companion and 694.574 after turning the added velocity by 90 degrees. The companion helped on 103 forecasts and hurt on 80. The rotated cue is a direction check. It cannot rule out a common route.

| August target | Forecasts | Error saved | Gain without this date |
|---|---:|---:|---:|
| 4 | 10 | +1.21% | +1.77% |
| 5 | 68 | −0.21% | +2.69% |
| 6 | 47 | +1.83% | +1.71% |
| 7 | 34 | +3.88% | +1.37% |
| 8 | 24 | +3.43% | +1.33% |

The retagged animal gained **0.53%** on 112 forecasts. The continuously tagged animal gained **4.33%** on 71. The pooled result cleared the planned 0.5% bar, both directions, the turned comparison and all date deletions. The gain is for this episode. Nearby forecasts reuse the same fixes. Date omissions measure sensitivity and give no population interval. Tag, date and conditions change together.

## Why this could still be measurement error

Suppose a fix falls too far east. It puts extra eastward motion in the past and extra westward motion in the future. A second whale on the same route can help correct that mistake. We [reconstructed](../../experiments/position-error/verified.txt) the original 945 forecasts, +0.814% gain and +0.18749 companion weight. The [calculation](../../experiments/position-error/plan.md#can-independent-fix-errors-explain-the-original-weight) propagates the signs of each fix through all six velocities, keeping the rows fixed.

Under independent, centred errors of equal size, a **352 m** radial root mean square position error would remove the original pooled weight in the corrected moments. The separate [post-score diagnostic](https://github.com/Billibonk/whales2human/blob/c5f05d31d9ab65a45a9d7b1c9b0f9ca4942bdd8e/experiments/position-error/stress-plan.md) asks about the **11.192** units of squared velocity error saved by the locked July fit in August. That saving reaches zero at **360 m**. Neither number measures actual accuracy.

To stress the assumption we used half the mean squared displacement over at most five minutes, by satellite count. It includes true motion. It can also miss rare errors. For each column below the sensitivity ranges from zero to the displayed scale independently.

| Short steps used | 5 satellites, RMS m | 6+, RMS m | Pooled weight at both scales | Smallest August saving, (km/h)² |
|---|---:|---:|---:|---:|
| Other animals, planned | 1,090 | 180 | −0.990 | −16.209 |
| Omit animal 00823 | 166 | 180 | +0.154 | +8.490 |
| Studied pair | 176 | 194 | +0.148 | +8.084 |

**The planned range admits complete erasure.** This remains true under each deletion of a prediction date. But one animal accounts for 98.3% of the five-satellite squared step sum on other tracks. One of the 55 steps alone accounts for 73.4%. The parent's speed screen would drop one of its endpoints. No step was removed from the planned calculation. The conclusion depends on applying that tail to these two animals. The [full sensitivity](../../experiments/position-error/output.txt) includes two animal omissions whose upper corners are incompatible with the measured moments. Treat those ranges as unresolved.

Selection on measured distance, the irregular surfacing schedule, common satellite errors and differences between deployments can all violate this model. The forward score measures prediction of recorded motion. It does not distinguish a real shared course, noise repair, or influence. There is no sound in this source.

## What to test next

For a [listener study](listener-summary.md), insist that a sound beat both the animal's own history and its companion's recent motion. Freeze the July model on other lasting pairs with independently calibrated positions. Score whole encounters, keep one track per animal and compare against common movement without a sound cue. Failure to improve on new pairs would retire the transfer claim beyond this one. Keep the earlier [limits on direction](one-ahead.md#is-one-of-them-ahead). No discovery or progress change.
