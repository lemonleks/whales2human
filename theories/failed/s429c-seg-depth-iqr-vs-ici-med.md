# T-4756 · Within-segment depth IQR vs. median ICI in deep foraging segments (S429C)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused multi-site tagged-whale click-time dataset; zero listener or next-move claim) · **Frozen plan commit:** `9414e4273e` · **PR:** [#4756](https://github.com/DenisSergeevitch/whales2human/pull/4756)

## Question
Within qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`, split at gaps `>= 300 s`) in `S429C`, does within-segment depth IQR (`Q3(z) - Q1(z)`) correlate with median ICI across tags?

## Results
| Spec | Tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive tags |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 96 | 1170 | 0.1669 | [0.0910, 0.2401] | 0.0001 | 58/96 |
| `G1` | 53 | 844 | 0.1595 | [0.0619, 0.2534] | 0.0020 | 33/53 |
| `G2` | 87 | 973 | 0.1133 | [0.0288, 0.1982] | 0.0114 | 49/87 |
| `G3` | 23 | 301 | 0.2686 | [0.1141, 0.4076] | 0.0020 | 16/23 |
| `G4` | 45 | 431 | 0.1716 | [0.0630, 0.2832] | 0.0053 | 27/45 |

## Interpretation & Scope
- `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`) filters every click strictly to `z >= 200 m` (`z >= 400 m` in `G2`, and `G4` restricted strictly to documented non-Azores tags in `ListOfTagsUsed.txt`) before segmenting at gaps `>= 300 s` and retaining segments with `>= 30` clicks and `>= 300 s` duration.
- No discovery or translation check changed. This is a single-tag foraging-click measurement with no listener-response claim.


## Post-Review Follow-Up Sensitivities (Non-Decisive; Planned `NOT_SUPPORTED` Verdict Preserved)
Reproducible via `python3 experiments/s429c-seg-depth-iqr-vs-ici-med/followups.py --data-dir "$DATA_DIR"`:

### Follow-Up A: Listed Tags Only (`ListOfTagsUsed.txt`)
All five listed-tag panels are positive with `p < 0.01` (`G1`: `31` tags, `455` segments, `p = 0.0055`; `G2`: `67` tags, `693` segments, `p = 0.0025`; `G3`: `23` Azores tags, `p = 0.0020`).

| Spec | Listed tags | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 68 | 732 | 0.2044 | [0.1150, 0.2921] | 0.0001 | 43/68 |
| `G1` | 31 | 455 | 0.1944 | [0.0724, 0.3136] | 0.0055 | 20/31 |
| `G2` | 67 | 693 | 0.1472 | [0.0559, 0.2361] | 0.0025 | 41/67 |
| `G3` | 23 | 301 | 0.2686 | [0.1141, 0.4076] | 0.0020 | 16/23 |
| `G4` | 45 | 431 | 0.1716 | [0.0630, 0.2832] | 0.0053 | 27/45 |

### Follow-Up B: Original Tag Scores Grouped by Deployment-Date Prefix
Averaging original tag scores within each deployment-date prefix (`74` dates for `P1`, `65` dates for `G2` with `p = 0.0090`, `33` dates for `G4` with `p = 0.0355`):

| Spec | Date prefixes | Segments | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 74 | 1170 | 0.1773 | [0.0981, 0.2597] | 0.0002 | 47/74 |
| `G1` | 46 | 844 | 0.1742 | [0.0733, 0.2723] | 0.0025 | 30/46 |
| `G2` | 65 | 973 | 0.1246 | [0.0307, 0.2167] | 0.0090 | 39/65 |
| `G3` | 20 | 301 | 0.2832 | [0.1283, 0.4269] | 0.0017 | 14/20 |
| `G4` | 33 | 431 | 0.1437 | [0.0191, 0.2718] | 0.0355 | 19/33 |

## Strongest Limitation & Next Decisive Test
- Reused `S429C` click tables contain single-tag click times and depths without synchronous neighbor tracks, so foraging-segment correlations cannot test inter-whale communication.
- Next decisive test: measure whether deep-segment click patterns predict an independently tagged neighbor's foraging or dive change after controlling for the neighbor's prior trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s429c-seg-depth-iqr-vs-ici-med/score.py --self-test
python3 experiments/s429c-seg-depth-iqr-vs-ici-med/score.py --data-dir "$DATA_DIR" --json-out "$D/s429c-seg-depth-iqr-vs-ici-med.json"
python3 experiments/s429c-seg-depth-iqr-vs-ici-med/check.py --data-dir "$DATA_DIR" --json-in "$D/s429c-seg-depth-iqr-vs-ici-med.json"
```
