# T-4714 · Interval CV vs. total duration in 4-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `35c84e12cf` · **PR:** [#4714](https://github.com/DenisSergeevitch/whales2human/pull/4714)

## Question
In clean 4-click Mediterranean codas (`nclicks == 4`, `len(icis) == 3`) in `S782M`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 78 | 3181 | -0.1147 | [-0.2362, 0.0083] | 0.0700 | 33/78 |
| `G1` | 60 | 2998 | -0.0943 | [-0.2283, 0.0428] | 0.1850 | 26/60 |
| `G2` | 80 | 3181 | -0.0924 | [-0.2145, 0.0258] | 0.1310 | 36/80 |
| `G3` | 40 | 1971 | -0.2969 | [-0.4448, -0.1425] | 0.0009 | 11/40 |
| `G4` | 40 | 1210 | 0.1122 | [-0.0500, 0.2652] | 0.1782 | 25/40 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- Pooled dates in `P1`/`G1` combine `BAL` and `HEL` on `2006-07-23` and `2006-07-24`; `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.388e-17).
```bash
D=$(mktemp -d)
python3 experiments/s782m-4click-cv-vs-duration/score.py --self-test
python3 experiments/s782m-4click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-4click-cv-vs-duration.json"
python3 experiments/s782m-4click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-4click-cv-vs-duration.json"
```
