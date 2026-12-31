# T-4768 · Qualifying deep segment duration vs. within-segment depth SD (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `09fc31460d` · **PR:** [#4768](https://github.com/DenisSergeevitch/whales2human/pull/4768)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does segment duration (`t_last - t_first`) correlate with within-segment depth SD across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.1784 | [0.0869, 0.2666] | 0.0001 | 64/96 |
| `G1` | 53 | 844 | 0.2272 | [0.1094, 0.3394] | 0.0005 | 37/53 |
| `G2` | 87 | 973 | 0.1253 | [0.0362, 0.2147] | 0.0085 | 54/87 |
| `G3` | 23 | 301 | 0.1009 | [-0.0376, 0.2482] | 0.1967 | 14/23 |
| `G4` | 45 | 431 | 0.0996 | [-0.0360, 0.2277] | 0.1462 | 28/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Post-review `G2` follow-ups & tag-dependence limitation: alongside `G2` (`p = 0.0085`), averaging within the `65` deployment-date prefixes gives `0.1131` (`p = 0.0257`), and restricting to the `67` listed tags in `ListOfTagsUsed.txt` gives `0.0851` (`p = 0.0960`); both place `G2` above the `0.01` cutoff, consistent with the negative verdict.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-dur-vs-depth-sd/score.py --self-test
python3 experiments/s429c-seg-dur-vs-depth-sd/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-dur-vs-depth-sd.json"
python3 experiments/s429c-seg-dur-vs-depth-sd/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-dur-vs-depth-sd.json"
```
