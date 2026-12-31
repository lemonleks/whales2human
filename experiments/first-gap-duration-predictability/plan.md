# Pre-Registered Plan: Opening-Gap Predictability of Remaining Coda Duration Across Five Catalogues

- **Status:** Frozen pre-registration (committed in its own standalone commit before writing or running `score.py`).
- **Framing:** Exploratory cross-ocean reanalysis of five familiar public sperm whale coda catalogues (`S02`, `S782M`, `S01`, `S03`, plus overlapping `S19A` validation). This is **not** an independent biological replication on unseen recordings, makes **zero** listener/semantic/translation claims, and does **not** alter any discovery-table row or progress bar.
- **Owner:** `@lebedevilya` with Antigravity.
- **Branch:** `research/first-gap-duration-predictability`

---

## 1. Scientific Question & Disjoint Estimands

For sperm whale codas with `4 <= n <= 10` clicks (`m = n - 1` inter-click intervals `ICI_1 .. ICI_m`, `3 <= m <= 9`), define two strictly disjoint log-duration variables:

- **Opening gap (predictor):**
  $$x = \ln(\text{ICI}_1)$$
- **Remaining coda duration (target):**
  $$y = \ln(\text{Dur}_{\text{rem}}) = \ln(\text{Duration} - \text{ICI}_1) = \ln\!\left(\sum_{j=2}^{n-1} \text{ICI}_j\right)$$

Because `Dur_rem` sums only intervals `j = 2 .. n - 1` (at least two intervals for `n >= 4`), `x` and `y` share **zero** common clicks or intervals—completely eliminating part-whole arithmetic overlap (`ICI_1` vs `Duration`).

We ask two primary questions across **12 non-overlapping cohorts** spanning four catalogues (`S02`, `S782M`, `S01`, `S03`), plus a separate timestamped within-whale focal validation in **`S19A_FOCAL`** (Assayag et al., 2026):

1. **Predictability of remaining duration from the opening gap:**
   - **Primary (retrospective, length-conditioned within `(Date, nClicks)`):** Conditioning on recording date and final click count `nClicks`, what is the within-`(Date, nClicks)` partial correlation `r(ln ICI_1, ln Dur_rem)` and out-of-date leave-one-date-out `R^2_LODO` across all 12 cohorts?
   - **Causal unconditioned check (without knowing `nClicks`):** Because a listener hearing only `ICI_1` does not yet know `nClicks`, what is the within-`Date` (unconditioned on `nClicks`) correlation `r_uncond(ln ICI_1, ln Dur_rem)` and out-of-date `R^2_LODO,uncond`? We also record the within-`Date` correlation `r(ln ICI_1, ln(nClicks - 1))` to decompose tempo coupling from click-count coupling.
2. **Click-count decay and sensitivities:**
   - Does `r(ln ICI_1, ln Dur_rem)` **decay with click count `n`** (comparing `n = 4` vs `n >= 6`, and fitting the slope of `r(n)` on `ln(n - 1)`)?
   - Does the signal survive `S02` timing-grid/era guards (`S02_POST1993`, `S02_FINE_GRID`), within-type conditioning (`(Date, CodaType)` residuals across the 11 typed cohorts), and `S19A_FOCAL` validation (with tag-off truncation `sw106a < 30,625 s` and both keep-one and drop-both dual-focal `tools/coda-pairs.csv` deduplication)?

### Strongest Competing Explanations
1. **Coda-type mixture artifact:** If a recording day mixes two distinct rhythmic coda types (e.g., a fast short type and a slow long type of the same click count), `ICI_1` and `Dur_rem` will correlate within `(Date, nClicks)` solely from between-type clustering. We test this directly via the `(Date, CodaType)` within-type sensitivity.
2. **Click-count conditioning artifact:** Conditioning on `nClicks` uses future knowledge (how many clicks the whale will produce). The unconditioned causal check tests how much predictability remains without knowing `nClicks`.
3. **Coarse quantization / duplicate copies:** Early `S02` 1985–1993 coarse timing grids or repeated annotations in `S782M`, `S01`, and `S19A` could inflate apparent coupling. We enforce pinned SHA-256 verification, `>= 15 ms` gap floors, catalogue-specific deduplication, and `S02_POST1993` / `S02_FINE_GRID` guards.

---

## 2. Pinned Inputs & SHA-256 Digests

Only file SHA-256 digests, column headers, non-outcome categorical domains (`clan_name`, `loc`, `codacontam`, `Clan`, `Tag`), `tools/coda-pairs.csv`, and `tools/s06.py:31` were inspected before freezing this plan. No correlations, slopes, or interval distributions were computed prior to this commit.

| Source ID | External Filename (never redistributed) | Pinned SHA-256 | Cohorts / Role |
| :--- | :--- | :--- | :--- |
| [S02](../../SOURCES.md#s02-pacific-codas) | `S02/pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 7 Pacific clans: `FP`, `PALI`, `PO`, `REG`, `RI`, `SH`, `SI` |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 2 Mediterranean regions: `BAL`, `HEL` |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | `S01/DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 2 Caribbean clans: `EC1`, `EC2` |
| [S03](../../SOURCES.md#s03-galapagos-codas) | `S03/codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | 1 Galápagos 2023 cohort: `GAL_2023` |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Separate validation: `S19A_FOCAL` (Dominica DTAGs, Assayag et al. 2026; overlaps `S01`, excluded from 12-cohort RE meta-analysis) |

---

## 3. Deterministic Hygiene, Deduplication, and Cohort Definitions

Both `score.py` and `check.py` verify all five CSV SHA-256 digests and fail closed on mismatch.

### Common Coda Validity Rules
- `4 <= nclicks <= 10` (integer; `m = nclicks - 1` active intervals, `3 <= m <= 9`).
- Every active interval `ICI1 .. ICI_m` parses as a finite float `>= 0.015 s` (`15 ms` floor).
- Reported coda duration (`duration` / `Duration` / `codadur`) is finite `> 0` and satisfies `|sum(ICI1..ICI_m) - reported_duration| <= 0.010 s`.
- Define `Dur_rem = sum(ICI_2 .. ICI_m)` (strictly `> 0` and identically `sum(ICI_1..ICI_m) - ICI_1`), `x = ln(ICI_1)`, and `y = ln(Dur_rem)`.

### Catalogue-Specific Parsing & Deduplication
1. **`S02` (7 Pacific clans — exact-deduped):**
   - Keep `clan_name` in `{"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}`.
   - Parse `date` strictly as ISO `YYYY-MM-DD` via `datetime.date`.
   - Deduplicate exact rows on `(iso_date, clan_name, nclicks, tuple(round(g, 6) for g in icis))`, retaining first occurrence.
   - Cohort label: `S02_<clan_name>`.
   - **Sensitivities:**
     - `S02_POST1993`: retain rows with `year >= 1994`.
     - `S02_FINE_GRID`: retain rows with `year >= 1994` AND drop any `(iso_date, clan_name)` date on which `>= 50%` of retained ICIs fall on an exact `10 ms` grid (`abs(g * 100 - round(g * 100)) < 1e-4`).
   - **Within-type sensitivity (`(Date, CodaType)`):** strip `coda_type`; drop empty, `#N/A`, `NA`, `NaN`, `UNK`, `?`, or labels containing `NOISE` (case-insensitive).

2. **`S782M` (`BAL` & `HEL` — clean & 19-exact-dup removed):**
   - Keep `loc` in `{"BAL", "HEL"}` and `codacontam.strip().lower() == "clean"`.
   - Parse `(year, month, day)` via `datetime.date(y, m, d).isoformat()`.
   - Exact-duplicate removal: deduplicate on `(iso_date, loc, nclicks, tuple(round(g, 6) for g in icis))`, retaining first occurrence (removes the 19 known exact-duplicate Balearic rows documented in `SOURCES.md` / `T-3183`).
   - Cohort label: `S782M_BAL`, `S782M_HEL`.
   - **Within-type sensitivity (`(Date, CodaType)`):** strip `codatype`; drop empty, `#N/A`, `NA`, `UNK`, `?`, or `NOISE`-containing labels.
   - **Secondary `T-3340` repeat check:** also verify sensitivity when excluding all `T-3340` second-mark `codanum` rows (`135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`).

3. **`S01` (`DominicaCodas.csv` `EC1` & `EC2` — deduped via `tools/coda-pairs.csv`):**
   - Keep `Clan` in `{"EC1", "EC2"}`.
   - Parse mixed `dd/mm/yyyy` and `dd-mm-yyyy` strings strictly to ISO `YYYY-MM-DD`.
   - Exclude every row whose 1-based CSV file line number (header = line 1) appears in `second("DominicaCodas")` from `tools/coda-pairs.csv` (`behind(r) = click_twice or max(line, other_line)`).
   - Cohort label: `S01_EC1`, `S01_EC2`.
   - **Within-type sensitivity (`(Date, CodaType)`):** strip `CodaType`; drop empty, `#N/A`, `NA`, `UNK`, `?`, or `*-NOISE` / `NOISE` labels.

4. **`S03` (Galápagos 2023):**
   - Parse `YYYYMMDD` `date` strictly to ISO `YYYY-MM-DD`.
   - Require contiguous non-empty `ICI1 .. ICI_m` among `ICI1..ICI25` (reject any row with a non-empty ICI after an empty column); `nclicks = m + 1`.
   - Exact-dedup on `(iso_date, nclicks, tuple(round(g, 6) for g in icis))`, retaining first occurrence.
   - Cohort label: `S03_GAL2023` (no `CodaType` column in `S03`, so excluded from within-type `(Date, CodaType)` analysis).

5. **`S19A_FOCAL` (Separate Validation — Dominica DTAGs, Assayag et al., 2026):**
   - Normalize `Date`: replace Hebrew month strings (`ינואר`→`01`, `פברואר`→`02`, `מרץ`→`03`, `אפריל`→`04`, `מאי`→`05`, `יוני`→`06`, `יולי`→`07`, `אוגוסט`→`08`, `ספטמבר`→`09`, `אוקטובר`→`10`, `נובמבר`→`11`, `דצמבר`→`12`) and `/`→`-`, parse `DD-MM-YYYY` to canonical `YYYY-MM-DD` (yielding the **14 canonical ISO dates**).
   - Require `Focal == 1` (`abs(float(Focal) - 1.0) < 1e-9`; excludes `sw133b` where `Focal` is empty).
   - Apply `tools/s06.py:31` tag-off truncation for `sw106a`: if `Tag.strip().lower() == "sw106a"`, require finite `TsTo < 30625.0`.
   - **Primary dedup (`S19A_FOCAL`):** exclude 1-based CSV lines in `second("S19A")` from `tools/coda-pairs.csv`.
   - **Dual-focal drop-both sensitivity (`S19A_FOCAL_DROP_BOTH`):** exclude BOTH rows (`line` and `other_line`) of any `S19A` pair in `tools/coda-pairs.csv` where both rows satisfy `Focal == 1` (plus report `S19A_FOCAL_DROP_ALL_PAIRED`, dropping every row appearing in any `S19A` pair in `tools/coda-pairs.csv`).
   - **Within-type sensitivity (`S19A_FOCAL_BY_TYPE`):** condition on `(Date, guy_coda_type)` excluding unclassified/noise labels.

---

## 4. Statistical Estimands, LODO `R^2`, CIs, and Meta-Analysis

All computations are implemented in Python 3.11+ standard library only with deterministic seeds.

### 4.1 Within-Stratum Correlation & Slope (`(Date, nClicks)` Primary, `Date` Unconditioned, `(Date, CodaType)` Within-Type)
For any stratum key `s` (primary: `(iso_date, nclicks)`; unconditioned causal: `iso_date`; within-type: `(iso_date, coda_type)`):
- Retain strata `s` with `n_s >= 2` calls. Compute stratum means `xbar_s`, `ybar_s` and centered residuals `dx_i = x_i - xbar_s`, `dy_i = y_i - ybar_s`.
- Per-date centered sums `(Sxx_d, Syy_d, Sxy_d, n_d)` are summed over all retained strata belonging to date `d`.
- Cohort-level pooled within-stratum statistics (computed across retained dates `D` provided `sum(Sxx_d) > 1e-12` and `sum(Syy_d) > 1e-12`):
  - Partial correlation: `r = sum(Sxy_d) / sqrt(sum(Sxx_d) * sum(Syy_d))`
  - Fisher transform: `z = atanh(clip(r, -0.999999, 0.999999))`
  - Within-stratum OLS slope: `beta = sum(Sxy_d) / sum(Sxx_d)`
- **Date-cluster bootstrap 95% CIs (`B = 2,000`, `random.Random(20261229)`):**
  Resample the `D` dates with replacement `2,000` times, sum `(Sxx_d*, Syy_d*, Sxy_d*)` across the sampled dates, and recompute `r*`, `z*`, and `beta*`. Report percentile 95% CIs (`idx = 0.025*(B-1)` and `0.975*(B-1)` via linear interpolation) and bootstrap standard error `SE_boot(z) = stdev(z*)`.
- **Within-stratum permutation p-value (`P = 1,999`, `random.Random(20261230)`):**
  Independently permute `y` values within each retained stratum `s` (`n_s >= 2`), holding `x` fixed, and recompute `r_perm`. Two-sided `p_perm = (1 + count(|r_perm| >= |r_obs|)) / (P + 1)`.

### 4.2 Out-of-Date Leave-One-Date-Out (`R^2_LODO`)
Requires `>= 2` dates in the cohort. For each held-out date `d_hold`:
- **Primary length-conditioned (`R^2_LODO`):**
  - On training dates `d != d_hold`, for each `nClicks` value `n` with `n_train(n) >= 2`, compute training means `xbar_{-d, n}` and `ybar_{-d, n}`, and fit the pooled within-`(Date, nClicks)` training slope `beta_{-d}` across training `(date, nClicks)` cells (`n_{d,n} >= 2`).
  - Score every held-out row `i` on `d_hold` whose `nClicks` has `n_train(n(i)) >= 2`:
    - Baseline `M0`: `yhat_0(i) = ybar_{-d, n(i)}`
    - Predictor `M1`: `yhat_1(i) = ybar_{-d, n(i)} + beta_{-d} * (x_i - xbar_{-d, n(i)})`
  - Accumulate squared errors across all scorable held-out rows over all dates:
    $$R^2_{\text{LODO}} = 1 - \frac{\sum_i (y_i - \hat{y}_1(i))^2}{\sum_i (y_i - \hat{y}_0(i))^2}$$
  - Also report **within-date LODO** `R^2_LODO,within`: evaluating `beta_{-d}` purely on within-`(d_hold, n)` deviations `(y_i - ybar_{d,n})` vs `beta_{-d} * (x_i - xbar_{d,n})` across held-out `(d_hold, n)` cells with `>= 2` rows.
- **Unconditioned causal (`R^2_LODO,uncond`):**
  - On training dates `d != d_hold`, compute training global means `xbar_{-d}`, `ybar_{-d}` (without `nClicks`) and fit within-`Date` OLS slope `beta_{-d, uncond}`.
  - Baseline `M0_uncond`: `yhat_0(i) = ybar_{-d}`; Model `M1_uncond`: `yhat_1(i) = ybar_{-d} + beta_{-d, uncond} * (x_i - xbar_{-d})`.
  - Compute `R^2_LODO,uncond = 1 - SSE(M1_uncond) / SSE(M0_uncond)` (plus within-date `R^2_LODO,uncond,within`).

### 4.3 Click-Count Decay (`r(n)` vs `n`)
Within each cohort:
- For each `n in 4..10` with `>= 20` calls across `>= 3` dates (in `(date, n)` strata with `>= 2` calls and `Sxx > 1e-12`, `Syy > 1e-12`), compute `r_n` (`r(ln ICI_1, ln Dur_rem | Date, nClicks = n)`).
- **Contrast `n = 4` vs `n >= 6`:** For cohorts having both `n = 4` and pooled `n >= 6` (`6 <= n <= 10`, demeaned within `(Date, nClicks)`) supported (`>= 20` calls, `>= 3` dates each), compute `Delta_r = r_{n>=6} - r_{n=4}` and `Delta_z = atanh(r_{n>=6}) - atanh(r_{n=4})` with `B = 2,000` date-cluster bootstrap 95% CIs and bootstrap SE.
- **Slope on `ln(n - 1)`:** For cohorts with `>= 3` supported `n` values, fit WLS (weighted by `n_calls_n`, plus unweighted OLS) of `r_n` on `ln(n - 1)` to obtain `gamma_decay`, refit across `B = 2,000` date-cluster bootstrap draws for 95% CIs and `SE_boot(gamma_decay)`.

### 4.4 DerSimonian–Laird Random-Effects (RE) Meta-Analysis Across the 12 Non-Overlapping Cohorts
Across the 12 cohorts (`S02` 7 clans, `S782M` 2 regions, `S01` 2 clans, `S03` 1 cohort — strictly excluding `S19A_FOCAL` to avoid Dominica double-counting):
- For correlation estimands (`r_primary`, `r_uncond`, `r_by_type` across 11 typed cohorts), pool `z_k = atanh(r_k)` using date-cluster bootstrap variance `v_k = max(SE_boot(z_k)^2, 1 / max(N_k - 3, 1))`.
- Compute fixed-effect `z_FE`, Cochran's `Q`, `I^2`, DerSimonian–Laird `tau^2`, RE pooled `z_RE`, `SE_RE`, 95% CI, two-sided `p_RE`, and back-transformed `r_RE = tanh(z_RE)` with 95% CI.
- Perform the same DerSimonian–Laird RE pooling for `Delta_z` (`n >= 6` minus `n = 4`) and `gamma_decay` (`slope of r_n on ln(n - 1)`) across all eligible cohorts among the 12.

---

## 5. Pre-Registered Verdict & Destination

| Verdict | Criteria (all evaluated on primary length-conditioned `r(ln ICI_1, ln Dur_rem \| Date, nClicks)` & LODO) | Destination |
| :--- | :--- | :--- |
| **`STRONG_CROSS_OCEAN`** | (1) 12-cohort DerSimonian–Laird RE pooled `\|r_RE\| >= 0.15`, 95% RE CI excludes `0`, and two-sided `p_RE < 0.001`; (2) at least `10/12` cohorts share the same sign as `r_RE`, at least `9/12` have `R^2_LODO > 0` with median `R^2_LODO >= 0.02`, and same-sign positive-`R^2_LODO` cohorts appear in all `4` catalogues (`S02`, `S782M`, `S01`, `S03`); (3) `S02_POST1993`, `S02_FINE_GRID`, and the 11-cohort `(Date, CodaType)` within-type RE `r_RE` all retain the same direction with 95% RE CI excluding `0`; AND (4) separate validation `S19A_FOCAL` (both keep-one and drop-both dual-focal sensitivity) retains the same sign with date-bootstrap 95% CI excluding `0` and `R^2_LODO > 0`. | `theories/current/first-gap-duration-predictability.md` |
| **`HETEROGENEOUS_OR_WEAK`** | Any other outcome (weak pooled effect `\|r_RE\| < 0.15`, CI spanning `0`, `< 10/12` sign agreement, `< 9/12` `R^2_LODO > 0` or median `R^2_LODO < 0.02`, absence in one or more catalogues, collapse under `S02_FINE_GRID` or within-type `(Date, CodaType)` conditioning, or failure on `S19A_FOCAL` validation). | `theories/failed/first-gap-duration-predictability.md` |

---

## 6. Verification & Programmatic Rendering Plan

1. Commit this frozen `plan.md` in its own standalone commit before writing `score.py`.
2. Write stdlib-only `experiments/first-gap-duration-predictability/score.py` (with `--self-test` synthetic checks) and run it to produce `results.json`.
3. Write an independent stdlib-only `experiments/first-gap-duration-predictability/check.py` (zero imports from `score.py`) that re-parses all five raw CSVs, verifies SHA-256 hashes, and independently verifies every reported count, correlation, LODO `R^2`, bootstrap CI, permutation p-value, decay slope, RE meta-analysis, and verdict in `results.json` (`python3 -I experiments/first-gap-duration-predictability/check.py`).
4. Write `experiments/first-gap-duration-predictability/render_docs.py` (with `--check` mode) to programmatically generate `report.md` and the `theories/current/` or `theories/failed/` note from `results.json` with zero hand-copied numbers.
