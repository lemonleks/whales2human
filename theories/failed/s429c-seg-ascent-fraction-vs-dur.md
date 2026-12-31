# T-4813 · Ascending-step fraction vs. segment duration in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `f99f756d14` · **PR:** [#4813](https://github.com/DenisSergeevitch/whales2human/pull/4813)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does the fraction of ascending click steps (`z_{k+1} < z_k`) correlate with segment duration across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.0388 | [-0.0248, 0.1014] | 0.2428 | 57/96 |
| `G1` | 53 | 844 | 0.0862 | [0.0081, 0.1639] | 0.0372 | 33/53 |
| `G2` | 87 | 973 | -0.0418 | [-0.1114, 0.0322] | 0.2629 | 38/87 |
| `G3` | 23 | 301 | 0.0396 | [-0.0744, 0.1446] | 0.5097 | 15/23 |
| `G4` | 45 | 431 | -0.0204 | [-0.1206, 0.0819] | 0.6923 | 22/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-ascent-fraction-vs-dur/score.py --self-test
python3 experiments/s429c-seg-ascent-fraction-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-ascent-fraction-vs-dur.json"
python3 experiments/s429c-seg-ascent-fraction-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-ascent-fraction-vs-dur.json"
```
