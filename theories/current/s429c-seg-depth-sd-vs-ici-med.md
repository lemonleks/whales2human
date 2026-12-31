# T-4829 · Within-segment depth SD vs. median ICI in deep foraging segments (S429C)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `5efeaa2878` · **PR:** [#4829](https://github.com/DenisSergeevitch/whales2human/pull/4829)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does within-segment depth SD correlate with median ICI across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.2121 | [0.1340, 0.2886] | 0.0001 | 66/96 |
| `G1` | 53 | 844 | 0.2125 | [0.1073, 0.3172] | 0.0009 | 37/53 |
| `G2` | 87 | 973 | 0.1473 | [0.0597, 0.2343] | 0.0016 | 54/87 |
| `G3` | 23 | 301 | 0.3947 | [0.2593, 0.5231] | 0.0001 | 19/23 |
| `G4` | 45 | 431 | 0.1742 | [0.0669, 0.2828] | 0.0031 | 29/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Deployment-date sensitivity: averaging `G4` tag correlations (`0.1742`, `p = 0.0031` across `45` tags) within their `33` deployment dates before the same sign test gives `0.1131` (`p = 0.0848`, missing `0.01`); support is therefore specific to weighting tags equally.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.665e-16).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-depth-sd-vs-ici-med/score.py --self-test
python3 experiments/s429c-seg-depth-sd-vs-ici-med/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-depth-sd-vs-ici-med.json"
python3 experiments/s429c-seg-depth-sd-vs-ici-med/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-depth-sd-vs-ici-med.json"
```
