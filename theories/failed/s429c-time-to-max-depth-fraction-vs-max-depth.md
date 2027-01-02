# T-4164 · Within-whale deepest click depth vs. fractional time of deepest click in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4164](https://github.com/DenisSergeevitch/whales2human/pull/4164)
- **Frozen plan:** [`experiments/s429c-time-to-max-depth-fraction-vs-max-depth/plan.md`](../../experiments/s429c-time-to-max-depth-fraction-vs-max-depth/plan.md) (committed in `ea912d9ca` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-time-to-max-depth-fraction-vs-max-depth/score.py) · [`check.py`](../../experiments/s429c-time-to-max-depth-fraction-vs-max-depth/check.py) (`CHECK_PASS max_diff=5.204e-18`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125.

## Plain-language summary

Within deep `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`) in `S429C`, does `max_seg_z` predict the fractional time at which the deepest listed click occurs `(t_max_z - t[0]) / (t[-1] - t[0])`? Across `70` qualifying tags (`759` items), `P1` is **`0.0188`** (`36/70` positive tags, `p = 0.5760`, 95% CI `[-0.0487, 0.0857]`). Guards: `G1` `0.0188` (`U=70`, `p=0.5830`), `G2` `0.0424` (`U=55`, `p=0.2322`), `G3` `0.0075` (`U=67`, `p=0.8315`), `G4` `0.0031` (`U=67`, `p=0.9344`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Segments with `>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m` (`>= 6` segs/tag).) | 70 | 759 | `0.0188` | `0.5760` | `36/70` | `[-0.0487, 0.0857]` |
| **`G1`** (Restricted to `>= 50` clicks (`>= 6` segs/tag).) | 70 | 759 | `0.0188` | `0.5830` | `36/70` | `[-0.0478, 0.0840]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 55 | 759 | `0.0424` | `0.2322` | `30/55` | `[-0.0248, 0.1112]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 67 | 717 | `0.0075` | `0.8315` | `32/67` | `[-0.0632, 0.0738]` |
| **`G4`** (Restricted to `z[0] <= 0.50 * max_seg_z` (`>= 6` segs/tag).) | 67 | 702 | `0.0031` | `0.9344` | `33/67` | `[-0.0719, 0.0791]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Longer descent transit time on deeper dives shifting `t_max_z` later relative to total clicking span.
- **Next decisive test:** Test dive-profile asymmetry on continuous-pressure DTAGs with true surface-to-surface dive boundaries.

## Reproduction

```bash
python3 -I experiments/s429c-time-to-max-depth-fraction-vs-max-depth/score.py --self-test
python3 -I experiments/s429c-time-to-max-depth-fraction-vs-max-depth/score.py --data-dir "$D" --json-out "$D/t4164.json"
python3 -I experiments/s429c-time-to-max-depth-fraction-vs-max-depth/check.py --data-dir "$D" --score-json "$D/t4164.json"
```
