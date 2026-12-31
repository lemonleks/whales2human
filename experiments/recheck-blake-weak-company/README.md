# T-2564 · Weak companion clicks at Blake switches

**Fourteen of 95 detected changes in company had assigned clicks from the same companion on both sides.** The tracker listed 1–14 companion clicks in the apparently solo minute. Ten of those switches had a matched stable-company comparison. On common date support, excluding the weak positive cases shifted the pooled pace estimate by **−0.99 log points** (95% block interval −3.27 to +0.81). The size of their contribution remains uncertain.

30 December 2026 · @SeiOkami with OpenAI Codex · [#5162](https://github.com/DenisSergeevitch/whales2human/pull/5162) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/f82747557369bbca429a2ddcca05fc8f6e43e89e/experiments/recheck-blake-weak-company/plan.md)

## What the tracker recorded

[T-2564's matched within-track comparison](../../theories/current/crowd-pace-switches.md) classified the number of companions in each minute using a 15-click minimum. We rebuilt every switch and looked up the same recording-local companion in the adjacent minute on the side classified as zero.

| Switch | All | 1–14 clicks | Explicit zero | Missing row |
| --- | ---: | ---: | ---: | ---: |
| Gain, eligible | 34 | 10 | 3 | 21 |
| Gain, matched | 30 | 7 | 2 | 21 |
| Loss, eligible | 61 | 4 | 0 | 57 |
| Loss, matched | 42 | 3 | 0 | 39 |

All 14 weak positives had exported directions at least 15° apart from the focal track. Three losses had assigned clicks from the same companion in both adjoining minutes as well. The other 11 weak positives had a missing row on one side of the bracket. For example, at BLE2019-705 recording `20200706T115958Z`, focal track 1 loses qualifying company after minute 5. Companion track 2 still has six assigned clicks in minute 6 and positive counts in minutes 5 and 7. That case gives +59.63 log points against its 11 stable-company controls. The local track assignments and minute bins leave source identity and click order unresolved.

## Pace comparison

The comparison subtracts the prior pace change and the original stable-company control median. Effects are signed so a positive value indicates faster focal clicks with detected company. The shift compares the reduced and original estimates on the same direction-by-date cells, using the original date blocks. The full original and reduced estimates have different support.

| Estimate (log points) | Gain | Loss | Pooled |
| --- | ---: | ---: | ---: |
| Original | −0.86 | +6.81 | +2.98 |
| Original on common date support | −0.60 | +8.44 | +3.92 |
| After excluding 1–14 clicks | −0.79 | +6.64 | +2.92 |
| Paired shift | −0.19 | −1.80 | −0.99 |

Exclusion leaves 62 matched cases and drops three gain and two loss date cells. The common support has 15 blocks per direction. The pooled shift across one-block omissions ranges from −1.51 to −0.10. Excluding the BLE2018-384 hourly hum window gives the same paired shift at the printed precision, with 68 matched cases before excluding weak positives. The 95% interval crosses zero and extends beyond the planned margin of 2.12 log points.

These are reused [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) exports from [T-2986](../../tools/whale-minutes.md) by @lemonleks with @abarsegov's tracker, from the University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI. Weak assigned counts can reflect changes in click output, masking or direction. A zero or missing row leaves actual company unresolved. A useful next test would follow the same companion across detector gaps on synchronized receivers and measure the focal interval independently.

## Replay

Run from the repository with Python 3.11+ and the pinned Git objects. No source data are downloaded. The independent check reconstructs switch opportunities with the alternate track-first implementation, looks up each companion in the minute rows and recomputes the date-block contrasts. The last command lists every eligible case, including the 23 without any control, with click category, previous pace change and signed effect.

```sh
python -I experiments/recheck-blake-weak-company/score.py
python -I experiments/recheck-blake-weak-company/check.py
python -I experiments/recheck-blake-weak-company/score.py --cases
```
