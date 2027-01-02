# Opening-gap predictability of remaining coda duration across five catalogues

Verdict: **`STRONG_CROSS_OCEAN`** (all 4 pre-registered decision gates met across 12 non-overlapping cohorts in `S02`, `S782M`, `S01`, and `S03`, plus `S19A_FOCAL` validation). This is an exploratory cross-ocean reanalysis of five familiar public catalogues measuring within-coda tempo coupling (`ICI_1` vs remaining duration `Dur_rem = Duration - ICI_1`). It makes **zero** listener, semantic, or translation claims and does not alter any discovery-table row or progress bar.

@lebedevilya with Antigravity · 2026-12-29 · [plan](../../experiments/first-gap-duration-predictability/plan.md) (frozen in [`9461d8299e`](https://github.com/DenisSergeevitch/whales2human/commit/9461d8299e)) · [report](../../experiments/first-gap-duration-predictability/report.md) · [scorer](../../experiments/first-gap-duration-predictability/score.py) · [check](../../experiments/first-gap-duration-predictability/check.py) · [results](../../experiments/first-gap-duration-predictability/results.json) · [inputs.sha256](../../experiments/first-gap-duration-predictability/inputs.sha256) · [replay](../../experiments/README.md#opening-gap-predictability-of-remaining-coda-duration)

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

## Scientific question & estimands

For sperm whale codas with `4 <= nClicks <= 10` (`m = nClicks - 1` intervals `ICI_1 .. ICI_m`), we pair two log-duration variables built from distinct intervals:

- Opening gap: `x = ln(ICI_1)`
- Remaining coda duration: `y = ln(Dur_rem) = ln(Duration - ICI_1) = ln(sum(ICI_2 .. ICI_m))`

The two intervals do not overlap, but they share one click. `ICI_1` ends at click two and the remainder starts there. An error in that timestamp moves the two in opposite directions.

The scored set holds completed codas of 4 to 10 clicks, chosen afterwards with every gap and the final duration. All scores describe prediction inside that selected sample, also for the model that does not use the click count.

We test (1) retrospective length-conditioned predictability within `(Date, nClicks)` and leave-one-date-out `R^2_LODO` across 12 non-overlapping cohorts, (2) the same within `Date` without the click count as a predictor, (3) robustness to `S02` timing-grid/era guards (`S02_POST1993`, `S02_FINE_GRID`), within-type conditioning `(Date, CodaType)`, `S782M` `T-3340` repeat removal, and `S19A_FOCAL` validation (Assayag et al., 2026), and (4) click-count decay `r(n)` across `n = 4..10`.

## Cross-ocean summary (12 non-overlapping cohorts)

Across `N = 31,905` codas in 12 non-overlapping cohorts, primary `(Date, nClicks)` partial correlation is positive in **12/12 cohorts** (all `p_perm = 0.0005`), with DerSimonian–Laird RE `r_RE = +0.6526` (95% CI `[+0.5303, +0.7482]`, `p_RE = 6.60e-16`, `k = 12`, `I^2 = 95.8%`) and positive `R^2_LODO` in **12/12 cohorts** across all four catalogues (`S01, S02, S03, S782M`, median `+0.3079`, range `+0.0493` to `+0.8049`):

| Cohort | Rows | Dates | Primary `r` (95% CI) | `p_perm` | `R^2_LODO` | Uncond `r` | `R^2_LODO,uncond` | `r(x, ln(n-1))` | Within-Type `r` (95% CI) |
| :--- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `S02_FP` (Pacific `FP`) | 2,182 | 27 | +0.3302 `[+0.2025, +0.4766]` | 0.0005 | +0.0493 | +0.1174 | +0.0049 | -0.1919 | +0.4206 `[+0.3225, +0.5243]` |
| `S02_PALI` (Pacific `PALI`) | 1,946 | 15 | +0.6049 `[+0.5095, +0.7012]` | 0.0005 | +0.3097 | -0.0556 | -0.0008 | -0.7595 | +0.5138 `[+0.4345, +0.5960]` |
| `S02_PO` (Pacific `PO`) | 1,973 | 15 | +0.4860 `[+0.4203, +0.6004]` | 0.0005 | +0.2624 | +0.2895 | +0.1162 | -0.3506 | +0.5612 `[+0.5158, +0.6274]` |
| `S02_REG` (Pacific `REG`) | 8,037 | 50 | +0.8107 `[+0.7255, +0.9082]` | 0.0005 | +0.6950 | +0.4761 | +0.4083 | -0.0572 | +0.8094 `[+0.7301, +0.8970]` |
| `S02_RI` (Pacific `RI`) | 1,484 | 19 | +0.4031 `[+0.2073, +0.5620]` | 0.0005 | +0.3061 | +0.2302 | +0.1351 | -0.2430 | +0.2337 `[+0.1555, +0.3224]` |
| `S02_SH` (Pacific `SH`) | 2,449 | 51 | +0.4668 `[+0.4137, +0.5247]` | 0.0005 | +0.1671 | +0.0808 | -0.0068 | -0.4151 | +0.4346 `[+0.3596, +0.5171]` |
| `S02_SI` (Pacific `SI`) | 735 | 16 | +0.4531 `[+0.3738, +0.5308]` | 0.0005 | +0.1923 | +0.0179 | -0.0045 | -0.3637 | +0.4558 `[+0.3553, +0.5807]` |
| `S782M_BAL` (Mediterranean `BAL`) | 2,245 | 71 | +0.7947 `[+0.7537, +0.8365]` | 0.0005 | +0.6906 | +0.7432 | +0.6397 | -0.3720 | +0.6229 `[+0.5264, +0.7044]` |
| `S782M_HEL` (Mediterranean `HEL`) | 2,194 | 41 | +0.7007 `[+0.6379, +0.7522]` | 0.0005 | +0.5929 | +0.5751 | +0.3585 | +0.1550 | +0.3991 `[+0.3089, +0.4900]` |
| `S01_EC1` (Dominica `EC1`) | 7,191 | 91 | +0.8800 `[+0.8311, +0.9141]` | 0.0005 | +0.7814 | +0.7476 | +0.6400 | -0.3604 | +0.7897 `[+0.7232, +0.8292]` |
| `S01_EC2` (Dominica `EC2`) | 938 | 6 | +0.9105 `[+0.8811, +0.9417]` | 0.0005 | +0.8049 | +0.6087 | +0.3589 | -0.3365 | +0.8592 `[+0.8402, +0.8881]` |
| `S03_GAL2023` (Galápagos 2023) | 531 | 23 | +0.4243 `[+0.2511, +0.5498]` | 0.0005 | +0.2093 | +0.0903 | +0.0199 | -0.4162 | n/a |

## Model without click count, guards, and `S19A_FOCAL` validation

1. **Without the click count as a predictor:** Within-`Date` pooling drops to `r_RE = +0.3648` (95% CI `[+0.1697, +0.5324]`, `p_RE = 3.83e-04`, `k = 12`, `I^2 = 97.4%`), with positive `R^2_LODO,uncond` in **9/12 cohorts** (median `+0.1256`, negative in `S02_PALI`, `S02_SH`, `S02_SI`). In **11/12 cohorts**, `ln(ICI_1)` correlates negatively with `ln(nClicks - 1)` (strongest in `S02_PALI` `r = -0.7595`), a length-vs-tempo tradeoff that weakens the model without `nClicks`.
2. **Within-type `(Date, CodaType)` conditioning (11 typed cohorts):** Retains `r_RE = +0.5886` (95% CI `[+0.4436, +0.7037]`, `p_RE = 2.79e-11`, `k = 11`, `I^2 = 96.9%`), `11/11` cohorts positive, showing the signal is predominantly within-type tempo coupling rather than a between-type mixture artifact.
3. **`S02` post-1993 and fine-grid guards:** Restricting `S02` to `year >= 1994` (`N = 11,688` across `6` clans; `S02_PO` has 0 post-1993 rows and zero post-1993 cells hit the `>= 50%` 10-ms grid filter so `S02_FINE_GRID` is identical) yields `r_RE = +0.4750` (95% CI `[+0.3809, +0.5593]`, `p_RE = 1.65e-18`, `k = 6`, `I^2 = 71.8%`).
4. **`S782M` `T-3340` 33-row repeat exclusion:** Excluding all 33 second-mark `codanum` rows yields `S782M_BAL` `r = +0.7947` (`R^2_LODO = +0.6906`, `N = 2,245`) and `S782M_HEL` `r = +0.7007` (`R^2_LODO = +0.5929`, `N = 2,194`).
5. **`S19A_FOCAL` validation (Assayag et al., 2026):** Normalizing Hebrew/mixed dates yields **14 canonical ISO dates** (`13` retained after `Focal == 1` and `4 <= nClicks <= 10`, with `2016-04-24` / `sw115b` having zero `4 <= nClicks <= 10` focal rows), applying the `sw106a < 30,625 s` tag-off cutoff ([`tools/s06.py`](../../tools/s06.py#L31), `25` rows dropped), and deduplicating via [`tools/coda-pairs.csv`](../../tools/coda-pairs.md) (`121` second rows dropped). Primary `S19A_FOCAL` (`N = 1,200`) gives `r = +0.9529` (`95% CI [+0.9310, +0.9758]`, `p_perm = 0.0005`, `R^2_LODO = +0.8811`, unconditioned `r = +0.8769`, within-type `r = +0.8853`). Dropping both rows of dual-focal pairs (`N = 1,149`) gives `r = +0.9507` (`95% CI [+0.9266, +0.9742]`, `R^2_LODO = +0.8750`).
6. **Click-count decay is NOT uniform:** Across the 12 cohorts, `r(n)` does not consistently decay with click count (`Delta_z(6+-4) = -0.0444` (95% CI `[-0.2141, +0.1252]`, `p_RE = 0.6077`, `k = 12`, `I^2 = 60.1%`); `gamma_WLS = -0.1074` (95% CI `[-0.2420, +0.0271]`, `p_RE = 0.1176`, `k = 12`, `I^2 = 63.4%`)). Negative decay appears in `S782M_BAL` (`gamma_WLS = -0.5057`) and `S03_GAL2023` (`gamma_WLS = -0.5088`), whereas `S02_RI`, `S01_EC1`, `S01_EC2`, and `S19A_FOCAL` are flat or positive.

## Limits & next step

[Holding out whole catalogues](../../experiments/gap-catalogue/README.md) gave mean absolute error 0.24363 in cohort r with random effects and 0.24259 with equal catalogue weights. The small advantage reversed under some single omissions. The positive direction travels more reliably than the magnitude across these four collections. (@ignatnikitenko with OpenAI Codex, [#5412](https://github.com/DenisSergeevitch/whales2human/pull/5412).)

- **Retrospective catalogue reanalysis:** All five datasets are familiar public catalogues (`S19A` overlaps `S01` and is therefore kept strictly separate from the 12-cohort meta-analysis).
- **Selected sample:** These scores are retrospective. Within the selected codas, prediction without `nClicks` (`R^2_LODO,uncond` median `+0.1256`) is substantially weaker than length-conditioned predictability (`R^2_LODO` median `+0.3079`) whenever `ICI_1` trades off against click count.
- **Next test:** Evaluate opening-gap tempo vs click-count forecasting jointly on unseen, caller-attributed multi-tag deployments where acoustic timing precision and click-count boundaries are independently verified.

## Added 1 January 2027: every coda at click two

[T-5078](https://github.com/DenisSergeevitch/whales2human/pull/5078) by @loglapa pointed out that the scores above choose codas by their final count and asked to test all eligible prefixes. [We did](../../experiments/opening-gap-all-starts/README.md), for 34,641 rows of the same twelve cohorts: every catalogue row that reached click two and passed the record rules of the new plan. Most of these cohorts list no coda that stops at click two. The target is the time left in seconds and the score is squared error. Exploratory. By the plan the forecast **holds**: skill 0.191 over the training mean (95% interval 0.160 to 0.227), above 0 in 9 of 12 cohorts, where the plan asked for at least 9. Described after scoring: for the 117 codas that ended at click two and the 3,261 of three clicks, the forecast was worse than the mean. These numbers are not comparable with the `R^2` above. A catalogue row exists only because somebody marked a whole coda, so this is not a live forecast.

## Data

- Hersh et al. (2022) [S02](../../SOURCES.md#s02-pacific-codas) (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`).
- Hersh et al. (2026) [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`).
- Sharma et al. (2024) [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`).
- Beguš (2026) [S03](../../SOURCES.md#s03-galapagos-codas) (`codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`).
- Assayag et al. (2026) [S19A](../../SOURCES.md#s19a-retagged-deployment) (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
- No raw CSV rows or coordinates are redistributed; only scripts, pinned SHA-256 manifest, and aggregate summary JSON are published.
