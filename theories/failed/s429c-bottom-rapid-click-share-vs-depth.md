# T-4166 · Within-whale bottom-phase depth vs. rapid-click interval share in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4166](https://github.com/DenisSergeevitch/whales2human/pull/4166)
- **Frozen plan:** [`experiments/s429c-bottom-rapid-click-share-vs-depth/plan.md`](../../experiments/s429c-bottom-rapid-click-share-vs-depth/plan.md) (committed in `59a9f6814` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-bottom-rapid-click-share-vs-depth/score.py) · [`check.py`](../../experiments/s429c-bottom-rapid-click-share-vs-depth/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090, T-4121–T-4125.

## Plain-language summary

Within deep bottom-phase clicks (`z >= 0.80 * max_seg_z`, `>= 20` intervals `<= 2.50 s`) in `S429C`, does median bottom depth (`med_z_bot`) predict the fraction of rapid/buzz intervals (`dt < 0.20 s`, or `<= 0.50 s` in `G4`) within each whale? Across `66` qualifying tags (`730` items), `P1` is **`0.1776`** (`49/66` positive tags, `p = 0.0002`, 95% CI `[0.0923, 0.2596]`). Guards: `G1` `0.1602` (`U=66`, `p=0.0006`), `G2` `0.1663` (`U=52`, `p=0.0007`), `G3` `0.1517` (`U=63`, `p=0.0027`), `G4` `-0.1409` (`U=70`, `p=0.0216`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Bottom clicks `z >= 0.80 * max_seg_z`, `>= 20` intervals in `(0, 2.50] s`, rapid share `dt < 0.20 s` (`>= 6` segs/tag).) | 66 | 730 | `0.1776` | `0.0002` | `49/66` | `[0.0923, 0.2596]` |
| **`G1`** (Stricter bottom zone `z >= 0.85 * max_seg_z` (`>= 6` segs/tag).) | 66 | 729 | `0.1602` | `0.0006` | `44/66` | `[0.0699, 0.2503]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 52 | 730 | `0.1663` | `0.0007` | `39/52` | `[0.0754, 0.2592]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 63 | 688 | `0.1517` | `0.0027` | `47/63` | `[0.0600, 0.2470]` |
| **`G4`** (Wider buzz-approach threshold `dt <= 0.50 s` (`>= 6` segs/tag).) | 70 | 759 | `-0.1409` | `0.0216` | `30/70` | `[-0.2548, -0.0237]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Inconsistent rapid-click/buzz inclusion across regional tag teams in `S429C` (`T-3619`: only 29/118 tags have `>= 10%` rapid clicks).
- **Next decisive test:** Test buzz rate vs. foraging depth on uniformly annotated DTAG datasets with explicit buzz markers.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-rapid-click-share-vs-depth/score.py --self-test
python3 -I experiments/s429c-bottom-rapid-click-share-vs-depth/score.py --data-dir "$D" --json-out "$D/t4166.json"
python3 -I experiments/s429c-bottom-rapid-click-share-vs-depth/check.py --data-dir "$D" --score-json "$D/t4166.json"
```
