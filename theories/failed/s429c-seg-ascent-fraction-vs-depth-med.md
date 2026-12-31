# T-4814 · Ascending-step fraction vs. median depth in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `5259759c84` · **PR:** [#4814](https://github.com/DenisSergeevitch/whales2human/pull/4814)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does the fraction of ascending click steps (`z_{k+1} < z_k`) correlate with median segment depth across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | -0.0376 | [-0.1089, 0.0338] | 0.3045 | 41/96 |
| `G1` | 53 | 844 | 0.0093 | [-0.0773, 0.1021] | 0.8395 | 25/53 |
| `G2` | 87 | 973 | -0.1319 | [-0.2052, -0.0551] | 0.0009 | 27/87 |
| `G3` | 23 | 301 | -0.0677 | [-0.1831, 0.0508] | 0.2889 | 9/23 |
| `G4` | 45 | 431 | -0.0660 | [-0.1734, 0.0431] | 0.2506 | 18/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=0.000e+00).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-ascent-fraction-vs-depth-med/score.py --self-test
python3 experiments/s429c-seg-ascent-fraction-vs-depth-med/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-ascent-fraction-vs-depth-med.json"
python3 experiments/s429c-seg-ascent-fraction-vs-depth-med/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-ascent-fraction-vs-depth-med.json"
```
