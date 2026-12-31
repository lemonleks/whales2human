# Pre-Registered Plan: Partner Click-Count Convergence (`Delta_n_focal` vs `Delta_n_partner`) in Dominica DTAG Exchanges (`S19A`)

**Track:** `[NEW]` Listener frontier (reused Dominica `S19A` exploratory test with 40 `tools/no_answer.py` null-world calibration)
**Owner:** `@lebedevilya`
**Date:** 2026-12-29
**Status:** Frozen pre-registration (committed in its own standalone commit before writing or running `score.py`)

---

## 1. Scientific Question, Prior Work, and Scope Framing

### Question
In Dominica DTAG exchanges (`S19A`, crediting Assayag et al. 2026), consider consecutive focal-role (`Focal == 1`) codas `(prev, next)` within the same `(Date, Tag, Bout)` separated by `0 < onset_next - offset_prev <= 20 s` that have at least one intervening non-focal (`Focal == 0`) partner coda strictly completed before `next` starts (`onset_partner > offset_prev` and `offset_partner < onset_next`). Does the focal click-count change `Delta_n_focal = n_next - n_prev` shift in the direction of the partner difference `Delta_n_partner = n_partner - n_prev` after controlling for **mean reversion** (`n_prev - mean_session(n_focal)`) and `(Date, Tag)` fixed effects?

```text
Delta_n_focal ~ beta_conv * (n_partner - n_prev) + beta_rev * (n_prev - mean_session) + FE(Date, Tag)
```

### Closest Prior Results & Distinction
- **Closest prior results:** [T-1242 (`count-convergence`)](../../theories/failed/count-convergence.md) (retired multi-step convergence on `S01`; single-return approaches tied reassigned continuations: `158` vs `159.91` on `640` unequal pairs, with [T-3152](../../experiments/forced-approaches/README.md) showing only `7` of `496` approach scores on `14` `S19A` dates could flip under within-conversation reassignment), [T-251 (`count-direction`)](../../theories/failed/count-direction.md) (binary directional shift on `S01` failed: `-0.00532` equal-date gain, shuffle `p = 0.7562`), and [T-896 (`heard-count`)](../../theories/failed/heard-count.md) (click-count class prediction on `S19A` lost `−0.140` bits/coda).
- **How this study differs:** Rather than binning binary "closer" indicators or multinomial click-count classes, we test the continuous linear signed shift `Delta_n_focal` on `Delta_n_partner` while explicitly controlling for focal mean reversion (`n_prev - mean_session(n_focal)`) inside `(Date, Tag)` fixed effects, enforcing strict prospective eligibility (`offset_partner < onset_next`), `tools/s06.py:31` tag attachment cutoffs (`sw106a` `TsTo < 30,625 s`), canonical ISO date normalization across `14` calendar dates, `tools/coda-pairs.csv` two-tag deduplication (with drop-both 51 dual-focal sensitivity), and pre-calibration against `40` whole-voice shifted `tools/no_answer.py` null worlds (`20` `turned` + `20` `family`).
- **Encounters shared:** All `14` calendar dates (`23` tags) of `S19A` overlap the Dominica Sperm Whale Project archive (`S01`, `S06`) previously examined in `T-251`, `T-896`, `T-1242`, `T-3074`, `T-3152`, and related `S19A` studies.

### Explicit Annotation-Role Framing & Limitations (Pre-Specified)
1. **Annotation-role framing only:** `Focal == 1` and `Focal == 0` are table-level annotation role flags in `S19A`, not independently localized biological callers. Neither **listener identity** (whether all `Focal == 1` codas on a tag came from one whale and all `Focal == 0` codas came from one partner) nor **acoustic arrival / reception** at the focal whale (whether the focal whale heard `partner` before producing `next`, or sound-path travel time) is verified here.
2. **Strongest competing explanation:** Mechanical **mean reversion** (`beta_rev < 0`: when `n_prev` is unusually large or small relative to the session mean, `n_next - n_prev` tends to revert toward `mean_session`, inducing a spurious positive slope on `n_partner - n_prev` because `-n_prev` appears in both terms!), shared bout-level click-count regimes or coda-type composition (`turned` / `family` null structure), and cross-tag duplicate credit (`51` dual-focal pairs in `tools/coda-pairs.csv`).
3. **Reused archive:** Because `S19A` has been examined repeatedly in this repository, even a `SUPPORTED_CONVERGENCE` result is an exploratory archive finding on reused Dominica recordings (`README.md` discovery table and `assets/progress.json` remain unchanged) and requires independent multi-tag / localized-array encounters to confirm.

---

## 2. Pinned Inputs and Checksums

No source data are committed to Git. All external CSVs are verified by SHA-256 before scoring:

1. **S19A (`dswp-2014-2016-retagged-maor-2025.csv`)** — [SOURCES.md#s19a-retagged-deployment](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise, & Diamant 2026, *Bioacoustics*, DSWP 2014–2016)
   - Expected SHA-256: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
   - Columns read: `Tag`, `TsTo`, `Duration`, `Focal`, `nClicks`, `Date`, `Bout`, `codaNUM2018`.
2. **S01 (`sperm-whale-dialogues.csv` & `DominicaCodas.csv`)** — [SOURCES.md#s01-dominica-dialogues](../../SOURCES.md#s01-dominica-dialogues) (used solely by `tools/no_answer.py` to generate the `40` null-world tables outside the repository)
   - `sperm-whale-dialogues.csv` SHA-256: `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`
   - `DominicaCodas.csv` SHA-256: `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
3. **Two-tag duplicate registry (`tools/coda-pairs.csv`)** — [tools/coda-pairs.md](../../tools/coda-pairs.md) (`T-3074`)
   - Expected SHA-256: `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`
   - Uses `table == "S19A"` (`461` pairs).
4. **Attachment cutoff registry (`tools/s06.py:31`)** — [tools/s06.md](../../tools/s06.md) (`END` dictionary, specifically `sw14_106a: 30625` -> `sw106a < 30,625 s`).

---

## 3. Canonical Normalization, Hygiene, and Eligibility Rules

### 3.1 Canonical ISO Calendar-Date Normalization & `1-Tag-to-1-Day` Assertion
1. Strip whitespace from `Date`; replace Hebrew month spellings (`ינואר`→`01`, `פברואר`→`02`, `מרץ`→`03`, `אפריל`→`04`, `אפר`→`04`, `מאי`→`05`, `יוני`→`06`, `יולי`→`07`, `אוגוסט`→`08`, `ספטמבר`→`09`, `אוקטובר`→`10`, `נובמבר`→`11`, `דצמבר`→`12`); replace `/` with `-`; parse `DD-MM-YYYY` (or `YYYY-MM-DD`) and validate via `datetime.date.fromisoformat` to canonical `YYYY-MM-DD`.
2. **Hard assertions (abort on failure):**
   - Every distinct `Tag` in the table maps to **exactly 1** canonical ISO `Date`.
   - Total distinct canonical ISO dates across `S19A` (and each `no_answer.py` table) equals **14**.

### 3.2 Attachment Cutoff & Field Validity
1. **Attachment cutoff (`tools/s06.py:31`):** Map every key `swYY_XXXv` in `tools/s06.py:31` `END` to `swXXXv`. Exclude any row whose `Tag` is in `END` with `TsTo >= END[Tag]` (in `S19A`, this specifically cuts `sw106a` at `TsTo < 30,625 s`).
2. **Valid fields:** Require finite `TsTo >= 0`, finite `Duration > 0`, integer-valued `nClicks >= 2`, non-empty `Bout`, and `Focal` equal to `1.0` (`focal`) or `0.0` (`partner`). Define `onset = TsTo` and `offset = TsTo + Duration`.

### 3.3 Two-Tag Deduplication (`tools/coda-pairs.csv`) & Single-Tag Duplicate Check
1. **Dual-tag pairs (`tools/coda-pairs.csv`, `table == "S19A"`):**
   - For each pair `(line, other_line)`, `behind = int(click_twice)` if `click_twice` is non-empty else `max(line, other_line)`, and `stays = line + other_line - behind` (matching `tools/coda_pairs.py:behind`).
   - Identify **dual-focal pairs**: pairs where **both** `stays` and `behind` have `Focal == 1.0` in raw `S19A` (`51` pairs).
   - **Primary deduplication (`KEEP_ONE_DUAL_FOCAL`):** Drop the `behind` row of each dual-focal pair (matched in `S19A` by CSV line number and in `tools/no_answer.py` worlds by the immutable focal row key `(Tag, TsTo_raw, nClicks, codaNUM2018)` since `no_answer.py` never moves `Focal == 1` rows). Keep `Focal == 0` partner rows on each tag's own acoustic record per `tools/coda-pairs.md` (*"Where you ask what one tag heard in the last minute, keep both rows: each belongs to the record of its own tag"*).
   - **Pre-registered dedup sensitivities:**
     - `S_DROP_BOTH_DUAL_FOCAL`: Drop **both** rows (`stays` and `behind`) of all `51` dual-focal pairs.
     - `S_DROP_ALL_SECOND_TAG`: Drop **all** `tools/coda_pairs.py:second("S19A")` rows (`454` rows across all roles).
     - `S_ONE_TAG_PER_DATE`: Retain strictly one `Tag` per canonical date (the tag with the largest valid row count on that date, tie-broken lexicographically).
     - `S_NO_SW133B`: Exclude `sw133b`.
2. **Single-tag duplicate check:** Within each `(Date, Tag)`, sort surviving rows by `(TsTo, line_num)`. Flag and remove any subsequent row `j` matching an earlier row `i` in the same `(Date, Tag)` with `|TsTo_j - TsTo_i| <= 0.002 s`, `nClicks_j == nClicks_i`, and same `Focal` status (keep earlier row, drop later row; report exact count removed and also report any cross-role `<= 0.002 s` coincidences).

### 3.4 Prospective Transition Construction (`(prev, partner, next)`)
1. Within each `(Date, Tag, Bout)`, sort surviving rows ascending by `(TsTo, line_num)`.
2. Let `F_0, F_1, ..., F_{K-1}` be the chronological sequence of focal (`Focal == 1`) codas in that `(Date, Tag, Bout)`.
3. For each consecutive focal pair `(prev, next) = (F_k, F_{k+1})`:
   - Require `0.0 < onset_next - offset_prev <= 20.0` s (`MAX_GAP_S = 20.0`).
   - Collect all surviving non-focal (`Focal == 0`) codas `P` in the same `(Date, Tag, Bout)` satisfying **strict prospective eligibility**:
     `onset_P > offset_prev` AND `offset_P < onset_next`
     (ensuring `P` has completely finished, so its full click count `n_partner` is defined before `next` starts).
   - If `0` partner codas satisfy this condition, the focal pair is ineligible (abstain, report count).
   - **Primary partner selection (`LATEST_ELIGIBLE_PARTNER`):** If `>= 1` partner codas qualify, select the **latest** completed eligible partner coda (maximum `offset_P`, tie-broken by maximum `onset_P`, then maximum `line_num`).
   - **Pre-registered partner-selection sensitivities:** Also report `S_FIRST_PARTNER` (earliest eligible partner) and `S_SINGLE_PARTNER` (only pairs with `count == 1` eligible partner).

---

## 4. Statistical Model, Inference, and `tools/no_answer.py` Calibration

### 4.1 Mean-Reversion-Controlled `(Date, Tag)` Fixed-Effects OLS
For each `(Date, Tag)` session `s`:
- Compute `mean_session_s(n_focal)` = arithmetic mean of `nClicks` over all surviving `Focal == 1` codas in session `s`.
- Exclude `(Date, Tag)` sessions with `< 2` qualifying transitions (`MIN_SESSION_TRANSITIONS = 2`, since fixed-effect demeaning leaves zero degrees of freedom for singletons).
- For each qualifying transition `i` in session `s`:
  - `y_i = Delta_n_focal_i = n_next_i - n_prev_i`
  - `x1_i = Delta_n_partner_i = n_partner_i - n_prev_i`
  - `x2_i = n_prev_i - mean_session_s(n_focal)`
- Demean within each `(Date, Tag)` session `s`:
  `dy_i = y_i - mean_s(y)`, `dx1_i = x1_i - mean_s(x1)`, `dx2_i = x2_i - mean_s(x2)`.
- Solve the `2 x 2` normal equations analytically via Frisch-Waugh-Lovell:
  `S11 = sum(dx1_i^2)`, `S22 = sum(dx2_i^2)`, `S12 = sum(dx1_i * dx2_i)`, `S1y = sum(dx1_i * dy_i)`, `S2y = sum(dx2_i * dy_i)`, `det = S11 * S22 - S12^2`.
  If `det <= 1e-12`, abstain (`beta_conv = 0.0`, `beta_rev = 0.0`, mark degenerate). Otherwise:
  `beta_conv = (S22 * S1y - S12 * S2y) / det`, `beta_rev = (S11 * S2y - S12 * S1y) / det`.

### 4.2 Uncertainty, Within-Date Permutation, and LODO
1. **Date-Cluster Refit Bootstrap 95% CI (`B = 1000`, `random.Random(20261229)`):**
   Let `D` be the sorted list of canonical dates with `>= 1` qualifying `(Date, Tag)` session (`n_s >= 2`). On each draw `b = 1..1000`, sample `|D|` dates with replacement from `D`, keeping each sampled draw's `(draw_pos, Date, Tag)` as its own fixed-effect group, and **refit `beta_conv^{(b)}` and `beta_rev^{(b)}` from scratch** by FE-OLS. Compute 2.5th and 97.5th percentiles via linear interpolation (`idx = p * (B - 1)`).
2. **Within-Session Partner Permutation `p`-value (`R = 1000`, `random.Random(20261230)`):**
   On each draw `r = 1..1000`, independently permute `n_partner` across qualifying transitions **within each `(Date, Tag)` session** (preserving each session's `n_prev`, `n_next`, `n_prev - mean_session`, and marginal `n_partner` distribution), recompute `x1_i^{(r)} = n_partner_i^{(r)} - n_prev_i`, and refit `beta_conv^{(r)}` by FE-OLS. Compute:
   - One-sided convergence `p_perm_one = (1 + count(beta_conv^{(r)} >= beta_conv_obs)) / (R + 1)`
   - Two-sided `p_perm_two = (1 + count(|beta_conv^{(r)}| >= |beta_conv_obs|)) / (R + 1)`.
3. **Leave-One-Date-Out (LODO) Evaluation (`M0` reversion-only vs `M1` reversion + convergence):**
   For each canonical date `d` in `D`:
   - Fit `M0` (`beta_rev_only_{-d} = sum(dx2 * dy) / sum(dx2^2)`) and `M1` (`(beta_conv_{-d}, beta_rev_{-d})`) on all qualifying transitions with `date != d`.
   - Evaluate within-session demeaned residual MSE and MAE on held-out date `d`:
     `MSE_0(d) = mean((dy_i - beta_rev_only_{-d} * dx2_i)^2)`, `MSE_1(d) = mean((dy_i - beta_conv_{-d} * dx1_i - beta_rev_{-d} * dx2_i)^2)`, `Delta_MSE(d) = MSE_0(d) - MSE_1(d)` (positive = `M1` improves out-of-sample).
   - Report equal-date mean `MSE_0`, `MSE_1`, `Delta_MSE`, `dates_won`, and LODO `Delta_MAE`.

### 4.3 Pre-Calibration on 40 `tools/no_answer.py` Null Worlds
Generate `40` null-world tables into `/tmp/pcc_null_worlds` (outside the repository) using `tools/no_answer.py`:
- `20` `--world turned` (`turned01` .. `turned20`, `--first 1 --tables 20`)
- `20` `--world family` (`family01` .. `family20`, `--first 1 --tables 20`)

Run the **identical** canonical date normalization (`1-tag-to-1-day`, `14` days assertion), `sw106a < 30,625 s` cutoff, dual-focal dedup, single-tag duplicate check, prospective eligibility, FE-OLS, `B = 1000` date-cluster refit bootstrap, `R = 1000` within-session permutation, and LODO pipeline on every one of the `40` worlds **before** evaluating real `S19A` outcomes. Summarize across the `20` worlds of each type using `statistics.median` (exact even-length median) and count false alarms (`FA`) where a null world satisfies the primary pass rule (`beta_conv > 0`, date-cluster refit 95% CI lower bound `> 0`, `p_perm_one < 0.025`, and `Delta_MSE > 0`). Also report nominal `p_perm_one < 0.05` and `p_perm_two < 0.05` rates.

- **Calibration Gate:** Require `FA <= 2 / 20` in `--world turned` AND `FA <= 2 / 20` in `--world family`.

---

## 5. Pre-Registered Verdict Rule

1. **Calibration Check:** Both null-world families must pass `FA <= 2 / 20`. If either exceeds `2 / 20`, the pipeline cannot separate convergence from `no_answer` null structure -> verdict `NULL_OR_NO_ANSWER_ARTIFACT`.
2. **Primary Real-Data Gate:** Verdict is **`SUPPORTED_CONVERGENCE`** if and only if ALL of the following hold on primary `S19A`:
   - Calibration gate passes (`<= 2/20` FA in both `turned` and `family`);
   - `beta_conv > 0` and its 95% date-cluster refit bootstrap CI lower bound `> 0`;
   - Within-session partner permutation `p_perm_one < 0.025`;
   - LODO equal-date `Delta_MSE > 0`;
   - Both `S_DROP_BOTH_DUAL_FOCAL` (all `51` dual-focal pairs removed) and `S_DROP_ALL_SECOND_TAG` sensitivities retain `beta_conv > 0` and `p_perm_one < 0.05`.
3. Otherwise, verdict is **`NULL_OR_NO_ANSWER_ARTIFACT`**.
