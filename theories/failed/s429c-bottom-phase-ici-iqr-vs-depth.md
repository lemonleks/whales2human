# T-4122 · Within-whale bottom-phase depth vs. click-interval spread IQR(ln ICI) in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4122](https://github.com/DenisSergeevitch/whales2human/pull/4122)
- **Frozen plan:** [`experiments/s429c-bottom-phase-ici-iqr-vs-depth/plan.md`](../../experiments/s429c-bottom-phase-ici-iqr-vs-depth/plan.md) (committed in `fcdf64843` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-bottom-phase-ici-iqr-vs-depth/score.py) · [`check.py`](../../experiments/s429c-bottom-phase-ici-iqr-vs-depth/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks on `S429C`: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090.

## Plain-language summary

Within deep `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`) restricted strictly to bottom-phase clicks (`z >= 0.80 * max_seg_z`, `>= 20` intervals in `(0.20, 2.50] s`), does median bottom depth (`med_z_bot`) predict `IQR(ln ICI)` within each whale? Across `70` qualifying tags (`759` items), `P1` is **`0.2107`** (`47/70` positive tags, `p = 0.0007`, 95% CI `[0.1000, 0.3191]`). Guards: `G1` `0.1810` (`U=70`, `p=0.0018`), `G2` `0.1971` (`U=55`, `p=0.0050`), `G3` `0.1895` (`U=67`, `p=0.0028`), `G4` `0.1176` (`U=70`, `p=0.0397`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Bottom clicks `z >= 0.80 * max_seg_z`, `max_seg_z >= 200 m`, `>= 20` intervals in `(0.20, 2.50] s` (`>= 6` segs/tag).) | 70 | 759 | `0.2107` | `0.0007` | `47/70` | `[0.1000, 0.3191]` |
| **`G1`** (Stricter bottom threshold `z >= 0.85 * max_seg_z` (`>= 6` segs/tag).) | 70 | 758 | `0.1810` | `0.0018` | `43/70` | `[0.0685, 0.2903]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 55 | 759 | `0.1971` | `0.0050` | `36/55` | `[0.0667, 0.3243]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 67 | 717 | `0.1895` | `0.0028` | `44/67` | `[0.0762, 0.3000]` |
| **`G4`** (Exclude buzz-approach intervals (`<= 0.50 s`), keeping only `(0.50, 2.50] s` (`>= 20` intervals, `>= 6` segs/tag).) | 70 | 756 | `0.1176` | `0.0397` | `41/70` | `[0.0051, 0.2231]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Higher prey-encounter / buzz-approach rate at preferred foraging depths (`<= 0.50 s` intervals explicitly excluded in `G4`).
- **Next decisive test:** Compare bottom-phase ICI dispersion vs. depth after removing buzz-approach sequences on continuous-depth DTAGs.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-phase-ici-iqr-vs-depth/score.py --self-test
python3 -I experiments/s429c-bottom-phase-ici-iqr-vs-depth/score.py --data-dir "$D" --json-out "$D/t4122.json"
python3 -I experiments/s429c-bottom-phase-ici-iqr-vs-depth/check.py --data-dir "$D" --score-json "$D/t4122.json"
```
