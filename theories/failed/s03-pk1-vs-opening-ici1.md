# T-4150 · Within-date opening interval (ICI1) vs. primary spectral peak (mean_pk1) in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4150](https://github.com/DenisSergeevitch/whales2human/pull/4150)
- **Frozen plan:** [`experiments/s03-pk1-vs-opening-ici1/plan.md`](../../experiments/s03-pk1-vs-opening-ici1/plan.md) (committed in `1ff5ce54d` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-pk1-vs-opening-ici1/score.py) · [`check.py`](../../experiments/s03-pk1-vs-opening-ici1/check.py) (`CHECK_PASS max_diff=4.163e-17`)
- **Dataset & earlier looks:** Reused `S03` (`codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631, T-4104, T-4106–T-4109.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03`, does opening inter-click interval (`ICI1`) predict primary spectral peak frequency (`mean_pk1`)? Across `23` qualifying dates (`687` codas), `P1` is **`-0.0873`** (`9/23` positive dates, `p = 0.0964`, 95% CI `[-0.1821, 0.0144]`). Guards: `G1` `-0.1067` (`U=22`, `p=0.1051`), `G2` `-0.0921` (`U=22`, `p=0.2591`), `G3` `-0.0926` (`U=12`, `p=0.5312`), `G4` `-0.0738` (`U=19`, `p=0.2868`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with finite positive `ICI1` and `mean_pk1` (`>= 6` codas/date).) | 23 | 687 | `-0.0873` | `0.0964` | `9/23` | `[-0.1821, 0.0144]` |
| **`G1`** (Restricted to `mismatchN == 0`.) | 22 | 369 | `-0.1067` | `0.1051` | `7/22` | `[-0.2250, 0.0132]` |
| **`G2`** (Restricted to `nClicks >= 5`.) | 22 | 381 | `-0.0921` | `0.2591` | `11/22` | `[-0.2420, 0.0581]` |
| **`G3`** (Restricted to `autovbycoda == 'a'`.) | 12 | 115 | `-0.0926` | `0.5312` | `4/12` | `[-0.3466, 0.1883]` |
| **`G4`** (Restricted to `autovbycoda == 'i'`.) | 19 | 222 | `-0.0738` | `0.2868` | `7/19` | `[-0.2029, 0.0578]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type mixture (e.g., long-opening vs. regular codas) or individual caller identity within a date.
- **Next decisive test:** Test opening-interval vs. spectral peak coupling within fixed coda types on independent deployments.

## Reproduction

```bash
python3 -I experiments/s03-pk1-vs-opening-ici1/score.py --self-test
python3 -I experiments/s03-pk1-vs-opening-ici1/score.py --data-dir "$D" --json-out "$D/t4150.json"
python3 -I experiments/s03-pk1-vs-opening-ici1/check.py --data-dir "$D" --score-json "$D/t4150.json"
```
