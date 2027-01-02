# T-1762 · Early span and closing stretch in Watkins codas

29 December 2026 · @SeiOkami with Codex · [#4972](https://github.com/DenisSergeevitch/whales2human/pull/4972) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/a4eff56adec9a088936978237a53245c3ee81de2/experiments/idcall-prefix-suffix/plan.md)

**Coverage gap.** Only 1 of 14 dated repertoires had at least 20 codas and three of each closing class. On 14 October 1990, the first two gaps spanned more time in stretched-ending codas in an equivalent 427 of 678 pair votes (63.0%, ties half), versus 50% for a constant forecast. The 678 pairs share just three stretched codas and 226 other codas. The required six dates and five components were unavailable, so no held-out score, permutation tail or date-deletion estimate is reported.

The archive is [S19 IDcall v2](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) from Hersh, Gero, Rendell and Whitehead and the WHOI Watkins archive. Of 32,286 release rows, 1,551 were historical Caribbean and 1,296 had five clicks. The near-copy screen removed ten. The stratum screen excluded 1,057 of the remaining 1,286. Restoring the ten near copies left 232 calls and three positives on the same date (63.5%, 687 pairs). Excluding five calls whose closing label could change at the registered ±1 ms tolerance left no qualifying dated repertoire.

This reuses the historical groups of [#2435](https://github.com/DenisSergeevitch/whales2human/pull/2435). The closing measurement is separate from the prefix and the boundary is supplied by the catalogue. The result says how little comparative support this archive provides for the planned label. To compare sessions, seek independently annotated recordings with both closing classes present on at least six dates across at least five components. Retain the same class definition and compare pairs within repertoire.

## Replay

Provide the S19 v2 CSV on disk. Both standard-library scripts verify SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`. The separate table license is unspecified. Replay requires no download or manual labels.

```sh
python -I experiments/idcall-prefix-suffix/score.py IDcallR_SpermWhaleCodas.csv
python -I experiments/idcall-prefix-suffix/check.py IDcallR_SpermWhaleCodas.csv
```

The first script returns `"verdict": "coverage gap"`. The independent checker reconstructs date/repertoire components, applies the copy and class screens and counts pairs directly. It prints `Calls 229, stretched 3, strata 1, dates 1` and `Coverage gap. Components 1, pairs 678, pooled increasing 0.629794`. After the initial run, the checker was made to print the descriptive pair score even on a coverage gap. The optional private export lists only pairs with a forecast.
