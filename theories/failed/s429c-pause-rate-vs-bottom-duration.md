# T-4123 · Within-whale bottom-phase duration vs. internal pause rate in S429C (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S429C`)
- **PR:** [#4123](https://github.com/DenisSergeevitch/whales2human/pull/4123)
- **Frozen plan:** [`experiments/s429c-pause-rate-vs-bottom-duration/plan.md`](../../experiments/s429c-pause-rate-vs-bottom-duration/plan.md) (committed in `3c3adb422` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s429c-pause-rate-vs-bottom-duration/score.py) · [`check.py`](../../experiments/s429c-pause-rate-vs-bottom-duration/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; credits Tiago A. Marques' supplement and original multi-site tag teams, including the Dominica Sperm Whale Project; no separate license identified; local analysis only). Earlier looks on `S429C`: T-2463, T-2465, T-2630, T-3524, T-3619–T-3630, T-4086–T-4090.

## Plain-language summary

Within deep `> 120 s` segments (`>= 30` clicks, `>= 300 s`, `max_seg_z >= 200 m`), does bottom-phase duration (`dur_bot = t_last - t_first` over clicks with `z >= 0.80 * max_seg_z`, requiring `dur_bot >= 60 s`) predict the rate of internal click pauses (`5.0 < dt <= 60.0 s` per minute of `dur_bot`) within each whale? Across `70` qualifying tags (`759` items), `P1` is **`-0.0845`** (`28/70` positive tags, `p = 0.1001`, 95% CI `[-0.1808, 0.0180]`). Guards: `G1` `-0.0450` (`U=70`, `p=0.3757`), `G2` `-0.0875` (`U=55`, `p=0.1121`), `G3` `-0.0698` (`U=67`, `p=0.1820`), `G4` `-0.0489` (`U=68`, `p=0.3302`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units | Items | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Bottom clicks `z >= 0.80 * max_seg_z`, `dur_bot >= 60 s`, pauses `5.0 < dt <= 60.0 s` (`>= 6` segs/tag).) | 70 | 759 | `-0.0845` | `0.1001` | `28/70` | `[-0.1808, 0.0180]` |
| **`G1`** (Longer pauses `10.0 < dt <= 60.0 s` (`>= 6` segs/tag).) | 70 | 759 | `-0.0450` | `0.3757` | `29/70` | `[-0.1458, 0.0537]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`) on `P1` tag correlations.) | 55 | 759 | `-0.0875` | `0.1121` | `20/55` | `[-0.1942, 0.0188]` |
| **`G3`** (Deeper segments `max_seg_z >= 400 m` (`>= 6` segs/tag).) | 67 | 717 | `-0.0698` | `0.1820` | `28/67` | `[-0.1682, 0.0332]` |
| **`G4`** (Restricted to longer bottom phases `dur_bot >= 300 s` (`>= 6` segs/tag).) | 68 | 713 | `-0.0489` | `0.3302` | `30/68` | `[-0.1490, 0.0476]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Ratio coupling (`pause_count / dur_bot` vs. `dur_bot` has a mechanical `1/dur_bot` denominator effect when `pause_count` is near zero; `G4` tests raw `pause_count` per 300 s window or `dur_bot >= 300 s`).
- **Next decisive test:** Test whether prey-search pause frequency varies with dive duration on continuous-pressure DTAGs with independent dive boundaries.

## Reproduction

```bash
python3 -I experiments/s429c-pause-rate-vs-bottom-duration/score.py --self-test
python3 -I experiments/s429c-pause-rate-vs-bottom-duration/score.py --data-dir "$D" --json-out "$D/t4123.json"
python3 -I experiments/s429c-pause-rate-vs-bottom-duration/check.py --data-dir "$D" --score-json "$D/t4123.json"
```
