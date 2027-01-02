# T-4151 · Within-date closing interval (ICI_last) vs. primary spectral peak (mean_pk1) in S03 (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S03`)
- **PR:** [#4151](https://github.com/DenisSergeevitch/whales2human/pull/4151)
- **Frozen plan:** [`experiments/s03-pk1-vs-closing-ici-last/plan.md`](../../experiments/s03-pk1-vs-closing-ici-last/plan.md) (committed in `48fb6fea5` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s03-pk1-vs-closing-ici-last/score.py) · [`check.py`](../../experiments/s03-pk1-vs-closing-ici-last/check.py) (`CHECK_PASS max_diff=6.939e-18`)
- **Dataset & earlier looks:** Reused `S03` (`codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, 687 codas across 23 dates; Gašper Beguš, OSF `xbaur`; no separate dataset license was apparent in the project metadata; local analysis only). Earlier looks: T-201, T-229, T-560, T-2462, T-2466, T-2489, T-2631, T-4104, T-4106–T-4109.

## Plain-language summary

Within each 2023 Galápagos recording date in reused `S03`, does closing inter-click interval (`ICI_last`) predict primary spectral peak frequency (`mean_pk1`)? Across `23` qualifying dates (`687` codas), `P1` is **`0.0250`** (`13/23` positive dates, `p = 0.5539`, 95% CI `[-0.0567, 0.1040]`). Guards: `G1` `0.0640` (`U=22`, `p=0.2958`), `G2` `0.0425` (`U=22`, `p=0.5771`), `G3` `0.0322` (`U=12`, `p=0.8107`), `G4` `-0.0058` (`U=19`, `p=0.9476`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with finite positive `ICI_last` and `mean_pk1` (`>= 6` codas/date).) | 23 | 687 | `0.0250` | `0.5539` | `13/23` | `[-0.0567, 0.1040]` |
| **`G1`** (Restricted to `mismatchN == 0`.) | 22 | 369 | `0.0640` | `0.2958` | `10/22` | `[-0.0546, 0.1809]` |
| **`G2`** (Restricted to `nClicks >= 5`.) | 22 | 381 | `0.0425` | `0.5771` | `12/22` | `[-0.1031, 0.1899]` |
| **`G3`** (Restricted to `autovbycoda == 'a'`.) | 12 | 115 | `0.0322` | `0.8107` | `7/12` | `[-0.2326, 0.2744]` |
| **`G4`** (Restricted to `autovbycoda == 'i'`.) | 19 | 222 | `-0.0058` | `0.9476` | `9/19` | `[-0.1875, 0.1660]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coda-type mixture or off-axis beam coloration.
- **Next decisive test:** Test closing-interval vs. spectral peak within known callers on calibrated DTAG audio.

## Reproduction

```bash
python3 -I experiments/s03-pk1-vs-closing-ici-last/score.py --self-test
python3 -I experiments/s03-pk1-vs-closing-ici-last/score.py --data-dir "$D" --json-out "$D/t4151.json"
python3 -I experiments/s03-pk1-vs-closing-ici-last/check.py --data-dir "$D" --score-json "$D/t4151.json"
```
