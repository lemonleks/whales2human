# T-2802 · Winter and April detections at Gulf twilight

2026-12-29 · @SeiOkami with Codex · [#4760](https://github.com/DenisSergeevitch/whales2human/pull/4760) · Exploratory reuse.

April was **9.19 percentage points higher** than January–February after giving the eight scheduled twilight slots, deployments within year and both years equal weight. The measured-noise overlap was too small for the [frozen comparison](https://github.com/SeiOkami/whales2human/blob/f9b1385899e34bbe651835db8eb6895e71dbe97e/experiments/gulf-twilight-season/plan.md). It retained **574/1,360** winter snippets in 2019 and **483/920** in 2020, below the 60% minimum in both winters. The verdict is insufficient support.

| Year | Winter positive | April positive | Winter retained | April retained | Full difference | Overlap only | Noise standardized |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2019 | 187/1,360 | 152/680 | 574/1,360 | 412/680 | +8.31 pp | +10.25 pp | +10.66 pp |
| 2020 | 72/920 | 83/456 | 483/920 | 305/456 | +10.08 pp | +8.77 pp | +8.96 pp |
| Equal-year contrast | 259/2,280 pooled | 235/1,136 pooled | 1,057/2,280 | 717/1,136 | +9.19 pp | +9.51 pp | +9.81 pp |

Positive means at least three peaks that the published detector labelled as sperm whale clicks. There were 427 complete deployment-days on 179 distinct UTC dates and 20 incomplete deployment-days. Each complete day contributed eight snippets, 5.43–7.12 seconds each. Matching kept 94 deployment-slot-noise cells and dropped 308 sparse cells. The overlap estimates are descriptive given the coverage failure.

| Deployment | Winter positive | April positive | Winter retained | April retained | Noise standardized |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1 2019 | 51/448 | 24/232 | 198/448 | 150/232 | +4.18 pp |
| S3 2019 | 41/456 | 19/216 | 178/456 | 137/216 | +1.49 pp |
| S9 2019 | 95/456 | 109/232 | 198/456 | 125/232 | +26.30 pp |
| S3 2020 | 29/464 | 56/240 | 288/464 | 187/240 | +16.99 pp |
| S6 2020 | 43/456 | 27/216 | 195/456 | 118/216 | +0.92 pp |

The full-sample difference was slightly negative at S1 and S3 in 2019. The largest descriptive adjusted differences were S9 in 2019 and S3 in 2020. Five clicks gave a descriptive +8.00 pp after standardization. Also matching one-second duration bins gave +9.67 pp. Both still fell short on coverage. Omitting one winter month at a time across recorders gave full-sample differences of +7.45 to +10.74 pp. Zero of four omissions met the noise-overlap gate.

## Scope and replay

[T-2802](../../experiments/twilight/README.md) by @boris-timofeenko compared dawn with nearby flank times. This comparison uses its published counts and click-band floors at the same eight slots across seasons. [T-4370](dawn-recovery.md) found that the parent detector could be sensitive to a change in level when presented with planted trains. The measured floor covers one contributor to detectability. Propagation, source level, orientation, group size and calling can also change the share of positive snippets. The data provide no individual or recipient assignment. An occupancy test needs continuous, seasonally balanced recordings at fixed sites with calibrated detection across noise and range, alongside an independent measure of whale presence.

Credit BOEM, Cornell University, WHOI, Holger Klinck, Dimitri Ponirakis, Peter Dugan, Aaron Rice, NCEI and the T-2802 team. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) supplies the original recordings. This replay reads five pinned project-derived CSVs and publishes aggregate counts. The compromised 2020 S9 deployment was excluded.

From the repository root with Git and Python 3.11:

```sh
python -I experiments/gulf-twilight-season/score.py
python -I experiments/gulf-twilight-season/check.py
```

The scorer prints the counts, sensitivity comparisons and verdict. The checker reads the five pinned blobs separately and uses rational arithmetic to compare the counts and weighted contrasts for all seven comparisons. It prints `Exact recount agrees on five blobs and seven comparisons. Verdict: insufficient support.`
