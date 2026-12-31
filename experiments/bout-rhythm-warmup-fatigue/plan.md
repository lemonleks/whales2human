# Pre-Registered Plan: Within-Run Coda Rhythm Precision Warm-Up vs. Fatigue Across Oceans

**Status:** Frozen pre-registration (committed in its own standalone commit before writing or running `score.py`).  
**Stage & Scope:** Stage 2 (within-call vocal rhythm precision within contiguous same-type coda runs). Exploratory reanalysis of reused public sperm whale coda catalogues (`S19A` and `S782M`); **no discovery-table row or translation progress bar change** (`README.md` and `assets/progress.json` remain unchanged).  
**Provisional Caller-Label Framing:** In `S19A`, `Focal == 1` is a provisional tag-level loudness/near-wearer label (`coda-loudness-label` in [known-faults.csv](../../tools/known-faults.csv)) rather than verified individual caller identity; 51 pairs are credited to `Focal == 1` on two tags simultaneously (`coda-two-wearers`). In `S782M`, recording files (`file`, ordered by `codanum`) can pool multiple unlocalized whales. Any within-run pattern is therefore framed provisionally at the level of contiguous same-type coda runs within tag/file records rather than confirmed single-individual motor control.

---

## 1. Scientific Question

Within contiguous same-type coda runs of length $L \ge 4$, does each coda's **within-coda rhythm deviation** $d_i$ from its stratum centroid systematically decrease with run position (**warm-up**, $\beta_{\text{pos}} < 0$, precision tightening) or increase with run position (**fatigue**, $\beta_{\text{pos}} > 0$, precision drift/degradation)?

- **Rhythm vector ($r_i$):** For each eligible coda $i$ with $n_{\text{clicks}} \ge 3$ ($m = n_{\text{clicks}} - 1 \ge 2$ active inter-click intervals $\text{ICI}_1, \dots, \text{ICI}_m$):
  $$r_{i,j} = \frac{\text{ICI}_{i,j}}{\sum_{\ell=1}^{m} \text{ICI}_{i,\ell}}, \quad j = 1, \dots, m, \quad \mathbf{r}_i \in \Delta^{m-1}.$$
- **Full-stratum centroid ($\bar{\mathbf{r}}_s$):** Computed over **all** eligible tokens in stratum $s = (\text{Date}, \text{Tag/File}, \text{CodaType}, n_{\text{clicks}})$ **before** filtering runs to $L \ge 4$ (eliminating run-level centroid shrinkage and contrast-filtering ambiguity):
  $$\bar{\mathbf{r}}_s = \frac{1}{|s|} \sum_{j \in s} \mathbf{r}_j.$$
- **Within-coda rhythm deviation ($d_i$):** Euclidean distance in simplex coordinates:
  $$d_i = \|\mathbf{r}_i - \bar{\mathbf{r}}_s\|_2 = \sqrt{\sum_{j=1}^{m} (r_{i,j} - \bar{r}_{s,j})^2}.$$
- **Strongest competing explanations:**
  1. **Run-length or coda-type composition confounding:** Controlled directly by `(Date, Tag/File, CodaType, nClicks, RunID)` fixed effects (within-run demeaning).
  2. **First-position initiation outlier (`pos == 0`):** An opening coda after a pause or type switch could start off-centroid and pull the entire slope negative without continuing monotonic warm-up across the run. Tested directly by the pre-registered `pos >= 1` guard (dropping `pos == 0` before within-run demeaning).
  3. **Duplicate or detached-tag contamination:** Addressed via `sw106a < 30,625 s`, `tools/coda-pairs.csv` cross-tag deduplication, drop-both 51 dual-focal sensitivity, single-tag-per-day sensitivity, and Balearic exact-duplicate removal.

---

## 2. Input Catalogues and Pinned SHA-256 Hashes

Only column schemas/headers, `tools/coda-pairs.csv`, `tools/s06.py:31`, `tools/known-faults.csv`, and file SHA-256 digests were inspected before freezing this plan. No warm-up or fatigue slopes were computed prior to committing this file.

| Source ID | File (external datasets under `$WHALES_DATA_DIR`) | Pinned SHA-256 | Credit |
| :--- | :--- | :--- | :--- |
| [`S19A`](../../SOURCES.md#s19a-retagged-deployment) | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Assayag, Gero, Paradise & Diamant (2026); Dominica Sperm Whale Project |
| [`S782M`](../../SOURCES.md#s782m-mediterranean-dialects) | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis & Rendell (2026); Balearic & Hellenic survey teams |
| [`T-3074`](../../tools/coda-pairs.md) | `tools/coda-pairs.csv` (committed) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` | `@lemonleks` cross-tag coda pair register |

Scripts fail closed if any SHA-256 digest mismatches.

---

## 3. Hygiene, Deduplication, and Run Segmentation Rules

### 3.1 Common Coda-Level Validity Floor
- `nClicks >= 3` (at least 2 active ICIs; 2-click codas have identically zero rhythm variation `d_i = 0`).
- `Duration > 0`, finite.
- All `m = nClicks - 1` active ICI columns (`ICI1..ICIm`) present, finite, and `>= 0.015 s` (`15 ms` floor).
- `|sum(active_ICIs) - Duration| <= 0.005 s` (`5 ms` consistency check).
- Valid `CodaType`: stripped string non-empty and not in unclassified set `{"", "na", "#n/a", "noise", "-noise", "i"}` (case-insensitive) and not ending with `"-noise"`.

### 3.2 Primary 1: Dominica DTAG (`S19A`)
1. **Canonical 14 ISO dates & 1-tag-to-1-day assertion:** Parse `Date` (`DD-MM-YYYY`, mapping Hebrew months `מרץ -> 03` and `מאי -> 05`) to ISO `YYYY-MM-DD`. Assert across all raw rows of `S19A` that every `Tag` maps to a unique canonical ISO date (`len(dates_for_tag) == 1`) and total distinct canonical ISO dates equals `14`.
2. **Focal & detachment screening:**
   - Retain `Focal.strip() in {"1", "1.0"}` (automatically excludes `sw16_133b` where `Focal` is empty).
   - Enforce `sw106a` tag-off cutoff per [tools/s06.py:31](../../tools/s06.py#L31) (`coda-after-tag-off`): drop any row with `Tag in {"sw106a", "sw14_106a"}` and `TsTo >= 30625.0 s`.
   - `3 <= nClicks <= 41` (matches `ICI1..ICI40`), finite `TsTo`, `guy_coda_type` valid.
3. **Cross-tag duplicate handling (`tools/coda-pairs.csv`, `table == "S19A"`, 1-based CSV line `orig_idx + 2`):**
   - **Primary (`S19A_primary`):** Among pairs `(line, other_line)` in `tools/coda-pairs.csv` where **both** rows remain in the filtered `Focal == 1` cohort (dual-focal pairs), drop the redundant copy designated by `tools/coda_pairs.py:behind` (`click_twice` if non-empty, else `max(line, other_line)`).
   - **Sensitivity 1 (`S19A_drop_both_dual_focal`):** Drop **both** copies (`line` and `other_line`) of every dual-focal pair in `tools/coda-pairs.csv` where both rows are in the filtered `Focal == 1` cohort (covers the 51 `coda-two-wearers` dual-focal pairs).
   - **Sensitivity 2 (`S19A_single_tag_per_day`):** On each of the 14 canonical ISO dates, keep only the single `Tag` with the largest count of valid `Focal == 1` codas (tie-breaking lexicographically by `Tag`), eliminating all same-day multi-tag overlap.
   - **Sensitivity 3 (`S19A_global_coda_pairs_second`):** Drop every line listed in `coda_pairs.second("S19A")` regardless of partner `Focal` status.
4. **Full-stratum centroid:** Within each specification's eligible `S19A` cohort, compute `r_bar(s)` over ALL eligible rows in stratum `s = (iso_date, Tag, guy_coda_type, nClicks)` and compute `d_i = ||r_i - r_bar(s)||_2`.
5. **Contiguous same-type run segmentation:** Sort eligible rows within each `Tag` by `(TsTo, orig_idx)`. Start a new run between consecutive codas `i` and `i + 1` whenever:
   - Offset-to-onset inter-coda gap `TsTo_{i+1} - (TsTo_i + Duration_i) > 10.0 s` (primary `T_bout = 10.0 s`), OR
   - `(guy_coda_type, nClicks)` changes.
   Keep runs of length `L >= 4`.
6. **Additional `S19A` sensitivities:**
   - `S19A_unnormalized_k`: unnormalized position `k in {0, ..., L - 1}`.
   - `S19A_pos_ge_1`: exclude `k == 0` from each `L >= 4` run before within-run demeaning (predictor remains `pos_norm = k / (L - 1)` on `k in {1, ..., L - 1}`).
   - `S19A_T_bout_5s` and `S19A_T_bout_20s`: bout gap cutoffs `<= 5.0 s` and `<= 20.0 s`.
   - `S19A_onset_gap_10s`: onset-to-onset gap `TsTo_{i+1} - TsTo_i <= 10.0 s`.
   - `S19A_decision_tree_type`: use `decision_tree_coda_type` instead of `guy_coda_type` for strata and run breaks.
   - `S19A_all_whales`: include all `Focal` values (still enforcing `sw106a < 30625.0 s` and `coda-pairs.csv` dedup across all pairs).

### 3.3 Primary 2: Mediterranean (`S782M`)
1. **Clean & valid screening:**
   - Parse `date` (`M/D/YYYY`) to ISO `YYYY-MM-DD`; require non-empty `loc`, `file`, and finite `codanum`.
   - Retain `codacontam.strip().lower() == "clean"` only.
   - `3 <= nclicks <= 10` (matches `ICI1..ICI9`), valid `codatype`.
2. **Exact-duplicate Balearic deduplication:**
   - **Primary (`S782M_primary`):** Deduplicate clean valid rows on `(iso_date, loc, nclicks, tuple(round(v, 6) for v in active_ICIs))`, keeping the first occurrence (removes exact-duplicate Balearic rows while retaining real recordings).
   - **Sensitivity (`S782M_T3340_dedup`):** Additionally exclude the 33 `T-3340` duplicate `codanum` rows (`135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`).
   - **Sensitivity (`S782M_with_dups`):** Retain exact-duplicate clean rows.
3. **Full-stratum centroid:** Within each specification's eligible `S782M` cohort, compute `r_bar(s)` over ALL eligible rows in stratum `s = (iso_date, loc, file, codatype, nclicks)` and compute `d_i = ||r_i - r_bar(s)||_2`.
4. **Contiguous same-type run segmentation (recording-file order):**
   - `S782M` has no `TsTo` timestamps. Sort eligible rows within each `(iso_date, loc, file)` by `(codanum, orig_idx)`.
   - Start a new run whenever `(codatype, nclicks)` changes. Keep runs of length `L >= 4`.
5. **Regional splits and `S782M` sensitivities:**
   - `S782M_BAL` (`loc == "BAL"`) and `S782M_HEL` (`loc == "HEL"`).
   - `S782M_codamax_ge_080`: restrict eligible clean deduplicated rows to `codamax >= 0.80` prior to centroiding and run segmentation.
   - `S782M_unnormalized_k`: unnormalized `k in {0, ..., L - 1}`.
   - `S782M_pos_ge_1`: exclude `k == 0` from each `L >= 4` run before within-run demeaning (predictor `pos_norm = k / (L - 1)`).

---

## 4. Statistical Estimands and Inference

For each qualifying run $r$ ($L_r \ge 4$, or $L_r - 1 \ge 3$ under `pos >= 1`):
- Predictor: $x_{i} = \text{pos\_norm}_i = k / (L_r - 1) \in [0, 1]$ (or $k$ in unnormalized sensitivity).
- Within-run fixed-effect demeaning:
  $$\Delta x_i = x_i - \bar{x}_r, \quad \Delta d_i = d_i - \bar{d}_r.$$
  For run $r$: $S_{xx,r} = \sum_{i \in r} (\Delta x_i)^2$, $S_{xd,r} = \sum_{i \in r} \Delta x_i \Delta d_i$.
  For date $d$: $S_{xx,d} = \sum_{r \in d} S_{xx,r}$, $S_{xd,d} = \sum_{r \in d} S_{xd,r}$.
- **Estimands:**
  1. **Primary Pooled Within-Run FE-OLS Slope:** $\beta_{\text{pooled}} = \frac{\sum_d S_{xd,d}}{\sum_d S_{xx,d}}$.
  2. **Secondary Equal-Date Within-Run FE-OLS Slope:** $\beta_{\text{eq\_date}} = \frac{1}{D} \sum_{d=1}^{D} \frac{S_{xd,d}}{S_{xx,d}}$ over the $D$ dates with $S_{xx,d} > 10^{-12}$.
- **Inference:**
  1. **Date-cluster bootstrap 95% CI ($B = 4,000$ draws, seed `202612291`):** Sample $D$ eligible dates with replacement and **refit OLS from scratch** on each draw ($\beta_{\text{pooled}}^* = \sum S_{xd,d^*} / \sum S_{xx,d^*}$, $\beta_{\text{eq\_date}}^* = \frac{1}{D}\sum \beta_{d^*}$). Report 2.5th and 97.5th percentiles.
  2. **Within-run order-permutation test ($P = 4,000$ draws, seed `202612292`):** Randomly permute $\{d_i : i \in r\}$ within each run $r$ (preserving run length, stratum, and date structure) and refit $\beta_{\text{pooled}}$ and $\beta_{\text{eq\_date}}$. Two-sided $p = (1 + \#\{|\beta_{\text{perm}}| \ge |\beta_{\text{obs}}| - 10^{-15}\}) / (P + 1)$.
  3. **Leave-One-Date-Out (LODO):** Drop each eligible date $d$ in turn and report `[min, max]` and whether all LODO estimates share the same nonzero sign.
  4. **Heterogeneity:** Report per-coda-type fits in `S19A_primary` and `S782M_primary` for every coda type with $\ge 1$ qualifying run (with full bootstrap/permutation inference whenever $D_{\text{type}} \ge 2$).

---

## 5. Pre-Registered Decision Rules and Destination

| Verdict | Criteria | Destination |
| :--- | :--- | :--- |
| **`WARMUP_CROSS_OCEAN`** | **Both** Primary 1 (`S19A_primary`) and Primary 2 (`S782M_primary`) satisfy: $\beta_{\text{pooled}} < 0$, date-cluster bootstrap 95% CI strictly $< 0$, within-run permutation $p_{\text{pooled}} < 0.05$, all LODO drops $< 0$, $\beta_{\text{eq\_date}} < 0$, and `pos >= 1` guard keeps $\beta_{\text{pooled}} < 0$; **AND** `S19A_drop_both_dual_focal` and `S19A_single_tag_per_day` both keep $\beta_{\text{pooled}} < 0$; **AND** `S782M_codamax_ge_080` keeps $\beta_{\text{pooled}} < 0$ with neither `S782M_BAL` nor `S782M_HEL` showing a significant positive reversal ($95\%$ CI $> 0$ and $p < 0.05$). | `theories/current/bout-rhythm-warmup-fatigue.md` |
| **`FATIGUE_CROSS_OCEAN`** | Exact positive mirror ($\beta > 0$, 95% CI strictly $> 0$, $p < 0.05$, all LODO drops $> 0$, $\beta_{\text{eq\_date}} > 0$, and all listed dedup/`pos >= 1`/`codamax` guards $> 0$, with neither `BAL` nor `HEL` showing a significant negative reversal). | `theories/current/bout-rhythm-warmup-fatigue.md` |
| **`HETEROGENEOUS_OR_NULL`** | All other outcomes (null, CI spanning zero, $p \ge 0.05$, failure of `pos >= 1` / dedup / LODO / `codamax` guards, or effect present in one ocean only / opposite across oceans or sub-basins). | `theories/failed/bout-rhythm-warmup-fatigue.md` |

---

## 6. Verification Plan

1. `score.py`: Standard-library-only deterministic implementation with `--self-test`, verifying SHA-256 hashes, computing all primary, sensitivity, and heterogeneity outputs to `experiments/bout-rhythm-warmup-fatigue/results.json`.
2. `check.py`: Completely independent standard-library-only verifier (**zero imports from `score.py`**) that independently parses raw CSVs, verifies SHA-256 hashes, recomputes all slopes, CIs, permutation p-values, LODO ranges, per-type fits, and verdict logic, and asserts exact numerical agreement with `results.json`.
3. `render_docs.py` (with `--check`): Programmatically generates `experiments/bout-rhythm-warmup-fatigue/report.md` and the destination theory note directly from `results.json` with zero hand-copied numbers.
