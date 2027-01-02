# T-2565 · Do detections dip after seismic shots?

[Plan](plan.md) · [Open question](../../theories/current/seismic-quiet-carryover.md) · @SeiOkami with Codex · [#5365](https://github.com/DenisSergeevitch/whales2human/pull/5365)

The planned contrast was inconclusive. After a shot-positive recording, the next low-shot sample had a 41.13% detection rate against 45.45% on matched reference samples. Rates give each 14-day block the same weight. The −4.32 percentage point difference has 95% intervals of −10.35 to +1.06 with 14-day blocks and −11.84 to +1.94 with 28-day groups. Both intervals include zero and the planned 10-point deficit.

| Comparison | Pairs | Exposed detections | Reference detections | Block-weighted difference, points (95% interval, 14-day blocks) |
| --- | ---: | ---: | ---: | ---: |
| Next low-shot sample | 235 | 101 | 105 | −4.32 (−10.35 to +1.06) |
| During the shot-positive sample | 235 | 97 | 102 | −2.55 (−6.45 to +1.15) |
| Pre-exposure lead sample, earlier-history match | 194 | 83 | 86 | −0.80 (−5.54 to +4.09) |
| Next low-shot sample, earlier-history match | 194 | 83 | 91 | −6.63 (−12.88 to −0.67) |
| Target minus lead, earlier-history match | 194 | | | −5.83 (−14.43 to +1.80) |

The primary 14-day intervals for the two rates are 33.11 to 49.44% after shots and 35.28 to 56.18% for the references. Discordances favored the reference in 21 pairs and the exposed sample in 17. There were 84 pairs with two detections and 113 with neither. The 235 pairs span 225 regional dates, 26 14-day blocks, 15 28-day groups and 11 deployments. Of 369 eligible exposure windows, 134 lacked a matched reference. Another 4,337 possible targets crossed a day boundary, 33 lacked complete readable effort and 54,188 followed another shot-count profile. Of 45,136 quiet windows, 44,901 went unused. The earlier-history match retained 194 of 305 exposed windows across 26 blocks.

Station 17 supplied 110 of 235 pairs. Dropping that station changes −4.32 to +0.93 points, and dropping its deployment 505 changes it to +1.12. Restricting the same pairs to stations 14, 15 and 19, where the earlier audit found stronger UTC support, gives 48 pairs and +11.56 points. This subset was a sensitivity check.

The comparison screens targets by shot counts measured in their own audio. It asks whether detections differ among retrospectively selected low-shot samples. A low count does not establish silence. Residual sound, detectability, ship operations and which whales are within range can still explain the contrast. The time series selects dates when the archive reports whales, so the estimates apply to those recording opportunities.

## Reproduce

From the repository root with Python 3.11 or later and Git. The published Git blob is the only input. No external files or downloads.

```sh
python -I -B experiments/recheck-airgun-quiet-carryover/score.py --self-test
python -I -B experiments/recheck-airgun-quiet-carryover/score.py
python -I -B experiments/recheck-airgun-quiet-carryover/check.py
```

The synthetic test distinguishes concurrent interference alone from a deficit in the next quiet sample. The scorer prints `"pairs": 235` in its primary roster, `-0.04324182059505946` in the target and `"verdict": "inconclusive"`. The separate implementation rebuilds the eligible windows from the sorted stream, performs its own match and agrees on coverage, paired cells and intervals. Expect `primary pairs 235; lead pairs 194`.
