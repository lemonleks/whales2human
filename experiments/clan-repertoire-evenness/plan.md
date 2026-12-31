# Pre-registered Plan: Repertoire Concentration, Pielou Evenness & Zipf Slope Across 3 Oceans

- **Status:** Exploratory cross-ocean reanalysis of three familiar public coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)). Does not alter any discovery or the translation progress bar.
- **Date frozen:** 2026-12-29 (committed before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question and Scope

Across the **11 named sperm whale coda-type cohorts** spanning three oceans — Pacific ([`S02`](../../SOURCES.md#s02-pacific-codas): `FP`, `PALI`, `PO`, `REG`, `RI`, `SH`, `SI`), Mediterranean ([`S782M`](../../SOURCES.md#s782m-mediterranean-dialects): `BAL`, `HEL`), and Eastern Caribbean / Dominica ([`S01`](../../SOURCES.md#s01-dominica-dialogues): `EC1`, `EC2`) — under equal-sample rarefaction (`N = 500` codas per cohort, `B = 200` draws):

1. What are **Pielou's evenness** $J = H / \ln(K)$, **Top-1 and Top-3 coda-type concentration shares**, and the **Zipf rank-frequency log-log slope** $s$ ($\ln(\text{freq}_r) \sim -s \ln(r)$) for each cohort?
2. Do sperm whale cohorts across oceans share a **narrow universal repertoire-evenness and Zipf concentration regime**, or do they **diverge sharply across clans and oceans** beyond within-cohort rarefaction and date-cluster bootstrap uncertainty?
3. Does Pielou's evenness $J$ correlate with rarefied repertoire richness $K$ across the 11 cohorts (`rho(K, J)`)?

**Status and independence caveat:** This is an exploratory reanalysis of familiar, previously examined public catalogues (`S02`, `S782M`, `S01`), **not** an independent biological replication on unseen recordings and **not** evidence of individual learning, communicative efficiency, or listener response.

## Pinned Inputs (Never Redistributed)

All external CSVs are read locally outside the repository and verified by SHA-256 before scoring; zero raw rows or coordinates are published.

1. **`S02` (Pacific, 7 clans):** `pacific_coda_data.csv` — SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
   - Columns used: `clan_name`, `coda_type`, `date`, `year`, `coda_number`, `nclicks`, `duration`, `ICI1`..`ICI30`.
2. **`S782M` (Mediterranean, `BAL`/`HEL`):** `data_MedSpermWhales_AnalysedCodas.csv` — SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
   - Columns used: `loc`, `codanum`, `codacontam`, `codamax`, `codatype`, `year`, `month`, `day`, `date`, `nclicks`, `duration`, `ICI1`..`ICI9`.
3. **`S01` (Caribbean / Dominica, `EC1`/`EC2`):** `DominicaCodas.csv` — SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
   - Columns used: `codaNUM2018`, `Date`, `Clan`, `CodaType`, `nClicks`, `Duration`, `ICI1`..`ICI9`.
4. **Cross-tag duplicate ledger (`S01`):** [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) — SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` (from [T-3074](../../tools/coda-pairs.md)).

## Eligibility, Hygiene & Deduplication Rules (Fixed Before Scoring)

All three catalogues are parsed with UTF-8 BOM handling (`utf-8-sig`) and screened using the following fixed rules:

- **Common click-count, type, and interval hygiene:**
  - Require integer `nclicks` in `[3, 10]` (note `S02` assigns `coda_type` only for `3..10` clicks, and `S01`/`S782M` have 9 ICI columns capping complete vectors at `10` clicks).
  - Require stripped coda-type label to be non-empty, not in `{"#N/A", "NA", "NAN", "?"}` (case-insensitive), and not containing `"NOISE"` or `"UNCLASS"` (case-insensitive, excluding `S01` `1-NOISE`..`10-NOISE`).
  - Require contiguous finite `ICI1..ICI_{nclicks-1}` all `>= 0.015` s (`15 ms`), finite `duration > 0.0`, and `|sum(ICI) - duration| <= 0.010` s (`10 ms`).

- **`S02` (`pacific_coda_data.csv`):**
  - Keep `clan_name` in `{"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}`.
  - Parse `date` strictly as ISO `YYYY-MM-DD` via `datetime.date(y, m, d).isoformat()` AND require `int(year) == dt.year` (explicitly dropping the 36 year-only `1992` rows and the 1 date/year mismatch row `1986-06-03` / `1987` documented in [SOURCES.md](../../SOURCES.md#which-recordings-overlap)).
  - Read `coda_number` as text (retaining alphanumeric prefixed IDs such as `TON0001` and `WatGal001` per [`known-faults.csv`](../../tools/known-faults.csv) `#1599`).
  - **Exact deduplication:** Keep the first occurrence of each `(iso_date, clan_name, coda_type, nclicks, tuple(round(x, 6) for x in icis))`.

- **`S782M` (`data_MedSpermWhales_AnalysedCodas.csv`):**
  - Keep `loc` in `{"BAL", "HEL"}` and require `codacontam == "clean"`.
  - Parse `(year, month, day)` via `datetime.date(y, m, d).isoformat()`.
  - **19-exact-duplicate removal:** Keep the first occurrence of each `(iso_date, loc, nclicks, tuple(round(x, 6) for x in icis))`, removing the known exact-duplicate Balearic rows (`19` exact pairs documented in [SOURCES.md](../../SOURCES.md#s782m-mediterranean-dialects), `2` already removed by `codacontam == "clean"` and `17` clean duplicates dropped here).

- **`S01` (`DominicaCodas.csv`):**
  - Keep `Clan` in `{"EC1", "EC2"}`.
  - Normalize `Date` by replacing `-` with `/` (`dd/mm/yyyy` and `dd-mm-yyyy`) and validate `datetime.date(y, m, d).isoformat()` (fixing the 4 dual-spelled dates of [T-2793](../../experiments/one-day-two-names/README.md)).
  - **Cross-tag deduplication via [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv):** Filter `table == "DominicaCodas"` and exclude every 1-based CSV file line equal to `int(click_twice) if click_twice else max(int(line), int(other_line))` (matching [`tools/coda_pairs.py`](../../tools/coda_pairs.py), where header is line `1` and first data row is line `2`).
  - Also drop any residual exact duplicates on `(iso_date, Clan, nClicks, tuple(round(x, 6) for x in icis))`, keeping first occurrence.

## Metrics & Rarefaction Design

Given any sample of $N$ codas with $K \ge 2$ observed distinct coda types having sorted counts $c_{(1)} \ge c_{(2)} \ge \dots \ge c_{(K)} > 0$ ($\sum_{r=1}^K c_{(r)} = N$):

1. **Richness ($K$):** Number of distinct coda types observed in the sample.
2. **Pielou's evenness ($J$):**
   $$H = -\sum_{r=1}^{K} p_r \ln(p_r), \quad p_r = \frac{c_{(r)}}{N}, \qquad J = \frac{H}{\ln(K)}.$$
   (If $K \le 1$, $J$ is undefined and excluded from averages.)
3. **Concentration shares:**
   $$\text{Top-1} = \frac{c_{(1)}}{N}, \qquad \text{Top-3} = \frac{\sum_{r=1}^{\min(3, K)} c_{(r)}}{N}.$$
4. **Zipf rank-frequency log-log slope ($s$):**
   Across ranks $r = 1, \dots, K$, let $x_r = \ln(r)$ and $y_r = \ln(c_{(r)})$. Fit ordinary least squares $y_r \approx a - s\, x_r$:
   $$s = -\frac{\sum_{r=1}^{K} (x_r - \bar{x})(y_r - \bar{y})}{\sum_{r=1}^{K} (x_r - \bar{x})^2}.$$
   Positive $s > 0$ corresponds to steeper rank-frequency decay ($\text{freq}_r \propto r^{-s}$). Also record OLS $R^2_{\text{Zipf}}$ as a descriptive linearity diagnostic.

### Primary & Sensitivity Regimes

1. **Primary (`RAREF_500`):** Equal-sample rarefaction at **$N = 500$ codas per cohort**, **$B = 200$ draws without replacement** per cohort (deterministic per-cohort RNG seeded from `sha256(f"rarefy:500:{cohort_key}")`). Any cohort with fewer than `500` eligible rows is reported at its full observed sample and flagged as ineligible for `RAREF_500` cross-cohort summaries.
2. **Sample-size sensitivity (`RAREF_300`):** Equal-sample rarefaction at **$N = 300$ codas per cohort**, **$B = 200$ draws without replacement** (`sha256(f"rarefy:300:{cohort_key}")`).
3. **Date-balanced sensitivity (`DATE_BALANCED_1PER_DATE`):** In each of `B = 200` draws (`sha256(f"datebal:1perdate:{cohort_key}")`), sample **exactly 1 coda uniformly at random from each distinct `iso_date`** in the cohort (yielding $D_c$ codas per draw, eliminating burst-day weighting). Separately report an equal-date rarefied check (`DATE_BALANCED_MIN_D`, sampling $D_{\min} = \min_c D_c$ distinct dates per cohort and 1 call per date, provided $D_{\min} \ge 20$).
4. **Dominant-date omission (`LLDO` & `REG 2000-04-09`):**
   - Explicitly evaluate `REG` without its dominant date `2000-04-09` (`REG_NO_2000_04_09`) under `N = 500` rarefaction (`B = 200` draws).
   - For every cohort $c$, omit its single highest-count date (`LLDO`) and recompute `N = 500` (or `min(500, n_lldo)` if `< 500`) rarefaction (`B = 200` draws) and full cross-cohort heterogeneity.
5. **Catalogue-hygiene sensitivities:**
   - **`S02_NUMERIC_ID`:** Restrict `S02` to rows where `coda_number.strip().isdigit()` (testing the impact of omitting the ~3,077 prefixed alphanumeric `coda_number` rows), then re-run `RAREF_500` across `S02` + `S782M` + `S01`.
   - **`S02_NO_COARSE_1992_93`:** Exclude `S02` dates in `1992-06-01 <= iso_date <= 1993-04-30` (coarse 12.5 ms step window, [T-3399](../../experiments/pacific-steps/README.md)), then re-run `RAREF_500`.
   - **`S782M_T3340_DEDUP` & `S782M_CONF80`:** Separately test `S782M` after excluding all 33 second-mark `codanum` rows of [T-3340](../../experiments/mediterranean-repeats/README.md) (`135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`) and after requiring `codamax >= 0.80`.
   - **`S01_NO_PAIRS_DEDUP`:** Compare `S01` without `tools/coda-pairs.csv` removal to quantify dual-tag overlap bias.

## Uncertainty, Heterogeneity & Richness-Correlation Tests

1. **Within-cohort rarefaction uncertainty (`SD_raref`):** Standard deviation (ddof=1) and linear-interpolated 2.5%–97.5% interval across the `B = 200` `RAREF_500` draws.
2. **Within-cohort date-cluster bootstrap (`SD_boot` and 95% CI):** For each cohort $c$ with $D_c$ distinct recording dates, draw **$B_{\text{boot}} = 1{,}000$ date-cluster bootstrap replicates** (`sha256(f"dateboot:20261229:{cohort_key}")`): sample $D_c$ dates with replacement, pool their codas (pooled count $M$), and evaluate a sample of size $N = 500$ (without replacement if $M \ge N$; with replacement if $M < N$, recording the fallback fraction). Compute `SD_boot(c)` (ddof=1) and 95% CI (`q = 0.025, 0.975`).
3. **Between-cohort vs within-cohort heterogeneity:**
   Across the $C$ qualifying cohorts in `RAREF_500` (and separately across the 7 `S02` Pacific clans sharing a single taxonomy pipeline):
   - Between-cohort sample SD `SD_between` (ddof=1), `range = max - min`, and `IQR`.
   - Pooled within-cohort RMS uncertainties: `RMS_SD_raref = sqrt(mean(SD_raref^2))` and `RMS_SD_boot = sqrt(mean(SD_boot^2))`.
   - Ratios: `ratio_vs_raref = SD_between / RMS_SD_raref` and `ratio_vs_boot = SD_between / RMS_SD_boot`.
   - Inverse-variance Cochran's heterogeneity using date-cluster bootstrap variances $v_c = \text{SD}_{\text{boot}}(c)^2$:
     $$\bar{\mu}_w = \frac{\sum_c \mu_c / v_c}{\sum_c 1 / v_c}, \qquad Q_{\text{boot}} = \sum_{c=1}^{C} \frac{(\mu_c - \bar{\mu}_w)^2}{v_c}, \qquad I^2 = \max\!\left(0,\, \frac{Q_{\text{boot}} - (C - 1)}{Q_{\text{boot}}}\right),$$
     with upper-tail $\chi^2_{C-1}$ p-value $p_Q$ (computed via standard-library regularized upper incomplete gamma function) and the count of cohort pairs out of $\binom{C}{2}$ whose 95% date-cluster bootstrap CIs are disjoint.
4. **Richness-evenness correlation `rho(K, J)`:**
   Across the $C$ qualifying `RAREF_500` cohorts using rarefied means $(K_c, J_c)$:
   - Compute Spearman rank correlation $\rho(K, J)$ (with exact average-rank tie handling) and Pearson $r(K, J)$ (plus secondary $\rho(K, s)$ and $\rho(K, \text{Top-1})$).
   - Compute a **20,000-draw two-sided permutation test** (`random.Random(20261229)`):
     $$p_{\text{perm}} = \frac{1 + \#\{|\rho_{\text{perm}}| \ge |\rho_{\text{obs}}| - 10^{-12}\}}{20000 + 1},$$
     alongside the parametric $t$-test p-value ($df = C - 2$).

## Pre-Registered Verdict Rules & Destination

Evaluated strictly on the primary `RAREF_500` cohort set ($C_{500}$ cohorts) and its pre-registered sensitivities:

1. **`UNIVERSAL_CONCENTRATION`** -> file under **`theories/current/clan-repertoire-evenness.md`**:
   - Narrow between-cohort dispersion on BOTH evenness and Zipf slope:
     `ratio_vs_boot(J) <= 1.5` AND `ratio_vs_boot(s) <= 1.5` (or `SD_between(J) < 0.05` AND `SD_between(s) < 0.15`), AND
     `I^2(J) < 0.50` AND `I^2(s) < 0.50`, AND
     preserved under `DATE_BALANCED_1PER_DATE` (`SD_between(J) < 0.05` or `SD_between(J) / RMS_SD_raref(J) <= 1.5`), `LLDO`, and `S02_NUMERIC_ID`.
2. **`COHORT_DIVERGENT`** -> file under **`theories/failed/clan-repertoire-evenness.md`** (retiring the cross-ocean universal-evenness hypothesis while preserving the empirical clan/ocean divergence and `rho(K, J)` findings):
   - Between-cohort heterogeneity substantially exceeds within-cohort date-cluster bootstrap uncertainty on `J` AND at least one of `{s, top1_share, top3_share}`:
     - `ratio_vs_boot(J) >= 2.0` AND `I^2(J) >= 0.75` AND `p_Q(J) < 0.001`, AND
     - At least one of `{s, top1_share, top3_share}` has `ratio_vs_boot >= 2.0`, `I^2 >= 0.75`, and `p_Q < 0.001`, AND
   - Divergence persists across **all** robustness checks:
     1. `RAREF_300`: `ratio_vs_boot(J) >= 2.0` (with date-cluster bootstrap at `N = 300`),
     2. `DATE_BALANCED_1PER_DATE`: `SD_between(J) / RMS_SD_raref(J) >= 2.0` AND `SD_between(J)` remains `>= 0.04`,
     3. `LLDO` (including `REG` without `2000-04-09`): `ratio_vs_boot(J) >= 2.0`,
     4. `S02_NUMERIC_ID`: `ratio_vs_boot(J) >= 2.0`, AND
     5. **Within-`S02` alone** (7 Pacific clans classified under a single pipeline): `ratio_vs_boot_S02(J) >= 2.0` AND `p_Q_S02(J) < 0.001`.
3. **`MIXED_OR_DATE_DEPENDENT`** -> file under **`theories/failed/clan-repertoire-evenness.md`**:
   - Any outcome failing `UNIVERSAL_CONCENTRATION` and failing one or more robustness gates of `COHORT_DIVERGENT` (e.g., dispersion driven by burst dates such as `REG 2000-04-09`, by numeric-ID filtering, or confined to inter-catalogue pipeline differences with uniform within-`S02` evenness).

## Strongest Competing Explanations

1. **Catalogue taxonomy & clustering granularity:** `S02` (OPTICS/hierarchical clustering), `S782M` (model-based GMM clustering), and `S01` (DSWP rhythm taxonomy) assign coda types using different algorithms, thresholds, and click-count caps. Apparent cross-ocean differences in `K`, `J`, or `s` could partly reflect taxonomy splitting/lumping granularity rather than biological vocal concentration. Within-`S02` clan comparisons (single pipeline) and the `rho(K, J)` richness-evenness test directly constrain this artifact.
2. **Recording-date bursts & duplicate counting:** Single high-volume days (notably `REG 2000-04-09`) or dual-tag double-counting (`S01` / `S782M`) can inflate apparent concentration of a day's dominant type. Exact/pair deduplication, date-cluster bootstrapping, 1-call-per-date balancing, and `LLDO` / `REG 2000-04-09` omission directly test this confound.

## Planned Replay Commands

```sh
python3 -I experiments/clan-repertoire-evenness/score.py
python3 -I experiments/clan-repertoire-evenness/check.py
python3 -I experiments/clan-repertoire-evenness/render_docs.py --check
```
