# T-4830 · Upper-tail ICI (Q95) vs. segment duration in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `107c9b2053` · **PR:** [#4830](https://github.com/DenisSergeevitch/whales2human/pull/4830)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does 95th-percentile ICI (`Q95(ici)`) correlate with segment duration across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | -0.0138 | [-0.0908, 0.0674] | 0.7383 | 42/96 |
| `G1` | 53 | 844 | -0.0234 | [-0.1195, 0.0721] | 0.6357 | 22/53 |
| `G2` | 87 | 973 | 0.0292 | [-0.0510, 0.1098] | 0.4711 | 48/87 |
| `G3` | 23 | 301 | 0.1186 | [-0.0325, 0.2654] | 0.1451 | 14/23 |
| `G4` | 45 | 431 | 0.0424 | [-0.0755, 0.1598] | 0.4934 | 21/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=4.163e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-ici-q95-vs-dur/score.py --self-test
python3 experiments/s429c-seg-ici-q95-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-ici-q95-vs-dur.json"
python3 experiments/s429c-seg-ici-q95-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-ici-q95-vs-dur.json"
```
