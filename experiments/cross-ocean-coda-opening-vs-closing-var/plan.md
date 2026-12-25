# Frozen Plan · Opening vs. Closing Gap Relative Variability Across Four Coda Archives (`S02`, `S782M`, `S01`, `S19A`)

- **Branch:** `research/cross-ocean-coda-opening-vs-closing-var`
- **Stage:** Stage 2 (within-coda motor-timing structure across 3 ocean archives + single-wearer tag control; zero listener claim)
- **Sources:** Pinned CSVs verified by SHA-256 at runtime (never committed to Git):
  - `pacific_coda_data.csv` (`S02`): `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  - `med.csv` (`S782M`): `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
  - `DominicaCodas.csv` (`S01`): `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
  - `S19A.csv` (`S19A`): `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- **Question:** Within matched `(date, group, coda_type, m)` cells (`n >= 10` codas, `m >= 4` gaps / `nClicks >= 5`), is the **closing gap (`ICI_m`)** systematically more (`+`) or less (`−`) variable in relative timing than the **opening gap (`ICI_1`)** as measured by `ln(SD(ln ICI_m) / SD(ln ICI_1))` across Pacific (`S02`), Mediterranean (`S782M` `clean`), Eastern Caribbean (`S01`), and single-wearer Dominica tags (`S19A`)?

## 1. Data Hygiene and Cell Construction (Frozen)

1. **`S02` (`pacific_coda_data.csv`):** Parse `date` (`YYYY-MM-DD`), `group = grpvar`, `coda_type = coda_type`, `m = nclicks - 1`.
2. **`S782M` (`med.csv`):** Filter `codacontam == 'clean'` strictly. Parse `date` (`M/D/YYYY` -> `YYYY-MM-DD`), `group = grpvar`, `coda_type = codatype`, `m = nclicks - 1`.
3. **`S01` (`DominicaCodas.csv`):** Parse `Date` supporting **both** `DD/MM/YYYY` and `DD-MM-YYYY` -> `YYYY-MM-DD`, `group = Unit`, `coda_type = CodaType`, `m = nClicks - 1`.
4. **`S19A` (`S19A.csv`):** Filter `Focal in {'1', '1.0'}`. Assign each `Tag` its modal `S01` date via `codaNUM2018` lookup in `DominicaCodas.csv` (drop tags with no `S01` match). Exclude **both** copies of any cross-tag duplicate pair within the same `(date, m)` having `max_k |ICI_k(a) - ICI_k(b)| <= 0.002 s`. Use `group = Tag`, `coda_type = decision_tree_coda_type` (fallback `guy_coda_type`).
5. **Coda eligibility:** `m >= 4`, all `ICI_1..ICI_m` finite and `> 0`, non-empty `coda_type` (not `NA`/`#N/A`) and non-empty `date`/`group`.
6. **Cell eligibility:** Group by `(date, group, coda_type, m)`; require `n >= 10` codas and `SD(ln ICI_1) > 0`, `SD(ln ICI_m) > 0` (`ddof = 1`).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying cell `c`, compute `v_c = ln(SD(ln ICI_m) / SD(ln ICI_1))` (`ddof = 1`). Average across cells within each date (`v_date`), then take the **equal-date mean `v_bar`**.
2. **Inference (seed `20261224`):** Two-sided date sign-flip `p_date` (exact `2^D` if `D <= 14`, else `10,000` Monte Carlo flips) and 95% date-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (`min_ICI > 0.050 s`):** Drop codas with `min(ICI_1..ICI_m) <= 0.050 s` before cell formation.
   - **`G2` (`IQR` robust scale):** Compute `ln(IQR(ln ICI_m) / IQR(ln ICI_1))` (linear `Q75 - Q25`), requiring both `IQR > 0`.
   - **`G3` (even vs. uneven architecture):** Classify each qualifying `P1` cell as `even` if `max_k(median(ICI_k / dur)) / min_k(median(ICI_k / dur)) <= 1.5`, else `uneven`; report equal-date means for each subset.
4. **Verification:** `--self-test` (synthetic equal-jitter codas give `p_date > 0.10`; planted `2x` closing jitter gives `~+0.693`, `p_date < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts and `v_bar` for `P1`, `G1`, `G2`, and `G3` across all 4 datasets to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on `P1` Across the 3 Ocean Archives `S02`, `S782M`, `S01`)

- **`CROSS_OCEAN_ASYMMETRY`:** All `3/3` ocean archives share the same sign of `v_bar`, `|v_bar| >= 0.05` and `p_date <= 0.01` in all `3/3` oceans, AND same sign with `p_date <= 0.025` in `>= 2/3` oceans under both `G1` (`min_ICI > 0.050 s`) and `G2` (`IQR`).
- **`NOT_SUPPORTED`:** Fewer than `2/3` oceans have `p_date <= 0.05` with the same sign, OR `S02` has `p_date > 0.05`.
- **`PARTIAL_OR_MIXED`:** Otherwise.
