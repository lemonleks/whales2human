# T-4108 · Within-date coda duration vs. within-coda first-peak dispersion (meandist_pk1) in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4108](https://github.com/DenisSergeevitch/whales2human/pull/4108)
- **Frozen plan:** [`experiments/s03-pk1-dispersion-vs-duration/plan.md`](../../experiments/s03-pk1-dispersion-vs-duration/plan.md) (committed in `3338bd30a` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-pk1-dispersion-vs-duration/score.py) · [`check.py`](../../experiments/s03-pk1-dispersion-vs-duration/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S03` (`s03_galapagos_2023.csv` / `codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks on `S03`: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03`, does coda duration (`codadur`) predict within-coda first-peak frequency dispersion (`meandist_pk1`)? Across `23` qualifying recording dates (`687` codas), `P1` is **`0.1206`** (`15/23` positive dates, `p = 0.0266`, 95% CI `[0.0212, 0.2178]`). Guards: `G1` `0.0662` (`U=22`, `p=0.3468`), `G2` `0.0534` (`U=22`, `p=0.4121`), `G3` `0.1182` (`U=12`, `p=0.2910`), `G4` `0.0112` (`U=19`, `p=0.9156`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with finite positive `codadur` and finite `meandist_pk1 >= 0` (`>= 6` codas/date).) | 23 | 687 | `0.1206` | `0.0266` | `15/23` | `[0.0212, 0.2178]` |
| **`G1`** (Restricted to `mismatchN == 0` (`>= 6` codas/date).) | 22 | 369 | `0.0662` | `0.3468` | `14/22` | `[-0.0671, 0.1994]` |
| **`G2`** (Restricted to `nClicks >= 5` (`>= 6` codas/date).) | 22 | 381 | `0.0534` | `0.4121` | `14/22` | `[-0.0756, 0.1745]` |
| **`G3`** (Restricted to `autovbycoda == 'a'` (`>= 6` codas/date).) | 12 | 115 | `0.1182` | `0.2910` | `7/12` | `[-0.0836, 0.3162]` |
| **`G4`** (Restricted to `autovbycoda == 'i'` (`>= 6` codas/date).) | 19 | 222 | `0.0112` | `0.9156` | `10/19` | `[-0.1868, 0.1912]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Head rotation or movement over longer codas causing greater off-axis spectral variation, or larger click count inflating dispersion estimates.
- **Next decisive test:** Test within-coda spectral dispersion vs. duration at fixed click count and controlled off-axis angle on new encounters.

## Reproduction

```bash
python3 -I experiments/s03-pk1-dispersion-vs-duration/score.py --self-test
python3 -I experiments/s03-pk1-dispersion-vs-duration/score.py --data-dir "$D" --json-out "$D/t4108.json"
python3 -I experiments/s03-pk1-dispersion-vs-duration/check.py --data-dir "$D" --score-json "$D/t4108.json"
```
