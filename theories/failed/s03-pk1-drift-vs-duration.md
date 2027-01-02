# T-4148 · Within-date coda duration vs. first-peak click-to-click difference (meandiff_pk1) in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4148](https://github.com/DenisSergeevitch/whales2human/pull/4148)
- **Frozen plan:** [`experiments/s03-pk1-drift-vs-duration/plan.md`](../../experiments/s03-pk1-drift-vs-duration/plan.md) (committed in `3378295a9` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-pk1-drift-vs-duration/score.py) · [`check.py`](../../experiments/s03-pk1-drift-vs-duration/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S03` (`codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631, T-4104, T-4106–T-4109.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03`, does coda duration (`codadur`) predict within-coda first-peak step difference (`meandiff_pk1`)? Across `23` qualifying dates (`687` codas), `P1` is **`0.0625`** (`15/23` positive dates, `p = 0.1938`, 95% CI `[-0.0326, 0.1491]`). Guards: `G1` `0.0033` (`U=22`, `p=0.9643`), `G2` `-0.0258` (`U=22`, `p=0.6636`), `G3` `-0.0174` (`U=12`, `p=0.8699`), `G4` `-0.0371` (`U=19`, `p=0.6503`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with finite `codadur > 0` and `meandiff_pk1` (`>= 6` codas/date).) | 23 | 687 | `0.0625` | `0.1938` | `15/23` | `[-0.0326, 0.1491]` |
| **`G1`** (Restricted to `mismatchN == 0`.) | 22 | 369 | `0.0033` | `0.9643` | `11/22` | `[-0.1293, 0.1274]` |
| **`G2`** (Restricted to `nClicks >= 5`.) | 22 | 381 | `-0.0258` | `0.6636` | `13/22` | `[-0.1370, 0.0814]` |
| **`G3`** (Restricted to `autovbycoda == 'a'`.) | 12 | 115 | `-0.0174` | `0.8699` | `5/12` | `[-0.2266, 0.1995]` |
| **`G4`** (Restricted to `autovbycoda == 'i'`.) | 19 | 222 | `-0.0371` | `0.6503` | `9/19` | `[-0.1929, 0.1121]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Longer codas spanning more head rotation or off-axis beam shift across clicks.
- **Next decisive test:** Test click-to-click spectral drift on calibrated DTAG audio with known head orientation.

## Reproduction

```bash
python3 -I experiments/s03-pk1-drift-vs-duration/score.py --self-test
python3 -I experiments/s03-pk1-drift-vs-duration/score.py --data-dir "$D" --json-out "$D/t4148.json"
python3 -I experiments/s03-pk1-drift-vs-duration/check.py --data-dir "$D" --score-json "$D/t4148.json"
```
