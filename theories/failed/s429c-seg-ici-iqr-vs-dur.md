# T-4812 · Within-segment ICI IQR vs. segment duration in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `8d849fa9a8` · **PR:** [#4812](https://github.com/DenisSergeevitch/whales2human/pull/4812)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does within-segment ICI IQR (`Q3(ici) - Q1(ici)`) correlate with segment duration across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.0022 | [-0.0715, 0.0747] | 0.9556 | 49/96 |
| `G1` | 53 | 844 | -0.0022 | [-0.0911, 0.0868] | 0.9609 | 25/53 |
| `G2` | 87 | 973 | -0.0254 | [-0.1058, 0.0574] | 0.5423 | 39/87 |
| `G3` | 23 | 301 | -0.0084 | [-0.1600, 0.1495] | 0.9230 | 9/23 |
| `G4` | 45 | 431 | 0.0150 | [-0.0895, 0.1159] | 0.7781 | 27/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Tag-dependence limitation: the `96` qualifying tags span `74` deployment-date prefixes and may share encounters or animals, so tag-level intervals may overstate precision. Grouping tag scores by the `74` deployment-date prefixes gives `0.0099` (`p = 0.8138`), consistent with the negative result.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=6.939e-18).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-ici-iqr-vs-dur/score.py --self-test
python3 experiments/s429c-seg-ici-iqr-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-ici-iqr-vs-dur.json"
python3 experiments/s429c-seg-ici-iqr-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-ici-iqr-vs-dur.json"
```
