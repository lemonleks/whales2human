# T-4903 · Segment click rate vs. maximum segment depth in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `a3ade55343` · **PR:** [#4903](https://github.com/DenisSergeevitch/whales2human/pull/4903)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does click rate (`n_clicks / seg_dur`) correlate with maximum segment depth across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | -0.1045 | [-0.1939, -0.0137] | 0.0241 | 39/96 |
| `G1` | 53 | 844 | -0.0816 | [-0.2012, 0.0384] | 0.1810 | 24/53 |
| `G2` | 87 | 973 | -0.0962 | [-0.1884, -0.0019] | 0.0511 | 36/87 |
| `G3` | 23 | 301 | -0.1932 | [-0.3634, -0.0214] | 0.0438 | 8/23 |
| `G4` | 45 | 431 | -0.1511 | [-0.2909, -0.0105] | 0.0411 | 17/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Tag-dependence limitation: the `96` qualifying tags span `74` deployment-date prefixes and may share encounters or animals, so tag-level intervals may overstate precision. Grouping tag scores by the `74` deployment-date prefixes gives `-0.0958` (`p = 0.0532`), consistent with the negative result.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-crate-vs-depth-max/score.py --self-test
python3 experiments/s429c-seg-crate-vs-depth-max/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-crate-vs-depth-max.json"
python3 experiments/s429c-seg-crate-vs-depth-max/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-crate-vs-depth-max.json"
```
