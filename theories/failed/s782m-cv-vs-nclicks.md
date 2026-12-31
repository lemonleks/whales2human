# T-4811 · Within-coda interval CV vs. click count in Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `379cc7add4` · **PR:** [#4811](https://github.com/DenisSergeevitch/whales2human/pull/4811)

## Question
Across clean Mediterranean codas (`>= 4` clicks, `nclicks == len(icis) + 1`) in `S782M`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with `nclicks` across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 62 | 3943 | -0.1852 | [-0.2726, -0.0940] | 0.0002 | 20/62 |
| `G1` | 56 | 3883 | -0.2367 | [-0.3188, -0.1512] | 0.0001 | 15/56 |
| `G2` | 63 | 3923 | -0.1915 | [-0.2813, -0.1025] | 0.0002 | 20/63 |
| `G3` | 23 | 1755 | -0.0462 | [-0.1466, 0.0538] | 0.3886 | 9/23 |
| `G4` | 40 | 2168 | -0.2750 | [-0.3869, -0.1537] | 0.0003 | 11/40 |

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
python3 experiments/s782m-cv-vs-nclicks/score.py --self-test
python3 experiments/s782m-cv-vs-nclicks/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-cv-vs-nclicks.json"
python3 experiments/s782m-cv-vs-nclicks/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-cv-vs-nclicks.json"
```
