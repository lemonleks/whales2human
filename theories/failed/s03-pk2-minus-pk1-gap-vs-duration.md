# T-4149 · Within-date coda duration vs. spectral peak spacing (mean_pk2 - mean_pk1) in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4149](https://github.com/DenisSergeevitch/whales2human/pull/4149)
- **Frozen plan:** [`experiments/s03-pk2-minus-pk1-gap-vs-duration/plan.md`](../../experiments/s03-pk2-minus-pk1-gap-vs-duration/plan.md) (committed in `ee9d805b3` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-pk2-minus-pk1-gap-vs-duration/score.py) · [`check.py`](../../experiments/s03-pk2-minus-pk1-gap-vs-duration/check.py) (`CHECK_PASS max_diff=2.082e-17`)
- **Dataset & earlier looks:** Reused `S03` (`codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631, T-4104, T-4106–T-4109.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03`, does coda duration (`codadur`) predict the spectral peak spacing (`mean_pk2 - mean_pk1`) across codas with both peaks measured? Across `23` qualifying dates (`551` codas), `P1` is **`-0.0342`** (`11/23` positive dates, `p = 0.5759`, 95% CI `[-0.1508, 0.0584]`). Guards: `G1` `0.0746` (`U=19`, `p=0.2595`), `G2` `0.0876` (`U=22`, `p=0.1566`), `G3` `NA` (`U=0`, `p=NA`), `G4` `0.0746` (`U=19`, `p=0.2550`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with finite positive `codadur`, `mean_pk1`, `mean_pk2` (`>= 6` codas/date).) | 23 | 551 | `-0.0342` | `0.5759` | `11/23` | `[-0.1508, 0.0584]` |
| **`G1`** (Restricted to `mismatchN == 0`.) | 19 | 222 | `0.0746` | `0.2595` | `11/19` | `[-0.0496, 0.1934]` |
| **`G2`** (Restricted to `nClicks >= 5`.) | 22 | 325 | `0.0876` | `0.1566` | `11/22` | `[-0.0292, 0.2000]` |
| **`G3`** (Restricted to `autovbycoda == 'a'`.) | 0 | 0 | `NA` | `NA` | `0/0` | `NA` |
| **`G4`** (Restricted to `autovbycoda == 'i'`.) | 19 | 222 | `0.0746` | `0.2550` | `11/19` | `[-0.0488, 0.1937]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type or vocal-clan mixture within a date, or peak-picker availability bias (`T-229`).
- **Next decisive test:** Test spectral peak spacing vs. duration within single tagged individuals on independent encounters.

## Reproduction

```bash
python3 -I experiments/s03-pk2-minus-pk1-gap-vs-duration/score.py --self-test
python3 -I experiments/s03-pk2-minus-pk1-gap-vs-duration/score.py --data-dir "$D" --json-out "$D/t4149.json"
python3 -I experiments/s03-pk2-minus-pk1-gap-vs-duration/check.py --data-dir "$D" --score-json "$D/t4149.json"
```
