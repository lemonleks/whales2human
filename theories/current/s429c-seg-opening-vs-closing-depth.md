# T-4763 · Final-listed-click vs. first-listed-click depth difference in deep segments (S429C)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `9c941ef718` · **PR:** [#4763](https://github.com/DenisSergeevitch/whales2human/pull/4763)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, is the depth difference between the final listed click and first listed click (`z_last - z_first`) systematically nonzero across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 201.7018 | [173.5332, 231.7192] | 0.0001 | 92/96 |
| `G1` | 53 | 844 | 179.3442 | [133.6878, 227.4430] | 0.0001 | 51/53 |
| `G2` | 87 | 973 | 125.5976 | [105.6611, 148.7027] | 0.0001 | 86/87 |
| `G3` | 23 | 301 | 295.5723 | [268.0368, 324.4183] | 0.0001 | 23/23 |
| `G4` | 45 | 431 | 210.4747 | [183.2656, 236.2123] | 0.0001 | 45/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Tag-dependence limitation: the `96` qualifying tags span `74` deployment-day prefixes (equal-date weighting gives `191.8 m` vs. `201.7 m` across `96` tags); shared encounters or repeated animals can narrow tag-level uncertainty estimates.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.684e-14).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-opening-vs-closing-depth/score.py --self-test
python3 experiments/s429c-seg-opening-vs-closing-depth/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-opening-vs-closing-depth.json"
python3 experiments/s429c-seg-opening-vs-closing-depth/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-opening-vs-closing-depth.json"
```
