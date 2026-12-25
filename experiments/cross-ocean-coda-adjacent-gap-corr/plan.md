# Frozen Plan · Within-Coda Adjacent-Gap Timing Residual Correlation Across Four Coda Archives (`S02`, `S782M`, `S01`, `S19A`)

- **Branch:** `research/cross-ocean-coda-adjacent-gap-corr`
- **Stage:** Stage 2 (within-coda motor-timing error structure across 3 ocean archives + single-wearer tag control; zero listener claim)
- **Sources:** Pinned CSVs verified by SHA-256 at runtime (never committed to Git):
  - `pacific_coda_data.csv` (`S02`): `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  - `med.csv` (`S782M`): `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
  - `DominicaCodas.csv` (`S01`): `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
  - `S19A.csv` (`S19A`): `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- **Question:** After removing each `(date, group, coda_type, m)` cell's rhythm template (`mu_k = mean_i(ln ICI_{i,k})`) and each coda's global multiplicative tempo shift (`bar_E_i = mean_k(ln ICI_{i,k} - mu_k)`), do adjacent gap-timing residuals `R_{i,k}` inside a coda show **negative** lag-1 excess correlation (Wing–Kristofferson click-boundary jitter / compensatory correction), **positive** lag-1 excess correlation (smooth within-coda tempo drift / local rubato), or **zero** (exchangeable interval-level noise) across `S02`, `S782M` (`clean`), `S01`, and `S19A`?

## 1. Data Hygiene and Cell Construction (Frozen)

1. **`S02` (`pacific_coda_data.csv`):** `date` (`YYYY-MM-DD`), `group = grpvar`, `coda_type = coda_type`, `m = nclicks - 1`.
2. **`S782M` (`med.csv`):** Filter `codacontam == 'clean'` strictly; `date` (`M/D/YYYY` -> `YYYY-MM-DD`), `group = grpvar`, `coda_type = codatype`, `m = nclicks - 1`.
3. **`S01` (`DominicaCodas.csv`):** Parse `Date` supporting **both** `DD/MM/YYYY` and `DD-MM-YYYY` -> `YYYY-MM-DD`, `group = Unit`, `coda_type = CodaType`, `m = nClicks - 1`.
4. **`S19A` (`S19A.csv`):** Filter `Focal in {'1', '1.0'}`; assign each `Tag` its modal `S01` date via `codaNUM2018` in `DominicaCodas.csv`; exclude **both** copies of any cross-tag duplicate pair within `(date, m)` at `max_k |ICI_k(a) - ICI_k(b)| <= 0.002 s`; `group = Tag`, `coda_type = decision_tree_coda_type` (fallback `guy_coda_type`).
5. **Eligibility:** `m >= 4` (`nClicks >= 5`), all `ICI_1..ICI_m` finite and `> 0`, non-empty `date`/`group`/`coda_type`. Group by `(date, group, coda_type, m)` and retain cells with `n >= 10` codas.

## 2. Test Statistic, Exact Permutation Baseline, Inference, and Guards (Frozen)

1. **Double-centered timing residual:** Inside each qualifying cell `c` with `n` codas and `m` gaps:
   - Let `L_{i,k} = ln(ICI_{i,k})`, `mu_k = (1/n) sum_i L_{i,k}`, `E_{i,k} = L_{i,k} - mu_k`, and `R_{i,k} = E_{i,k} - (1/m) sum_j E_{i,j}`.
   - For each coda `i` with `S_i = sum_{k=1}^m R_{i,k}^2 > 1e-18`, define the lag-1 residual correlation `r_1(i) = sum_{k=1}^{m-1} (R_{i,k} * R_{i,k+1}) / S_i`.
   - Under uniform random permutation of the `m` entries of `R_i` (since `sum_k R_{i,k} = 0`), the exact expectation is `E_perm[r_1(i)] = -1 / m`.
   - Define the **excess adjacent-gap correlation** `adj_i = r_1(i) + 1 / m`.
2. **Aggregation (`P1`):** Average `adj_i` across codas in each cell (`adj_c`), average `adj_c` across cells in each date (`adj_date`), and compute the **equal-date mean `adj_bar`** for each dataset.
3. **Inference (seed `20261224`):** Two-sided date sign-flip `p_date` (exact `2^D` if `D <= 14`, else `10,000` Monte Carlo flips) and 95% date-bootstrap CI (`2,000` resamples, linear quantiles).
4. **Guards:**
   - **`G1` (`min_ICI > 0.050 s`):** Drop codas with `min(ICI) <= 0.050 s` before cell formation (guards against short-gap digitization/marking click-boundary noise).
   - **`G2` (`even` vs. `uneven` architecture):** Split `P1` cells by whether `max_k(median(ICI_k / dur)) / min_k(median(ICI_k / dur)) <= 1.5` (`even`) vs `> 1.5` (`uneven`).
   - **`G3` (`m >= 5` longer codas, `nClicks >= 6`):** Restrict to codas with `>= 5` gaps (`>= 4` adjacent pairs per coda).
5. **Verification:** `--self-test` verifying all 3 synthetic regimes (exchangeable gap noise -> `p_date > 0.10`; Wing–Kristofferson click-boundary jitter -> `adj_bar < 0`, `p_date < 0.01`; smooth within-coda tempo drift -> `adj_bar > 0`, `p_date < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts and `adj_bar` across `P1`, `G1`, `G2_even`, `G2_uneven`, and `G3` on all 4 datasets to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on `P1` Across the 3 Ocean Archives `S02`, `S782M`, `S01`)

- **`CROSS_OCEAN_ADJACENT_COUPLING`:** All `3/3` ocean archives share the same sign of `adj_bar`, `|adj_bar| >= 0.03` and `p_date <= 0.01` in all `3/3` oceans, AND same sign with `p_date <= 0.025` in `>= 2/3` oceans under `G1` (`min_ICI > 0.050 s`).
- **`NOT_SUPPORTED`:** Fewer than `2/3` oceans have `p_date <= 0.05` with the same sign, OR `S02` has `p_date > 0.05`.
- **`PARTIAL_OR_MIXED`:** Otherwise.
