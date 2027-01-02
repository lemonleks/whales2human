# Pre-Registered Plan: Terminal-Gap Ratio Scaling Across Click Counts (`n = 4..10`) in Five Coda Catalogues

- **Status:** Pre-registered exploratory reanalysis of five familiar public catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`). **Not** an independent biological replication on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding. Leaves `README.md` (discovery table) and `assets/progress.json` unchanged.
- **Date frozen:** 2026-12-29 (committed in its own standalone commit before writing or running any scoring code).
- **Owner:** `@lebedevilya` with Antigravity.

## 1. Scientific Question & Framing

Prior cross-ocean work ([T-1762](../../theories/current/rhythm-universals.md), [T-2471](../../theories/failed/interior-coda-deceleration.md), [T-3551](../../theories/failed/gap-entropy-scaling.md)) established that sperm whale codas across Pacific, Mediterranean, and Caribbean populations often lengthen their final inter-click interval (`ICI_{n-1}`), while showing substantial clan- and type-level heterogeneity (e.g., Dominica `EC1` `5R1` shortens at the end, and `S782M_HEL` 4-click codas have large terminal lengthening).

Here we ask a targeted, scale-invariant question across the shared click-count range `4 <= n <= 10` (`m = n - 1` gaps in `3..9`, matching the `ICI1..ICI9` schema cap of `S782M` and `S01`):

For any eligible coda with `4 <= n <= 10` clicks and inter-click intervals `ICI_1, ..., ICI_{n-1}`, define the scale-invariant **log terminal-gap ratio**:

$$R_{\text{term}} = \ln\!\left(\frac{\text{ICI}_{n-1}}{\text{median}(\text{ICI}_1, \dots, \text{ICI}_{n-2})}\right) = \ln(\text{ICI}_{n-1}) - \ln\!\big(\text{median}(\text{ICI}_1, \dots, \text{ICI}_{n-2})\big),$$

where `median(...)` is the exact arithmetic median of the `n - 2 >= 2` interior intervals `ICI_1 .. ICI_{n-2}`.

**Question:** Within recording dates, does `R_term` systematically grow (`beta > 0`), shrink (`beta < 0`), or remain invariant (`beta ~ 0`) as click count increases (`x = ln(n - 1)`) across 12 non-overlapping cross-ocean cohorts (`S02` 7 Pacific clans, `S782M` `BAL`/`HEL`, `S01` `EC1`/`EC2`, `S03` Galápagos 2023) and in the separate overlapping Dominica focal-tag validation cohort (`S19A_FOCAL`)?

### Strongest Competing Explanations & Pre-Registered Guards

1. **Coda-type / repertoire mixture across click counts:** Different click counts correspond to distinct named coda types (e.g., `5R1` or `1+1+3` at `n = 5` vs. `4R` at `n = 4` vs. longer codas at `n >= 7`). Within-date OLS captures total length scaling across types produced on the same day. To separate isochronous/regular codas from uneven codas, we pre-register a **non-regular-only sensitivity (`max(ICI) / min(ICI) >= 1.3`)**.
2. **Date / encounter clustering:** Correlated codas on a single busy recording day can inflate coda-level regressions. All slopes are fitted strictly **within date**, averaged equally across qualifying dates, evaluated with **date-cluster refit bootstrap 95% CIs**, **within-date permutation p-values**, and **leave-one-date-out (LODO)** influence checks.
3. **Coarse 5 ms / 12.5 ms timing grids in `S02` (1992–1993):** Early 1992–1993 Pacific records include coarse-stepped ICIs ([T-3399](../pacific-steps/README.md)). We pre-register both **`S02_FINE_GRID`** (dropping the 1992–1993 coarse-step rows) and **`S02_POST1993`** (`date >= 1994-01-01`).
4. **Cross-tag duplicate inflation & tag-off contamination in Dominica (`S01` & `S19A`):** Two tags recording the same coda duplicate rows in `DominicaCodas.csv` and `S19A`, and `sw106a` floated off the whale at `30,625 s` ([`tools/s06.py`](../../tools/s06.py)). We deduplicate using [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) ([T-3074](../../tools/coda-pairs.md)), enforce `sw106a < 30,625 s`, keep `S19A_FOCAL` strictly separate from the 12-cohort meta-analysis so Dominica 2014–2016 is never double-counted, and run a **`S19A_FOCAL_DROP_BOTH`** dual-focal sensitivity.

## 2. Pinned Inputs (Never Redistributed)

All five CSV files are read locally from a user-supplied input root directory outside git and verified by SHA-256 before parsing:

| Source ID | Filename | Pinned SHA-256 | Cohorts | Credit / Ledger |
| --- | --- | --- | --- | --- |
| `S02` | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 7 Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`) | [S02 Pacific codas](../../SOURCES.md#s02-pacific-codas) (Hersh et al. 2022) |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 2 Mediterranean regions (`BAL`, `HEL`) | [S782M Mediterranean dialects](../../SOURCES.md#s782m-mediterranean-dialects) (Hersh et al. 2026) |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 2 Dominica clans (`EC1`, `EC2`) | [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. 2024; DSWP) |
| `S03` | `codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | 1 Galápagos 2023 cohort (`S03_GAL`) | [S03 Galapagos codas](../../SOURCES.md#s03-galapagos-codas) (Beguš 2026) |
| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | 1 Dominica focal validation (`S19A_FOCAL`) | [S19A Retagged deployment](../../SOURCES.md#s19a-retagged-deployment) (**Assayag, Gero, Paradise & Diamant 2026**, *Bioacoustics*; DSWP) |

### Cohort Set & Non-Overlap

- **Primary non-overlapping cross-ocean set (12 cohorts, indices `0..11`):**
  `S02_REG`, `S02_SH`, `S02_FP`, `S02_PALI`, `S02_PO`, `S02_RI`, `S02_SI`, `S782M_BAL`, `S782M_HEL`, `S01_EC1`, `S01_EC2`, `S03_GAL`.
- **Focal-wearer validation cohort (index `12`, excluded from 12-cohort meta-analysis):**
  `S19A_FOCAL` (Dominica 2014–2016 DTAG focal wearers, overlapping `S01` on 2014–2016 calendar dates).

## 3. Eligibility, Hygiene & Deduplication Rules (Fixed Before Scoring)

Read every CSV with `encoding="utf-8-sig"`.

1. **Common interval rules (`4 <= n <= 10`):**
   - `n` must be an exact integer with `4 <= n <= 10` (`m = n - 1` gaps in `3..9`, `n - 2` interior gaps in `2..8`).
   - All required intervals `ICI1 .. ICI_m` must parse as finite floats `>= 0.015 s`.
   - Any trailing interval column beyond `ICI_m` (up to `ICI30` in `S02`, `ICI9` in `S782M`/`S01`, `ICI25` in `S03`, `ICI40` in `S19A`) that is non-empty and parses as a non-zero float (`abs(val) > 0`) rejects the row (`trailing_ici`).

2. **Catalogue-specific parsing & deduplication:**
   - **`S02` (`pacific_coda_data.csv`):**
     - Require `date` stripped to parse strictly as 10-char ISO `YYYY-MM-DD` (`datetime.date.fromisoformat`, excluding year-only strings like `1992`).
     - Require `clan_name` stripped in `{"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}`.
     - Require integer `4 <= nclicks <= 10`; retain numeric `coda_type` IDs (`coda_type` is an integer ID on all `n = 4..10` valid rows, while `coda_number` includes alphanumeric IDs such as `TON0001`/`WatGal001` and is NOT filtered to integers).
     - **Exact dedup:** Within `(cohort, iso_date, nclicks)`, collapse exact duplicate ICI vectors using `tuple(round(x, 6) for x in icis)`, retaining the first row in CSV order.
   - **`S782M` (`data_MedSpermWhales_AnalysedCodas.csv`):**
     - Require `codacontam.strip().lower() == "clean"`.
     - Parse integer `(year, month, day)` -> valid `datetime.date(y, m, d).isoformat()`.
     - Require `loc.strip() in {"BAL", "HEL"}` and integer `4 <= nclicks <= 10`.
     - **19-exact-dup removal:** Within `(cohort, iso_date, nclicks)`, collapse exact duplicate ICI vectors using `tuple(round(x, 6) for x in icis)`, retaining the first row in CSV order (which removes the 19 known exact-duplicate Balearic rows).
   - **`S01` (`DominicaCodas.csv`):**
     - Parse `Date.strip()` strictly as `DD/MM/YYYY` or `DD-MM-YYYY` -> `datetime.date(y, m, d).isoformat()`.
     - Require `Clan.strip() in {"EC1", "EC2"}`.
     - Exclude unclassified/noise `CodaType`: reject if `CodaType.strip().lower()` is in `{"", "na", "#n/a", "unk", "noise", "-noise", "i"}` or ends with `"-noise"`.
     - Require integer `4 <= nClicks <= 10`.
     - **`tools/coda-pairs.csv` deduplication (`table == "DominicaCodas"`, `once` rule):** Using 1-based CSV line numbers (header = line `1`, first data row = line `2`), collect all `DominicaCodas` pairs `(line, other_line)` in [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) for which **both** `line` and `other_line` passed the eligibility checks above. Drop the row `behind = int(click_twice) if click_twice else max(line, other_line)` for each such pair. Then collapse any remaining exact duplicate `(cohort, iso_date, nClicks, tuple(round(x, 6) for x in icis))`, keeping first in CSV order.
   - **`S03` (`codasp.galapagos.20260423.csv`):**
     - Parse `date.strip()` strictly as 8-digit `YYYYMMDD` -> `datetime.date(y, m, d).isoformat()`.
     - Read `ICI1..ICI25`: count contiguous leading non-empty entries, reject if any non-empty entry follows an empty entry (`non_contiguous_ici`), set `n = m + 1`, require `4 <= n <= 10`.
     - **Exact dedup:** Within `("S03_GAL", iso_date, n)`, collapse exact duplicate `tuple(round(x, 6) for x in icis)`, keeping first in CSV order.
   - **`S19A_FOCAL` (`dswp-2014-2016-retagged-maor-2025.csv`):**
     - Require `Focal` parses as finite float `1.0` (`Focal == 1.0`).
     - Normalize `Date.strip()` by replacing `/` with `-` and replacing Hebrew month names (`ינואר`->`01`, `פברואר`->`02`, `מרץ`->`03`, `אפריל`->`04`, `מאי`->`05`, `יוני`->`06`, `יולי`->`07`, `אוגוסט`->`08`, `ספטמבר`->`09`, `אוקטובר`->`10`, `נובמבר`->`11`, `דצמבר`->`12`), then parse `DD-MM-YYYY` (or `YYYY-MM-DD`) into canonical ISO `YYYY-MM-DD` (spanning the canonical `14` ISO dates `2014-04-16` through `2016-05-13`).
     - **Tag-off cutoff ([`tools/s06.py`](../../tools/s06.py) line 31):** Parse `TsTo` as finite float; reject rows with `Tag.strip() == "sw106a"` and `TsTo >= 30625.0` (enforcing `sw106a < 30,625 s`).
     - Exclude unclassified/noise `guy_coda_type` (same rule as `S01`, if any) and require integer `4 <= nClicks <= 10`.
     - **`tools/coda-pairs.csv` deduplication (`table == "S19A"`):**
       - **Primary (`once`):** For all `S19A` pairs `(line, other_line)` in `tools/coda-pairs.csv` where **both** `line` and `other_line` passed eligibility above, drop `behind = int(click_twice) if click_twice else max(line, other_line)`, then collapse any exact duplicates on `(iso_date, nClicks, tuple(round(x, 6) for x in icis))`.
       - **Sensitivity (`S19A_FOCAL_DROP_BOTH`):** For all `S19A` pairs where both `line` and `other_line` passed eligibility above, drop **both** `line` and `other_line`, then collapse any exact duplicates on `(iso_date, nClicks, tuple(round(x, 6) for x in icis))`.

## 4. Statistical Estimator, Bootstrap, Permutation Test & Meta-Analysis

Within each cohort `c` (canonical index `0..12`):

1. **Date qualification gate:** Retain ISO dates `d` with `>= 5` eligible codas spanning `>= 2` distinct click counts `n` (so `sum_{i in d} (x_i - xbar_d)^2 > 0`).
2. **Per-date & cohort OLS slope (`beta`):**
   - For each coda `i` on qualifying date `d`, set `x_i = ln(n_i - 1)` and `y_i = R_{term, i}`.
   - Within-date OLS slope:
     $$\hat{\beta}_d = \frac{\sum_{i \in d}(x_i - \bar{x}_d)(y_i - \bar{y}_d)}{\sum_{i \in d}(x_i - \bar{x}_d)^2}.$$
   - Cohort summary: equal-date mean $\bar{\beta}_c = \frac{1}{D_c}\sum_{d=1}^{D_c} \hat{\beta}_d$, median $\hat{\beta}_d$, fraction of dates with $\hat{\beta}_d > 0$, and pooled within-date-demeaned OLS slope $\hat{\beta}_{\text{pool}, c}$. Also report per-`n` (`n = 4..10`) equal-date mean `R_term` for transparency.
3. **Date-cluster bootstrap 95% CI (refit on each draw, `B = 1,000`):**
   - Seed `rng = random.Random(20261229 + 1000 * spec_idx + c)` (`spec_idx = 0` primary, `1` `S02_FINE_GRID`, `2` `S02_POST1993`, `3` `NON_REGULAR_ONLY`, `4` `S19A_FOCAL_DROP_BOTH`).
   - On each draw `b = 1..1000`, sample `D_c` qualifying dates with replacement from the sorted list of qualifying dates, refitting $\hat{\beta}_d$ from raw `(x_i, y_i)` on each sampled date and averaging across the `D_c` draws.
   - Report 2.5% and 97.5% linear-interpolated quantiles (at positions `p * (B - 1)`) and bootstrap standard error `SE_c` (sample standard deviation with `ddof = 1`).
4. **Within-date permutation p-value (`B_perm = 2,000`):**
   - Seed `rng = random.Random(20261229 + 100000 + 1000 * spec_idx + c)`.
   - On each draw `r = 1..2000`, independently permute `y_i = R_{term, i}` across codas **within each qualifying date `d`** (in sorted date order, using `rng.shuffle` on a copy of that date's `y` list) while holding `x_i = ln(n_i - 1)` fixed, refit $\hat{\beta}_d^{(r)}$ on every date `d`, and compute $\bar{\beta}_c^{(r)} = \frac{1}{D_c}\sum_d \hat{\beta}_d^{(r)}$.
   - Two-sided permutation p-value:
     $$p_{\text{perm}} = \frac{1 + \#\{r : |\bar{\beta}_c^{(r)}| \ge |\bar{\beta}_c| - 10^{-15}\}}{B_{\text{perm}} + 1}.$$
5. **Leave-One-Date-Out (LODO) sensitivity per cohort:**
   - When `D_c >= 2`, omit each qualifying date `d` in turn and recompute $\bar{\beta}_{c,-d} = \frac{1}{D_c - 1}\sum_{d' \ne d}\hat{\beta}_{d'}$. Report `[min, max]` LODO slope range, whether all `D_c` LODO folds preserve the sign of $\bar{\beta}_c$, and the highest-leverage date (date whose removal moves $\bar{\beta}_{c,-d}$ closest to `0`, or most strongly toward the opposite sign).
6. **DerSimonian-Laird random-effects (RE) meta-analysis across the 12 non-overlapping cohorts:**
   - Across all primary cohorts with `D_c >= 2` and `SE_c > 0` (`K = 12` primary cohorts):
     - $\hat{\theta}_c = \bar{\beta}_c$, $v_c = \text{SE}_c^2$, $w_c = 1 / v_c$.
     - Fixed-effect mean $\hat{\mu}_{\text{FE}} = \sum w_c \hat{\theta}_c / \sum w_c$, $\text{SE}_{\text{FE}} = (\sum w_c)^{-1/2}$.
     - Cochran's $Q = \sum w_c (\hat{\theta}_c - \hat{\mu}_{\text{FE}})^2$ ($df = K - 1$), $I^2 = \max(0, (Q - (K - 1)) / Q) \times 100\%$ (`0%` if `Q <= 0`).
     - Between-cohort variance $\hat{\tau}^2_{\text{DL}} = \max(0, (Q - (K - 1)) / C)$ where $C = \sum w_c - \sum w_c^2 / \sum w_c$.
     - Random-effects weights $w_c^* = 1 / (v_c + \hat{\tau}^2_{\text{DL}})$, pooled RE mean $\hat{\mu}_{\text{RE}} = \sum w_c^* \hat{\theta}_c / \sum w_c^*$, $\text{SE}_{\text{RE}} = (\sum w_c^*)^{-1/2}$, 95% normal CI $\hat{\mu}_{\text{RE}} \pm 1.959963984540054\,\text{SE}_{\text{RE}}$, $z = \hat{\mu}_{\text{RE}} / \text{SE}_{\text{RE}}$, and two-sided $p_{\text{RE}} = \text{erfc}(|z| / \sqrt{2})$.
   - **Leave-One-Cohort-Out (LOCO) RE sensitivity:** Omit each of the 12 cohorts in turn and recompute the full DerSimonian-Laird RE meta-analysis (`mu_RE`, 95% CI, `Q`, `I^2`, `tau^2`, `p_RE`) on the remaining 11 cohorts.

## 5. Pre-Registered Sensitivity Analyses

1. **`S02_FINE_GRID`:** Drop `S02` coarse-step rows (`1992-06-01 <= date <= 1993-04-30` where every gap satisfies `abs(g - 0.005 * round(g / 0.005)) < 0.000051`, matching `tools/check_corpus_hygiene.py` / `T-3399`). Recompute all 7 `S02` cohorts and the 12-cohort RE meta-analysis.
2. **`S02_POST1993`:** Restrict `S02` to `date >= "1994-01-01"`. Recompute all qualifying `S02` cohorts (`D_c >= 2` and `SE_c > 0` for RE rollup) and the RE meta-analysis.
3. **`NON_REGULAR_ONLY` (`max(ICI) / min(ICI) >= 1.3`):** Restrict codas across all 13 cohorts to non-regular codas (`max(icis) / min(icis) >= 1.3`), then reapply date qualification (`>= 5` non-regular codas spanning `>= 2` distinct `n`), per-cohort slopes/CIs/permutation p-values, and the RE meta-analysis across qualifying primary cohorts (`D_c >= 2` and `SE_c > 0`).
4. **`S19A_FOCAL_DROP_BOTH`:** Drop both rows of every dual-focal pair in `tools/coda-pairs.csv` for `S19A_FOCAL`.

## 6. Pre-Registered Classification, Verdict & Destination Rules

Each cohort with `D_c >= 5` qualifying dates is classified individually as:
- `GROWS` if $\bar{\beta}_c > 0$, date-bootstrap 95% CI strictly `> 0`, and `p_perm < 0.05`;
- `SHRINKS` if $\bar{\beta}_c < 0$, date-bootstrap 95% CI strictly `< 0`, and `p_perm < 0.05`;
- `NULL` otherwise (`UNDERPOWERED` if `D_c < 5`).

Across the **12 non-overlapping primary cohorts** (and checked against `S02` sensitivities and `S19A_FOCAL`):
- **`GROWS_WITH_LENGTH`** (destination: `theories/current/terminal-gap-ratio-scaling.md`):
  1. RE pooled slope $\hat{\mu}_{\text{RE}} > 0$ with 95% RE CI strictly `> 0` (`p_RE < 0.05`), AND
  2. All 12/12 LOCO folds retain $\hat{\mu}_{\text{RE}, -j} > 0$ with 95% RE CI strictly `> 0`, AND
  3. At least `8/12` primary cohorts have $\bar{\beta}_c > 0$ and at least `5/12` are individually `GROWS`, AND
  4. Both `S02_FINE_GRID` and `S02_POST1993` RE pooled slopes remain `> 0` with 95% RE CI strictly `> 0`, AND
  5. `S19A_FOCAL` is not individually `SHRINKS`.
- **`SHRINKS_WITH_LENGTH`** (destination: `theories/current/terminal-gap-ratio-scaling.md`):
  Symmetric criteria with `< 0` and `SHRINKS` (`<= -0` / `95% RE CI < 0` in primary, 12/12 LOCO, `>= 8/12` negative, `>= 5/12` `SHRINKS`, both `S02` sensitivities `< 0` with 95% RE CI `< 0`, and `S19A_FOCAL` not `GROWS`).
- **`HETEROGENEOUS_OR_NULL`** (destination: `theories/failed/terminal-gap-ratio-scaling.md`):
  All other outcomes (e.g., RE CI spans zero, fewer than `8/12` cohorts share a sign or fewer than `5/12` reach individual significance, LOCO fails consistency, or `S02` coarse-grid/post-1993 sensitivities break the pooled result).

## 7. Planned Verification & Programmatic Rendering

1. Commit this `plan.md` in its own standalone commit before writing or running `score.py`.
2. Write stdlib-only `experiments/terminal-gap-ratio-scaling/score.py` (deterministic seeds, `--self-test`, zero hardcoded local paths) and generate `experiments/terminal-gap-ratio-scaling/results.json`.
3. Write an independent stdlib-only `experiments/terminal-gap-ratio-scaling/check.py` (zero imports from `score.py`, zero hardcoded local paths) verifying all SHA-256 digests, row/exclusion/dedup counts, per-cohort `beta`, bootstrap 95% CIs, within-date permutation p-values, LODO ranges, DerSimonian-Laird RE meta-analysis (`Q`, `I^2`, `tau^2`, LOCO), all sensitivity runs, and verdict in `results.json`.
4. Write `experiments/terminal-gap-ratio-scaling/render_docs.py` (with `--check` mode) to programmatically generate `experiments/terminal-gap-ratio-scaling/report.md` and the destination theory note directly from `results.json` with zero hand-copied numbers.
