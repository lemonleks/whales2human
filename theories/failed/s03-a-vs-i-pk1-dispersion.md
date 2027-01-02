# T-4152 · Within-date first-peak dispersion ratio of 'a'-vowel vs. 'i'-vowel codas in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4152](https://github.com/DenisSergeevitch/whales2human/pull/4152)
- **Frozen plan:** [`experiments/s03-a-vs-i-pk1-dispersion/plan.md`](../../experiments/s03-a-vs-i-pk1-dispersion/plan.md) (committed in `3ca1e3093` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-a-vs-i-pk1-dispersion/score.py) · [`check.py`](../../experiments/s03-a-vs-i-pk1-dispersion/check.py) (`CHECK_PASS max_diff=2.220e-16`)
- **Dataset & earlier looks:** Reused `S03` (`codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631, T-4104, T-4106–T-4109.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03` having `>= 3` `'a'`-vowel and `>= 3` `'i'`-vowel codas (`autovbycoda`), does within-coda first-peak dispersion (`meandist_pk1`) differ systematically between `'a'` and `'i'` codas (`ln(median_dist_a / median_dist_i)`)? Across `14` qualifying dates (`241` codas), `P1` is **`-1.3456`** (`1/14` positive dates, `p = 0.0006`, 95% CI `[-1.8515, -0.8808]`). Guards: `G1` `-1.3760` (`U=11`, `p=0.0014`), `G2` `-1.3456` (`U=14`, `p=0.0003`), `G3` `-1.7370` (`U=3`, `p=0.2476`), `G4` `-1.2581` (`U=14`, `p=0.0002`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `'a'` vs. `'i'` codas with finite positive `meandist_pk1` (`>= 3` per vowel per date).) | 14 | 241 | `-1.3456` | `0.0006` | `1/14` | `[-1.8515, -0.8808]` |
| **`G1`** (Restricted to `nClicks >= 4`.) | 11 | 171 | `-1.3760` | `0.0014` | `1/11` | `[-1.9437, -0.8658]` |
| **`G2`** (Restricted to `mismatchN == 0`.) | 14 | 241 | `-1.3456` | `0.0003` | `1/14` | `[-1.8558, -0.8842]` |
| **`G3`** (Restricted to `nClicks == 5`.) | 3 | 31 | `-1.7370` | `0.2476` | `0/3` | `[-3.1781, -0.8755]` |
| **`G4`** (Outcome replaced by `meandiff_pk1 > 0` (`>= 3` per vowel per date).) | 14 | 241 | `-1.2581` | `0.0002` | `1/14` | `[-1.8146, -0.7330]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Frequency-scale proportionality (higher-frequency `'i'` peaks having larger absolute Hz spread than lower-frequency `'a'` peaks) or automated classifier boundary effects.
- **Next decisive test:** Compare relative (log-frequency) peak dispersion between `'a'` and `'i'` codas on independent recordings.

## Reproduction

```bash
python3 -I experiments/s03-a-vs-i-pk1-dispersion/score.py --self-test
python3 -I experiments/s03-a-vs-i-pk1-dispersion/score.py --data-dir "$D" --json-out "$D/t4152.json"
python3 -I experiments/s03-a-vs-i-pk1-dispersion/check.py --data-dir "$D" --score-json "$D/t4152.json"
```
