# T-4871 · Within-segment depth IQR vs. segment duration in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `30b0fd367c` · **PR:** [#4871](https://github.com/DenisSergeevitch/whales2human/pull/4871)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does depth IQR (`Q3(z) - Q1(z)`) correlate with segment duration across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.1079 | [0.0296, 0.1894] | 0.0112 | 57/96 |
| `G1` | 53 | 844 | 0.1305 | [0.0265, 0.2347] | 0.0202 | 30/53 |
| `G2` | 87 | 973 | 0.0391 | [-0.0426, 0.1204] | 0.3629 | 43/87 |
| `G3` | 23 | 301 | 0.0066 | [-0.1354, 0.1605] | 0.9316 | 10/23 |
| `G4` | 45 | 431 | 0.0544 | [-0.0587, 0.1685] | 0.3506 | 28/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Tag-dependence limitation: the `96` qualifying tags span `74` deployment-date prefixes and may share encounters or animals, so tag-level intervals may overstate precision. Grouping tag scores by the `74` deployment-date prefixes gives `0.1055` (`p = 0.0165`), consistent with the negative result.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-depth-iqr-vs-dur/score.py --self-test
python3 experiments/s429c-seg-depth-iqr-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-depth-iqr-vs-dur.json"
python3 experiments/s429c-seg-depth-iqr-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-depth-iqr-vs-dur.json"
```
