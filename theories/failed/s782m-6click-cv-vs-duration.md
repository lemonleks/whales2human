# T-4852 · Interval CV vs. total duration in 6-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `7635c0733e` · **PR:** [#4852](https://github.com/DenisSergeevitch/whales2human/pull/4852)

## Question
In clean 6-click Mediterranean codas (`nclicks == 6`, `len(icis) == 5`) in `S782M`, does scale-invariant within-coda interval CV (`sd / mean`) correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 18 | 194 | -0.3913 | [-0.5591, -0.1984] | 0.0021 | 2/18 |
| `G1` | 3 | 65 | 0.0635 | [-0.4113, 0.7165] | 1.0000 | 1/3 |
| `G2` | 18 | 191 | -0.3941 | [-0.5612, -0.1936] | 0.0013 | 2/18 |
| `G3` | 2 | 29 | 0.0606 | [-0.5952, 0.7165] | 1.0000 | 1/2 |
| `G4` | 16 | 162 | -0.4510 | [-0.5969, -0.2996] | 0.0003 | 1/16 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- In this 6-click subset, only `2006-07-23` combines both basins in `P1` (`3 BAL` and `7 HEL` codas; `2006-07-24` has `6 HEL` only, and neither date reaches `15` codas for `G1`); `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- Note on sparse coverage: `G1` (`3` dates) and `G3` (`BAL`, `2` dates) both fall below the required `6` qualifying dates, so the planned combined rule cannot pass due to insufficient coverage.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s782m-6click-cv-vs-duration/score.py --self-test
python3 experiments/s782m-6click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-6click-cv-vs-duration.json"
python3 experiments/s782m-6click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-6click-cv-vs-duration.json"
```
