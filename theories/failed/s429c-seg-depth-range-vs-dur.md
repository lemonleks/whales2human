# T-4872 · Within-segment depth range vs. segment duration in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `2d28dfbc97` · **PR:** [#4872](https://github.com/DenisSergeevitch/whales2human/pull/4872)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) in `S429C`, does depth range (`max(z) - min(z)`) correlate with segment duration across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.2865 | [0.1974, 0.3679] | 0.0001 | 72/96 |
| `G1` | 53 | 844 | 0.3700 | [0.2681, 0.4733] | 0.0001 | 43/53 |
| `G2` | 87 | 973 | 0.2939 | [0.2103, 0.3743] | 0.0001 | 66/87 |
| `G3` | 23 | 301 | 0.2332 | [0.0701, 0.3824] | 0.0107 | 16/23 |
| `G4` | 45 | 431 | 0.2281 | [0.1069, 0.3478] | 0.0008 | 33/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Deployment-date follow-up & unit-choice sensitivity: the `23` Azores tags in `G3` span only `20` deployment-date prefixes (so some may share an encounter). Averaging tag scores within each date prefix before the same `10,000` sign flips gives `0.2548` (`p = 0.0037`) on `G3` (vs. `0.2332`, `p = 0.0107` by tag), so all five comparisons clear `0.01` under date grouping. The planned tag-level `NOT_SUPPORTED` verdict is preserved, with the date-grouped follow-up reported separately because equal-date weighting alters the relative weight of multi-tag days and changes the `G3` threshold crossing.
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-depth-range-vs-dur/score.py --self-test
python3 experiments/s429c-seg-depth-range-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-depth-range-vs-dur.json"
python3 experiments/s429c-seg-depth-range-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-depth-range-vs-dur.json"
```
