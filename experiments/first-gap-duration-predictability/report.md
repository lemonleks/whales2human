# Opening-Gap Predictability of Remaining Coda Duration Across Five Catalogues: Full Report

- **Pre-registered verdict:** **`STRONG_CROSS_OCEAN`** (summary page: [theories/current/first-gap-duration-predictability.md](../../theories/current/first-gap-duration-predictability.md))
- **Frozen plan:** [`plan.md`](plan.md) (commit [`9461d8299e`](https://github.com/DenisSergeevitch/whales2human/commit/9461d8299e))
- **Code & artifacts:** [`score.py`](score.py) · [`check.py`](check.py) · [`render_docs.py`](render_docs.py) · [`results.json`](results.json) · [`inputs.sha256`](inputs.sha256)
- **Scope & claims:** Exploratory cross-ocean reanalysis of five familiar public sperm whale coda catalogues (`S02`, `S782M`, `S01`, `S03`, plus overlapping `S19A` focal validation). Makes **zero** listener, semantic, or translation claims and leaves the `README.md` discovery table and `assets/progress.json` unchanged.

## Correction in review: repeated Mediterranean codas

[T-3340](../../experiments/mediterranean-repeats/README.md) lists 33 codas that stand twice in `S782M`. The frozen filter removed exact duplicates only, so 11 `BAL` and 1 `HEL` of the listed second copies stayed in. All numbers on this page leave out every listed second copy. This change was made in review, after the outcomes were seen. The frozen run is kept here for comparison and in full in `results.json`.

| | Corrected (leads) | Frozen plan |
| --- | ---: | ---: |
| Codas in 12 cohorts | 31,905 | 31,917 |
| `S782M` codas | 4,439 | 4,451 |
| Pooled `r` with click count [95% CI] | `+0.65255` `[+0.53028, +0.74823]` | `+0.65254` `[+0.53027, +0.74822]` |
| Pooled `r` without click count [95% CI] | `+0.36479` `[+0.16970, +0.53236]` | `+0.36478` `[+0.16967, +0.53237]` |
| Median held-date `R^2`, with click count | `+0.30791` | `+0.30791` |
| Median held-date `R^2`, without click count | `+0.12564` | `+0.12564` |
| Gate 1 | PASS | PASS |
| Gate 2 | PASS | PASS |
| Gate 3 | PASS | PASS |
| Gate 4 | PASS | PASS |
| Verdict | `STRONG_CROSS_OCEAN` | `STRONG_CROSS_OCEAN` |

---

## 1. Decision Gates & Executive Summary

Across **12 non-overlapping cohorts** (`N = 31,905` codas with `4 <= nClicks <= 10` across `S02`, `S782M`, `S01`, and `S03`), the opening gap `x = ln(ICI_1)` positively predicts remaining coda duration `y = ln(Duration - ICI_1)` within `(Date, nClicks)` in **all 12/12 cohorts** (all permutation `p_perm = 0.0005` over `1,999` within-stratum shuffles):

- **Primary 12-cohort RE meta-analysis (`(Date, nClicks)`):** `r_RE = +0.6526` (95% CI `[+0.5303, +0.7482]`, `p_RE = 6.60e-16`, `k = 12`, `I^2 = 95.8%`), Cochran's `Q = 262.61` (`df = 11`, `tau^2 = 0.1047`), fixed-effect `r_FE = +0.5941`.
- **Out-of-date generalization (`R^2_LODO`):** Positive in **12/12 cohorts** across all four catalogues (`S01, S02, S03, S782M`), median `R^2_LODO = +0.3079` (mean `+0.4217`, range `+0.0493` to `+0.8049`).
- **Without the click count as a predictor:** Within-`Date` pooling attenuates to `r_RE = +0.3648` (95% CI `[+0.1697, +0.5324]`, `p_RE = 3.83e-04`, `k = 12`, `I^2 = 97.4%`), with positive `R^2_LODO,uncond` in **9/12 cohorts** (median `+0.1256`, range `-0.0068` to `+0.6400`). This attenuation occurs because `ln(ICI_1)` correlates negatively with `ln(nClicks - 1)` within `Date` in **11/12 cohorts** (long opening gaps tend to precede codas with fewer clicks).
- **Within-type `(Date, CodaType)` conditioning (11 typed cohorts):** `r_RE = +0.5886` (95% CI `[+0.4436, +0.7037]`, `p_RE = 2.79e-11`, `k = 11`, `I^2 = 96.9%`), ruling out between-type clustering as the sole driver.
- **`S02` era & fine-grid guards (`year >= 1994`, `n = 11,688` across `6` retained clans):** `r_RE = +0.4750` (95% CI `[+0.3809, +0.5593]`, `p_RE = 1.65e-18`, `k = 6`, `I^2 = 71.8%`) (`S02_FINE_GRID` retains the identical `11,688` rows because zero post-1993 `(Date, Clan)` cells hit the `>= 50%` 10-ms quantization threshold).
- **`S19A_FOCAL` Dominica DTAG validation (Assayag et al., 2026):** `r = +0.9529` (`95% CI [+0.9310, +0.9758]`, `p_perm = 0.0005`, `R^2_LODO = +0.8811`, `N = 1,200` across `13` retained dates of 14 canonical ISO dates); dual-focal drop-both `r = +0.9507` (`95% CI [+0.9266, +0.9742]`, `R^2_LODO = +0.8750`, `N = 1,149`).
- **Click-count decay (`r(n)` vs `n`):** Across the 12 cohorts, RE meta-analysis finds **no uniform negative decay** (`Delta_z(6+-4) = -0.0444` (95% CI `[-0.2141, +0.1252]`, `p_RE = 0.6077`, `k = 12`, `I^2 = 60.1%`); `gamma_WLS = -0.1074` (95% CI `[-0.2420, +0.0271]`, `p_RE = 0.1176`, `k = 12`, `I^2 = 63.4%`)).

| Pre-Registered Gate | Requirement | Observed Result | Status |
| :--- | :--- | :--- | :---: |
| Gate 1: RE pooled strength | abs(`r_RE`) >= 0.15, 95% CI excludes 0, `p_RE < 0.001` | `r_RE = +0.6526` `[+0.5303, +0.7482]`, `p_RE = 6.60e-16` | PASS |
| Gate 2: Cross-ocean LODO breadth | >= 10/12 same sign, >= 9/12 `R^2_LODO > 0`, median >= 0.02, all 4 catalogues | 12/12 positive, 12/12 `R^2_LODO > 0`, median `+0.3079`, catalogues `S01, S02, S03, S782M` | PASS |
| Gate 3: `S02` timing/era & within-type guards | `S02_POST1993`, `S02_FINE_GRID`, and 11-cohort `(Date, CodaType)` RE CIs exclude 0 in same direction | `S02_POST1993` `+0.4750` `[+0.3809, +0.5593]`, `S02_FINE_GRID` `+0.4750` `[+0.3809, +0.5593]`, within-type `+0.5886` `[+0.4436, +0.7037]` | PASS |
| Gate 4: `S19A_FOCAL` validation | `S19A_FOCAL` keep-one & drop-both dual-focal same sign, 95% CI excludes 0, `R^2_LODO > 0` | keep-one `r = +0.9529` `[+0.9310, +0.9758]` `R^2 = +0.8811`; drop-both `r = +0.9507` `[+0.9266, +0.9742]` `R^2 = +0.8750` | PASS |

---

## 2. Pinned Inputs, Hygiene, and Deduplication

All five CSV files are verified via SHA-256 against [`inputs.sha256`](inputs.sha256) prior to parsing (raw CSVs are never redistributed):

| Source ID | Credit | Pinned SHA-256 | Raw Rows | Kept Rows (`4 <= n <= 10`) | Key Exclusions |
| :--- | :--- | :--- | ---: | ---: | :--- |
| [S02](../../SOURCES.md#s02-pacific-codas) | Hersh et al. (2022) & Pacific teams | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 24,237 | 18,806 | `drop_clan=682`, `drop_date=36`, `drop_nclicks=4,566`, `drop_ici=47`, `drop_exact_dup=100` |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | Hersh et al. (2026) & Med teams | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 5,291 | 4,439 | `drop_contam=412`, `drop_nclicks=412`, `drop_ici=1`, `drop_t3340_second=27`, `drop_exact_dup=0` |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | Sharma et al. (2024) & CETI / DSWP | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 8,719 | 8,129 | `drop_coda_pairs=445`, `drop_nclicks=116`, `drop_ici=29` |
| [S03](../../SOURCES.md#s03-galapagos-codas) | Beguš (2026) | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | 687 | 531 | `drop_nclicks=150`, `drop_ici=6` |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | Assayag et al. (2026) & DSWP | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | 3,933 | 1,200 | `drop_nonfocal=2,510`, `drop_sw106a_tag_off=25`, `drop_nclicks=66`, `drop_ici=11`, `drop_coda_pairs_second=121` |

### `S19A` (Assayag et al., 2026) Normalization & Deduplication Details

- **14 canonical ISO dates:** Hebrew month strings and mixed `DD/MM/YYYY` / `DD-MM-YYYY` dates in `dswp-2014-2016-retagged-maor-2025.csv` normalize cleanly to **14 canonical ISO dates** (`2014-04-16` through `2016-05-13`). After filtering to `Focal == 1` and `4 <= nClicks <= 10`, **13 of 14** canonical ISO dates retain valid codas (all `Focal == 1` rows on `2016-04-24` / `sw115b` fall outside `4 <= nClicks <= 10`).
- **`sw106a < 30,625 s` tag-off cutoff:** Following [`tools/s06.py`](../../tools/s06.py#L31), rows on tag `sw106a` with `TsTo >= 30,625.0 s` are excluded (`25` rows dropped).
- **`tools/coda-pairs.csv` deduplication:** Primary `S19A_FOCAL` drops `second("S19A")` (`121` rows) via [`tools/coda-pairs.md`](../../tools/coda-pairs.md). Sensitivity `S19A_FOCAL_DROP_BOTH_DUAL` additionally excludes `51` rows belonging to dual-focal pairs (`N = 1,149`), and `S19A_FOCAL_DROP_ALL_PAIRED` excludes `199` rows appearing in any `S19A` pair (`N = 1,001`).

---

## 3. Primary, Without Click Count, and Within-Type Results Across 12 Cohorts

| Cohort | Rows | Dates | Primary `r` (95% CI) | Slope `beta` | `p_perm` | `R^2_LODO` (pos/total dates) | `R^2_LODO,within` | Uncond `r` | `R^2_LODO,uncond` | `r(x, ln(n-1))` | Within-Type `r` (95% CI) |
| :--- | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| `S02_FP` (Pacific `FP`) | 2,182 | 27 | +0.3302 `[+0.2025, +0.4766]` | +0.1852 | 0.0005 | +0.0493 (18/27) | +0.0963 | +0.1174 | +0.0049 | -0.1919 | +0.4206 `[+0.3225, +0.5243]` |
| `S02_PALI` (Pacific `PALI`) | 1,946 | 15 | +0.6049 `[+0.5095, +0.7012]` | +0.3572 | 0.0005 | +0.3097 (14/15) | +0.3552 | -0.0556 | -0.0008 | -0.7595 | +0.5138 `[+0.4345, +0.5960]` |
| `S02_PO` (Pacific `PO`) | 1,973 | 15 | +0.4860 `[+0.4203, +0.6004]` | +0.4840 | 0.0005 | +0.2624 (14/15) | +0.2266 | +0.2895 | +0.1162 | -0.3506 | +0.5612 `[+0.5158, +0.6274]` |
| `S02_REG` (Pacific `REG`) | 8,037 | 50 | +0.8107 `[+0.7255, +0.9082]` | +0.7153 | 0.0005 | +0.6950 (49/50) | +0.6494 | +0.4761 | +0.4083 | -0.0572 | +0.8094 `[+0.7301, +0.8970]` |
| `S02_RI` (Pacific `RI`) | 1,484 | 19 | +0.4031 `[+0.2073, +0.5620]` | +0.3041 | 0.0005 | +0.3061 (16/19) | +0.1439 | +0.2302 | +0.1351 | -0.2430 | +0.2337 `[+0.1555, +0.3224]` |
| `S02_SH` (Pacific `SH`) | 2,449 | 51 | +0.4668 `[+0.4137, +0.5247]` | +0.3905 | 0.0005 | +0.1671 (41/51) | +0.2129 | +0.0808 | -0.0068 | -0.4151 | +0.4346 `[+0.3596, +0.5171]` |
| `S02_SI` (Pacific `SI`) | 735 | 16 | +0.4531 `[+0.3738, +0.5308]` | +0.1875 | 0.0005 | +0.1923 (13/16) | +0.1945 | +0.0179 | -0.0045 | -0.3637 | +0.4558 `[+0.3553, +0.5807]` |
| `S782M_BAL` (Mediterranean `BAL`) | 2,245 | 71 | +0.7947 `[+0.7537, +0.8365]` | +0.6303 | 0.0005 | +0.6906 (67/71) | +0.6167 | +0.7432 | +0.6397 | -0.3720 | +0.6229 `[+0.5264, +0.7044]` |
| `S782M_HEL` (Mediterranean `HEL`) | 2,194 | 41 | +0.7007 `[+0.6379, +0.7522]` | +0.3722 | 0.0005 | +0.5929 (40/41) | +0.4886 | +0.5751 | +0.3585 | +0.1550 | +0.3991 `[+0.3089, +0.4900]` |
| `S01_EC1` (Dominica `EC1`) | 7,191 | 91 | +0.8800 `[+0.8311, +0.9141]` | +0.6181 | 0.0005 | +0.7814 (84/91) | +0.7721 | +0.7476 | +0.6400 | -0.3604 | +0.7897 `[+0.7232, +0.8292]` |
| `S01_EC2` (Dominica `EC2`) | 938 | 6 | +0.9105 `[+0.8811, +0.9417]` | +0.7153 | 0.0005 | +0.8049 (6/6) | +0.8116 | +0.6087 | +0.3589 | -0.3365 | +0.8592 `[+0.8402, +0.8881]` |
| `S03_GAL2023` (Galápagos 2023) | 531 | 23 | +0.4243 `[+0.2511, +0.5498]` | +0.2692 | 0.0005 | +0.2093 (18/23) | +0.1508 | +0.0903 | +0.0199 | -0.4162 | n/a (untyped) |

### DerSimonian–Laird Random-Effects Meta-Analysis (12 Non-Overlapping Cohorts)

| Estimand | Cohorts `k` | `r_RE` or `theta_RE` | 95% RE CI | `r_FE` or `theta_FE` | `z` | `p_RE` | `Q` (`df`) | `I^2` | `tau^2` |
| :--- | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| Primary `r(ln ICI_1, ln Dur_rem)` within `(Date, nClicks)` | 12 | +0.6526 | `[+0.5303, +0.7482]` | +0.5941 | 8.08 | `6.60e-16` | 262.61 (11) | 95.8% | 0.1047 |
| Without click count, `r(ln ICI_1, ln Dur_rem)` within `Date` | 12 | +0.3648 | `[+0.1697, +0.5324]` | +0.3526 | 3.55 | `3.83e-04` | 428.60 (11) | 97.4% | 0.1343 |
| Within-type `r(ln ICI_1, ln Dur_rem)` within `(Date, CodaType)` | 11 | +0.5886 | `[+0.4436, +0.7037]` | +0.5527 | 6.66 | `2.79e-11` | 327.52 (10) | 96.9% | 0.1086 |
| Decay contrast `Delta_z = z(n>=6) - z(n=4)` | 12 | -0.0444 | `[-0.2141, +0.1252]` | -0.0423 | -0.51 | `0.6077` | 27.58 (11) | 60.1% | 0.0489 |
| Decay slope `gamma_WLS` of `r(n)` on `ln(n - 1)` | 12 | -0.1074 | `[-0.2420, +0.0271]` | -0.0298 | -1.56 | `0.1176` | 30.08 (11) | 63.4% | 0.0310 |

---

## 4. Sensitivity Analyses & `S19A_FOCAL` Validation

### 4.1 `S02` Post-1993 (`S02_POST1993`) and Fine-Grid (`S02_FINE_GRID`) Guards

Filtering `S02` to `year >= 1994` retains `11,688` codas across `6` clans (`S02_PO` has 0 post-1993 rows). Zero post-1993 `(Date, Clan)` cells had `>= 50%` of ICIs on an exact `10 ms` grid, so `S02_FINE_GRID` is identical to `S02_POST1993`. Pooled RE correlation is `r_RE = +0.4750` (95% CI `[+0.3809, +0.5593]`, `p_RE = 1.65e-18`, `k = 6`, `I^2 = 71.8%`):

| Cohort (`S02` Post-1993 / Fine-Grid) | Rows | Dates | Primary `r` (95% CI) | Slope `beta` | `p_perm` | `R^2_LODO` |
| :--- | ---: | ---: | --- | ---: | ---: | ---: |
| `S02_FP` | 1,083 | 17 | +0.2983 `[+0.1339, +0.5200]` | +0.1667 | 0.0005 | -0.0019 |
| `S02_PALI` | 1,916 | 14 | +0.6056 `[+0.5080, +0.7037]` | +0.3572 | 0.0005 | +0.3109 |
| `S02_PO` | 0 | 0 | n/a (0 post-1993 rows) | n/a | n/a | n/a |
| `S02_REG` | 4,990 | 15 | +0.7186 `[+0.4174, +0.8502]` | +0.6489 | 0.0005 | +0.5426 |
| `S02_RI` | 1,243 | 16 | +0.2767 `[+0.0958, +0.4328]` | +0.2016 | 0.0005 | +0.2419 |
| `S02_SH` | 1,868 | 34 | +0.4893 `[+0.4467, +0.5458]` | +0.4222 | 0.0005 | +0.1276 |
| `S02_SI` | 588 | 11 | +0.4902 `[+0.4104, +0.5684]` | +0.1807 | 0.0005 | +0.2016 |

### 4.2 `S782M` Full 33-Row `T-3340` Second-Mark Exclusion (`S782M_T3340`)

- **`S782M_BAL` (`N = 2,245`, `71` dates):** `r = +0.7947` (`95% CI [+0.7537, +0.8365]`, `p_perm = 0.0005`, `R^2_LODO = +0.6906`).
- **`S782M_HEL` (`N = 2,194`, `41` dates):** `r = +0.7007` (`95% CI [+0.6379, +0.7522]`, `p_perm = 0.0005`, `R^2_LODO = +0.5929`).

### 4.3 `S19A_FOCAL` Dominica DTAG Validation (Assayag et al., 2026)

| Run | Rows | Retained Dates | Primary `r` (95% CI) | Slope `beta` | `p_perm` | `R^2_LODO` (pos/total) | Uncond `r` | `R^2_LODO,uncond` | Within-Type `r` (95% CI) |
| :--- | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | --- |
| `S19A_FOCAL` (Primary (`coda-pairs.csv` keep-one)) | 1,200 | 13 | +0.9529 `[+0.9310, +0.9758]` | +0.7189 | 0.0005 | +0.8811 (13/13) | +0.8769 | +0.7583 | +0.8853 `[+0.8369, +0.9294]` |
| `S19A_FOCAL_DROP_BOTH_DUAL` (Drop both rows of dual-focal pairs) | 1,149 | 13 | +0.9507 `[+0.9266, +0.9742]` | +0.7038 | 0.0005 | +0.8750 (13/13) | +0.8715 | +0.7459 | +0.8878 `[+0.8450, +0.9324]` |
| `S19A_FOCAL_DROP_ALL_PAIRED` (Drop every row in any `S19A` pair) | 1,001 | 13 | +0.9451 `[+0.9203, +0.9693]` | +0.6783 | 0.0005 | +0.8556 (13/13) | +0.8570 | +0.7157 | +0.8981 `[+0.8598, +0.9499]` |

---

## 5. Click-Count Decay (`r(n)` vs `n`)

| Cohort | `r(n=4)` | `r(n>=6)` | `Delta_r (6+ - 4)` (95% CI) | `Delta_z` (95% CI) | Supported `n` | `gamma_WLS` (95% CI) | `gamma_OLS` |
| :--- | --- | --- | --- | --- | :--- | --- | ---: |
| `S02_FP` | +0.4267 (`n=561`) | +0.3054 (`n=1059`) | -0.1214 `[-0.4523, +0.2409]` | -0.1405 `[-0.5498, +0.2894]` | 4,5,6,7,8 | -0.1213 `[-0.6055, +0.4069]` | -0.0223 |
| `S02_PALI` | +0.7455 (`n=679`) | +0.5556 (`n=949`) | -0.1899 `[-0.3312, +0.0199]` | -0.3363 `[-0.5998, +0.0335]` | 4,5,6,7,8,9,10 | -0.2625 `[-0.4532, +0.1103]` | -0.3616 |
| `S02_PO` | +0.5254 (`n=234`) | +0.4745 (`n=1122`) | -0.0508 `[-0.2405, +0.2965]` | -0.0678 `[-0.3593, +0.3657]` | 4,5,6,7,8,9,10 | -0.1617 `[-0.3112, +0.1164]` | -0.3168 |
| `S02_REG` | +0.7200 (`n=162`) | +0.7484 (`n=3471`) | +0.0284 `[-0.2014, +0.3030]` | +0.0617 `[-0.4947, +0.7080]` | 4,5,6,7,8,9,10 | -0.1663 `[-0.5411, +0.1884]` | +0.0942 |
| `S02_RI` | +0.1924 (`n=521`) | +0.5330 (`n=667`) | +0.3406 `[+0.0966, +0.5535]` | +0.3995 `[+0.1132, +0.6554]` | 4,5,6,7,8,9,10 | +0.2759 `[-0.0697, +0.5185]` | -0.0728 |
| `S02_SH` | +0.5120 (`n=855`) | +0.4829 (`n=967`) | -0.0291 `[-0.2137, +0.1876]` | -0.0387 `[-0.2801, +0.2535]` | 4,5,6,7,8,9,10 | -0.0019 `[-0.2397, +0.2829]` | +0.0715 |
| `S02_SI` | +0.5726 (`n=275`) | +0.4964 (`n=305`) | -0.0762 `[-0.2682, +0.1842]` | -0.1069 `[-0.3772, +0.2516]` | 4,5,6,7,8,9 | -0.0377 `[-0.4591, +0.3120]` | +0.2034 |
| `S782M_BAL` | +0.8082 (`n=2066`) | +0.5870 (`n=49`) | -0.2213 `[-0.6480, +0.0737]` | -0.4489 `[-0.9533, +0.2662]` | 4,5,6 | -0.5057 `[-1.0215, +0.1214]` | -0.5167 |
| `S782M_HEL` | +0.7080 (`n=1214`) | +0.5649 (`n=528`) | -0.1431 `[-0.2910, -0.0114]` | -0.2432 `[-0.4795, -0.0198]` | 4,5,6,7,8,9 | -0.3213 `[-0.5678, -0.0816]` | -0.6638 |
| `S01_EC1` | +0.7995 (`n=748`) | +0.8862 (`n=1066`) | +0.0867 `[+0.0179, +0.2633]` | +0.3066 `[+0.0623, +0.7732]` | 4,5,6,7,8,9,10 | +0.0967 `[+0.0041, +0.2203]` | +0.1107 |
| `S01_EC2` | +0.8479 (`n=52`) | +0.9490 (`n=193`) | +0.1011 `[+0.0002, +0.4609]` | +0.5730 `[+0.0016, +1.1224]` | 4,5,6,7,8,9,10 | +0.0792 `[-0.4707, +0.1027]` | +0.0544 |
| `S03_GAL2023` | +0.6218 (`n=173`) | +0.3127 (`n=153`) | -0.3091 `[-0.5536, +0.0439]` | -0.4044 `[-0.7886, +0.0542]` | 4,5,6,7,8,9 | -0.5088 `[-0.8275, -0.1020]` | -0.4291 |

<details>
<summary>Per-click-count breakdown (all supported cohort x n cells with n_kept >= 20 and >= 3 dates)</summary>

| Cohort | `nClicks` | `n_kept` | Dates | `r` (95% CI) | `beta` | `p_perm` |
| :--- | ---: | ---: | ---: | --- | ---: | ---: |
| `S02_FP` | 4 | 561 | 23 | +0.4267 `[+0.1947, +0.6544]` | +0.2777 | 0.0005 |
| `S02_FP` | 5 | 543 | 25 | +0.2453 `[+0.1040, +0.3815]` | +0.1373 | 0.0005 |
| `S02_FP` | 6 | 801 | 24 | +0.2729 `[+0.0103, +0.5978]` | +0.1233 | 0.0005 |
| `S02_FP` | 7 | 190 | 21 | +0.4664 `[+0.3054, +0.6563]` | +0.3075 | 0.0005 |
| `S02_FP` | 8 | 45 | 12 | +0.3082 `[-0.2360, +0.7379]` | +0.1086 | 0.0590 |
| `S02_PALI` | 4 | 679 | 15 | +0.7455 `[+0.6139, +0.8371]` | +0.4752 | 0.0005 |
| `S02_PALI` | 5 | 310 | 11 | +0.5675 `[+0.2434, +0.7493]` | +0.3612 | 0.0005 |
| `S02_PALI` | 6 | 135 | 14 | +0.4419 `[+0.1056, +0.6467]` | +0.2453 | 0.0005 |
| `S02_PALI` | 7 | 377 | 14 | +0.8148 `[+0.7286, +0.8744]` | +0.4060 | 0.0005 |
| `S02_PALI` | 8 | 188 | 13 | +0.5439 `[+0.3386, +0.7498]` | +0.3002 | 0.0005 |
| `S02_PALI` | 9 | 167 | 12 | +0.2988 `[+0.0254, +0.7541]` | +0.1976 | 0.0010 |
| `S02_PALI` | 10 | 82 | 10 | +0.2412 `[-0.0746, +0.6622]` | +0.1712 | 0.0215 |
| `S02_PO` | 4 | 234 | 15 | +0.5254 `[+0.1988, +0.6815]` | +0.5804 | 0.0005 |
| `S02_PO` | 5 | 605 | 15 | +0.5268 `[+0.3782, +0.7795]` | +0.4270 | 0.0005 |
| `S02_PO` | 6 | 470 | 15 | +0.5840 `[+0.3838, +0.7004]` | +0.5933 | 0.0005 |
| `S02_PO` | 7 | 276 | 15 | +0.5154 `[+0.3846, +0.6521]` | +0.5095 | 0.0005 |
| `S02_PO` | 8 | 278 | 14 | +0.4516 `[+0.3075, +0.7499]` | +0.5951 | 0.0005 |
| `S02_PO` | 9 | 68 | 7 | +0.1769 `[+0.0546, +0.8577]` | +0.1570 | 0.2030 |
| `S02_PO` | 10 | 30 | 5 | +0.2126 `[+0.1165, +0.7039]` | +0.1580 | 0.4085 |
| `S02_REG` | 4 | 162 | 25 | +0.7200 `[+0.4909, +0.9239]` | +0.6954 | 0.0005 |
| `S02_REG` | 5 | 4,383 | 50 | +0.8919 `[+0.8059, +0.9299]` | +0.9182 | 0.0005 |
| `S02_REG` | 6 | 874 | 49 | +0.7612 `[+0.6802, +0.8722]` | +0.5607 | 0.0005 |
| `S02_REG` | 7 | 925 | 48 | +0.6792 `[+0.4424, +0.9515]` | +0.4585 | 0.0005 |
| `S02_REG` | 8 | 1,133 | 45 | +0.7679 `[+0.5204, +0.9467]` | +0.5522 | 0.0005 |
| `S02_REG` | 9 | 371 | 40 | +0.8058 `[+0.5615, +0.9604]` | +0.6316 | 0.0005 |
| `S02_REG` | 10 | 168 | 35 | +0.9619 `[+0.8927, +0.9841]` | +0.7497 | 0.0005 |
| `S02_RI` | 4 | 521 | 19 | +0.1924 `[-0.0045, +0.4434]` | +0.1197 | 0.0005 |
| `S02_RI` | 5 | 284 | 17 | +0.5476 `[+0.3836, +0.7017]` | +0.3993 | 0.0005 |
| `S02_RI` | 6 | 239 | 18 | +0.6155 `[+0.2746, +0.7895]` | +0.4620 | 0.0005 |
| `S02_RI` | 7 | 180 | 13 | +0.6220 `[+0.3647, +0.7366]` | +0.6131 | 0.0005 |
| `S02_RI` | 8 | 136 | 13 | +0.5174 `[-0.0785, +0.7813]` | +0.4901 | 0.0005 |
| `S02_RI` | 9 | 86 | 8 | +0.1436 `[-0.0077, +0.3324]` | +0.2145 | 0.1745 |
| `S02_RI` | 10 | 26 | 5 | +0.2480 `[-0.2363, +0.3303]` | +0.3027 | 0.5700 |
| `S02_SH` | 4 | 855 | 48 | +0.5120 `[+0.3706, +0.6074]` | +0.5564 | 0.0005 |
| `S02_SH` | 5 | 573 | 42 | +0.3996 `[+0.2490, +0.5234]` | +0.2693 | 0.0005 |
| `S02_SH` | 6 | 343 | 39 | +0.4942 `[+0.3394, +0.6457]` | +0.3550 | 0.0005 |
| `S02_SH` | 7 | 287 | 38 | +0.3474 `[+0.1461, +0.5682]` | +0.2744 | 0.0005 |
| `S02_SH` | 8 | 151 | 23 | +0.5764 `[+0.4391, +0.6912]` | +0.3738 | 0.0005 |
| `S02_SH` | 9 | 121 | 19 | +0.6333 `[+0.4091, +0.8214]` | +0.4184 | 0.0005 |
| `S02_SH` | 10 | 65 | 15 | +0.4671 `[+0.3137, +0.6926]` | +0.2684 | 0.0005 |
| `S02_SI` | 4 | 275 | 14 | +0.5726 `[+0.3758, +0.6722]` | +0.5317 | 0.0005 |
| `S02_SI` | 5 | 134 | 13 | +0.3948 `[+0.1759, +0.5281]` | +0.1461 | 0.0005 |
| `S02_SI` | 6 | 192 | 15 | +0.3328 `[+0.1544, +0.5126]` | +0.0725 | 0.0005 |
| `S02_SI` | 7 | 45 | 10 | +0.8622 `[+0.7734, +0.9315]` | +0.5061 | 0.0005 |
| `S02_SI` | 8 | 30 | 9 | +0.6032 `[-0.1134, +0.8962]` | +0.2433 | 0.0080 |
| `S02_SI` | 9 | 23 | 7 | +0.6400 `[-0.5273, +0.9970]` | +0.1791 | 0.3330 |
| `S782M_BAL` | 4 | 2,066 | 68 | +0.8082 `[+0.7733, +0.8397]` | +0.6426 | 0.0005 |
| `S782M_BAL` | 5 | 100 | 12 | +0.6677 `[+0.4541, +0.9028]` | +0.5383 | 0.0005 |
| `S782M_BAL` | 6 | 43 | 7 | +0.5436 `[+0.1443, +0.8605]` | +0.3581 | 0.0110 |
| `S782M_HEL` | 4 | 1,214 | 41 | +0.7080 `[+0.6244, +0.7764]` | +0.4234 | 0.0005 |
| `S782M_HEL` | 5 | 422 | 38 | +0.8294 `[+0.7775, +0.8763]` | +0.4104 | 0.0005 |
| `S782M_HEL` | 6 | 220 | 33 | +0.6734 `[+0.5634, +0.7701]` | +0.2475 | 0.0005 |
| `S782M_HEL` | 7 | 157 | 25 | +0.4940 `[+0.2586, +0.6200]` | +0.1390 | 0.0005 |
| `S782M_HEL` | 8 | 110 | 25 | +0.3091 `[+0.1134, +0.5346]` | +0.0915 | 0.0020 |
| `S782M_HEL` | 9 | 29 | 10 | +0.0883 `[-0.3649, +0.6057]` | +0.0290 | 0.7385 |
| `S01_EC1` | 4 | 748 | 44 | +0.7995 `[+0.6407, +0.8497]` | +0.5336 | 0.0005 |
| `S01_EC1` | 5 | 5,292 | 86 | +0.8873 `[+0.8335, +0.9307]` | +0.6492 | 0.0005 |
| `S01_EC1` | 6 | 312 | 41 | +0.8295 `[+0.7135, +0.8920]` | +0.5065 | 0.0005 |
| `S01_EC1` | 7 | 327 | 34 | +0.9078 `[+0.8756, +0.9492]` | +0.4883 | 0.0005 |
| `S01_EC1` | 8 | 222 | 35 | +0.9046 `[+0.8472, +0.9502]` | +0.5419 | 0.0005 |
| `S01_EC1` | 9 | 152 | 34 | +0.9373 `[+0.8844, +0.9633]` | +0.5175 | 0.0005 |
| `S01_EC1` | 10 | 53 | 18 | +0.9241 `[+0.6586, +0.9652]` | +0.6484 | 0.0005 |
| `S01_EC2` | 4 | 52 | 5 | +0.8479 `[+0.4870, +0.9379]` | +0.6360 | 0.0005 |
| `S01_EC2` | 5 | 691 | 6 | +0.8917 `[+0.8473, +0.9426]` | +0.7757 | 0.0005 |
| `S01_EC2` | 6 | 75 | 6 | +0.9821 `[+0.9513, +0.9908]` | +0.7330 | 0.0005 |
| `S01_EC2` | 7 | 44 | 5 | +0.9506 `[+0.9063, +0.9882]` | +0.6069 | 0.0005 |
| `S01_EC2` | 8 | 26 | 6 | +0.7994 `[+0.6772, +0.9007]` | +0.8762 | 0.0005 |
| `S01_EC2` | 9 | 27 | 6 | +0.9685 `[+0.9012, +0.9951]` | +1.0049 | 0.0005 |
| `S01_EC2` | 10 | 21 | 5 | +0.9405 `[-0.4447, +0.9570]` | +0.5299 | 0.0840 |
| `S03_GAL2023` | 4 | 173 | 21 | +0.6218 `[+0.3124, +0.8054]` | +0.3873 | 0.0005 |
| `S03_GAL2023` | 5 | 175 | 22 | +0.2971 `[+0.0919, +0.4238]` | +0.1946 | 0.0060 |
| `S03_GAL2023` | 6 | 69 | 15 | +0.4428 `[+0.1667, +0.6524]` | +0.2767 | 0.0050 |
| `S03_GAL2023` | 7 | 41 | 10 | +0.1289 `[-0.0469, +0.4599]` | +0.0671 | 0.1570 |
| `S03_GAL2023` | 8 | 21 | 6 | -0.2379 `[-0.6401, -0.1265]` | -0.1405 | 0.1785 |
| `S03_GAL2023` | 9 | 22 | 7 | +0.4849 `[-0.0898, +0.9472]` | +0.3983 | 0.4650 |

</details>

---

## 6. Competing Explanations, Limits, and Reproducibility

1. **Coda-type mixture artifact:** Conditioned on `(Date, CodaType)` across all 11 typed cohorts, the pooled correlation drops modestly from `r_RE = +0.6526` to `r_RE = +0.5886` (`p_RE = 2.79e-11`), with `11/11` cohorts positive and `S19A_FOCAL` retaining `r = +0.8853`. Between-type mixing contributes part of the raw signal in some clans (e.g., `S782M_HEL`, `S02_RI`) but cannot explain the within-type tempo coupling.
2. **Selected sample:** The scored set holds completed codas of 4 to 10 clicks, chosen afterwards with every gap and the final duration. All scores describe prediction inside that selected sample, also for the model that does not use the click count. The main model also uses the final click count. Without it, the within-`Date` correlation falls to `r_RE = +0.3648` and median `R^2_LODO,uncond = +0.1256` (`9/12` cohorts positive) because `ln(ICI_1)` correlates negatively with `ln(nClicks - 1)` in `11/12` cohorts.
3. **Biological / annotation scope:** `r(ln ICI_1, ln Dur_rem)` measures within-coda tempo coherence from the whale's own opening interval. It provides **no** evidence of listener perception, semantic content, or cross-whale causality, and reuses familiar public catalogues.

### Reproducibility Commands

```bash
python3 -I experiments/first-gap-duration-predictability/score.py --self-test
python3 -I experiments/first-gap-duration-predictability/score.py --data-dir "$WHALES_DATA_DIR"
python3 -I experiments/first-gap-duration-predictability/check.py --self-test
python3 -I experiments/first-gap-duration-predictability/check.py --data-dir "$WHALES_DATA_DIR"
python3 -I experiments/first-gap-duration-predictability/render_docs.py --check
```
