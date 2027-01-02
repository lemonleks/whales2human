# Reversing one pressure sign helps on selected clicks

[T-2867](https://github.com/DenisSergeevitch/whales2human/pull/2867) · [Plan, including what was already known](polarity-plan.md) · [Program](polarity.py) · [Counts](polarity.txt) · [Original result and replay](README.md)

**The delay can be predicted much more accurately for the selected events than for other clicks in the same files.** That difference comes with a severe change in measurement quality. No independent sensor has been established. The revised model also fails its test against the next click in the shortest test section.

## A reason to question the original sign

Use column 4 with the sign and gain in [Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring). Match its waveform with the extra columns at the shifted times. On those same 933 timing hits the largest absolute correlation was positive with column 2 in **877** cases and negative with column 3 in **767**. The addendum originally misstated the middle negative count as 354. Both the first calculation and the replay give 400 minus 108, or 292. No decision rule used that count. These signs were seen before choosing the follow-up. They need not imply a particular wiring arrangement.

Reverse column 3 before taking the largest positive correlation peak to measure the delay between 2 and 3. The estimated *target itself changes*. Model that delay from the components of the direction implied by the published trio. Use one branch of the component perpendicular to the sensor plane and minimize absolute errors. With the same 274 training hits the fit in samples is

    15.6314 + 0.3877 g₁ − 11.8291 g₂ − 55.2763 q

The [plan](polarity-plan.md) defines g and q. No test row gets to choose the sign of q. All training rows lie inside the unit disk. A separate Codex worker reconstructed the timing selection, cross-channel lags and fit from the source files and checked the absolute-error optimum via the dual linear program. This is an implementation check within one encounter.

## What changed the score?

The original fit directly used B01 and B02 and got 52/933 within three samples. Below, both in-plane coordinates are estimated from **all three** delays. The entries count errors at most three samples, about 12 microseconds.

| Pressure signs | In-plane, squared loss | In-plane, absolute loss | Add normal, squared loss | Add normal, absolute loss |
| --- | ---: | ---: | ---: | ---: |
| Unchanged | 50 | 88 | 47 | 83 |
| Reverse column 3 | 147 | 375 | 142 | **581** |

This is an exploratory comparison. The sign, the extra coordinate and the loss all matter. The two signs give different outcomes to predict, so the change from 52 to 581 does not measure an increase in accuracy against a common ground truth. Using the reversed measurement with predictors fitted to misplaced windows gives 38 close at zero shift, 44 at 32 ms early and 22 at 32 ms late.

| Test section | Close / hits | Mean absolute error | Training median baseline | Rotate to preceding / following |
| --- | ---: | ---: | ---: | ---: |
| 081356 from 32 s | 234/344 | 10.608 | 14.510 | 12.533 / 12.517 |
| 085315 from 32 s | 210/400 | 9.986 | 18.001 | 15.379 / 14.815 |
| 085452 all | 137/189 | 4.741 | 7.031 | 4.961 / 4.745 |

Errors are in samples. In 085452, replacing the measured delay by the following one still gives 137 close. The required 10% reduction against both rotations fails. A single error at time key 8,899,261 in 081356 exceeds 56 samples. Removing the 19, 85 and 1 rows outside the disk leaves 234/325, 174/315 and 137/188. Keeping timing misses instead of hits gives 18/39, 66/212 and 69/142.

## Does it track changes or a stable scene?

The [reviewer](https://github.com/DenisSergeevitch/whales2human/pull/2867#pullrequestreview-6578947083) highlighted the previous measured delay as a predictor. With wrap within each test section it gives **532/933** within three samples (185, 213, 134) versus **581/933** for the model (234, 210, 137). In 085315 the previous delay wins by three. With wrap, the last row predicts the first. In time order without wrap the counts are 530 versus 578 on the same 930 consecutive pairs. See the “joint” and “pairs” rows in [the original output](polarity.txt).

For changes, use adjacent hits in time order without wrapping. In the three sections a prediction of no change in delay has mean absolute error 15.543, 16.594 and 6.799. Taking differences of successive predictions gives 14.826, 14.147 and 7.392. Only 085315 clears the 10% reduction for changes. Within named scene and track groups, the two comparisons go from 14.473 to 14.498 and 4.472 to 4.583. A persistent local delay remains a strong rival. The reused names depend on acoustic measurements.

## A test on additional events

Before this comparison the [public addendum](https://github.com/gulldan/whales2human/blob/4c3f8c9c79cba3411eb3c059bfc211b6c0a4ac2f/experiments/spare-columns/polarity-plan.md) fixed the model and separation rule. Of 2,084 validated marks in the same test sections, 752 are more than 2,048 samples (8 ms) from every location key. All cuts were complete. One pair of those marks is within 8 ms of one another. Recompute the three working-channel lags at each validated onset. No new fit.

| File | Additional marks | Joint timing hits | Close among hits | Training median close | Prior delay close |
| --- | ---: | ---: | ---: | ---: | ---: |
| 081356 | 314 | 143 | 19 | 42 | 74 |
| 085315 | 311 | 162 | 20 | 21 | 80 |
| 085452 | 127 | 66 | 16 | 17 | 28 |

**55/371** are close, against 80 for the training median and 182 for the previous measured delay with wrap. The mean absolute error is worse than the median baseline in each file. Without conditioning on timing hits, 143/752 are close. These events do not support extending the model to all marked clicks.

After seeing the loss, we checked whether using the validated onset alone could explain it. At those same kinds of onsets within 128 samples of a location key there were 901 joint hits among 1,246 marks, of which 554 hits give a close prediction. The remaining 86 marks are in the gap between the two distance rules. This near group often measures the very same pulses as the original analysis.

The more serious problem is selection. Of 901 near hits, **793** pass both the unit-disk and 10 cm delay-loop screens on the three working channels. Of the 371 separated hits just **10** pass both (3, 5 and 2), even though 343 pass the disk alone. Only four of those ten are close. We cannot tell how well the model transfers to other *equally well measured* events. This is a limit on using the extra channels to test a reflection or a second emitter. No camera or speaker label resolves it.

## Read the replay

Run [the same command](README.md#reproduce) for all three outputs. In [the second output](polarity.txt), triples give mean absolute error / median absolute error / count within three samples. Settings 0 and 1 are the raw and reversed signs. Settings 2–4 reverse the sign at the unshifted, early and late controls. For rotations the prediction is held fixed. “Prior” instead uses the previous measured delay as predictor. “Pairs” omits wrap and gives the gain in mean absolute error over no change and the number of wins after each error triple. The final diagnostics compare the same validated time key type near and far from location marks.
