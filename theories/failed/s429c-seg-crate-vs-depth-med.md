# T-4832 · Segment click rate vs. median depth in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `bed8f15d90` · **PR:** [#4832](https://github.com/DenisSergeevitch/whales2human/pull/4832)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does click rate (`n_clicks / seg_dur`) correlate with median segment depth across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | -0.1027 | [-0.1948, -0.0129] | 0.0297 | 42/96 |
| `G1` | 53 | 844 | -0.0350 | [-0.1565, 0.0884] | 0.5870 | 25/53 |
| `G2` | 87 | 973 | -0.0994 | [-0.1938, -0.0077] | 0.0442 | 36/87 |
| `G3` | 23 | 301 | -0.1488 | [-0.3294, 0.0384] | 0.1378 | 10/23 |
| `G4` | 45 | 431 | -0.1580 | [-0.2929, -0.0179] | 0.0310 | 17/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-crate-vs-depth-med/score.py --self-test
python3 experiments/s429c-seg-crate-vs-depth-med/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-crate-vs-depth-med.json"
python3 experiments/s429c-seg-crate-vs-depth-med/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-crate-vs-depth-med.json"
```
