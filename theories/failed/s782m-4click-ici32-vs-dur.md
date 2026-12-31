# T-4808 · Log ratio ln(ICI3 / ICI2) vs. total duration in 4-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `9e5cb24b8c` · **PR:** [#4808](https://github.com/DenisSergeevitch/whales2human/pull/4808)

## Question
In clean 4-click Mediterranean codas (`nclicks == 4`, `len(icis) == 3`) in `S782M`, does scale-invariant `ln(ICI3 / ICI2)` correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 78 | 3181 | -0.1252 | [-0.2401, -0.0077] | 0.0419 | 31/78 |
| `G1` | 60 | 2998 | -0.1101 | [-0.2343, 0.0256] | 0.1101 | 24/60 |
| `G2` | 80 | 3181 | -0.1008 | [-0.2177, 0.0102] | 0.0909 | 34/80 |
| `G3` | 40 | 1971 | -0.2668 | [-0.4269, -0.1080] | 0.0029 | 10/40 |
| `G4` | 40 | 1210 | 0.0651 | [-0.0873, 0.2153] | 0.4197 | 24/40 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- Pooled dates in `P1`/`G1` combine `BAL` and `HEL` on `2006-07-23` and `2006-07-24`; `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s782m-4click-ici32-vs-dur/score.py --self-test
python3 experiments/s782m-4click-ici32-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-4click-ici32-vs-dur.json"
python3 experiments/s782m-4click-ici32-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-4click-ici32-vs-dur.json"
```
