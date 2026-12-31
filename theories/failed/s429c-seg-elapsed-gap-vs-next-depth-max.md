# T-4816 · Elapsed time between qualifying deep segments vs. next-segment maximum depth (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `c194cc9a56` · **PR:** [#4816](https://github.com/DenisSergeevitch/whales2human/pull/4816)

## Question
Across consecutive qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) within each tag in `S429C`, does elapsed time between qualifying deep segments (`t_next_first - t_prev_last`, not claimed as acoustic silence) correlate with the next segment's maximum depth?

## Results
| Spec | Tags | Gap pairs | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 86 | 1024 | 0.0233 | [-0.0605, 0.1058] | 0.5815 | 43/86 |
| `G1` | 43 | 701 | -0.0098 | [-0.1055, 0.0869] | 0.8428 | 19/43 |
| `G2` | 78 | 841 | -0.0123 | [-0.0961, 0.0714] | 0.7825 | 40/78 |
| `G3` | 23 | 278 | 0.0954 | [-0.0578, 0.2495] | 0.2372 | 12/23 |
| `G4` | 36 | 341 | 0.1318 | [0.0099, 0.2569] | 0.0427 | 22/36 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Denominator note: the table above counts `1,024` usable consecutive-segment **gap pairs** (from `1,110` qualifying segments across `86` tags), because `>= 6` gap pairs per tag requires at least `7` qualifying segments in `P1` and `>= 10` gap pairs requires at least `11` qualifying segments in `G1`.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=8.674e-18).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-elapsed-gap-vs-next-depth-max/score.py --self-test
python3 experiments/s429c-seg-elapsed-gap-vs-next-depth-max/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-elapsed-gap-vs-next-depth-max.json"
python3 experiments/s429c-seg-elapsed-gap-vs-next-depth-max/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-elapsed-gap-vs-next-depth-max.json"
```
