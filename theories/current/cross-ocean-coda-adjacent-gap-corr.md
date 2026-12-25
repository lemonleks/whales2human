# T-2955 · Within-Coda Adjacent-Gap Timing Residual Correlation Across Four Coda Archives (`S02`, `S782M`, `S01`, `S19A`)

- **PR:** [#2955](https://github.com/DenisSergeevitch/whales2human/pull/2955) (`@kviz781`)
- **Stage:** Stage 2 (within-coda motor-timing structure across 3 ocean archives + single-wearer tag control; zero listener claim)
- **Frozen plan:** [`experiments/cross-ocean-coda-adjacent-gap-corr/plan.md`](../../experiments/cross-ocean-coda-adjacent-gap-corr/plan.md) (committed and pushed at `d06e09435` before scoring)
- **Verdict:** **`CROSS_OCEAN_ADJACENT_COUPLING`** — after removing each `(date, group, coda_type, m)` cell's rhythm template and each coda's global multiplicative tempo shift, adjacent gap-timing residuals inside a coda show a **positive** excess lag-1 correlation (`adj_bar = r_1 + 1/m > 0`) in all `3/3` ocean archives (`S02 +0.0899`, `p = 0.0001`; `S782M` `clean` `+0.1512`, `p = 0.0039`; `S01 +0.0870`, `p = 0.0001`) and on the overlapping single-wearer Dominica tag subset (`S19A +0.1226`, `p = 0.0010`), with positive point estimates across `G1` (`min_ICI > 50 ms`, where `S782M` has `5` dates and `p = 0.1250`), even and uneven architectures, and `m >= 5`. Post hoc review checks show this does **not** prove smooth local tempo modulation: in `S01`/`S19A` `1+1+3` codas, gaps scale in two blocks (`r(1,2) = +0.51`, `r(3,4) = +0.17`, but `r(2,3) = -0.70`), matching the gap-elasticity split of [T-2631](cross-ocean-gap-elasticity.md).

## 1. Motivation and Scope

In motor-timing theory, three distinct regimes govern timing deviations around a rhythm template after removing global tempo:
1. **Exchangeable interval-level noise:** `adj_i = r_1(i) + 1/m = 0` (exact permutation expectation of `r_1` for any zero-sum vector of length `m` is `-1/m`).
2. **Wing–Kristofferson click-boundary jitter / compensatory error correction:** Independent timing noise on click arrival times induces opposite-sign errors on consecutive gaps (`adj_i < 0`).
3. **Smooth within-coda tempo modulation / local rubato:** Gradual acceleration or deceleration within a single coda induces positive co-variation between adjacent gap residuals (`adj_i > 0`).

We tested `adj_i` across three ocean archives (`S02`, `S782M` `clean`, `S01`) and single-wearer tags (`S19A`).

## 2. Dataset Hygiene and Verification

- **Pinned SHA-256 verified inputs (never committed; all four tables were previously used in earlier studies in this repository, e.g. [T-2631](cross-ocean-gap-elasticity.md)):** `pacific_coda_data.csv` (`S02`), `med.csv` (`S782M`, strictly `codacontam == 'clean'`), `DominicaCodas.csv` (`S01`, parsing both `DD/MM/YYYY` and `DD-MM-YYYY`), and `S19A.csv` (`S19A`, `Focal in {'1', '1.0'}`, modal tag date via `S01` `codaNUM2018`, excluding **both** copies of cross-tag duplicates within `(date, m)` at `<= 0.002 s`). Note that `S19A` is **not** an independent fourth archive: ~`1,000` of its `1,010` scored codas also appear in `S01`, so `S19A` serves as an overlapping single-wearer subset rather than an independent sample (`16,652` codas across the three ocean archives `S02` + `S782M` + `S01`). Also note that `S02` and `S782M` cells pool callers within `(date, grpvar)` rather than separating individual whales.
- **Self-test & independent verification:**
  - `score.py --self-test` verified all three regimes: exchangeable null `adj_bar = -0.0036` (`p = 0.6842`); Wing–Kristofferson click-boundary jitter `adj_bar = -0.0986` (`p = 0.0001`); smooth within-coda drift `adj_bar = +0.3844` (`p = 0.0001`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 20 dataset × guard counts and `adj_bar` values to `max abs diff = 4.163e-16 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

### Primary (`P1`: `adj_i = r_1(i) + 1/m`, `m >= 4`, `n >= 10`)

| Dataset | Dates | Cells | Codas | `adj_bar` | Pos / Total Dates | `p_date` | 95% Date Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`S02` (Pacific)** | 118 | 331 | 10,117 | **`+0.0899`** | 95 / 118 | **`0.0001`** | `[+0.0696, +0.1094]` |
| **`S782M` (Med `clean`)** | 10 | 17 | 276 | **`+0.1512`** | 9 / 10 | **`0.0039`** | `[+0.0966, +0.2077]` |
| **`S01` (Dominica)** | 75 | 140 | 6,259 | **`+0.0870`** | 62 / 75 | **`0.0001`** | `[+0.0644, +0.1094]` |
| **`S19A` (Single-wearer)** | 13 | 27 | 1,010 | **`+0.1226`** | 11 / 13 | **`0.0010`** | `[+0.0722, +0.1698]` |

### Frozen Guards (`G1` `min_ICI > 50 ms`, `G2` Even vs. Uneven, `G3` `m >= 5`)

| Guard | `S02` `adj_bar` (`p_date`, dates) | `S782M` `adj_bar` (`p_date`, dates) | `S01` `adj_bar` (`p_date`, dates) | `S19A` `adj_bar` (`p_date`, dates) |
| --- | --- | --- | --- | --- |
| **`G1` (`min_ICI > 50 ms`)** | **`+0.0825`** (`0.0001`, 104 d) | `+0.1261` (`0.1250`, 5 d) | **`+0.0833`** (`0.0001`, 75 d) | **`+0.1169`** (`0.0015`, 13 d) |
| **`G2` (`even`, ratio `<= 1.5`)** | **`+0.0859`** (`0.0001`, 64 d) | `+0.1159` (`1.0000`, 2 d) | **`+0.0829`** (`0.0001`, 48 d) | **`+0.1252`** (`0.0312`, 7 d) |
| **`G2` (`uneven`, ratio `> 1.5`)** | **`+0.1084`** (`0.0001`, 70 d) | **`+0.1518`** (`0.0039`, 9 d) | **`+0.1065`** (`0.0001`, 52 d) | **`+0.1172`** (`0.0078`, 10 d) |
| **`G3` (`m >= 5`, `>= 6` clicks)** | **`+0.1173`** (`0.0001`, 91 d) | `+0.2613` (`0.1250`, 4 d) | **`+0.0946`** (`0.0449`, 11 d) | `+0.2273` (`1.0000`, 1 d) |

### Post-Hoc Diagnostics (Added 2026-12-25 After Review)

*Chosen after seeing the frozen results above.*

1. **`1+1+3` pair-by-pair double-centered residual correlations (`R`):**
   - `S01` (`n = 3,489` codas): `r(1,2) = +0.506`, **`r(2,3) = -0.697`**, `r(3,4) = +0.166`.
   - `S19A` (`n = 746` codas): `r(1,2) = +0.503`, **`r(2,3) = -0.711`**, `r(3,4) = +0.168`.
   - Adjacent gaps inside the long block `(1,2)` and inside the short block `(3,4)` correlate positively, whereas the boundary pair `(2,3)` is strongly negative (`-0.70`), directly matching the block-scaling / differential gap-elasticity pattern previously reported in [T-2631](cross-ocean-gap-elasticity.md) (`1+1+3` long vs. short gap elasticities `[1.15, 1.07, 0.53, 0.71]`). As noted in review, removing each gap's own tempo slope lowers `S02` from `+0.090` to `+0.048`.
2. **Independent-gap unequal-variance shuffle baseline (100 within-cell shuffles of each gap's residuals `E_{.,k}` across codas):**
   - `S02`: `+0.0055 ± 0.0054` (observed `+0.0899`)
   - `S782M`: `+0.0021 ± 0.0228` (observed `+0.1512`)
   - `S01`: `+0.0186 ± 0.0074` (observed `+0.0870`)
   - `S19A`: `+0.0103 ± 0.0156` (observed `+0.1226`)
   - When gap positions have unequal variances, independent gap noise gives a small **positive** baseline rather than exact zero; the observed coupling survives well above this baseline in every dataset.

## 4. Interpretation and Limits

1. **Positive within-coda lag-1 coupling, with block scaling as a strong rival (zero listener claim):** Across `16,652` codas in three ocean archives (`S02`, `S782M` `clean`, `S01`) and the overlapping single-wearer `S19A` subset, adjacent gap residuals are positively correlated (`+0.087` to `+0.151`), exceeding both the exact `-1/m` exchangeable expectation and the unequal-variance independent-gap shuffle baseline (`+0.002` to `+0.019`). Point estimates are positive across all guards, though `S782M` under `G1` (`min_ICI > 50 ms`) has only `5` dates (`p = 0.1250`).
2. **Block scaling vs. smooth tempo modulation:** We **withdraw** the stronger claim that this proves smooth local tempo modulation across all codas. In `1+1+3` codas (the commonest type in `S01`/`S19A`), the positive average `r_1` comes from two-block scaling (`r(1,2) = +0.51`, `r(3,4) = +0.17`, `r(2,3) = -0.70`, cf. [T-2631](cross-ocean-gap-elasticity.md)), and removing per-gap tempo slopes cuts `S02` roughly in half (`+0.090 -> +0.048`). Furthermore, `S02` and `S782M` cells pool callers within `(date, grpvar)`.
3. **What would falsify or refine this:** Test residual adjacent-gap correlation *after* removing per-gap tempo-elasticity slopes on new localized single-caller recordings outside Dominica, separating even codas from multi-block uneven codas.
