# T-4774 · Second vs. first interval ratio ln(ICI2 / ICI1) in 5-click Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `f72d26dba0` · **PR:** [#4774](https://github.com/DenisSergeevitch/whales2human/pull/4774)

## Question
In clean 5-click Mediterranean codas (`nclicks == 5`, `len(icis) == 4`) in `S782M`, is `ln(ICI2 / ICI1)` systematically nonzero across dates and basins (`BAL` vs. `HEL`)?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 29 | 444 | 0.1590 | [0.0878, 0.2249] | 0.0002 | 22/29 |
| `G1` | 9 | 240 | 0.1908 | [0.0729, 0.2801] | 0.0210 | 8/9 |
| `G2` | 30 | 444 | 0.1579 | [0.0896, 0.2233] | 0.0002 | 23/30 |
| `G3` | 6 | 83 | -0.0923 | [-0.1549, -0.0272] | 0.0666 | 1/6 |
| `G4` | 24 | 361 | 0.2204 | [0.1559, 0.2784] | 0.0001 | 22/24 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- In this 5-click subset, only `2006-07-23` pools both basins (`10 BAL` and `20 HEL` codas; `2006-07-24` has `8 HEL` codas and `0 BAL`); `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- Note on `G3` (`BAL`): with only `6` qualifying `BAL` dates, the exact two-sided sign-flip floor is `2 / 2^6 = 0.03125` (above `0.01`), AND `G3` also reverses sign (`-0.0923`, `1/6` positive dates vs. `+0.1590` overall and `+0.2204` in `HEL`), failing both the sign and significance rules (note that this observed sign change on 6 dates does not by itself establish a population difference).
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s782m-5click-ici2-vs-ici1-ratio/score.py --self-test
python3 experiments/s782m-5click-ici2-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-5click-ici2-vs-ici1-ratio.json"
python3 experiments/s782m-5click-ici2-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-5click-ici2-vs-ici1-ratio.json"
```
