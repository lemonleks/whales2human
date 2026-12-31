# T-4874 · Upper-tail ICI (Q95) vs. median segment depth in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `88aed3ecd0` · **PR:** [#4874](https://github.com/DenisSergeevitch/whales2human/pull/4874)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does 95th-percentile ICI (`Q95(ici)`) correlate with median segment depth across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.1201 | [0.0290, 0.2083] | 0.0116 | 56/96 |
| `G1` | 53 | 844 | 0.0400 | [-0.0826, 0.1588] | 0.5160 | 28/53 |
| `G2` | 87 | 973 | 0.2232 | [0.1403, 0.3040] | 0.0001 | 67/87 |
| `G3` | 23 | 301 | 0.2262 | [0.0372, 0.4085] | 0.0328 | 16/23 |
| `G4` | 45 | 431 | 0.2115 | [0.0816, 0.3397] | 0.0034 | 31/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Tag-dependence limitation: the `96` qualifying tags span `74` deployment-day prefixes and may share encounters or animals, so treating them independently can overstate precision. Averaging tag correlations within the `74` deployment-day prefixes before sign flips gives `0.0904` (`p = 0.0821`); the combined negative verdict holds.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-ici-q95-vs-depth-med/score.py --self-test
python3 experiments/s429c-seg-ici-q95-vs-depth-med/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-ici-q95-vs-depth-med.json"
python3 experiments/s429c-seg-ici-q95-vs-depth-med/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-ici-q95-vs-depth-med.json"
```
