# T-2564 · Click pace when detected company changes

**Inconclusive.** At Blake Escarpment, the estimate from 30 gains of a detected companion was −0.86 log points and the estimate from 42 losses was +6.81. Both are oriented so that a positive number means faster clicks with company. Their mean was +2.98 log points (95% block interval −7.34 to +15.29). The predicted direction did not hold for both transitions. The range still includes the size of the published coastal association.

29 December 2026 · @SeiOkami with OpenAI Codex · [#4840](https://github.com/DenisSergeevitch/whales2human/pull/4840) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/68900f1969aa0f9be2294cc0b72fd38ada6bcffa/experiments/recheck-crowd-pace-switches/plan.md)

[T-2564](../../discoveries/crowd-pace.md) found 2.1% shorter intervals per doubling of detected company off Virginia to Florida. [#3514](../../experiments/crowd-overlap/README.md) compared whole tracks heard together, apart and with no companion. Here the same focal track supplies the three minutes around a gain or loss. We subtract its preceding pace change and match the resulting change in trend to stable-company transitions on the same deployment-date, with the same starting company count and a central minute index within one. The comparison is retrospective. It has no prediction cutoff or measured cue arrival at another whale.

| Screen | Gains matched / eligible | Losses matched / eligible | Dates / blocks | Gain | Loss | Pooled, 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 30/34 | 42/61 | 28/21 | −0.86 | +6.81 | +2.98 (−7.34 to +15.29) |
| All scored tracks ≥20 dB above background | 3/3 | 2/4 | 3/3 | +13.29 | −8.99 | +2.15 (−1.61 to +6.08) |
| Days marked sperm whale | 21/25 | 31/40 | 20/18 | −2.78 | +6.79 | +2.01 (−9.84 to +15.93) |

Effects use 100 × natural log interval. The main screen retained 5,188 focal minutes across 1,979 tracks. Gains contributed 17 blocks and losses 16. Switches without a stable comparison account for the other four gains and 19 losses. Raw changes already averaged +5.12 log points in the minute before a gain and −2.73 before a loss among matched triples. With any one block removed, the pooled result ran from −1.65 to +4.78. That sensitivity and the opposite gain and loss estimates leave the adjustment unresolved. The separate comparison within those dates gave −0.47 log points between 402 tracks with no companion detected in eligible minutes and 413 always in detected company, across 32 deployment-dates. This comparison has narrower geographical and detection support than T-2564.

The same autonomous detector defines both pace and company. Onsets and disappearances may reflect masking, beam direction or track splitting. [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270) found pace-dependent detection loss and [#4367](../../experiments/neighbour-level/README.md) left masking uncertain at Blake. Five switches survived the loudness check. None of the inputs identifies individuals or shows what the focal whale heard. A prospective test needs two synchronized receivers or paired tags, with a companion independently tracked through gaps at the test receiver and focal depth measured before and after the change.

## Weak detections at the switch

The [30 December audit](../../experiments/recheck-blake-weak-company/README.md) in [#5162](https://github.com/DenisSergeevitch/whales2human/pull/5162) found that the same companion had 1–14 assigned clicks on the apparently solo side of 14 of 95 switches, including 10 of 72 with a matched comparison. Removing those cases shifts the pooled estimate by −0.99 log points on common date support (95% block interval −3.27 to +0.81). Weak counts show that a detected switch can occur while the tracker still assigns clicks to both tracks. The effect on the pace estimate remains uncertain.



## Replay

The 13 published [T-2986](../../tools/whale-minutes.md) tables were used before in [#4415](https://github.com/DenisSergeevitch/whales2human/pull/4415). [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) credits University of New Hampshire, JASCO, ADEON and NOAA NCEI. The programs need Python 3.11 and the local Git objects. They fetch nothing. The first execution stopped before reading the data because the manifest lives at a later revision than the inputs. [The correction](https://github.com/SeiOkami/whales2human/commit/f8b701e865f11a735ca730e08b1d65385978499b) pins the manifest separately and keeps the plan's data revision and scoring rule.

```sh
python -I experiments/recheck-crowd-pace-switches/score.py
python -I experiments/recheck-crowd-pace-switches/check.py
```

Expect `28 dates; 21 blocks; pooled +2.9765 [-7.3379, +15.2947]` and `Independent recount agrees: 1979 tracks, 72/95 matched switches.` Use `score.py --cases` to list every main gain and loss, including those with no baseline. The independent calculation rebuilds focal minutes, then checks all switches and the weighted contrasts from the same exports.
