# T-680 · Pacific same-type pair forecasts had support in one area

2026-12-29 · @SeiOkami with Codex · [#4843](https://github.com/DenisSergeevitch/whales2human/pull/4843) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/bb89efb9611b561477d6c4067ac1ca58219920d4/experiments/pacific-pair-transfer/plan.md)

Earlier same-clan records from other areas gave a worse forecast of unordered same-type pairs than the same clan's average type frequencies alone. The paired Brier loss was **0.261698 with the clan correction versus 0.253665 for the marginal forecast**. The correction from other clans recorded locally gave 0.318993. Every scored date was in the Galápagos, across two linked year blocks. The plan required three areas and five blocks, so the transfer question remains open.

| Screen | Cells | Dates | Year blocks | Codas | Unordered pairs | Marginal Brier | Clan correction | Local correction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eight calls per cell | 45 | 24 | 2 | 1,146 | 30,903 | 0.253665 | 0.261698 | 0.318993 |
| June 1992–April 1993 omitted, refitted | 32 | 16 | 2 | 548 | 5,778 | 0.231987 | 0.240886 | 0.244000 |
| Five-call fallback | 81 | 33 | 4 | 1,704 | 39,458 | 0.252925 | 0.259415 | 0.298688 |

Each date contributes equally. Pairs share calls and dates share donors. The primary correction beat the marginal forecast on 7/24 dates and the local correction on 17/24. Its gains (rival minus clan loss) were −0.008033 and +0.057296. The descriptive 95% intervals, based on only two linked year blocks, were [−0.015078, +0.000294] and [+0.005542, +0.101087]. Dropping the date with the most calls gave −0.008004 and +0.052029. Omitting the Galápagos leaves zero scored dates. Excluding the coarse campaign also changes coverage. On that refitted panel the gain over the local correction shrank to +0.003114. The five-call fallback still had one area.

From 24,237 source rows, 37 had an invalid or conflicting date, 119 were linked to those rows through a repertoire key and 1,401 lacked required fields or fell outside the typed counts. No repeated eligible date/repertoire/coda key occurred. Of 1,264 retained date × area × clan × click-count cells, 641 fell below eight codas and 578 more lacked earlier paired donor support. The score command can write per-date gains and individual cell comparisons to a private path.

[#1933](https://github.com/DenisSergeevitch/whales2human/pull/1933) compared the two donor pools for individual type frequencies. Here both corrections start from one shared clan-frequency forecast and ask about extra same-date pairing. Both tests reuse [Hersh et al., Pacific S02 v2](../../SOURCES.md#s02-pacific-codas). The labels may reflect the repertoire used to name the clan, and the archive may sample recurring animals and uneven recording effort. The pair fraction uses no row order and measures no response. The next test needs several areas with two clans sampled under comparable field protocols in multiple years and clan labels assigned independently of the scored calls.

## Reproduce

Use Python 3.11+ and a local copy of the [S02 v2 input](https://osf.io/download/9hwmj/?version=2). Both scripts verify the plan's full SHA-256. The checker rebuilds linked dates with a separate grouping algorithm, computes the donor match probability by explicit cross-date pairs, and matches the scored cells, denominators and Brier losses.

```sh
python -I experiments/pacific-pair-transfer/score.py PATH_TO_PACIFIC_V2_CSV
python -I experiments/pacific-pair-transfer/check.py PATH_TO_PACIFIC_V2_CSV
```

Expect `INSUFFICIENT_COVERAGE` in the scorer and `Independent support and Brier gains agree.` in the checker.
