# T-4163 · Within-whale acoustic descent rate vs. deepest listed click depth in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4163](https://github.com/DenisSergeevitch/whales2human/pull/4163)
- **Frozen plan:** [`experiments/s429c-descent-rate-vs-max-depth/plan.md`](../../experiments/s429c-descent-rate-vs-max-depth/plan.md) (committed in `2a72a0f97` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-descent-rate-vs-max-depth/score.py) · [`check.py`](../../experiments/s429c-descent-rate-vs-max-depth/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125.

## Plain-language summary

Within deep `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`, `z[0] <= 0.50 * max_seg_z`, `t_max_z - t[0] >= 60 s`) in `S429C`, does acoustic descent rate `(max_seg_z - z[0]) / (t_max_z - t[0])` correlate with `max_seg_z` within each whale? Across `67` qualifying tags (`702` items), `P1` is **`0.1880`** (`49/67` positive tags, `p = 0.0001`, 95% CI `[0.1022, 0.2743]`). Guards: `G1` `0.1880` (`U=67`, `p=0.0002`), `G2` `0.1744` (`U=53`, `p=0.0005`), `G3` `0.1831` (`U=64`, `p=0.0003`), `G4` `0.1554` (`U=32`, `p=0.0334`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Segments with `>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`, `z[0] <= 0.50 * max_seg_z`, `t_max_z - t[0] >= 60 s` (`>= 6` segs/tag).) | 67 | 702 | `0.1880` | `0.0001` | `49/67` | `[0.1022, 0.2743]` |
| **`G1`** (Restricted to `>= 50` clicks (`>= 6` segs/tag).) | 67 | 702 | `0.1880` | `0.0002` | `49/67` | `[0.1027, 0.2748]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 53 | 702 | `0.1744` | `0.0005` | `38/53` | `[0.0877, 0.2626]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 64 | 660 | `0.1831` | `0.0003` | `46/64` | `[0.0993, 0.2707]` |
| **`G4`** (Restricted to shallow starts `z[0] <= 150 m` (`>= 6` segs/tag).) | 32 | 319 | `0.1554` | `0.0334` | `22/32` | `[0.0198, 0.2851]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Algebraic numerator coupling (`max_seg_z` appears in both `(max_seg_z - z[0]) / dt` and `max_seg_z`) and variable timing of deepest click within multi-oscillation bottom phases.
- **Next decisive test:** Measure initial descent speed over the first 100 m of dive (independent of `max_dive_z`) on continuous-pressure DTAGs.

## Reproduction

```bash
python3 -I experiments/s429c-descent-rate-vs-max-depth/score.py --self-test
python3 -I experiments/s429c-descent-rate-vs-max-depth/score.py --data-dir "$D" --json-out "$D/t4163.json"
python3 -I experiments/s429c-descent-rate-vs-max-depth/check.py --data-dir "$D" --score-json "$D/t4163.json"
```
