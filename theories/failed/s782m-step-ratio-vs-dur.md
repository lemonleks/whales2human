# T-4902 · Mean log adjacent-interval step ratio vs. duration in Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `3f80a2e591` · **PR:** [#4902](https://github.com/DenisSergeevitch/whales2human/pull/4902)

## Question
Across clean Mediterranean codas (`>= 4` clicks, `nclicks == len(icis) + 1`) in `S782M`, does scale-invariant `mean(ln(ICI_{k+1} / ICI_k))` correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 81 | 4344 | -0.3510 | [-0.4424, -0.2589] | 0.0001 | 16/81 |
| `G1` | 67 | 4201 | -0.4025 | [-0.4910, -0.3088] | 0.0001 | 11/67 |
| `G2` | 83 | 4344 | -0.3470 | [-0.4361, -0.2569] | 0.0001 | 16/83 |
| `G3` | 42 | 2150 | -0.1942 | [-0.3329, -0.0495] | 0.0123 | 13/42 |
| `G4` | 41 | 2194 | -0.5034 | [-0.5876, -0.4031] | 0.0001 | 3/41 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- Pooled dates in `P1`/`G1` combine `BAL` and `HEL` on `2006-07-23` and `2006-07-24`; `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.110e-16).
```bash
D=$(mktemp -d)
python3 experiments/s782m-step-ratio-vs-dur/score.py --self-test
python3 experiments/s782m-step-ratio-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-step-ratio-vs-dur.json"
python3 experiments/s782m-step-ratio-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-step-ratio-vs-dur.json"
```
