# T-4870 · Mean within-coda IPI vs. click count in single-view S19A codas

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `99ef16e497` · **PR:** [#4870](https://github.com/DenisSergeevitch/whales2human/pull/4870)

## Question
In single-tag-per-calendar-date `S19A` codas (14 canonical calendar dates) with finite positive `IPI` values, does mean `IPI` correlate with `nClicks`?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 14 | 3082 | 0.0393 | [-0.0475, 0.1284] | 0.4019 | 8/14 |
| `G1` | 14 | 3082 | 0.0393 | [-0.0485, 0.1245] | 0.4019 | 8/14 |
| `G2` | 12 | 1142 | 0.1050 | [-0.0186, 0.2209] | 0.1260 | 7/12 |
| `G3` | 14 | 1796 | 0.0740 | [-0.0680, 0.1997] | 0.3153 | 9/14 |
| `G4` | 11 | 2833 | 0.0238 | [-0.0666, 0.1089] | 0.6270 | 6/11 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- Rows containing the `65535` missing-value sentinel in `IPI` columns (e.g., `IPI1` on `S19A` line 40) are excluded.
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s19a-ipi-mean-vs-nclicks/score.py --self-test
python3 experiments/s19a-ipi-mean-vs-nclicks/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-ipi-mean-vs-nclicks.json"
python3 experiments/s19a-ipi-mean-vs-nclicks/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-ipi-mean-vs-nclicks.json"
```
