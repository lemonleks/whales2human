# T-4778 · Interval CV vs. total duration in 5-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `2143f22b91` · **PR:** [#4778](https://github.com/DenisSergeevitch/whales2human/pull/4778)

## Question
In clean 5-click Mediterranean codas (`nclicks == 5`, `len(icis) == 4`) in `S782M`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 29 | 444 | -0.4100 | [-0.5283, -0.2718] | 0.0001 | 3/29 |
| `G1` | 9 | 240 | -0.5113 | [-0.6912, -0.2321] | 0.0134 | 1/9 |
| `G2` | 30 | 444 | -0.4133 | [-0.5334, -0.2797] | 0.0001 | 3/30 |
| `G3` | 6 | 83 | 0.0064 | [-0.3515, 0.3642] | 1.0000 | 3/6 |
| `G4` | 24 | 361 | -0.5182 | [-0.6017, -0.4291] | 0.0001 | 0/24 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- In this 5-click subset, only `2006-07-23` pools both basins (`10 BAL` and `20 HEL` codas; `2006-07-24` has `8 HEL` codas and `0 BAL`); `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- Note on `G3` (`BAL`) and `G1`: with only `6` qualifying `BAL` dates, the exact two-sided sign-flip floor is `2 / 2^6 = 0.03125` (above `0.01`), AND `G3` is near zero with opposite sign (`+0.0064`, `3/6` positive, `p = 1.0000` vs. `-0.4100` in `P1`), failing the sign rule as well (without establishing an opposite population effect). In addition, `G1` misses the cutoff at `p = 0.0134`.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.110e-16).
```bash
D=$(mktemp -d)
python3 experiments/s782m-5click-cv-vs-duration/score.py --self-test
python3 experiments/s782m-5click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-5click-cv-vs-duration.json"
python3 experiments/s782m-5click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-5click-cv-vs-duration.json"
```
