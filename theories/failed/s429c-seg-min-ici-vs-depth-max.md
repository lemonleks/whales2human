# T-4766 · Lower-tail ICI (Q05) vs. maximum segment depth in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `8d37dff371` · **PR:** [#4766](https://github.com/DenisSergeevitch/whales2human/pull/4766)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does 5th-percentile ICI (`Q05(ici)`) correlate with maximum segment depth (`max(z)`) across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.0818 | [-0.0062, 0.1693] | 0.0703 | 55/96 |
| `G1` | 53 | 844 | 0.1766 | [0.0678, 0.2844] | 0.0038 | 35/53 |
| `G2` | 87 | 973 | 0.0791 | [-0.0156, 0.1710] | 0.1085 | 45/87 |
| `G3` | 23 | 301 | 0.0082 | [-0.1861, 0.1865] | 0.9350 | 14/23 |
| `G4` | 45 | 431 | 0.0095 | [-0.1092, 0.1291] | 0.8787 | 21/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Shared-date sensitivity & tag-dependence limitation: the `96` qualifying tags span `74` deployment-day prefixes. Averaging tag correlations by deployment-day prefix and repeating `10,000` sign flips with each original seed gives `0.0881` on `74` dates for `P1` (`p = 0.0725`) and `0.1645` on `46` dates for `G1` (`p = 0.0113`), putting `G1` above the `0.01` cutoff while the overall negative verdict stands.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-min-ici-vs-depth-max/score.py --self-test
python3 experiments/s429c-seg-min-ici-vs-depth-max/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-min-ici-vs-depth-max.json"
python3 experiments/s429c-seg-min-ici-vs-depth-max/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-min-ici-vs-depth-max.json"
```
