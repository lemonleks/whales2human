# T-4208 · Within-whale bottom-phase depth vs. Bowley skewness of ln(ICI) in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4208](https://github.com/DenisSergeevitch/whales2human/pull/4208)
- **Frozen plan:** [`experiments/s429c-bottom-ici-skewness-vs-depth/plan.md`](../../experiments/s429c-bottom-ici-skewness-vs-depth/plan.md) (committed in `1dd6d52a4` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-bottom-ici-skewness-vs-depth/score.py) · [`check.py`](../../experiments/s429c-bottom-ici-skewness-vs-depth/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125, T-4163–T-4167.

## Plain-language summary

Within deep bottom-phase clicks (`z >= 0.80 * max_seg_z`, `>= 20` intervals in `(0.20, 2.50] s`) in `S429C`, does median bottom depth (`med_z_bot`) predict the Bowley skewness `(q75 + q25 - 2*q50) / (q75 - q25)` of `ln(ICI)` within each whale? Across `70` qualifying tags (`759` items), `P1` is **`-0.1410`** (`24/70` positive tags, `p = 0.0071`, 95% CI `[-0.2363, -0.0438]`). Guards: `G1` `-0.0986` (`U=70`, `p=0.0538`), `G2` `-0.1790` (`U=55`, `p=0.0016`), `G3` `-0.1154` (`U=67`, `p=0.0322`), `G4` `0.0522` (`U=70`, `p=0.3069`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Bottom clicks `z >= 0.80 * max_seg_z`, `>= 20` intervals in `(0.20, 2.50] s`, `q75 > q25` (`>= 6` segs/tag).) | 70 | 759 | `-0.1410` | `0.0071` | `24/70` | `[-0.2363, -0.0438]` |
| **`G1`** (Stricter bottom zone `z >= 0.85 * max_seg_z` (`>= 6` segs/tag).) | 70 | 758 | `-0.0986` | `0.0538` | `29/70` | `[-0.1944, -0.0041]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 55 | 759 | `-0.1790` | `0.0016` | `17/55` | `[-0.2803, -0.0753]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 67 | 717 | `-0.1154` | `0.0322` | `27/67` | `[-0.2146, -0.0134]` |
| **`G4`** (Exclude buzz-approach intervals (`<= 0.50 s`), keeping only `(0.50, 2.50] s` (`>= 20` intervals, `>= 6` segs/tag).) | 70 | 756 | `0.0522` | `0.3069` | `38/70` | `[-0.0437, 0.1518]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Short buzz-approach intervals (`<= 0.50 s`, explicitly excluded in `G4`) creating a left tail at preferred foraging depths.
- **Next decisive test:** Test bottom-phase ICI skewness after explicit buzz removal on continuous-pressure DTAGs.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-ici-skewness-vs-depth/score.py --self-test
python3 -I experiments/s429c-bottom-ici-skewness-vs-depth/score.py --data-dir "$D" --json-out "$D/t4208.json"
python3 -I experiments/s429c-bottom-ici-skewness-vs-depth/check.py --data-dir "$D" --score-json "$D/t4208.json"
```
