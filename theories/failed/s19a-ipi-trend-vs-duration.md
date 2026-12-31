# T-4736 · Within-coda IPI shift (IPI_last - IPI1) vs. coda duration in single-view S19A codas

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `b6d2b73ce8` · **PR:** [#4736](https://github.com/DenisSergeevitch/whales2human/pull/4736)

## Question
In single-tag-per-calendar-date `S19A` codas (14 canonical calendar dates) with `>= 3` contiguous positive `IPI` values, does `IPI_last - IPI1` correlate with coda `Duration`?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 14 | 3082 | 0.0272 | [-0.0303, 0.0853] | 0.3849 | 9/14 |
| `G1` | 14 | 3082 | 0.0272 | [-0.0304, 0.0852] | 0.3849 | 9/14 |
| `G2` | 13 | 1149 | -0.0178 | [-0.1619, 0.1398] | 0.8267 | 6/13 |
| `G3` | 14 | 1796 | 0.0250 | [-0.0811, 0.1192] | 0.6566 | 9/14 |
| `G4` | 11 | 2833 | 0.0175 | [-0.0416, 0.0782] | 0.5947 | 7/11 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- Post-review sentinel correction (retaining the original unscreened run for transparency): the original run included `103` codas with `65535` IPI sentinels (`70` with a sentinel endpoint + `33` with an interior sentinel), giving `P1 = 0.0182` (`p = 0.5454`, `3,185` codas, `14` dates). Excluding all `103` sentinel-bearing codas gives the corrected table above (`P1 = 0.0272`, `p = 0.3849`, `3,082` codas, `14` dates); both runs yield `NOT_SUPPORTED`.
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.735e-17).
```bash
D=$(mktemp -d)
python3 experiments/s19a-ipi-trend-vs-duration/score.py --self-test
python3 experiments/s19a-ipi-trend-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-ipi-trend-vs-duration.json"
python3 experiments/s19a-ipi-trend-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-ipi-trend-vs-duration.json"
```
