# T-4853 · Log ratio ln(ICI2 / ICI1) vs. total duration in 5-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `762cd2f9a2` · **PR:** [#4853](https://github.com/DenisSergeevitch/whales2human/pull/4853)

## Question
In clean 5-click Mediterranean codas (`nclicks == 5`, `len(icis) == 4`) in `S782M`, does scale-invariant `ln(ICI2 / ICI1)` correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 29 | 444 | -0.2848 | [-0.4235, -0.1335] | 0.0016 | 7/29 |
| `G1` | 9 | 240 | -0.3797 | [-0.5328, -0.2187] | 0.0043 | 0/9 |
| `G2` | 30 | 444 | -0.2990 | [-0.4413, -0.1531] | 0.0007 | 7/30 |
| `G3` | 6 | 83 | -0.2123 | [-0.4088, 0.0027] | 0.1587 | 1/6 |
| `G4` | 24 | 361 | -0.3207 | [-0.4861, -0.1343] | 0.0029 | 6/24 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- In this 5-click subset, only `2006-07-23` pools both basins (`10 BAL` and `20 HEL` codas; `2006-07-24` has `8 HEL` codas and `0 BAL`); `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- Note on `G3` (`BAL`) coverage: with only `6` qualifying `BAL` dates, even unanimous signs have an exact two-sided sign-flip floor of `2 / 2^6 = 0.03125`, so the planned `< 0.01` threshold is unreachable on `G3` (insufficient coverage rather than a directional reversal).
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s782m-5click-ici21-vs-dur/score.py --self-test
python3 experiments/s782m-5click-ici21-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-5click-ici21-vs-dur.json"
python3 experiments/s782m-5click-ici21-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-5click-ici21-vs-dur.json"
```
