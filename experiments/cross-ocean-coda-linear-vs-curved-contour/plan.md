# Frozen Plan · Linear Ramp vs. Curved Contour Variance Share in Within-Coda Timing Residuals (`S02`, `S782M`, `S01`, `S19A`)

- **Branch:** `research/cross-ocean-coda-linear-vs-curved-contour`
- **Stage:** Stage 2 (within-coda motor-timing contour decomposition across 3 ocean archives + single-wearer tag control; zero listener claim)
- **Sources:** Pinned CSVs verified by SHA-256 at runtime (never committed to Git):
  - `pacific_coda_data.csv` (`S02`): `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  - `med.csv` (`S782M`): `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
  - `DominicaCodas.csv` (`S01`): `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
  - `S19A.csv` (`S19A`): `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- **Motivation:** Open PR [#2955](https://github.com/DenisSergeevitch/whales2human/pull/2955) (still open) found universally positive lag-1 correlation in double-centered within-coda log-gap residuals (`r_1 + 1/m > 0`). Here we decompose that smooth within-coda modulation into its exact orthogonal **linear ramp** (`u_k`) vs. **quadratic arch/U-curve** (`v_k`) variance shares against the exact permutation null `1 / (m - 1)`.
- **Question:** After removing each `(date, group, coda_type, m)` cell's rhythm template and each coda's global multiplicative tempo (`R_{i,k}`), do individual codas concentrate more timing-residual variance in a **monotonic linear tempo ramp** (`excess_lin = R^2_lin - 1/(m-1) > 0`) than expected under exchangeable gap noise, and is there also excess variance in the orthogonal **quadratic contour** (`excess_quad = R^2_quad - 1/(m-1)`) across `S02`, `S782M` (`clean`), `S01`, and `S19A`?

## 1. Data Hygiene and Cell Construction (Frozen)

1. **`S02` (`pacific_coda_data.csv`):** `date` (`YYYY-MM-DD`), `group = grpvar`, `coda_type = coda_type`, `m = nclicks - 1`.
2. **`S782M` (`med.csv`):** Filter `codacontam == 'clean'` strictly; `date` (`M/D/YYYY` -> `YYYY-MM-DD`), `group = grpvar`, `coda_type = codatype`, `m = nclicks - 1`.
3. **`S01` (`DominicaCodas.csv`):** Parse `Date` supporting **both** `DD/MM/YYYY` and `DD-MM-YYYY` -> `YYYY-MM-DD`, `group = Unit`, `coda_type = CodaType`, `m = nClicks - 1`.
4. **`S19A` (`S19A.csv`):** Filter `Focal in {'1', '1.0'}`; assign each `Tag` its modal `S01` date via `codaNUM2018` in `DominicaCodas.csv`; exclude **both** copies of any cross-tag duplicate pair within `(date, m)` at `max_k |ICI_k(a) - ICI_k(b)| <= 0.002 s`; `group = Tag`, `coda_type = decision_tree_coda_type` (fallback `guy_coda_type`).
5. **Eligibility:** `m >= 4` (`nClicks >= 5`), all `ICI_1..ICI_m` finite and `> 0`, non-empty `date`/`group`/`coda_type`. Group by `(date, group, coda_type, m)` and retain cells with `n >= 10` codas.

## 2. Orthogonal Basis, Exact Permutation Baseline, Inference, and Guards (Frozen)

1. **Double-centered timing residual:** Inside each qualifying cell `c` with `n` codas and `m` gaps:
   - `L_{i,k} = ln(ICI_{i,k})`, `mu_k = (1/n) sum_i L_{i,k}`, `E_{i,k} = L_{i,k} - mu_k`, `R_{i,k} = E_{i,k} - (1/m) sum_j E_{i,j}`.
   - Retain codas with `S_i = sum_k R_{i,k}^2 > 1e-18`.
2. **Orthogonal unit basis in the `(m-1)`-dimensional zero-sum subspace:**
   - Linear basis `u`: `x_k = k - (m + 1) / 2` for `k = 1..m`; `u = x / ||x||_2`.
   - Quadratic basis `v`: `q_k = x_k^2 - mean(x^2)` (orthogonal to both `1` and `u` by symmetry); `v = q / ||q||_2`.
   - Variance shares: `R^2_lin(i) = (u . R_i)^2 / S_i` and `R^2_quad(i) = (v . R_i)^2 / S_i`.
   - By `S_m` permutation symmetry on the `(m-1)`-dimensional zero-sum subspace, **exact** `E_perm[R^2_lin(i)] = E_perm[R^2_quad(i)] = 1 / (m - 1)` for every zero-sum vector `R_i`.
   - Define `excess_lin(i) = R^2_lin(i) - 1 / (m - 1)` and `excess_quad(i) = R^2_quad(i) - 1 / (m - 1)`.
3. **Primary (`P1`):** Average `excess_lin(i)` to cell mean, then date mean, then **equal-date mean `lin_bar`**.
4. **Inference (seed `20261224`):** Two-sided date sign-flip `p_date` (exact `2^D` if `D <= 14`, else `10,000` flips) and 95% date-bootstrap CI (`2,000` resamples, linear quantiles).
5. **Guards:**
   - **`G1` (`min_ICI > 0.050 s`):** Drop codas with `min(ICI) <= 0.050 s` before cell formation.
   - **`G2` (`excess_quad`):** Orthogonal quadratic contour variance share `R^2_quad - 1 / (m - 1)`.
   - **`G3` (`even` vs. `uneven` architecture):** Split `P1` cells by `max_k(median(ICI_k / dur)) / min_k(median(ICI_k / dur)) <= 1.5` (`even`) vs `> 1.5` (`uneven`).
   - **`G4` (`m >= 5`, `nClicks >= 6`):** Restrict to codas with `>= 5` gaps.
6. **Verification:** `--self-test` (exchangeable null -> `lin_bar ~ 0`, `quad_bar ~ 0`, `p_date > 0.10`; planted linear ramp -> `lin_bar > 0.15`, `p_date < 0.01`; planted quadratic arch -> `quad_bar > 0.15`, `p_date < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts and means across all 6 metrics × 4 datasets to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on `P1` `excess_lin` Across the 3 Ocean Archives `S02`, `S782M`, `S01`)

- **`LINEAR_RAMP_DOMINANT`:** All `3/3` ocean archives have `lin_bar >= +0.02` and `p_date <= 0.01`, AND `>= 2/3` oceans have `lin_bar > 0` with `p_date <= 0.025` under `G1` (`min_ICI > 0.050 s`).
- **`NOT_SUPPORTED`:** Fewer than `2/3` oceans have `p_date <= 0.05` with the same sign, OR `S02` has `p_date > 0.05`.
- **`PARTIAL_OR_MIXED`:** Otherwise.
