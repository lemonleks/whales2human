# T-4779 · Log interval ratio ln(ICI2 / ICI1) vs. total duration in 3-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `a1261b56dc` · **PR:** [#4779](https://github.com/DenisSergeevitch/whales2human/pull/4779)

## Question
In clean 3-click Mediterranean codas (`nclicks == 3`, `len(icis) == 2`) in `S782M`, does scale-invariant `ln(ICI2 / ICI1)` correlate with total coda duration (`ICI1 + ICI2`) across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 22 | 336 | 0.0904 | [-0.0554, 0.2360] | 0.2651 | 13/22 |
| `G1` | 12 | 240 | 0.0391 | [-0.1261, 0.2123] | 0.6610 | 6/12 |
| `G2` | 22 | 331 | 0.0982 | [-0.0608, 0.2480] | 0.2249 | 13/22 |
| `G3` | 18 | 270 | 0.1066 | [-0.0697, 0.2705] | 0.2476 | 11/18 |
| `G4` | 4 | 61 | 0.0603 | [-0.2303, 0.3510] | 0.8712 | 2/4 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- In this 3-click subset, only `2006-07-23` combines both basins (`24 BAL` and `5 HEL` codas); those `5 HEL` codas drop out when the `>= 6` coda cutoff is applied separately per basin-date, explaining why `G2` has `331` codas instead of `336`; `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=0.000e+00).
```bash
D=$(mktemp -d)
python3 experiments/s782m-3click-ratio-vs-duration/score.py --self-test
python3 experiments/s782m-3click-ratio-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-3click-ratio-vs-duration.json"
python3 experiments/s782m-3click-ratio-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-3click-ratio-vs-duration.json"
```
