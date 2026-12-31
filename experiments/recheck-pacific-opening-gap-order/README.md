# Pacific opening-gap corrections had limited coverage

T-4161 · @SeiOkami with Codex · [#5271](https://github.com/DenisSergeevitch/whales2human/pull/5271) · [Frozen plan](plan.md) · Exploratory reuse.

On the same 1,912 target rows from 25 dates and four connected survey blocks, a clan-specific neighbor correction reduced mean absolute log-gap error by **0.00284 in catalogue order** and **0.00453 in linked stamp order** over the corresponding common correction. The study required six blocks and two clans with at least five dates each. REG supplied 24 dates and SH supplied one. Both order comparisons are **inconclusive under the registered coverage rule**.

| Order | Type template | Pooled correction | Clan correction | Clan gain over pooled | 97.5% block interval for clan gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| S02 file | 0.12174 | 0.11717 | 0.11434 | +0.00284 | −0.00064 to +0.00765 |
| Linked stamps | 0.12174 | 0.12112 | 0.11659 | +0.00453 | −0.00071 to +0.01337 |

The gain of the clan correction over the type template was +0.00740 for catalogue order and +0.00515 for stamp order. Each estimate is below the registered 0.02 margin. These intervals describe the fitted catalogue comparison across just four blocks. Removing the busiest block (1,349 targets) changes the gains over pooled to +0.00328 and +0.00584. Across all single-block omissions these gains lie between +0.00056 and +0.00424 for catalogue order and +0.00024 and +0.00642 for stamp order. Relative to pooled, the clan correction gained, tied and lost on 903, 13 and 996 catalogue-order targets and 901, 12 and 999 stamp-order targets. Counts give each target one vote. Mean errors weight dates equally within blocks and blocks equally.

The two orders supplied different predecessors for 418 targets. On those targets the type-only error was 0.10763. The clan correction gave 0.10365 with the catalogue predecessor and 0.11632 with the stamp predecessor. These are fixed-prediction descriptive subsets with their own block and date weights. For 198 scored targets, the catalogue predecessor had a later stamp. For 253 the catalogue stamp difference exceeded 10 s in absolute value. For 168 the group contained S02 rows without an accepted stamp.

| First recorded exclusion | Rows |
| --- | ---: |
| Unresolved date or repertoire | 2,747 |
| Outside period or on a coarse-marking day | 10,414 |
| Missing or tied usable stamp | 4,620 |
| Linkage flag | 2 |
| Clan or type | 150 |
| Count or interval validity | 913 |
| Missing common predecessors or same-clan endpoints | 2,885 |
| Training form support | 422 |
| Training clan support | 172 |
| Scored | 1,912 |

The exclusion counts sum to 24,237 records including the scored targets. Retaining close duplicates left both the score and the exclusion counts unchanged. No near-copy pair survived the earlier acoustic endpoint and unique-stamp screens.

[#4161](https://github.com/DenisSergeevitch/whales2human/pull/4161) reported an all-date catalogue-order association against unrestricted date permutations. The present matched reconstruction uses oracle type, joint predecessor eligibility and held-block absolute error. It does not re-estimate that association. [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) and [#4503](https://github.com/DenisSergeevitch/whales2human/pull/4503) tested categorical repetition with the linked stamps. Here the endpoint is the continuous first marked interval. Hersh, Gero, Rendell, Cantor, Weilgart and the Pacific field and archive teams provided [S02](../../SOURCES.md#s02-pacific-codas). The stamps come from Bermant, Bronstein, Wood, Gero and Gruber's [S20](../../SOURCES.md#s20-final-interval-pretraining) Supplementary File S7 (CC BY 4.0) through @crimeacs's published join. The source rows describe the same recordings.

The coda type and clan labels may already use the target acoustic marks. Some recordings have unknown order within a timestamp and incomplete annotation. The comparison cannot identify a caller, a listener, or a listener response. A new test needs at least six survey blocks with comparable coverage across multiple independently assigned clans, as well as clock-checked and source-separated recordings.

## Replay

Use Python 3.11 or later. Supply the S02 v2 CSV from its original archive. Both commands verify the external CSV and the linked Git blob by SHA-256. The first writes private row locators, abstentions, predictions, losses and case weights. Keep that file off-tree. The checker rebuilds the sample and coefficients with graph traversal and rational gap comparisons, verifies each prediction and loss, and independently recomputes weighted scores, bootstrap intervals and block omissions.

```sh
python -I -B -X utf8 experiments/recheck-pacific-opening-gap-order/score.py ../private/pacific_coda_data.csv --audit ../private/opening-gap-cases.json
python -I -B -X utf8 experiments/recheck-pacific-opening-gap-order/check.py ../private/pacific_coda_data.csv --verify ../private/opening-gap-cases.json
```

Expect `primary: 1912 targets, 25 dates, 4 blocks` and `VERIFY primary: PASS (1912 targets)`. The same coverage and check apply to the replay that retains close duplicates.
