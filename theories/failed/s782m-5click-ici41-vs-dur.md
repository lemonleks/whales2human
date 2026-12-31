# T-4810 · Log ratio ln(ICI4 / ICI1) vs. total duration in 5-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `6c564cf090` · **PR:** [#4810](https://github.com/DenisSergeevitch/whales2human/pull/4810)

## Question
In clean 5-click Mediterranean codas (`nclicks == 5`, `len(icis) == 4`) in `S782M`, does scale-invariant `ln(ICI4 / ICI1)` correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 29 | 444 | -0.3791 | [-0.5105, -0.2448] | 0.0001 | 5/29 |
| `G1` | 9 | 240 | -0.5234 | [-0.6924, -0.2878] | 0.0083 | 1/9 |
| `G2` | 30 | 444 | -0.3861 | [-0.5084, -0.2504] | 0.0002 | 5/30 |
| `G3` | 6 | 83 | 0.1066 | [-0.1825, 0.3318] | 0.4657 | 4/6 |
| `G4` | 24 | 361 | -0.5093 | [-0.6128, -0.4063] | 0.0001 | 1/24 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- In this 5-click subset, only `2006-07-23` pools both basins (`10 BAL` and `20 HEL` codas; `2006-07-24` has `8 HEL` codas and `0 BAL`); `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- Note on `G3` (`BAL`): with only `6` qualifying `BAL` dates, the exact two-sided sign-flip floor is `2 / 2^6 = 0.03125` (above `0.01`), AND `G3` also reverses sign (`+0.1066`, `4/6` positive dates vs. `-0.3791` in `P1`), failing both parts of the planned rule.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.388e-17).
```bash
D=$(mktemp -d)
python3 experiments/s782m-5click-ici41-vs-dur/score.py --self-test
python3 experiments/s782m-5click-ici41-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-5click-ici41-vs-dur.json"
python3 experiments/s782m-5click-ici41-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-5click-ici41-vs-dur.json"
```
