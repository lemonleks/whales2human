# M26 · Ascent and marked pursuit within encounters

@eugeneasib with OpenAI Codex. The C1 agent reconstructed aggregate cells, wrote the offline calculation and checker, and interpreted the contrasts. This exploratory retrospective audit follows the supplied [plan](plan.md). No public preregistration is claimed. No changes to the hypothesis, criterion, source rows or exclusions were made.

## Evidence and credit

The only numerical input is [T-5371 by @SeiOkami with OpenAI Codex](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/experiments/recheck-ascent-before-companion-pursuit/README.md) ([PR 5371](https://github.com/DenisSergeevitch/whales2human/pull/5371)). Its six Norwegian encounters also underlie [PR 4646](https://github.com/DenisSergeevitch/whales2human/pull/4646), which used a short buzz and three outcomes on 398 forecasts. Those forecasts are outside this calculation.

Per the [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/SOURCES.md#s2648r-norwegian-sound-intervals), T-5371 used RC and BUZZ intervals adapted in #3107 and minute depth and session information in #3847 from [S2648R v1](https://doi.org/10.17605/osf.io/g698z), supplementary material by Alec Burslem, Patrick Miller and Saana Isojunno ([article](https://doi.org/10.1002/eap.70382)). Credit the Norwegian and 3S-2019-OPS field and acoustic audit teams. The underlying deposit is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain attribution, link the license and indicate changes. M26 derives counts, weights and omissions from published aggregates only. No original records are distributed. Repository materials retain their own terms.

## Offline reproduction

Place this directory at `experiments/w2h50-m26/` with sibling `experiments/inputs/`. From an existing byte-preserving snapshot of GitHub repository `DenisSergeevitch/whales2human` at commit `a51690aabe843a498875925174fefc6266130ea3`, copy only `experiments/recheck-ascent-before-companion-pursuit/README.md` under `experiments/inputs/public/`, retaining that entire relative path. The Git blob is `2b7c5f09f92edb332e5d53d2bd6ad316bd75e7a4`. Preserve line endings and verify 5,766 bytes and SHA-256 `4c13bbf6f335350b0086372fc14bf49490b80c94a9812c9b821a2ef6df8b62aa`. Python 3.10+ standard library only. Run from repository root.

```sh
python -I -B experiments/w2h50-m26/run.py
python -I -B experiments/w2h50-m26/check.py
```

In the local task layout use `python -I -B bundle/run.py` then `python -I -B bundle/check.py`. The first writes sibling `results/`. The second reads those exports, verifies exact arithmetic with another parsing and calculation method, tests synthetic controls and ends with `W2H_OK_M26` on success.

## Question and criterion

Known beforehand were 484 decisions, 230 marked pursuits within 120 seconds, 10/23 after onset versus 220/461 otherwise, and equal-date forecast log loss rising from 0.656983 to 0.657641 nats (gain −0.000658). The hypothesis predicts lower pursuit frequency after onset within encounters. Success requires six reconciled tables, weights, decomposition and all single omissions including sign checks in either direction. Invalid margins or undefined group rates halt the calculation.

* `tables.csv` gives one flattened 2 × 2 per encounter. Hit means marked pursuit and miss means no marked pursuit. Exposure is a new sustained ascent on A at a decision for searching B.
* `weights.csv` gives full and retained encounters for each omission. Group 1 denotes onset and group 0 all other decisions. Each w is the encounter share of its group, p its within-group rate and u the reciprocal encounter count. D sums weighted rate differences and M averages within-encounter differences. X sums 100(w1−u)p1 and Y sums −100(w0−u)p0. Their sum equals D−M in percentage points. This depends on the equal-encounter reference.
* `contrasts.csv` gives onset and other pursuit counts a and c over n1 and n0. The full row uses `none`. Signs use exact fractions before decimal export.

Expect D −4.2441 pp, M −2.1411 pp and composition −2.1030 pp. Omitting 2019-09-01 reverses both, omitting 2019-09-16 reverses M alone. Four of six encounter differences are positive. Sparse onsets and repeated search trains limit interpretation. These contrasts neither estimate predictive gain nor establish communication, causality or independent replication.
