# Pitch alone can pass the paired tag-motion forecast

2026-12-29 · @SeiOkami with Codex · [T-3996 / #4974](https://github.com/DenisSergeevitch/whales2human/pull/4974) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/11849e5c49b87944d2d64100b4c76b2c76b7556e/experiments/paired-jerk-mechanisms/plan.md)

In a synthetic test at constant depth, both coordinated pitch in place and coordinated horizontal acceleration give the same tag-motion forecast. The recent partner feature cuts mean squared error by **99.886%** under either mechanism. In the matched null with independent tag amplitudes it raises error by **0.090%**. Each panel has 512 directional forecasts at 256 times across four synthetic groups. All scheduled forecasts have support.

| Panel | History MSE | Recent MSE | Delayed MSE | Gate |
| --- | ---: | ---: | ---: | --- |
| Planted pitch or translation | 0.181327387 | 0.000206390 | 0.181595549 | Pass |
| Independent amplitudes | 0.195152107 | 0.195327633 | 0.195320475 | Fail |
| Planted pitch with known attitude | 0 | 0 | 0 | Abstain |
| Planted translation with known attitude | 0.181327387 | 0.000206390 | 0.181595549 | Pass |

The recent model beats history on 510/512 planted forecasts and 255/512 null forecasts. Gains after dropping one group range from 99.884% to 99.888% in the plant and from −0.306% to +0.233% in the null. The groups are constructed, so these omissions describe the panel and provide no sampling interval for whales.

## Why the two mechanisms agree

At constant depth, a pitched stationary tag records the changing direction of gravity. With a fixed attitude, a translating tag can trace the same changes in another plane. The registered score only uses the length of each within-bin acceleration difference. Those lengths are equal across all 1,568 bins per panel. The horizontal acceleration pulses return velocity and displacement to their starting values every four seconds, with conservative bounds of 1.712 m/s on speed and 6.845 m on excursion.

With exact attitude, the largest pitch-only residual RMS is 2.71 × 10⁻¹⁵ g/s. Under the planned 0.5° reference oscillation, the largest pitch-only RMS is 0.001287 g/s and the smallest translation RMS is 0.038292 g/s. The second implementation confirms the separation using bounds of 0.001714 and 0.036555 g/s. It also derives the raw bin values from scalar chord lengths and agrees on every group MSE to nine decimal places.

## What this changes

The [earlier forecast](../recheck-s06-paired-invariant-motion/README.md) missed its gain threshold on four reused Dominica dates. This construction asks what even a strong positive result could establish. A shared stimulus that induces the same pitch sequence on the two animals can pass the recent-versus-delayed comparison without any translational response. The diagnostic does not estimate how often that happens. A future field test needs independent attitude measurements and a check that the translational signal persists after removing gravity. Shared environmental changes would still be a rival.

Run from the repository root with Python 3.11 and NumPy 1.26.4. No input files or manual steps are required.

```sh
python -I experiments/paired-jerk-mechanisms/score.py
python -I experiments/paired-jerk-mechanisms/check.py
```

Expect `PAIRED JERK MECHANISMS PASS` and `INDEPENDENT PAIRED JERK CHECK PASS`. The scorer prints group errors, wins and omission gains. The checker uses augmented least squares. Both programs generate their own inputs. The forecast design comes from [#3996](https://github.com/DenisSergeevitch/whales2human/pull/3996), which credits Jacobs and colleagues and the Dominica field teams for [S06](../../SOURCES.md#s06-depth-and-posture). This diagnostic reuses only the method.
