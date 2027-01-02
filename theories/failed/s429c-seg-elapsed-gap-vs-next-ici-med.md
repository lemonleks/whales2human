# T-4767 · Elapsed time between consecutive qualifying deep segments vs. next-segment median ICI (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `bc847fa738` · **PR:** [#4767](https://github.com/DenisSergeevitch/whales2human/pull/4767)

## Question
Across consecutive qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) within each tag in `S429C`, does elapsed time between qualifying deep segments (`t_next_first - t_prev_last`, not claimed as acoustic silence) correlate with the next segment's median ICI?

## Results
| Spec | Tags | Gap pairs | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 86 | 1024 | -0.0581 | [-0.1539, 0.0406] | 0.2434 | 40/86 |
| `G1` | 43 | 701 | -0.0193 | [-0.1452, 0.1009] | 0.7533 | 22/43 |
| `G2` | 78 | 841 | -0.0377 | [-0.1263, 0.0532] | 0.4273 | 32/78 |
| `G3` | 23 | 278 | -0.0151 | [-0.1915, 0.1592] | 0.8706 | 12/23 |
| `G4` | 36 | 341 | -0.1066 | [-0.2745, 0.0654] | 0.2167 | 15/36 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Implemented vs. frozen cutoff note: the table above counts `1,024` consecutive-segment **gap pairs** across `86` tags because `score.py` enforces `>= 6` pairs/tag (`>= 7` qualifying segments) in `P1` and `>= 10` pairs/tag (`>= 11` segments) in `G1`. Applying the frozen `plan.md` segment-count cutoff (`>= 6` qualifying segments/tag) yields `1,074` gap pairs across `96` tags (`P1 = -0.0673`, `p = 0.1668`), leaving the `NOT_SUPPORTED` verdict unchanged across all sensitivity checks. The frozen `plan.md` is preserved intact.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.


## Frozen Segment-Count Cutoff Comparison (`>= 6` segments in `P1`/`G2`–`G4`, `>= 10` in `G1`)
While the primary table above reflects `score.py`'s implemented pair-count cutoff (`>= 6` gap pairs/tag, i.e., `>= 7` segments in `P1`/`G2`–`G4`; `>= 10` gap pairs/tag, i.e., `>= 11` segments in `G1`), applying the frozen `plan.md` segment-count cutoff (allowing tags with `5` gap pairs from `6` qualifying segments, without `spearman_rho`'s `len >= 6` guard) yields the following results (all keeping the `NOT_SUPPORTED` verdict):

| Spec | Tags | Gap pairs | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1074 | -0.0673 | [-0.1615, 0.0297] | 0.1668 | 43/96 |
| `G1` | 53 | 791 | -0.0268 | [-0.1374, 0.0824] | 0.6498 | 26/53 |
| `G2` | 87 | 886 | -0.0381 | [-0.1221, 0.0522] | 0.4079 | 35/87 |
| `G3` | 23 | 278 | -0.0151 | [-0.1915, 0.1592] | 0.8706 | 12/23 |
| `G4` | 45 | 386 | -0.1379 | [-0.2834, 0.0112] | 0.0747 | 17/45 |


## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.082e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-elapsed-gap-vs-next-ici-med/score.py --self-test
python3 experiments/s429c-seg-elapsed-gap-vs-next-ici-med/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-elapsed-gap-vs-next-ici-med.json"
python3 experiments/s429c-seg-elapsed-gap-vs-next-ici-med/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-elapsed-gap-vs-next-ici-med.json"
```
