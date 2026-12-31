# T-5075 · Within-Run Coda Rhythm Precision Warm-Up vs. Fatigue Across Oceans

**Verdict:** `HETEROGENEOUS_OR_NULL` → [`theories/failed/bout-rhythm-warmup-fatigue.md`](../../theories/failed/bout-rhythm-warmup-fatigue.md).  
**Plan:** [plan.md](plan.md) (frozen in commit `26b91b028c` prior to writing or running `score.py`).  
**Stage & Framing:** Stage 2 exploratory reanalysis of reused public catalogues (`S19A` and `S782M`). In `S19A`, `Focal == 1` is a provisional tag-level loudness/near-wearer label (`coda-loudness-label` in [known-faults.csv](../../tools/known-faults.csv)), not verified individual caller identity. No discovery-table row or translation progress bar is altered.

## Correction in review: repeated Mediterranean codas

[T-3340](../../experiments/mediterranean-repeats/README.md) lists 33 codas that stand twice in `S782M`. The frozen filter removed exact duplicates only, so 13 of the listed second copies stayed in. All numbers on this page leave out every listed second copy. This change was made in review, after the outcomes were seen. The frozen run is kept here for comparison and in full in `results.json`.

| | Corrected (leads) | Frozen plan |
| --- | ---: | ---: |
| `S782M` clean codas | 4,848 | 4,861 |
| `S782M` runs, codas in runs | 208, 1,261 | 209, 1,273 |
| `S782M` pooled slope (95% CI) | +0.000082 (−0.003962 to +0.004192) | +0.000253 (−0.003806 to +0.004414) |
| `S782M` without the opening coda (95% CI) | −0.000924 (−0.005501 to +0.003493) | −0.000559 (−0.005100 to +0.003860) |
| `BAL` (95% CI) | −0.000498 (−0.004623 to +0.003658) | −0.000405 (−0.004420 to +0.003670) |
| `HEL` (95% CI) | +0.001433 (−0.007366 to +0.011069) | +0.001796 (−0.007227 to +0.011634) |
| Verdict | `HETEROGENEOUS_OR_NULL` | `HETEROGENEOUS_OR_NULL` |

---

## 1. Summary of Findings

- **Primary 1 (`S19A`, Dominica DTAG, `Focal == 1`, `sw106a < 30,625 s`, `coda-pairs.csv` dedup, `T_bout <= 10 s`, `L >= 4`):** Across 114 runs (863 codas, 14 canonical ISO dates), the pooled within-run slope of rhythm deviation `d_i = ‖r_i − r_bar‖₂` on normalized position `pos_norm` is −0.003979 (date-cluster 95% CI −0.008675 to +0.002268, within-run permutation `p = 0.0145`, LODO range −0.005859 to −0.001259). However, the date-cluster CI spans zero, the equal-date slope is −0.001148 (95% CI −0.007245 to +0.005599, `p = 0.6398`, 9/14 dates negative), and excluding the opening position (`pos >= 1` guard) gives a pooled slope of −0.000438 (95% CI −0.003139 to +0.003731, `p = 0.7978`). Thus, `s19a_clear` is `false` for warm-up and `false` for fatigue.
- **Primary 2 (`S782M`, Mediterranean clean recording-file order, all listed second copies left out, `L >= 4`):** Across 208 runs (1,261 codas, 70 dates), the pooled within-run slope is +0.000082 (95% CI −0.003962 to +0.004192, `p = 0.9630`, LODO range −0.000773 to +0.000655), and equal-date slope is −0.000700 (95% CI −0.006780 to +0.005504, `p = 0.7908`). Both `BAL` (−0.000498, `p = 0.7866`) and `HEL` (+0.001433, `p = 0.7713`) have intervals that include zero, so drift in either direction remains uncertain. Thus, `s782m_clear` is `false` for warm-up and `false` for fatigue.

---

## 2. Inputs, SHA-256 Verification, and Corpus Hygiene

- **`S19A`** ([SOURCES.md](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. 2026 / DSWP): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Raw rows: 3,933 across 23 tags and 14 canonical ISO dates (1-tag-to-1-day assertion passed). Raw `Focal == 1` rows: 1,423; dropped 25 focal rows at `sw106a >= 30,625 s` (59 all-row), 1 focal row with `nClicks < 3` or `> 41`, and 12 focal rows failing `ICI >= 15 ms` hygiene, leaving 1,385 valid focal rows. Across 51 dual-focal pairs in [coda-pairs.csv](../../tools/coda-pairs.md) (SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`), `coda-pairs.csv` dedup retains 1,334 rows, drop-both retains 1,283, and single-tag-per-day retains 1,156.
- **`S782M`** ([SOURCES.md](../../SOURCES.md#s782m-mediterranean-dialects), Hersh et al. 2026): SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Raw rows: 5,291; dropped 412 non-clean rows and 1 ICI-hygiene row, leaving 4,848 clean valid rows. Raw exact-duplicate Balearic rows: 19 (19 in `BAL`). The frozen filter removed 17 clean copies. The corrected run leaves out 30 clean second copies listed by T-3340, leaving 4,848 clean rows.
- **Inference parameters:** Date-cluster bootstrap `B = 4,000` (seed `202612291`, refit OLS per draw); within-run order permutation `P = 4,000` (seed `202612292`).

---

## 3. Primary 1 (`S19A`, Dominica DTAG) Results

| Specification | Codas | Obs | Runs | Dates | Pooled slope (95% CI) | Perm p | Equal-date slope (95% CI) | Perm p | Neg dates | LODO pooled range |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |
| **Primary (`Focal == 1`, `coda-pairs.csv` dedup, 10 s)** | 863 | 863 | 114 | 14 | −0.0040 (−0.0087 to +0.0023) | 0.0145 | −0.0011 (−0.0072 to +0.0056) | 0.6398 | 9 of 14 | −0.0059 to −0.0013 |
| Unnormalized `k` (`0..L−1`) | 863 | 863 | 114 | 14 | −0.0004 (−0.0009 to +0.0001) | 0.0132 | −0.0001 (−0.0012 to +0.0014) | 0.9203 | 10 of 14 | −0.0005 to −0.0002 |
| Guard `pos >= 1` (drop `pos == 0`) | 863 | 749 | 114 | 14 | −0.0004 (−0.0031 to +0.0037) | 0.7978 | +0.0028 (−0.0026 to +0.0086) | 0.3792 | 6 of 14 | −0.0018 to +0.0009 |
| Drop both of 51 dual-focal pairs | 821 | 821 | 108 | 14 | −0.0042 (−0.0091 to +0.0024) | 0.0082 | −0.0012 (−0.0073 to +0.0056) | 0.6036 | 9 of 14 | −0.0062 to −0.0014 |
| Single tag per canonical date (14 tags) | 737 | 737 | 97 | 14 | −0.0045 (−0.0090 to +0.0018) | 0.0107 | −0.0018 (−0.0077 to +0.0048) | 0.4846 | 9 of 14 | −0.0064 to −0.0013 |
| Global `coda_pairs.second` dedup | 811 | 811 | 107 | 14 | −0.0036 (−0.0084 to +0.0029) | 0.0317 | −0.0010 (−0.0071 to +0.0058) | 0.7058 | 9 of 14 | −0.0056 to −0.0004 |
| Bout gap cutoff `<= 5 s` | 730 | 730 | 108 | 14 | −0.0015 (−0.0039 to +0.0018) | 0.3359 | +0.0003 (−0.0042 to +0.0060) | 0.8855 | 8 of 14 | −0.0025 to +0.0001 |
| Bout gap cutoff `<= 20 s` | 933 | 933 | 109 | 14 | −0.0052 (−0.0094 to +0.0015) | 0.0010 | −0.0043 (−0.0094 to +0.0006) | 0.0377 | 9 of 14 | −0.0074 to −0.0029 |
| Onset-to-onset gap `<= 10 s` | 854 | 854 | 116 | 14 | −0.0035 (−0.0077 to +0.0023) | 0.0265 | −0.0011 (−0.0071 to +0.0056) | 0.6671 | 9 of 14 | −0.0053 to −0.0014 |
| `decision_tree_coda_type` strata | 857 | 857 | 113 | 14 | −0.0039 (−0.0084 to +0.0021) | 0.0130 | −0.0013 (−0.0073 to +0.0055) | 0.5829 | 9 of 14 | −0.0058 to −0.0015 |
| All whales (no `Focal == 1` filter) | 1,758 | 1,758 | 176 | 14 | +0.0004 (−0.0024 to +0.0036) | 0.7718 | +0.0005 (−0.0033 to +0.0046) | 0.7591 | 7 of 14 | −0.0004 to +0.0011 |

### `S19A` Per-Coda-Type Heterogeneity (Primary Run)

| Group | Codas | Runs | Dates | Median L | Pooled slope (95% CI) | Perm p | Equal-date slope | Neg dates |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| `1+1+3` | 636 | 78 | 10 | 6.0 | −0.0039 (−0.0094 to +0.0033) | 0.0350 | −0.0017 | 5 of 10 |
| `3D` | 9 | 2 | 2 | 4.5 | +0.0272 (+0.0240 to +0.0301) | 0.2232 | +0.0270 | 0 of 2 |
| `4R2` | 13 | 2 | 1 | 6.5 | +0.0131 | NA | +0.0131 | 0 of 1 |
| `5R1` | 163 | 24 | 9 | 6.0 | −0.0084 (−0.0165 to +0.0052) | 0.0357 | −0.0069 | 6 of 9 |
| `5R2` | 22 | 4 | 3 | 5.5 | −0.0018 (−0.0088 to +0.0085) | 0.7413 | +0.0007 | 1 of 3 |
| `5R3` | 16 | 3 | 1 | 6.0 | −0.0021 | NA | −0.0021 | 1 of 1 |
| `9i` | 4 | 1 | 1 | 4.0 | +0.0043 | NA | +0.0043 | 0 of 1 |

### `S19A` Per-Social-Unit Breakdown (Primary Run)

| Group | Codas | Runs | Dates | Median L | Pooled slope (95% CI) | Perm p | Equal-date slope | Neg dates |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| `A` | 273 | 35 | 3 | 6.0 | −0.0085 (−0.0111 to +0.0301) | 0.0227 | +0.0084 | 1 of 3 |
| `F` | 118 | 18 | 2 | 6.0 | +0.0055 (−0.0020 to +0.0062) | 0.0662 | +0.0021 | 1 of 2 |
| `J` | 108 | 11 | 4 | 8.0 | −0.0029 (−0.0164 to +0.0062) | 0.2762 | −0.0049 | 3 of 4 |
| `N` | 4 | 1 | 1 | 4.0 | +0.0240 | NA | +0.0240 | 0 of 1 |
| `S` | 153 | 20 | 3 | 6.0 | −0.0084 (−0.0146 to +0.0005) | 0.0177 | −0.0076 | 2 of 3 |
| `U` | 191 | 26 | 3 | 6.0 | −0.0016 (−0.0039 to +0.0058) | 0.5504 | −0.0001 | 2 of 3 |
| `ZZZ` | 16 | 3 | 1 | 6.0 | −0.0021 | NA | −0.0021 | 1 of 1 |

---

## 4. Primary 2 (`S782M`, Mediterranean) Results

| Specification | Codas | Obs | Runs | Dates | Pooled slope (95% CI) | Perm p | Equal-date slope (95% CI) | Perm p | Neg dates | LODO pooled range |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |
| **Primary (clean, listed second copies left out)** | 1,261 | 1,261 | 208 | 70 | +0.0001 (−0.0040 to +0.0042) | 0.9630 | −0.0007 (−0.0068 to +0.0055) | 0.7908 | 43 of 70 | −0.0008 to +0.0007 |
| Balearic only (`BAL`) | 895 | 895 | 141 | 43 | −0.0005 (−0.0046 to +0.0037) | 0.7866 | −0.0031 (−0.0091 to +0.0027) | 0.2162 | 25 of 43 | −0.0018 to +0.0002 |
| Hellenic only (`HEL`) | 366 | 366 | 67 | 28 | +0.0014 (−0.0074 to +0.0111) | 0.7713 | +0.0020 (−0.0103 to +0.0149) | 0.7391 | 19 of 28 | −0.0011 to +0.0034 |
| High-confidence `codamax >= 0.80` | 1,047 | 1,047 | 157 | 68 | +0.0002 (−0.0045 to +0.0054) | 0.9298 | +0.0011 (−0.0046 to +0.0074) | 0.7008 | 35 of 68 | −0.0009 to +0.0015 |
| Unnormalized `k` (`0..L−1`) | 1,261 | 1,261 | 208 | 70 | −0.0001 (−0.0006 to +0.0004) | 0.6516 | +0.0001 (−0.0015 to +0.0018) | 0.8788 | 45 of 70 | −0.0002 to −0.0000 |
| Guard `pos >= 1` (drop `pos == 0`) | 1,261 | 1,053 | 208 | 70 | −0.0009 (−0.0055 to +0.0035) | 0.7103 | +0.0005 (−0.0055 to +0.0067) | 0.8813 | 35 of 70 | −0.0018 to −0.0001 |
| Frozen filter (clean exact duplicates removed) | 1,273 | 1,273 | 209 | 70 | +0.0003 (−0.0038 to +0.0044) | 0.8908 | −0.0006 (−0.0067 to +0.0056) | 0.8388 | 43 of 70 | −0.0006 to +0.0008 |
| All copies kept (`with_exact_dups`) | 1,271 | 1,271 | 209 | 70 | +0.0002 (−0.0038 to +0.0044) | 0.8968 | −0.0006 (−0.0067 to +0.0056) | 0.8298 | 43 of 70 | −0.0006 to +0.0008 |

### `S782M` Per-Coda-Type Heterogeneity (Primary Run)

| Group | Codas | Runs | Dates | Median L | Pooled slope (95% CI) | Perm p | Equal-date slope | Neg dates |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| `31` | 45 | 8 | 8 | 5.0 | −0.0035 (−0.0199 to +0.0155) | 0.6491 | −0.0007 | 4 of 8 |
| `32` | 14 | 3 | 2 | 5.0 | +0.0223 (−0.0317 to +0.0464) | 0.3304 | +0.0073 | 1 of 2 |
| `33` | 27 | 5 | 5 | 5.0 | −0.0136 (−0.0347 to +0.0093) | 0.2632 | −0.0124 | 3 of 5 |
| `41` | 226 | 33 | 21 | 6.0 | −0.0055 (−0.0095 to −0.0010) | 0.0242 | −0.0047 | 14 of 21 |
| `42` | 82 | 18 | 11 | 4.0 | −0.0044 (−0.0144 to +0.0051) | 0.3457 | −0.0032 | 7 of 11 |
| `43` | 467 | 66 | 22 | 6.0 | +0.0006 (−0.0057 to +0.0058) | 0.7721 | −0.0016 | 11 of 22 |
| `44` | 4 | 1 | 1 | 4.0 | −0.0317 | NA | −0.0317 | 1 of 1 |
| `45` | 66 | 12 | 11 | 5.0 | +0.0089 (−0.0031 to +0.0212) | 0.0907 | +0.0104 | 4 of 11 |
| `46` | 47 | 9 | 6 | 5.0 | +0.0199 (−0.0041 to +0.0525) | 0.2869 | +0.0202 | 1 of 6 |
| `47` | 72 | 14 | 10 | 4.0 | +0.0264 (−0.0176 to +0.0675) | 0.2047 | +0.0225 | 4 of 10 |
| `48` | 6 | 1 | 1 | 6.0 | −0.0064 | NA | −0.0064 | 1 of 1 |
| `49` | 176 | 31 | 15 | 5.0 | −0.0048 (−0.0085 to −0.0017) | 0.1595 | −0.0051 | 10 of 15 |
| `52` | 4 | 1 | 1 | 4.0 | −0.0660 | NA | −0.0660 | 1 of 1 |
| `54` | 5 | 1 | 1 | 5.0 | −0.0047 | NA | −0.0047 | 1 of 1 |
| `55` | 4 | 1 | 1 | 4.0 | −0.0702 | NA | −0.0702 | 1 of 1 |
| `61` | 8 | 2 | 2 | 4.0 | −0.0087 (−0.0235 to +0.0062) | 0.6033 | −0.0087 | 1 of 2 |
| `71` | 4 | 1 | 1 | 4.0 | −0.0247 | NA | −0.0247 | 1 of 1 |
| `82` | 4 | 1 | 1 | 4.0 | −0.0147 | NA | −0.0147 | 1 of 1 |

---

## 5. Interpretation and Limitations

1. **No cross-ocean warm-up or fatigue precision trend:** Under the pre-registered criteria, neither `WARMUP_CROSS_OCEAN` nor `FATIGUE_CROSS_OCEAN` is supported. `S782M` fails the bootstrap criterion: its pooled slope is `+0.000082` and the date-cluster 95% CI (−0.003962 to +0.004192) includes zero, as do the `BAL` and `HEL` intervals. This does not show that drift is absent.
2. **First-position (`pos == 0`) sensitivity in `S19A`:** Although `S19A_primary` yields a small negative pooled slope (`−0.0040`, permutation `p = 0.0145`), its date-cluster bootstrap 95% CI (−0.0087 to +0.0023) crosses zero, equal-date weighting is near zero (`−0.0011`, `p = 0.6398`), and dropping `pos == 0` (`pos >= 1` guard) gives `−0.000438` (95% CI −0.00314 to +0.00373, `p = 0.7978`). That slope is still negative, so it passes the plan's sign guard. The criterion that fails is the bootstrap interval. Much of the point estimate comes from the opening coda, but the interval after dropping it is wide enough for drift in either direction.
3. **Provisional caller labels and file order:** `Focal == 1` in `S19A` reflects received acoustic prominence rather than verified caller identity (`all_whales_no_focal` gives `+0.0004`, `p = 0.7718`), and `S782M` relies on `codanum` ordering within recording files without inter-coda gap timestamps.

## 6. Verification

```sh
python3 -I experiments/bout-rhythm-warmup-fatigue/score.py --self-test
python3 -I experiments/bout-rhythm-warmup-fatigue/score.py --data-dir "$D"
python3 -I experiments/bout-rhythm-warmup-fatigue/check.py --data-dir "$D"
python3 -I experiments/bout-rhythm-warmup-fatigue/render_docs.py --check
```
