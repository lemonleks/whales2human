# T-4762 · Segment click rate vs. depth range in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `51d01aec61` · **PR:** [#4762](https://github.com/DenisSergeevitch/whales2human/pull/4762)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does click rate (`n_clicks / seg_dur`) correlate with depth range (`max(z) - min(z)`) across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | -0.1766 | [-0.2589, -0.0901] | 0.0003 | 33/96 |
| `G1` | 53 | 844 | -0.1272 | [-0.2397, -0.0121] | 0.0329 | 21/53 |
| `G2` | 87 | 973 | -0.1030 | [-0.1940, -0.0061] | 0.0389 | 35/87 |
| `G3` | 23 | 301 | -0.3600 | [-0.5132, -0.2005] | 0.0004 | 4/23 |
| `G4` | 45 | 431 | -0.2242 | [-0.3463, -0.0963] | 0.0012 | 15/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Tag-dependence limitation: the `96` qualifying tags span only `74` distinct deployment-day prefixes (e.g., `sw19_248a` and `sw19_248b` both contribute to `-0.1766`), so tags can share encounters or animals; flipping and resampling tags independently can overstate precision, and the negative verdict is scoped strictly to these tag streams.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=0.000e+00).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-click-rate-vs-depth-range/score.py --self-test
python3 experiments/s429c-seg-click-rate-vs-depth-range/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-click-rate-vs-depth-range.json"
python3 experiments/s429c-seg-click-rate-vs-depth-range/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-click-rate-vs-depth-range.json"
```
