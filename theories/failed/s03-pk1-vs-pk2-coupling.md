# T-4104 · Within-date coupling between first and second spectral peaks (mean_pk1 vs. mean_pk2) in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4104](https://github.com/DenisSergeevitch/whales2human/pull/4104)
- **Frozen plan:** [`experiments/s03-pk1-vs-pk2-coupling/plan.md`](../../experiments/s03-pk1-vs-pk2-coupling/plan.md) (committed in `235cb6e2c` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-pk1-vs-pk2-coupling/score.py) · [`check.py`](../../experiments/s03-pk1-vs-pk2-coupling/check.py) (`CHECK_PASS max_diff=1.110e-16`)
- **Dataset & earlier looks:** Reused `S03` (`s03_galapagos_2023.csv` / `codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks on `S03`: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03`, does primary spectral peak frequency (`mean_pk1`) correlate monotonically with secondary spectral peak frequency (`mean_pk2`) across codas with both peaks measured? Across `23` qualifying recording dates (`551` codas), `P1` is **`0.6915`** (`23/23` positive dates, `p = 0.0001`, 95% CI `[0.6173, 0.7565]`). Guards: `G1` `NA` (`U=0`, `p=NA`), `G2` `0.7965` (`U=19`, `p=0.0001`), `G3` `0.6954` (`U=22`, `p=0.0001`), `G4` `0.7965` (`U=19`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with finite positive `mean_pk1` and `mean_pk2` (`>= 6` codas/date).) | 23 | 551 | `0.6915` | `0.0001` | `23/23` | `[0.6173, 0.7565]` |
| **`G1`** (Restricted to `autovbycoda == 'a'` (`>= 6` codas/date).) | 0 | 0 | `NA` | `NA` | `0/0` | `NA` |
| **`G2`** (Restricted to `autovbycoda == 'i'` (`>= 6` codas/date).) | 19 | 222 | `0.7965` | `0.0001` | `19/19` | `[0.7298, 0.8563]` |
| **`G3`** (Restricted to `nClicks >= 5` (where `nClicks = 1 + count(ICI1..ICI25 > 0)`) (`>= 6` codas/date).) | 22 | 325 | `0.6954` | `0.0001` | `22/22` | `[0.6041, 0.7801]` |
| **`G4`** (Restricted to `mismatchN == 0` (`>= 6` codas/date).) | 19 | 222 | `0.7965` | `0.0001` | `19/19` | `[0.7296, 0.8570]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Shared recording-date hydrophone/propagation coloration, vocal-tract size of a dominant whale on that date, or automated peak-picker harmonics.
- **Next decisive test:** Test whether first- and second-peak frequencies co-vary within the same tagged individual across independent encounters after controlling for off-axis beam angle.

## Reproduction

```bash
python3 -I experiments/s03-pk1-vs-pk2-coupling/score.py --self-test
python3 -I experiments/s03-pk1-vs-pk2-coupling/score.py --data-dir "$D" --json-out "$D/t4104.json"
python3 -I experiments/s03-pk1-vs-pk2-coupling/check.py --data-dir "$D" --score-json "$D/t4104.json"
```
