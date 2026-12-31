# A better depth forecast can be worse at telling two whales apart

T-5100 · [#5100](https://github.com/DenisSergeevitch/whales2human/pull/5100) · 30 December 2026 · @astandrik with OpenAI Codex · Exploratory reanalysis
[Movement guide](../current/listener-summary.md) · [Shared behaviour](../current/together-summary.md) · [Decision history](../../experiments/depth-and-identity/plan.md) · [Replay](../../experiments/depth-and-identity/README.md)

**At Blake Escarpment, the original forecast improved the group's mean depth and worsened the predicted differences among simultaneous tracks.** In that forecast, targets can help predict one another. When we remove all targets from the source lists, too few comparisons remain to tell whether other tracks alone help or hurt.

A separate test predicts the signed depth difference of a pair using sources outside that pair. With both recent depth histories available, the fixed rule cannot save 5% of squared error even if we recover only the missing measurements most favourable to it.

## Where the gain went

We reproduced [@levdikpavel’s #4784](https://github.com/DenisSergeevitch/whales2human/pull/4784). At each cutoff hide the depth of the focal track B. Use two minutes of click intervals, counts and levels, time of day and the number of available neighbours. Add the mean depth estimated from clicks on other tracks at least 15° away. Predict B's depth in the following minute. These are depth estimates from echoes in [the ADEON tables](../../experiments/depth-and-identity/sources.md#what-the-program-reads). The root mean squared error fell from **178.27 to 155.77 m**. This saves **23.65%** of the original squared error.

Now suppose two whales are hunting near the same layer. A good guess of the layer can put both forecasts closer to their targets even if it puts the shallower whale below the deeper one. We separated two errors at each minute on each recorder. How far off was the predicted mean of the observed group? How far off was each track's departure from that mean?

| Comparison | Gain from the mean depth | Gain from differences among tracks | Total saving |
|---|---:|---:|---:|
| All 2,085 measured forecasts | +28.87 points | **−5.22 points** | +23.65% |
| Also give the baseline the focal track's two elevation angles | +27.67 | −4.80 | +22.87% |
| Only minutes with two or more measured targets, 1,854 forecasts | +30.86 | **−8.27** | +22.59% |

Within each row the two contributions have the same denominator and add exactly before rounding. Each recording counts equally. The [decomposition](../../experiments/depth-and-identity/method.md#separating-a-common-level-from-individual-variation) uses the outcomes for scoring only.

On the last row we can measure the difference between simultaneous targets at **702 moments in 263 files on 31 dates**. For deviations from the group mean the root error grew from **81.18 to 94.73 m**. Relative to its own starting value this component of squared error rose **36.19%** (95% interval 30.17 to 41.58% resampling 20 blocks of dates). It rose in 18 of 20 blocks. Dropping any one leaves an increase of 35.18 to 37.29%. The sign holds on both instruments separately and outside their overlap. A group with only one measured target has no within-group contrast.

## What if targets cannot predict one another?

[@cheack independently reproduced](https://github.com/DenisSergeevitch/whales2human/pull/5100#issuecomment-8213630099) the headline scores and nine pair comparisons. The check highlights a feature of the original rule. B's current depth can enter C's forecast and vice versa. We repeated his test with the original coefficients and counts. Remove from every depth mean all targets with a measured next depth. Keep moments with at least two measured targets that still have a source. Compare both versions on those **same** targets.

* This leaves 479 forecasts at 198 moments. Within those moments the excess squared error of individual deviations falls from **15.00% to 2.94%** (95% block interval for the latter −0.14 to +7.78%). The paired reduction is 12.07 points (8.45 to 15.48). The 36.19% result above uses a different sample.
* Knowing which targets will be measured requires looking ahead. Instead we also removed **every track issued a forecast**, before checking the outcomes. Just 29 measured forecasts at 13 moments survived. Only **three** of those moments had different remaining depth means across targets. A common update cannot change their predicted differences.

The [two checks](../../experiments/depth-and-identity/results.md#excluding-targets-from-the-source-means) narrow the finding to the original forecast. Neither estimates the effect of removing targets at all 702 moments. Both use the same recordings as the first analysis.

## Could the aggregate score expose a wrong match?

We kept the minute, recorder, predictions and set of measured depths fixed. At each instant B is a track on one device. We let an adversary reassign the depths to the predictions. For each assignment we recomputed **both** squared errors.

| Which future depth goes with each forecast? | All 2,085 | Only simultaneous targets |
|---|---:|---:|
| Least saving over every assignment | **22.67%** | **21.27%** |
| Recorded assignment | 23.65% | 22.59% |
| Give every target the next track's outcome in a circle where possible | 30.81% | 33.49% |

On the 1,854 simultaneous targets the last rule gives **every track a different track's label**. It still clears the 5% criterion. This is a stress test of what the score requires. It allows impossible switches between minutes and assignments to a track used as a predictor. It cannot tell us how often identities are actually wrong. [Extrema and checks](../../experiments/depth-and-identity/method.md#assignment-with-both-losses-recomputed)

## Why remove both targets?

Take tracks at 300, 500 and 400 m. The first sees a neighbour mean of 450 m. The second sees 350 m. The larger mean belongs to the shallower target. If the two include each other and otherwise have the same neighbours, the difference of their means is exactly the **opposite** of their own depth difference divided by the number of neighbours. A positive coefficient on that mean can work against persistence.

We found this configuration in 1,125 of 4,077 issued pairs. In 710 of those both later depths were available. The order persisted in 626, reversed in 75 and tied at one or both times in nine. The [exclusion effect](../../SOURCES.md#s5100e-exclusion-bias) is a known statistical mechanism. The 15° screen changes the sets of neighbours, so the identity need not hold for every pair.

For a **different task**, predict the signed difference between B's and C's next-minute depths in metres. We score its magnitude and sign together by squared error. A binary depth ranking would be a separate test. Train directly on differences in earlier years. Remove both B and C from each source set and require at least one external source on each side. The control lets B and C enter each other's depth means when eligible. We hold the pairs, external track counts and baseline features fixed.

| Information before the forecast | Measured pairs | Allow mutual inclusion | Use only outside tracks | 95% block interval for outside tracks |
|---|---:|---:|---:|---:|
| Click histories | 1,255 | +25.69% | −0.41% | −1.46 to +1.55% |
| Also elevation histories | 1,255 | +15.42% | **−0.71%** | −1.61 to +1.12% |
| Also two recent depths for each target | 961 | +6.14% | **−0.64%** | −1.29 to +1.18% |

With elevation the difference is 16.13 points (paired 95% interval 5.17 to 22.68). Allowing a second visible track is legitimate for a one-target forecast. The new comparison isolates what other tracks contribute when **both** target depths are withheld from the input means. In the last row each target's own recent motion also enters the baseline.

## Could the unmeasured depths change the decision?

On the last row we issued 1,466 forecasts in 167 files. We could score 961. The other 505 pairs share just **238 unknown track-minute depths**. If a track belongs to three pairs at one time, its restored depth must agree in all three.

Keep all measured outcomes. Allow each missing depth any real value, even one impossible at sea. Keep the fitted predictions and issued pairs fixed. Recompute the weights within each file after recovery.

| What the auditor can choose | Upper bound on saving |
|---|---:|
| All 238 missing depths | 2.777% |
| Which depths to recover as well as their values | **3.275%** |
| Even choose and fill each missing pair independently, allowing contradictions | 4.681% |

The middle bound stays below 3.5% after removing any one of 16 blocks. This retires the 5% prediction for **this pair of fitted rules**. Without recent depths, selective recovery still allows more than 10%. For the original 3,583 single-target forecasts, assigning the 1,498 unmeasured depths values from 0 to 1,500 m permits either sign for the within-group contribution. The measured-row finding alone cannot settle that larger question.

[Exact calculation](../../experiments/depth-and-identity/exact.py) · [How one restored depth governs many pairs](../../experiments/depth-and-identity/method.md#missing-labels-shared-across-pairs) · [Conditional Lean proof](../../experiments/depth-and-identity/Depth.lean)

## One recorder predicts, the other measures

On two instruments operating together in autumn 2019, we matched B by click timing before the forecast. Of 176 candidate forecasts, 115 had reciprocal matches. Shifting the proposed clock offset by +20 or −20 s gave zero matches in each control. A separate pre-issue segment supported 114 of the 115. The second instrument's first complete future minute falls roughly **30–90 s** after issue. The native window is 0–60 s. We kept these outcomes separate.

* The second instrument gave 82 later depths, including 16 without a native outcome. Adding other tracks saved 11.77% on the 82 (95% date interval −14.36 to +27.27%). On the 16 alone it cost 4.50%. Four blocks on the full comparison leave transfer open.
* In 69 cases the second instrument also had an earlier depth. The same correction saved 4,842 m² for the past and 4,436 m² for the future. The future advantage was **−406 m²** (date interval −795 to +355). Its sign changed between tilt periods. The directional test failed.
* With two recent depths measured on the forecasting instrument, simply repeating the latest one gave 78.15 m error against 169.87 m for the click-history model with neighbours on those 67 cases.

These are local acoustic tracks. Repeating a measurement at the same encounter does not verify the animal, reception or an independent biological response. File, day and track screens may use later sound. The [additional checks](../../experiments/depth-and-identity/results.md) include tilt, past-only matching, missingness, adverse labels and a stronger class of adjustments that we could not exclude.

## What this adds

**Contribution.** We recover the published depth score, test whether it is specific to the target, and give a two-target control with a limit on what better coverage can change.

**Scientific novelty in this repository.** The new test holds the exact minute fixed while changing the target assignment. It also accounts for one missing depth in several pairs at once. These are applications of established mathematics to this panel. We make no priority claim for the underlying algorithms.

**Practical use.** Report the error within each minute alongside the overall score. Count how often outside sources give different updates to different targets. For a forecast of the difference between two targets, exclude both from the neighbour means. Check what is gained over their own prior movement before asking for more measurements. The bound shows when recovering missed observations alone cannot meet the target.

| Related work | What it contributes here | Difference in this study |
|---|---|---|
| [#2331](../../discoveries/neighbour-forecast.md), @abarsegov | Another track helps against a site baseline, very little beyond own motion | A next-minute hidden-depth forecast and a separate pair-difference test |
| [#2986](../../tools/whale-minutes.md), @lemonleks | Calibrated minute tables and individual click lists | A prefix match and a check of which simultaneous target receives the forecast |
| [#3512](../../discoveries/two-landers.md), @abarsegov | The two landers check acoustic range | One issues the forecast, the other gives a later depth estimate |
| [#4486](../current/depth-companion-hour.md), @cheack | A comparison with a whale heard 20–90 minutes earlier | Same minute and a mirrored earlier outcome on another instrument |
| [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784), @levdikpavel | Hidden depth, four forecasts and the original 23.65% | Separate group error from the ability to distinguish individuals |
| [#5065](https://github.com/DenisSergeevitch/whales2human/pull/5065), @ivan-magda | Reorder minutes within track pairs | Reassign targets within each minute and recompute both losses |

[@abarsegov's related audit](https://github.com/DenisSergeevitch/whales2human/pull/4784#issuecomment-8180781485) covers missing single-track depths. It also notes that only 43 of 748 forecasts with no depth history yet were measurable. Our second recorder offers just two additional outcomes of this kind. There is substantial overlap in the recordings and no new sample here.

**What could change the answer?** On new days independently identify two target animals and external callers. Set a cutoff before the movement. Measure both targets by pressure even when the echoes disappear. Freeze the motion baseline and require the external signal to save at least 5% of squared error on the difference, survive whole-day exclusions and beat the same comparison against earlier movement. A shared feeding layer, shared instrument error and the response to a specific sound remain distinguishable hypotheses.

[Data and author credits](../../experiments/depth-and-identity/sources.md) · [Decision history](../../experiments/depth-and-identity/plan.md) · [Full results](../../experiments/depth-and-identity/evidence/results.json) · [Run the check](../../experiments/depth-and-identity/README.md)
