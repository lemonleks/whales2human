# Pre-Registered Plan: Coda Duration vs. Click-Count Allometry Across Five Multi-Ocean Catalogues

- **Status:** Pre-registered before writing or executing any scoring code or inspecting duration-vs-click-count slopes.
- **Framing:** Exploratory cross-catalogue reanalysis of five familiar public sperm-whale coda catalogues ([`S02`](../../SOURCES.md#s02-pacific-codas), [`S782M`](../../SOURCES.md#s782m-mediterranean-dialects), [`S01`](../../SOURCES.md#s01-dominica-dialogues), [`S03`](../../SOURCES.md#s03-galapagos-codas), and [`S19A`](../../SOURCES.md#s19a-retagged-deployment)). This study does **not** claim an independent-sample biological replication, does **not** alter any discovery row in `README.md` or `assets/progress.json`, and makes **no** caller-intent, listener-response, or linguistic claim.
- **Date frozen:** 2026-12-29
- **Owner:** `@lebedevilya` with Antigravity

---

## 1. Scientific Question

Across all **12 non-overlapping cross-ocean cohorts** in `S02` (7 Pacific clans), `S782M` (2 Mediterranean regions), `S01` (2 Eastern Caribbean clans), and `S03` (Galápagos 2023), plus a separate **`S19A_FOCAL`** DTAG focal-wearer validation (Assayag et al. 2026 / DSWP), how does total coda duration scale with click count ($4 \le n \le 10$) within recording dates?

$$\ln(\text{Duration}_i) \sim \alpha \cdot \ln(n_i - 1)$$

where $\text{Duration}_i = \sum_{j=1}^{n_i - 1} \text{ICI}_{i, j}$ is the total inter-click duration of coda $i$ (spanning $m_i = n_i - 1$ inter-click intervals):

- **Isometric scaling ($\alpha = 1.0$, i.e. $\alpha - 1.0 = 0$):** Mean inter-click interval $\overline{\text{ICI}}_i = \text{Duration}_i / (n_i - 1)$ is invariant to click count $n_i$.
- **Sub-linear scaling ($\alpha < 1.0$, i.e. $\alpha - 1.0 < 0$):** Menzerath-Altmann duration compression — longer codas (more clicks) use shorter mean inter-click intervals.
- **Super-linear scaling ($\alpha > 1.0$, i.e. $\alpha - 1.0 > 0$):** Duration expansion — longer codas use longer mean inter-click intervals.

Note the exact algebraic identity $\ln(\text{Duration}_i) - \ln(n_i - 1) = \ln(\overline{\text{ICI}}_i)$, so testing $H_0: \alpha = 1.0$ is algebraically identical to testing whether within-date $\ln(\overline{\text{ICI}}_i)$ has zero slope on $\ln(n_i - 1)$.

### Strongest Competing Explanations & Controls

1. **Between-date / between-encounter tempo confounding:** Different dates, groups, or behavioral contexts have different baseline tempos and click-count mixes. All primary regressions demean strictly **within canonical ISO date** so cross-date tempo variation cannot induce a spurious slope.
2. **Dominant-date leverage & single-cohort dominance:** A single heavily sampled recording day (such as `S02` `REG` on `2000-04-09`, which accounts for 1,963 raw rows) or a single large clan could dominate pooled regressions. We use date-cluster bootstrapping (refitting on every draw), exact/sampled date sign-flip tests, leave-one-date-out (LODO), explicit `REG` `2000-04-09` omission sensitivity, and a DerSimonian-Laird random-effects meta-analysis across the 12 cohorts with leave-one-cohort-out (LOCO).
3. **Coarse digitization grids (`S02` 1992–1993):** Earlier `S02` recordings (June 1992–April 1993) contain 12.5 ms quantization steps. We include explicit `S02_fine_grid` and `S02_post1993` (`year > 1993`) sensitivities.
4. **Cross-tag and exact duplicates & tag-off contamination:** Cross-tag duplicate detections in `S01` and `S19A` are removed using [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) (T-3074), `S19A` `sw106a` is truncated at `< 30,625 s` ([`tools/s06.py`](../../tools/s06.py)), `S782M` removes contaminated rows and exact duplicates (including the 19 exact-duplicate rows in [T-3340](../../experiments/mediterranean-repeats/README.md)), and `S19A` includes a drop-both dual-focal sensitivity for the 51 pairs credited to both tag wearers.

---

## 2. Pinned Inputs and SHA-256 Verification

No source rows are committed to Git. All five CSVs are read locally from the external input directory (passed via `--data-dir` or `$WHALES_DATA_DIR`, defaulting to `~/whales2human-inputs`) and verified byte-for-byte against their pinned SHA-256 digests before any parsing:

| Source ID | Relative Path | Pinned SHA-256 | Role / Cohorts | Ledger Entry |
| --- | --- | --- | --- | --- |
| `S02` | `S02/pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | Primary: 7 Pacific clans (`FP`, `PALI`, `PO`, `REG`, `RI`, `SH`, `SI`) | [S02 Pacific codas](../../SOURCES.md#s02-pacific-codas) |
| `S782M` | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | Primary: 2 Mediterranean regions (`BAL`, `HEL`) | [S782M Mediterranean dialects](../../SOURCES.md#s782m-mediterranean-dialects) |
| `S01` | `S01/DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | Primary: 2 Caribbean clans (`EC1`, `EC2`) | [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) |
| `S03` | `S03/codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | Primary: Galápagos 2023 (`S03_GAL2023`) | [S03 Galapagos codas](../../SOURCES.md#s03-galapagos-codas) |
| `S19A` | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Separate validation (`S19A_FOCAL`, Assayag et al. 2026 / DSWP) | [S19A Retagged deployment](../../SOURCES.md#s19a-retagged-deployment) |

Cross-tag duplicate register: [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) (SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`).

**Cohort independence:** The 12 primary cohorts (`S02_FP`, `S02_PALI`, `S02_PO`, `S02_REG`, `S02_RI`, `S02_SH`, `S02_SI`, `S782M_BAL`, `S782M_HEL`, `S01_EC1`, `S01_EC2`, `S03_GAL2023`) span non-overlapping recording campaigns across 1978–2014 (`S02`), 2003–2018 (`S782M`), 2005–2016 (`S01`), and 2023 (`S03`). Because `S19A` shares Dominica 2014–2016 recordings with `S01`, `S19A_FOCAL` is evaluated identically as a separate focal-wearer validation cohort and **excluded** from the 12-cohort meta-analysis.

---

## 3. Eligibility, Hygiene, and Deduplication Rules (Fixed Before Scoring)

All CSVs are read with `encoding="utf-8-sig"`. Across all cohorts:
- Require exact integer click count $4 \le n \le 10$ ($m = n - 1 \in \{3, \dots, 9\}$ intervals).
- Every active interval `ICI1 .. ICI_m` must parse as a finite float $\ge 0.015\text{ s}$ (`15 ms`).
- Any trailing ICI column beyond `ICI_m` (up to `ICI30` in `S02`, `ICI9` in `S782M`/`S01`, `ICI25` in `S03`, `ICI40` in `S19A`) that is non-empty and parses as non-zero (`abs(val) > 0`) rejects the row.
- Define $\text{Duration}_i = \sum_{k=1}^{m} \text{ICI}_{i, k}$. Where the table includes a duration column (`duration`, `Duration`, `codadur`), require it to parse as finite positive and agree with $\sum \text{ICI}$ within `0.005 s`.

### Catalogue-Specific Rules

1. **`S02` (`pacific_coda_data.csv`):**
   - Retain `clan_name` in `{"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}` (7 Pacific clans).
   - Require valid ISO `YYYY-MM-DD` `date` via `datetime.date.fromisoformat` (drops the 36 partial `1992` dates).
   - Require numeric IDs: integer `grpvar` and numeric `coda_type` (non-empty, not `#N/A`/`NA`). Read `coda_number` as non-empty text (per `tools/known-faults.csv` `pacific-coda-number`, preserving the 2,376 Pacific-island codas with prefixes like `TON0001`/`BOW0001`), and test pure-digit `coda_number` (`coda_number.isdigit()`) as an explicit sensitivity.
   - Exact deduplication on `(date_iso, clan_name, n, tuple(round(g, 6) for g in gaps))`, keeping first occurrence.

2. **`S782M` (`data_MedSpermWhales_AnalysedCodas.csv`):**
   - Retain `loc` in `{"BAL", "HEL"}` and `codacontam.strip().lower() == "clean"`.
   - Validate integer `(year, month, day)` via `datetime.date(y, m, d)` -> ISO `YYYY-MM-DD`.
   - Remove exact duplicates (including all `4 <= n <= 10` clean members of the 19 exact-duplicate pairs in `experiments/mediterranean-repeats/repeats.csv`) via exact deduplication on `(date_iso, loc, n, tuple(round(g, 6) for g in gaps))`, keeping the first occurrence. Also test removing all 33 T-3340 second-mark `codanum` rows as an explicit sensitivity.

3. **`S01` (`DominicaCodas.csv`):**
   - Exclude all 1-indexed file lines flagged as second views in `tools/coda-pairs.csv` where `table == "DominicaCodas"` using `behind(r) = int(r["click_twice"]) or max(int(r["line"]), int(r["other_line"]))`.
   - Retain `Clan` in `{"EC1", "EC2"}` and exclude unclassified/`*-NOISE` `CodaType` rows (empty, `na`, `#n/a`, `noise`, or ending with `-noise` case-insensitively).
   - Parse mixed `DD/MM/YYYY` and `DD-MM-YYYY` `Date` strings into canonical ISO `YYYY-MM-DD`.
   - Exact deduplication on `(date_iso, Clan, n, tuple(round(g, 6) for g in gaps))`, keeping first occurrence.

4. **`S03` (`codasp.galapagos.20260423.csv`):**
   - Parse `date` (`YYYYMMDD`) into canonical ISO `YYYY-MM-DD`.
   - Extract contiguous non-empty `ICI1..ICI25` (rejecting any row with an internal blank before a later non-empty column), setting $n = \text{count} + 1$.
   - Exact deduplication on `(date_iso, "S03_GAL2023", n, tuple(round(g, 6) for g in gaps))`, keeping first occurrence.

5. **`S19A_FOCAL` (`dswp-2014-2016-retagged-maor-2025.csv`, separate validation):**
   - Credit: Assayag et al. (2026) and Dominica Sperm Whale Project (`S19A`).
   - Normalize `Date` by replacing Hebrew month tokens (`ינואר`..`דצמבר` -> `01`..`12`) and parsing `DD-MM-YYYY` to canonical ISO `YYYY-MM-DD`, yielding the **canonical `14` ISO dates** (matching `Tag[:-1]` 1-to-1).
   - Require `Focal` parses to `1.0`.
   - Enforce `sw106a < 30,625 s` (`tools/s06.py` `END["sw14_106a"] = 30625`): reject any row with `Tag.strip() == "sw106a"` and `TsTo >= 30625.0`.
   - **Primary dedup (`S19A_FOCAL`):** Exclude 1-indexed file lines in `coda_pairs.second("S19A")` from `tools/coda-pairs.csv`, followed by exact dedup on `(date_iso, "S19A_FOCAL", n, tuple(round(g, 6) for g in gaps))`.
   - **Dual-focal sensitivity (`S19A_FOCAL_DROP_BOTH_DUAL`):** Among `Focal == 1.0` rows (after `sw106a < 30,625 s`), identify every pair in `tools/coda-pairs.csv` (`table == "S19A"`) where **both** `line` and `other_line` have `Focal == 1.0`, and drop **both** rows of every such dual-focal pair (also report `S19A_FOCAL_DROP_ALL_PAIRED`, dropping both rows of all `S19A` pairs in `tools/coda-pairs.csv`).

---

## 4. Statistical Estimators, Inference, and Meta-Analysis

### Within-Date OLS Slope ($\hat{\alpha}_c$)
Within each cohort $c$, for each retained coda $i$ on canonical ISO date $d$:
$$x_i = \ln(n_i - 1), \qquad y_i = \ln(\text{Duration}_i).$$

Within each date $d$, demean $\tilde{x}_i = x_i - \bar{x}_d$ and $\tilde{y}_i = y_i - \bar{y}_d$, and form:
$$w_d = \sum_{i \in d} \tilde{x}_i^2, \qquad s_d = \sum_{i \in d} \tilde{x}_i \tilde{y}_i, \qquad \Delta_d = s_d - w_d = \sum_{i \in d} \tilde{x}_i (\tilde{y}_i - \tilde{x}_i).$$

Dates with $w_d > 0$ (i.e., spanning $\ge 2$ distinct click counts) are **effective dates** ($D_{\text{eff}}$). The cohort's within-date OLS slope and departure from isometry are:
$$\hat{\alpha}_c = \frac{\sum_d s_d}{\sum_d w_d}, \qquad \hat{\delta}_c = \hat{\alpha}_c - 1.0 = \frac{\sum_d \Delta_d}{\sum_d w_d}.$$

For transparency, also report the unweighted mean of per-date slopes $\bar{\alpha}_{c,\text{eqdate}} = \frac{1}{D_{\text{eff}}}\sum_{d: w_d > 0} (s_d / w_d)$ and pooled within-date $R^2$.

### Per-Cohort Inference (`SEED = 20261229`)
1. **Date-cluster bootstrap 95% CI (`B_boot = 2000`, refit on each draw):**
   Resample the cohort's $D_c$ retained ISO dates with replacement (`rng.randrange(D_c)`). On each draw $b$, pool all observations from the sampled dates (with multiplicity) and refit $\hat{\alpha}_c^{*(b)} = \sum s_d^* / \sum w_d^*$ (skipping any degenerate draw with $\sum w_d^* = 0$, recording skipped count). Compute the linear-interpolated 2.5th and 97.5th percentiles `[ci_low, ci_high]` and bootstrap standard error $\text{SE}_c = \text{sd}(\hat{\alpha}_c^*)$.
2. **Sign-flip test of $H_0: \alpha = 1.0$ ($\delta = 0$):**
   Using the $D_{\text{eff}}$ effective dates' centered numerators $\Delta_d = s_d - w_d$:
   - If $D_{\text{eff}} \le 18$, enumerate **all $2^{D_{\text{eff}}}$ sign vectors** $\epsilon \in \{-1, +1\}^{D_{\text{eff}}}$ exactly:
     $$p_{\text{flip}} = \frac{\sum_{\epsilon} \mathbf{1}\!\left(\left|\sum_d \epsilon_d \Delta_d\right| \ge \left|\sum_d \Delta_d\right| - 10^{-12}\right)}{2^{D_{\text{eff}}}}.$$
   - If $D_{\text{eff}} > 18$, run $B_{\text{perm}} = 10{,}000$ deterministic Rademacher sign flips with $+1 / (B_{\text{perm}} + 1)$ correction:
     $$p_{\text{flip}} = \frac{1 + \sum_{b=1}^{B_{\text{perm}}} \mathbf{1}\!\left(\left|\sum_d \epsilon_{b,d} \Delta_d\right| \ge \left|\sum_d \Delta_d\right| - 10^{-12}\right)}{B_{\text{perm}} + 1}.$$
3. **Leave-One-Date-Out (LODO):**
   Omit each effective date $d$ in turn and recompute $\hat{\alpha}_c^{(-d)} = \sum_{d' \neq d} s_{d'} / \sum_{d' \neq d} w_{d'}$. Report `[min_LODO, max_LODO]`, the date causing the largest shift toward `1.0`, and whether `sign(alpha_c - 1.0)` holds across every LODO omission.

### 12-Cohort DerSimonian-Laird Random-Effects Meta-Analysis
Across all qualifying primary cohorts among the 12 non-overlapping cohorts (requiring `n_eff_dates >= 3` and $\text{SE}_c > 0$):
- Effect size $y_c = \hat{\alpha}_c - 1.0$, variance $v_c = \text{SE}_c^2$, fixed-effect weight $w_c = 1 / v_c$.
- Fixed-effect pooled $\hat{\delta}_{\text{FE}} = \sum w_c y_c / \sum w_c$, Cochran's $Q = \sum w_c (y_c - \hat{\delta}_{\text{FE}})^2$, $df = K - 1$, $I^2 = \max(0, (Q - df) / Q) \times 100\%$.
- Between-cohort variance $\tau^2 = \max\!\left(0, \frac{Q - df}{\sum w_c - (\sum w_c^2 / \sum w_c)}\right)$.
- Random-effects weights $w_c^* = 1 / (v_c + \tau^2)$, pooled $\hat{\delta}_{\text{RE}} = \sum w_c^* y_c / \sum w_c^*$, $\hat{\alpha}_{\text{RE}} = 1.0 + \hat{\delta}_{\text{RE}}$, $\text{SE}_{\text{RE}} = 1 / \sqrt{\sum w_c^*}$, 95% Wald CI $\hat{\delta}_{\text{RE}} \pm 1.96 \cdot \text{SE}_{\text{RE}}$, two-sided Wald $p_{\text{RE}} = \operatorname{erfc}(|\hat{\delta}_{\text{RE}} / \text{SE}_{\text{RE}}| / \sqrt{2})$.
- **Leave-One-Cohort-Out (LOCO):** Recompute $\hat{\delta}_{\text{RE}}^{(-c)}$, $\hat{\alpha}_{\text{RE}}^{(-c)}$, $I^2$, and $p_{\text{RE}}$ omitting each primary cohort $c$ in turn; report `[min, max]`.

---

## 5. Pre-Registered Sensitivity Analyses

1. **`S02_fine_grid`:** Exclude `S02` coarse 12.5 ms-step rows (`1992-06-01 <= date <= 1993-04-30` with all active ICIs in ms within `0.051` ms of a `5` ms multiple); recompute all 7 `S02` clans, the 7-clan `S02` RE rollup, and the 12-cohort RE rollup.
2. **`S02_post1993`:** Restrict `S02` to `year > 1993` (`date >= "1994-01-01"`); recompute all 7 `S02` clans, the 7-clan `S02` RE rollup, and the 12-cohort RE rollup.
3. **`S02_REG_omit_2000_04_09`:** Omit the dominant `S02_REG` date `2000-04-09`; recompute `S02_REG`, the 7-clan `S02` RE rollup, and the 12-cohort RE rollup.
4. **`S02_numeric_coda_number`:** Restrict `S02` to rows where `coda_number` is purely digits (`coda_number.isdigit()`); check sensitivity of `S02` clans and 12-cohort RE rollup.
5. **`S782M_t3340_dedup`:** Exclude all 33 T-3340 second-mark `codanum` rows in `S782M` (`135..148, 278, 279, 1029, 1030, 1032..1038, 2976, 3090..3092, 3095, 3096, 5917, 6101`) in addition to exact dedup; check `S782M_BAL`, `S782M_HEL`, and 12-cohort RE rollup.
6. **`S19A_FOCAL` dual-focal sensitivities:** Compare primary `S19A_FOCAL` (`coda_pairs.second("S19A")` dropped) against `S19A_FOCAL_DROP_BOTH_DUAL` (both rows dropped for all dual-focal pairs) and `S19A_FOCAL_DROP_ALL_PAIRED` (both rows dropped for all `S19A` pairs in `tools/coda-pairs.csv`).

---

## 6. Pre-Registered Verdict & Destination Rules

Evaluated strictly on the **12 non-overlapping primary cohorts** ($K = 12$):

1. **`SUBLINEAR_COMPRESSION`** -> destination `theories/current/coda-duration-allometry.md`:
   - Pooled random-effects $\hat{\delta}_{\text{RE}} = \hat{\alpha}_{\text{RE}} - 1.0 < 0$ with 95% RE CI upper bound $< 0$ and $p_{\text{RE}} < 0.01$;
   - At least $\lceil 2K / 3 \rceil = 8$ of $12$ cohorts individually have $\hat{\alpha}_c < 1.0$;
   - All 12 LOCO pooled $\hat{\delta}_{\text{RE}}^{(-c)} < 0$;
   - Negative pooled $\hat{\delta}_{\text{RE}} < 0$ persists under `S02_fine_grid`, `S02_post1993`, and `S02_REG_omit_2000_04_09`.
2. **`SUPERLINEAR_EXPANSION`** -> destination `theories/current/coda-duration-allometry.md`:
   - Pooled random-effects $\hat{\delta}_{\text{RE}} = \hat{\alpha}_{\text{RE}} - 1.0 > 0$ with 95% RE CI lower bound $> 0$ and $p_{\text{RE}} < 0.01$;
   - At least $\lceil 2K / 3 \rceil = 8$ of $12$ cohorts individually have $\hat{\alpha}_c > 1.0$;
   - All 12 LOCO pooled $\hat{\delta}_{\text{RE}}^{(-c)} > 0$;
   - Positive pooled $\hat{\delta}_{\text{RE}} > 0$ persists under `S02_fine_grid`, `S02_post1993`, and `S02_REG_omit_2000_04_09`.
3. **`ISOMETRIC_OR_HETEROGENEOUS`** -> destination `theories/failed/coda-duration-allometry.md`:
   - Any outcome not meeting `SUBLINEAR_COMPRESSION` or `SUPERLINEAR_EXPANSION`.

---

## 7. Verification & Reporting Plan

1. Freeze and commit `experiments/coda-duration-allometry/plan.md` in its own standalone commit before writing or running any scoring script.
2. Implement Python 3.11+ stdlib-only `experiments/coda-duration-allometry/score.py` (with `--self-test` synthetic verification mode and deterministic seed `20261229`) and run it to write `experiments/coda-duration-allometry/results.json`.
3. Implement an independent Python 3.11+ stdlib-only `experiments/coda-duration-allometry/check.py` (zero imports from `score.py`) that independently re-hashes all 5 CSVs, re-applies all hygiene/deduplication rules, and verifies every reported slope, CI, p-value, LODO range, RE meta-analysis metric (`Q`, `I^2`, `tau^2`, LOCO), sensitivity, and verdict in `results.json`.
4. Implement `experiments/coda-duration-allometry/render_docs.py` (with `--check` mode) to programmatically generate `experiments/coda-duration-allometry/report.md` and the destination theory note directly from `results.json` (zero hand-copied numbers).
