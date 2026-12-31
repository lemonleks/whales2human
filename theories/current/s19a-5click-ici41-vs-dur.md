# T-4866 · Closing-to-opening ratio ln(ICI4 / ICI1) vs. duration in single-view 5-click S19A codas

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `3b004eb722` · **PR:** [#4866](https://github.com/DenisSergeevitch/whales2human/pull/4866)

## Question
In single-tag-per-calendar-date 5-click `S19A` codas (`nClicks == 5`, contiguous ICIs matching `nClicks - 1`, 14 canonical calendar dates), does scale-invariant `ln(ICI4 / ICI1)` correlate with total duration?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 14 | 2382 | -0.5727 | [-0.6820, -0.4716] | 0.0001 | 0/14 |
| `G1` | 14 | 2382 | -0.5727 | [-0.6782, -0.4676] | 0.0001 | 0/14 |
| `G2` | 12 | 930 | -0.5876 | [-0.6615, -0.5055] | 0.0005 | 0/12 |
| `G3` | 14 | 1380 | -0.6002 | [-0.6929, -0.5065] | 0.0001 | 0/14 |
| `G4` | 11 | 2202 | -0.5815 | [-0.6984, -0.4661] | 0.0010 | 0/11 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- Independent sensitivity check & coda-type caveat (@raphaelorlev): an independent recount confirmed `P1` (`-0.5727`, `2,382` codas across `14` dates). Within-type sensitivity checks give `-0.359` in `1+1+3` (`p = 0.0215`) and `-0.221` in `5R1` (`p = 0.0137`, neither passing `0.01` alone; rank-centered type adjustment gives `-0.322`, `p = 0.003`). Because rhythm helps define `guy_coda_type`, the attenuation after type adjustment is described strictly as a sensitivity check rather than attributed entirely to coda-type mixture.
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.110e-16).
```bash
D=$(mktemp -d)
python3 experiments/s19a-5click-ici41-vs-dur/score.py --self-test
python3 experiments/s19a-5click-ici41-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-5click-ici41-vs-dur.json"
python3 experiments/s19a-5click-ici41-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-5click-ici41-vs-dur.json"
```
