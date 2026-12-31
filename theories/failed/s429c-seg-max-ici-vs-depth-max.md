# T-4765 · Upper-tail ICI (Q95) vs. maximum segment depth in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `9e74ca6386` · **PR:** [#4765](https://github.com/DenisSergeevitch/whales2human/pull/4765)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does 95th-percentile ICI (`Q95(ici)`) correlate with maximum segment depth (`max(z)`) across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.1546 | [0.0667, 0.2440] | 0.0013 | 60/96 |
| `G1` | 53 | 844 | 0.0790 | [-0.0412, 0.1972] | 0.2025 | 29/53 |
| `G2` | 87 | 973 | 0.2447 | [0.1540, 0.3297] | 0.0001 | 63/87 |
| `G3` | 23 | 301 | 0.3030 | [0.1254, 0.4627] | 0.0025 | 18/23 |
| `G4` | 45 | 431 | 0.2393 | [0.1052, 0.3684] | 0.0012 | 31/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Deployment-date sensitivity & tag-dependence limitation: the `96` qualifying tags span `74` distinct deployment-date prefixes (so tags may share encounters or animals). Averaging tag scores within the `74` date prefixes before two-sided sign flips gives `0.1167` (`p = 0.0297`), above the `0.01` cutoff that the tag-level `P1` calculation clears.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=0.000e+00).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-max-ici-vs-depth-max/score.py --self-test
python3 experiments/s429c-seg-max-ici-vs-depth-max/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-max-ici-vs-depth-max.json"
python3 experiments/s429c-seg-max-ici-vs-depth-max/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-max-ici-vs-depth-max.json"
```
