# T-4904 · Segment click rate vs. within-segment depth SD in deep foraging segments (S429C)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `f704217e08` · **PR:** [#4904](https://github.com/DenisSergeevitch/whales2human/pull/4904)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does click rate (`n_clicks / seg_dur`) correlate with within-segment depth SD across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | -0.2335 | [-0.3093, -0.1607] | 0.0001 | 26/96 |
| `G1` | 53 | 844 | -0.2117 | [-0.3105, -0.1155] | 0.0001 | 14/53 |
| `G2` | 87 | 973 | -0.1665 | [-0.2502, -0.0779] | 0.0003 | 31/87 |
| `G3` | 23 | 301 | -0.3825 | [-0.5224, -0.2446] | 0.0002 | 3/23 |
| `G4` | 45 | 431 | -0.2770 | [-0.3813, -0.1704] | 0.0001 | 10/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- Post-review date-grouped sensitivity: the `96` qualifying tags span `74` deployment-date prefixes; averaging tag scores per deployment date before two-sided sign flips gives `-0.2212` (`p = 0.0001`), consistent with the primary tag-level estimate (`-0.2335`, `p = 0.0001`).
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-crate-vs-depth-sd/score.py --self-test
python3 experiments/s429c-seg-crate-vs-depth-sd/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-crate-vs-depth-sd.json"
python3 experiments/s429c-seg-crate-vs-depth-sd/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-crate-vs-depth-sd.json"
```
