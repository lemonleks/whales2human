# Short Gulf calls and exact-millisecond ICI heaping

**Decision: under-supported; no detector-quantization claim.** The precommitted comparison yielded 7 matched pairs from 4 hours and 4 dates, below its minimum of 15 pairs and 5 hours. The exact-1-ms grid fraction was 0.0357 in rejected calls and 0.0000 in judge-positive calls (paired difference +0.0357; encounter-bootstrap 95% interval 0.0000–0.0577). Omitting the largest hour gave 0.0000.

The result comes from published, previously examined Gulf S6 detector and blind-card derivatives. The independent checker reproduced all seven pairs and the interval. See the [frozen plan](gulf-interval-heaping-plan.md), [scorer](gulf_interval_heaping.py), and [independent check](gulf_interval_heaping_check.py). The linked Draft PR is [#2046](https://github.com/DenisSergeevitch/whales2human/pull/2046).

The comparison holds hour, click count, coarse level and the predeclared four-click motif fixed, and excludes the first and last 120 seconds of each hourly file. It does not control every acoustic property. A real rhythm or another upstream processing step could also produce integer-millisecond gaps; judge rejection is not ground truth.

## Review checks and export precision

2026-12-24 · [Review 6488420338](https://github.com/DenisSergeevitch/whales2human/pull/2046#pullrequestreview-6488420338). The entire matched difference comes from one 79.0 ms interval on rejected card 0091. The other six pairs tie at zero. If the tenths digit of an exported interval is uniform, one of its ten possible values yields a whole millisecond, a 10% reference rate. The pooled eligible rates before matching are 43/442 (9.7%) among rejected calls and 12/167 (7.2%) among positives. Across all 2,761 exported four- and five-click codas, 907/9,339 gaps (9.7%) are whole milliseconds. These are descriptive per-gap rates. The frozen result instead weights each matched pair equally.

In [the detector code](gulf_codas.py), `clicks` downsamples the 197,368 Hz recording to 98,684 Hz, then locates an integer sample peak `p` and records its time as `zero + p / Q`. The resulting step is about 0.0101 ms. `stretch` differences the selected peak times and formats the gap values to one decimal millisecond only on export. The detected positions and call selection have no 1 ms binning step. A whole-millisecond exported gap is therefore compatible with ordinary rounding of a fine-grid interval. The reviewed result remains under-supported.

## Frozen comparison details

Four dates pass the three-date minimum. Seven pairs and four hours fall short of their respective minima of 15 and five. This includes four separate encounter IDs. The pair difference is rejected minus positive.

| Rejected card | Positive card | Hour UTC | Clicks | Rejected fraction | Positive fraction | Difference |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 0091 | 0305 | 2018-07-04T00:52:24 | 5 | 0.2500 | 0.0000 | +0.2500 |
| 0251 | 0717 | 2018-07-04T00:52:24 | 4 | 0.0000 | 0.0000 | 0.0000 |
| 0551 | 0119 | 2018-07-04T00:52:24 | 5 | 0.0000 | 0.0000 | 0.0000 |
| 0691 | 0408 | 2018-07-04T00:52:24 | 4 | 0.0000 | 0.0000 | 0.0000 |
| 0730 | 0562 | 2018-09-09T22:24:54 | 5 | 0.0000 | 0.0000 | 0.0000 |
| 0188 | 0227 | 2018-09-18T06:28:53 | 4 | 0.0000 | 0.0000 | 0.0000 |
| 0576 | 0074 | 2018-09-19T10:29:27 | 4 | 0.0000 | 0.0000 | 0.0000 |

| Matched hour UTC | Pairs | Mean difference |
| --- | ---: | ---: |
| 2018-07-04T00:52:24 | 4 | +0.0625 |
| 2018-09-09T22:24:54 | 1 | 0.0000 |
| 2018-09-18T06:28:53 | 1 | 0.0000 |
| 2018-09-19T10:29:27 | 1 | 0.0000 |

| Matched date | Pairs | Mean difference |
| --- | ---: | ---: |
| 2018-07-04 | 4 | +0.0625 |
| 2018-09-09 | 1 | 0.0000 |
| 2018-09-18 | 1 | 0.0000 |
| 2018-09-19 | 1 | 0.0000 |

| Judge category | Eligible calls | Matched calls | Unmatched calls | Whole-ms gaps among eligible | Whole-ms gaps among unmatched |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rejected | 129 | 7 | 122 | 43/442 | 42/418 |
| Positive | 52 | 7 | 45 | 12/167 | 12/143 |
| Total | 181 | 14 | 167 | 55/609 | 54/561 |

Both programs list the unmatched card IDs and reproduce the new pooled counts and the one matched whole-millisecond gap.

```sh
python -I -X utf8 experiments/gulf_interval_heaping.py
python -I -X utf8 experiments/gulf_interval_heaping_check.py
```
