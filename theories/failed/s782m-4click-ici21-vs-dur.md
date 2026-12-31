# T-4807 · Log ratio ln(ICI2 / ICI1) vs. total duration in 4-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `dd73b451c6` · **PR:** [#4807](https://github.com/DenisSergeevitch/whales2human/pull/4807)

## Question
In clean 4-click Mediterranean codas (`nclicks == 4`, `len(icis) == 3`) in `S782M`, does scale-invariant `ln(ICI2 / ICI1)` correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 78 | 3181 | -0.0233 | [-0.1036, 0.0558] | 0.5743 | 32/78 |
| `G1` | 60 | 2998 | -0.0264 | [-0.1063, 0.0531] | 0.5053 | 24/60 |
| `G2` | 80 | 3181 | -0.0245 | [-0.1014, 0.0547] | 0.5472 | 33/80 |
| `G3` | 40 | 1971 | 0.0814 | [-0.0230, 0.1919] | 0.1611 | 20/40 |
| `G4` | 40 | 1210 | -0.1304 | [-0.2342, -0.0275] | 0.0191 | 13/40 |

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
python3 experiments/s782m-4click-ici21-vs-dur/score.py --self-test
python3 experiments/s782m-4click-ici21-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-4click-ici21-vs-dur.json"
python3 experiments/s782m-4click-ici21-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-4click-ici21-vs-dur.json"
```
