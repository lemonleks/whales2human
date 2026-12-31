# T-5075 · Within-Run Coda Rhythm Precision Warm-Up vs. Fatigue Across Oceans

**Pre-registered verdict: `HETEROGENEOUS_OR_NULL`.** Neither consistent cross-ocean rhythm warm-up nor fatigue is established within contiguous same-type coda runs (`L >= 4`).

@lebedevilya with Antigravity · exploratory reanalysis of reused catalogues · [plan](../../experiments/bout-rhythm-warmup-fatigue/plan.md) frozen in `26b91b028c` before scoring · [report](../../experiments/bout-rhythm-warmup-fatigue/report.md) · [scorer](../../experiments/bout-rhythm-warmup-fatigue/score.py) · [independent verifier](../../experiments/bout-rhythm-warmup-fatigue/check.py) · [results](../../experiments/bout-rhythm-warmup-fatigue/results.json)

## What was tested

Within contiguous same-type coda runs of length `L >= 4`, we measured each coda's Euclidean rhythm deviation `d_i = ‖r_i − r_bar‖₂` from its full-stratum simplex centroid `r_bar` over all eligible tokens in `(Date, Tag/File, CodaType, nClicks)`, and fit within-run fixed-effects OLS of `d_i` on normalized run position `pos_norm = k / (L − 1) in [0, 1]` with 4,000-draw date-cluster bootstrap 95% CIs (refit on each draw), 4,000-draw within-run order-permutation p-values, and LODO checks.

- **Primary 1 (`S19A`, Dominica DTAG, Assayag et al. 2026):** `Focal == 1` (provisional loudness/near-wearer label, not verified caller identity), 14 canonical ISO dates with 1-tag-to-1-day assertion, `sw106a < 30,625 s` cutoff ([tools/s06.py](../../tools/s06.py#L31)), [coda-pairs.csv](../../tools/coda-pairs.md) deduplication (1,334 codas), and `TsTo` inter-coda gap `<= 10 s`.
- **Primary 2 (`S782M`, Mediterranean, Hersh et al. 2026):** `codacontam == clean` recording-file order (`codanum`), leaving out the 30 clean second copies listed by T-3340 (4,848 codas).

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

## Core Results

| Specification | Codas | Obs | Runs | Dates | Pooled slope (95% CI) | Perm p | Equal-date slope (95% CI) | Perm p | Neg dates | LODO pooled range |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |
| `S19A` primary (`Focal == 1`, `coda-pairs` dedup, 10 s) | 863 | 863 | 114 | 14 | −0.0040 (−0.0087 to +0.0023) | 0.0145 | −0.0011 (−0.0072 to +0.0056) | 0.6398 | 9 of 14 | −0.0059 to −0.0013 |
| `S19A` guard `pos >= 1` (drop `pos == 0`) | 863 | 749 | 114 | 14 | −0.0004 (−0.0031 to +0.0037) | 0.7978 | +0.0028 (−0.0026 to +0.0086) | 0.3792 | 6 of 14 | −0.0018 to +0.0009 |
| `S19A` drop both of 51 dual-focal pairs | 821 | 821 | 108 | 14 | −0.0042 (−0.0091 to +0.0024) | 0.0082 | −0.0012 (−0.0073 to +0.0056) | 0.6036 | 9 of 14 | −0.0062 to −0.0014 |
| `S19A` single tag per canonical date | 737 | 737 | 97 | 14 | −0.0045 (−0.0090 to +0.0018) | 0.0107 | −0.0018 (−0.0077 to +0.0048) | 0.4846 | 9 of 14 | −0.0064 to −0.0013 |
| `S782M` primary (clean, listed second copies left out) | 1,261 | 1,261 | 208 | 70 | +0.0001 (−0.0040 to +0.0042) | 0.9630 | −0.0007 (−0.0068 to +0.0055) | 0.7908 | 43 of 70 | −0.0008 to +0.0007 |
| `S782M` Balearic (`BAL`) | 895 | 895 | 141 | 43 | −0.0005 (−0.0046 to +0.0037) | 0.7866 | −0.0031 (−0.0091 to +0.0027) | 0.2162 | 25 of 43 | −0.0018 to +0.0002 |
| `S782M` Hellenic (`HEL`) | 366 | 366 | 67 | 28 | +0.0014 (−0.0074 to +0.0111) | 0.7713 | +0.0020 (−0.0103 to +0.0149) | 0.7391 | 19 of 28 | −0.0011 to +0.0034 |
| `S782M` `codamax >= 0.80` | 1,047 | 1,047 | 157 | 68 | +0.0002 (−0.0045 to +0.0054) | 0.9298 | +0.0011 (−0.0046 to +0.0074) | 0.7008 | 35 of 68 | −0.0009 to +0.0015 |
| `S782M` guard `pos >= 1` (drop `pos == 0`) | 1,261 | 1,053 | 208 | 70 | −0.0009 (−0.0055 to +0.0035) | 0.7103 | +0.0005 (−0.0055 to +0.0067) | 0.8813 | 35 of 70 | −0.0018 to −0.0001 |

## Why the pre-registered cross-ocean claim fails

1. **Mediterranean, bootstrap criterion failed:** the pooled `S782M` slope is `+0.000082`. Its date-cluster 95% CI (`−0.00396 to +0.00419`) includes zero, and permutation gives `p = 0.9630`. The `BAL` (`−0.00462 to +0.00366`) and `HEL` (`−0.00737 to +0.01107`) intervals also include zero.
2. **Dominica, bootstrap criterion failed:** `S19A` has a negative pooled slope (`−0.003979`, permutation `p = 0.0145`), but its date-cluster 95% CI (`−0.00868 to +0.00227`) includes zero. That alone fails the plan's gate. Without the opening coda the slope is `−0.000438`. It is still negative, so it passes the plan's sign guard.
3. **Drift after the opening coda remains uncertain:** without `pos == 0` the pooled 95% intervals run from `−0.00314 to +0.00373` in `S19A` and from `−0.00550 to +0.00349` in `S782M`. Only the point estimates are close to zero.

## What to preserve and next step

- **What to preserve:** Across 114 Dominica runs and 208 Mediterranean runs (`L >= 4`), no cross-ocean drift in rhythm precision was established. The intervals after the opening coda still allow drift in either direction, so this is not evidence of zero drift. Full-table breakdown and per-type heterogeneity (`S782M` type `41` `−0.0055`, `p = 0.0242`; `S19A` `1+1+3` `−0.0039`, `5R1` `−0.0084`) are preserved in [report.md](../../experiments/bout-rhythm-warmup-fatigue/report.md).
- **Next:** Test whether `pos == 0` excess deviation reflects coda-type switching or bout-initiation acoustics on independent, caller-verified multi-hydrophone deployments with continuous timestamps.
