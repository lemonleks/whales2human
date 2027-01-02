# T-4165 · Within-whale deepest click depth vs. bottom-zone click fraction in S429C (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S429C` data** (Stage 3; all 5 pre-registered specs met `p < 0.01` with consistent sign on reused recordings with no held-out split; zero listener or next-move claim)
- **PR:** [#4165](https://github.com/DenisSergeevitch/whales2human/pull/4165)
- **Frozen plan:** [`experiments/s429c-bottom-click-fraction-vs-max-depth/plan.md`](../../experiments/s429c-bottom-click-fraction-vs-max-depth/plan.md) (committed in `0f9a7ecf6` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-bottom-click-fraction-vs-max-depth/score.py) · [`check.py`](../../experiments/s429c-bottom-click-fraction-vs-max-depth/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125.

## Plain-language summary

Within deep `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`) in `S429C`, does `max_seg_z` predict the fraction of listed clicks occurring in the bottom zone (`z >= 0.80 * max_seg_z`)? Across `70` qualifying tags (`759` items), `P1` is **`-0.3859`** (`12/70` positive tags, `p = 0.0001`, 95% CI `[-0.4731, -0.2927]`). Guards: `G1` `-0.3580` (`U=70`, `p=0.0001`), `G2` `-0.3712` (`U=55`, `p=0.0001`), `G3` `-0.3996` (`U=67`, `p=0.0001`), `G4` `-0.3813` (`U=67`, `p=0.0001`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Segments with `>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`, bottom zone `z >= 0.80 * max_seg_z` (`>= 6` segs/tag).) | 70 | 759 | `-0.3859` | `0.0001` | `12/70` | `[-0.4731, -0.2927]` |
| **`G1`** (Stricter bottom zone `z >= 0.85 * max_seg_z` (`>= 6` segs/tag).) | 70 | 759 | `-0.3580` | `0.0001` | `11/70` | `[-0.4455, -0.2639]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 55 | 759 | `-0.3712` | `0.0001` | `9/55` | `[-0.4660, -0.2708]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 67 | 717 | `-0.3996` | `0.0001` | `10/67` | `[-0.4869, -0.3093]` |
| **`G4`** (Restricted to `z[0] <= 0.50 * max_seg_z` (`>= 6` segs/tag).) | 67 | 702 | `-0.3813` | `0.0001` | `14/67` | `[-0.4746, -0.2820]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Deeper dives spending a larger fraction of clicking time in transit (descent/ascent) or having a wider absolute 20% depth band (`0.20 * max_seg_z`).
- **Next decisive test:** Measure bottom-phase foraging fraction using a fixed absolute vertical band (e.g., within 100 m of max depth) on continuous-pressure DTAGs.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-click-fraction-vs-max-depth/score.py --self-test
python3 -I experiments/s429c-bottom-click-fraction-vs-max-depth/score.py --data-dir "$D" --json-out "$D/t4165.json"
python3 -I experiments/s429c-bottom-click-fraction-vs-max-depth/check.py --data-dir "$D" --score-json "$D/t4165.json"
```
