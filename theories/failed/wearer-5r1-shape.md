# Does 5R1 timing shape carry across the wearer's next coda?

2026-12-31 · T-4206 · @SeiOkami with OpenAI Codex · [#5399](https://github.com/DenisSergeevitch/whales2human/pull/5399)

**The frozen prediction failed on eight reused Dominica dates.** Across 93 adjacent same-wearer 5R1 pairs, the absolute difference in log final-to-opening gap ratio averaged **0.145371**, compared with **0.140058** after assigning ratios to different call positions within the same wearer's one-minute bout block. Improvement was **−0.005313** (95% date bootstrap −0.016861 to +0.003738, one-sided permutation p = .7242). The upper bound is below the plan's target of +0.02 for these blocks and dates.

[The plan](../../experiments/recheck-wearer-5r1-shape/plan.md) was frozen at `11c82f7e538fe7bada548cb03e7eb616ee92cc36`. The scorer and independent recount were committed in `bfaae7c5c41562bd3594905fa50dbaa1dd49c5a4` before calculating the comparison. The recount rebuilt both sets of edges, expected shuffle distances and edge weights. It used decimal clock arithmetic and computed expected distances from sorted ratios. The scorer also checks a synthetic sequence where order matters and a sequence where the two means agree.

| Comparison | Dates | Pairs | Observed difference (95% interval) | Expected under local shuffle (95% interval) | Improvement (95% interval) |
| --- | ---: | ---: | --- | --- | --- |
| Frozen primary | 8 | 93 | 0.145371 (0.106087 to 0.203314) | 0.140058 (0.105186 to 0.195722) | −0.005313 (−0.016861 to +0.003738) |
| Restore shared-click rows only | 9 | 112 | 0.139053 (0.101181 to 0.192716) | 0.135619 (0.101970 to 0.186834) | −0.003434 (−0.012208 to +0.003606) |

The primary comparison uses 24 blocks containing 127 unique shuffle slots. The 93 pairs use 121 unique endpoints, 65 of them twice. Forty-eight pairs are closer than their block's expected distance and 45 are farther. Three of eight dates show positive improvement. The largest date supplies 28 pairs (30.1%) and gets one eighth of the estimate. Dropping it gives −0.007779. Every single-date omission gives a negative estimate (−0.007779 to −0.000276).

The tagged-wearer annotations come from [S19A](../../SOURCES.md#s19a-retagged-deployment), by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant using Dominica Sperm Whale Project recordings. Five development dates and three spent dates contribute to the primary score. Of the 247 labeled focal 5R1 rows, 59 were on other tags than the one selected per date. Among rows on selected tags, 23 were excluded for disputed copies, 14 for shared marks and five for tag-off timing. A row can meet more than one screen. Excluded wearer rows interrupt adjacency. The raw inputs and case-level values stay off-tree.

The [parent finding](../current/s01-5r1-rubato-shape-lag1-perm.md) concerns calendar-date comparisons. It used the catalogue, and [#4716](https://github.com/DenisSergeevitch/whales2human/pull/4716) checked the clock on the overlapping years. This follow-up asks whether order adds similarity within a single wearer's minute of a bout, with both opportunities already labeled 5R1. The confidence interval resamples dates and treats them as exchangeable. Wearers can recur, and gaps in annotation can hide actual calls. The result concerns these completed annotated codas and this local comparison. The next test needs new deployments with independently checked callers and multiple well-covered minutes per caller.

## Replay

From the repository root, use the pinned S19A CSV stored as `../private/retag.csv` or substitute its path. The scripts read the three fault tables from the commit listed in the plan, which must be in the checkout's Git history. Use Python with its standard library.

```sh
python -I -B experiments/recheck-wearer-5r1-shape/score.py ../private/retag.csv
python -I -B experiments/recheck-wearer-5r1-shape/check.py ../private/retag.csv
```

Expect `PRIMARY FAILED_TARGET dates=8 edges=93` and `CHECK_PASS primary dates=8 cases=93 edge_null_and_weight_agree`.
