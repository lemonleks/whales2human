# T-4567 · Within-`(Name, Date)` Anatomical Invariance of Coda Mean IPI in `S19A`

> **Corrected on 1 January 2027.** With the known faults of `S19A` repaired, the click-count test turns borderline and the verdict becomes `MIXED_OR_OVERLAP_ARTIFACT`. No effect is shown. [The corrected page](../../theories/current/ipi-anatomical-invariance.md) leads. Below is the first result as published.

- **Pre-registered verdict (original `n = 1,246`):** `INVARIANT_WITHIN_WHALE` (failed to detect reliable covariation under the planned rule) -> [`theories/failed/ipi-anatomical-invariance.md`](../../theories/failed/ipi-anatomical-invariance.md)
- **Post-hoc attachment-screened verdict (`n = 1,221`, `sw106a` `TsTo < 30,625 s`, [`tools/s06.py:31`](../../tools/s06.py#L31)):** `INVARIANT_WITHIN_WHALE` (same planned rule)
- **Frozen plan:** [`plan.md`](plan.md) (commit `9711f58c0b`)
- **Source:** [`S19A`](../../SOURCES.md#s19a-retagged-deployment) (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) + [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) + [`tools/s06.py`](../../tools/s06.py#L31)
- **Framing:** Exploratory reanalysis of the familiar `S19A` Dominica coda catalogue (automated IPI measurements on tag-wearer `Focal == 1` annotations, not independently verified caller identity). No raw waveforms, no new recordings, and no discovery or progress-bar changes.

## 1. Data Hygiene & Exclusion Funnel

| Stage | Original pre-registered | Post-hoc attachment-screened |
| --- | ---: | ---: |
| Raw rows in `S19A` | 3,933 | 3,933 |
| Cross-tag pairs in `tools/coda-pairs.csv` (`S19A`) | 461 | 461 |
| Rows dropped via `tools/coda-pairs.csv` | 454 | 454 |
| Rows dropped via single-tag duplicate check | 8 | 8 |
| Deduplicated rows retained | 3,471 | 3,471 |
| Excluded post-detachment (`tools/s06.py:31`, `sw106a` `TsTo >= 30,625 s`) | 0 | 59 (25 `Focal==1`, 34 `Focal==0`) |
| `65535.0` IPI sentinel entries stripped (raw / dedup) | 342 / 338 | 342 / 338 |
| Eligible `Focal == 1` rows before hygiene filters | 1,295 | 1,270 |
| Excluded `UNID` / empty `Name` | 47 | 47 |
| Excluded `< 3` clicks or `< 3` valid IPIs | 1 | 1 |
| Excluded invalid `Duration` | 0 | 0 |
| Excluded singleton `(Name, Date)` strata | 1 | 1 |
| **Eligible `Focal == 1` codas** | **1,246** | **1,221** |
| `(Name, Date)` strata / dates / named whales | 19 / 13 / 14 | 19 / 13 / 14 |
| `mean_IPI` mean ± SD (ms) | 3.1626 ± 0.2995 | 3.1618 ± 0.2670 |

Across all `tools/s06.py:31` (`END`) attachment cutoffs, only `sw106a` (`sw14_106a`, cutoff `30,625 s`) has deduplicated `S19A` rows at or after detachment: `25` `Focal == 1` `FRUIT` codas (`S19A` lines `3272` and `3289`–`3330`) and `34` `Focal == 0` `sw106a` codas. The original `1,246`-row run is retained unchanged as the pre-registered run, and all tests, intervals, permutations, LODO ranges, and sensitivities are repeated side by side on the `1,221`-row attachment-screened sample.

## 2. Primary Fixed-Effects Results: Original (`n = 1,246`) vs. Post-Hoc Attachment-Screened (`n = 1,221`)

All estimates hold `(Name, Date)` fixed (`19` whale-date strata, `13` dates, `14` named whales; `1,999` sampled within-stratum permutations and `1,999` date-cluster bootstrap refits).

| Test | Run (`n`) | Point estimate | Date-cluster 95% CI | Sampled perm `p` | LODO `[min, max]` | Detected / Borderline |
| --- | --- | ---: | --- | ---: | --- | --- |
| T1: Click count (`beta_nclicks`, ms/click) | Original (`1,246`) | `+0.003164` | `[-0.001322, +0.017206]` | `0.1115` | `[+0.001370, +0.007869]` | `False` / `False` |
| T1: Click count (`beta_nclicks`, ms/click) | Attachment-screened (`1,221`) | `+0.003230` | `[-0.001150, +0.017829]` | `0.0555` | `[+0.001430, +0.008263]` | `False` / `False` |
| T2: Tempo (`beta_lndur` \| `nClicks`, ms) | Original (`1,246`) | `-0.033995` | `[-0.108477, +0.007500]` | `0.0145` | `[-0.046415, -0.016035]` | `False` / `False` |
| T2: Tempo (`beta_lndur` \| `nClicks`, ms) | Attachment-screened (`1,221`) | `-0.022209` | `[-0.090514, +0.007930]` | `0.0290` | `[-0.031038, -0.002990]` | `False` / `False` |
| T3: Coda type (`R2_type` / `R2_adj`) | Original (`n=1,201`) | `0.138063` / `+0.070614` | `[+0.004711, +0.113049]` (`R2_adj`) | `0.2475` | `[+0.049405, +0.083776]` (`R2_adj`) | `False` / `False` |
| T3: Coda type (`R2_type` / `R2_adj`) | Attachment-screened (`n=1,176`) | `0.143891` / `+0.078769` | `[+0.019050, +0.117491]` (`R2_adj`) | `0.1105` | `[+0.058491, +0.086517]` (`R2_adj`) | `False` / `False` |

- **T1 variance explained:** within-`(Name, Date)` `R2_within = 0.001572` (attachment-screened: `0.002738`).
- **T2 joint details:** original per-doubling shift `-0.023564` ms, `partial_R2_lndur = 0.004789`, joint `R2_within = 0.006354`; attachment-screened per-doubling shift `-0.015394` ms, `partial_R2_lndur = 0.003306`, joint `R2_within = 0.006034`.
- **T3 ANOVA details (original):** `n = 1,201` typed codas across `16` strata (`12` dates, `20` types; `df = (86, 1099)`, `F = 2.0469`). Observed `R2_type = 0.138063` exceeds the `1,999`-permutation within-stratum null mean `0.128959` by `+0.009104` (`p = 0.2475` from `1,999` sampled permutations). Classical homoscedastic `R2_adj = +0.070614` is inflated relative to the sampled permutation null because within-stratum IPI variance is strongly heteroscedastic across whale-days; under the planned permutation rule, `R2_type` is not reliably above chance.
- **T3 ANOVA details (attachment-screened):** `n = 1,176` typed codas across `16` strata (`12` dates, `19` types; `df = (82, 1078)`, `F = 2.2096`). Observed `R2_type = 0.143891` exceeds the `1,999`-permutation within-stratum null mean `0.092314` by `+0.051576` (`p = 0.1105`), likewise failing to meet the planned detection rule.

## 3. Sensitivity & Diagnostic Arms

### 3a. Original Pre-Registered Run (`n = 1,246` primary)

| Arm | `n` (strata / dates) | T1 `beta_nclicks` (`p`, 95% CI) | T2 `beta_lndur\|n` (`p`, 95% CI) | T3 `R2_type` / `R2_adj` (excess, `p`) |
| --- | --- | --- | --- | --- |
| Primary (`Focal==1`, `mean_IPI`) | 1,246 (19 / 13) | `+0.003164` (`p=0.1115`, `[-0.001322, +0.017206]`) | `-0.033995` (`p=0.0145`, `[-0.108477, +0.007500]`) | `0.1381` / `+0.0706` (`+0.0091`, `p=0.2475`) |
| S1: `Focal==1`, `median_IPI` | 1,246 (19 / 13) | `+0.003246` (`p=0.1330`, `[-0.003189, +0.017140]`) | `-0.029172` (`p=0.0600`, `[-0.104006, +0.012320]`) | `0.1144` / `+0.0451` (`-0.0217`, `p=0.3200`) |
| S2: `Focal==1`, non-overlap (`overlap_pair`) | 932 (19 / 13) | `+0.002220` (`p=0.2735`, `[-0.004433, +0.011925]`) | `-0.030855` (`p=0.0510`, `[-0.100271, +0.006562]`) | `0.1231` / `+0.0345` (`-0.0358`, `p=0.3515`) |
| S2b: `Focal==1`, strict non-overlap | 932 (19 / 13) | `+0.002220` (`p=0.2735`, `[-0.004433, +0.011925]`) | `-0.030855` (`p=0.0510`, `[-0.100271, +0.006562]`) | `0.1231` / `+0.0345` (`-0.0358`, `p=0.3515`) |
| S3: `Focal==0` non-focal (`(Tag, Date)` FE) | 2,011 (19 / 14) | `+0.011620` (`p=0.0245`, `[+0.003049, +0.020294]`) | `-0.015901` (`p=0.5930`, `[-0.101145, +0.026616]`) | `0.1077` / `+0.0478` (`+0.0399`, `p=0.0260`) |
| S4: `Focal==1`, drop dual-focal pairs | 1,195 (19 / 13) | `+0.003462` (`p=0.0895`, `[+0.000383, +0.018415]`) | `-0.034741` (`p=0.0275`, `[-0.117188, +0.009850]`) | `0.1371` / `+0.0699` (`+0.0059`, `p=0.2455`) |

- **S5 (Frequent coda-type cells, `n_gt >= 3`):** `n = 1,115` codas (`13` strata, `10` dates, `12` types), `R2_type = 0.118963`, `R2_adj = +0.085779`, sampled permutation null mean `0.072676`, excess `+0.046288`, `p = 0.1335`.

### 3b. Post-Hoc Attachment-Screened Run (`n = 1,221` primary; `sw106a` `TsTo < 30,625 s`)

| Arm | `n` (strata / dates) | T1 `beta_nclicks` (`p`, 95% CI) | T2 `beta_lndur\|n` (`p`, 95% CI) | T3 `R2_type` / `R2_adj` (excess, `p`) |
| --- | --- | --- | --- | --- |
| Screened Primary (`Focal==1`, `mean_IPI`) | 1,221 (19 / 13) | `+0.003230` (`p=0.0555`, `[-0.001150, +0.017829]`) | `-0.022209` (`p=0.0290`, `[-0.090514, +0.007930]`) | `0.1439` / `+0.0788` (`+0.0516`, `p=0.1105`) |
| Screened S1: `Focal==1`, `median_IPI` | 1,221 (19 / 13) | `+0.003616` (`p=0.0385`, `[-0.000831, +0.018387]`) | `-0.014286` (`p=0.1820`, `[-0.075421, +0.013593]`) | `0.1205` / `+0.0536` (`+0.0295`, `p=0.1930`) |
| Screened S2: `Focal==1`, non-overlap (`overlap_pair`) | 911 (19 / 13) | `+0.002713` (`p=0.0835`, `[-0.001647, +0.013721]`) | `-0.022055` (`p=0.0360`, `[-0.088750, +0.007241]`) | `0.1516` / `+0.0684` (`+0.0452`, `p=0.1515`) |
| Screened S2b: `Focal==1`, strict non-overlap | 911 (19 / 13) | `+0.002713` (`p=0.0835`, `[-0.001647, +0.013721]`) | `-0.022055` (`p=0.0360`, `[-0.088750, +0.007241]`) | `0.1516` / `+0.0684` (`+0.0452`, `p=0.1515`) |
| Screened S3: `Focal==0` non-focal (`(Tag, Date)` FE) | 1,977 (19 / 14) | `+0.010813` (`p=0.0130`, `[+0.001578, +0.020589]`) | `-0.014058` (`p=0.5830`, `[-0.103541, +0.027801]`) | `0.0709` / `+0.0090` (`+0.0172`, `p=0.0845`) |
| Screened S4: `Focal==1`, drop dual-focal pairs | 1,170 (19 / 13) | `+0.003530` (`p=0.0380`, `[+0.000743, +0.018851]`) | `-0.021780` (`p=0.0345`, `[-0.096940, +0.010056]`) | `0.1425` / `+0.0776` (`+0.0502`, `p=0.1275`) |

- **Screened S5 (Frequent coda-type cells, `n_gt >= 3`):** `n = 1,091` codas (`13` strata, `10` dates, `12` types), `R2_type = 0.114533`, `R2_adj = +0.082180`, sampled permutation null mean `0.059756`, excess `+0.054777`, `p = 0.0705`.

## 4. Per-Whale Heterogeneity Breakdown (`Focal == 1`, `n >= 10`)

All whales except `FRUIT` are unchanged by the `tools/s06.py:31` attachment cutoff. For `FRUIT` (`sw106a`, `2014-04-16`), excluding the `25` post-detachment codas (`TsTo >= 30,625 s`) changes `n` from `50` to `25`, mean ± SD IPI from `3.0135 ± 0.7350` ms to `2.8261 ± 0.0151` ms, `beta_nclicks` from `-0.000305` to `+0.003787` ms/click, and `beta_lndur|n` from `-0.263003` to `+0.008506` ms.

| Whale (`Name`) | `n` codas | Dates | Mean IPI (ms) | SD IPI (ms) | `beta_nclicks` (ms/click) | `beta_lndur\|n` (ms) | `R2_type` (`R2_adj`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ATWOOD` | 406 | 1 | 3.0884 | 0.0448 | `+0.001708` | `+0.004125` | `0.1136` (`+0.0842`) |
| `FORK` | 280 | 3 | 3.2989 | 0.0861 | `+0.000471` | `+0.008423` | `0.0256` (`-0.0328`) |
| `FRUIT` | 50 | 1 | 3.0135 | 0.7350 | `-0.000305` | `-0.263003` | `0.1296` (`-0.0663`) |
| `FRUIT` (attachment-screened) | 25 | 1 | 2.8261 | 0.0151 | `+0.003787` | `+0.008506` | `0.4690` (`+0.3292`) |
| `JOCASTA` | 59 | 2 | 3.4829 | 0.0481 | `-0.020840` | `+0.017930` | `0.3606` (`+0.2991`) |
| `LAIUS` | 42 | 2 | 3.1602 | 0.0235 | `-0.000812` | `-0.015823` | `0.2076` (`+0.0248`) |
| `PINCHY` | 140 | 1 | 3.4268 | 0.0969 | `-0.011735` | `+0.017695` | `0.1493` (`+0.1041`) |
| `SALLY` | 59 | 1 | 3.0120 | 0.1599 | `-0.070444` | `-0.004048` | `0.2253` (`+0.1359`) |
| `SAM` | 16 | 1 | 3.0924 | 0.0454 | `n/a` | `n/a` | `0.0511` (`-0.0949`) |
| `SOPH` | 54 | 1 | 2.8850 | 0.7177 | `+0.037524` | `-0.699028` | `0.1446` (`+0.0748`) |
| `SOURSOP` | 35 | 1 | 2.7142 | 0.3973 | `+0.008921` | `-0.151854` | `0.1555` (`-0.0634`) |
| `TBB` | 71 | 2 | 2.9302 | 0.0855 | `+0.003291` | `-0.065548` | `0.1670` (`+0.0877`) |
| `TWEAK` | 19 | 1 | 2.9056 | 0.0692 | `+0.003999` | `-0.012642` | `0.0092` (`-0.2738`) |

## 5. Leave-One-Date-Out (LODO) Sensitivity (`Focal == 1`, `mean_IPI`)

| Dropped date | Orig `beta_nclicks` | Screened `beta_nclicks` | Orig `beta_lndur\|n` | Screened `beta_lndur\|n` | Orig `R2_type_adj` | Screened `R2_type_adj` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `2014-04-16` | `+0.003182` | `+0.003182` | `-0.018042` | `-0.018042` | `+0.083776` | `+0.083776` |
| `2014-04-24` | `+0.003164` | `+0.003231` | `-0.035320` | `-0.023040` | `+0.070715` | `+0.078965` |
| `2014-04-29` | `+0.003349` | `+0.003416` | `-0.036980` | `-0.023764` | `+0.070025` | `+0.077011` |
| `2015-03-02` | `+0.007869` | `+0.008263` | `-0.046415` | `-0.031038` | `+0.049405` | `+0.058491` |
| `2015-03-19` | `+0.003131` | `+0.003200` | `-0.034778` | `-0.022393` | `+0.078431` | `+0.086517` |
| `2015-03-26` | `+0.003414` | `+0.003485` | `-0.040413` | `-0.027341` | `+0.068278` | `+0.079878` |
| `2015-03-31` | `+0.003326` | `+0.003394` | `-0.043941` | `-0.030511` | `+0.067400` | `+0.075816` |
| `2015-04-01` | `+0.003158` | `+0.003228` | `-0.032737` | `-0.020034` | `+0.070361` | `+0.078598` |
| `2015-04-07` | `+0.003162` | `+0.003229` | `-0.034107` | `-0.022272` | `+0.072290` | `+0.080473` |
| `2015-04-10` | `+0.001370` | `+0.001430` | `-0.016035` | `-0.002990` | `+0.065707` | `+0.077225` |
| `2016-04-24` | `+0.003164` | `+0.003230` | `-0.034001` | `-0.022214` | `+0.070614` | `+0.078769` |
| `2016-05-12` | `+0.003181` | `+0.003247` | `-0.038590` | `-0.026112` | `+0.070951` | `+0.078916` |
| `2016-05-13` | `+0.003180` | `+0.003247` | `-0.033976` | `-0.022162` | `+0.072185` | `+0.080380` |

## 6. Interpretation & Scope Limits

1. **Click count (`nClicks`):** Among tag-wearer-annotated `Focal == 1` codas holding `(Name, Date)` fixed, `beta_nclicks = +0.003164` ms/click (`p = 0.1115`, 95% CI `[-0.001322, +0.017206]`) in the original `1,246`-row run and `+0.003230` ms/click (`p = 0.0555`, 95% CI `[-0.001150, +0.017829]`) in the attachment-screened `1,221`-row run. In `Focal == 0` recordings (`n = 2,011` original; `n = 1,977` screened), `beta_nclicks = +0.011620` ms/click (`p = 0.0245`, 95% CI `[+0.003049, +0.020294]`; screened `+0.010813`, `p = 0.0130`). Mixing of unidentified callers of different body sizes is a possible explanation for the larger slope in `Focal == 0`, alongside differences in recording geometry, off-axis/multipath propagation, and automated IPI measurement conditions between tag-wearer and non-focal recordings; `Focal == 1` labels represent tag-wearer annotations rather than independently verified caller identity.
2. **Coda tempo (`ln Duration | nClicks`):** Excluding the `25` post-detachment `FRUIT` codas (`sw106a` `TsTo >= 30,625 s`, `tools/s06.py:31`) shifts the pooled focal tempo slope from `-0.033995` ms (`p = 0.0145`, 95% CI `[-0.108477, +0.007500]`) to `-0.022209` ms (`p = 0.0290`, 95% CI `[-0.090514, +0.007930]`). In both runs, the date-cluster 95% CI spans zero (while still permitting meaningful negative shifts), and neither run meets the planned detection rule. Changes in `p`-values across `median_IPI` (`p = 0.0600` original; `0.1820` screened) or non-overlap subsets (`p = 0.0510` original; `0.0360` screened) alone do not establish that an effect disappears; the planned rule simply fails to detect reliable covariation.
3. **Coda type (`guy_coda_type`):** In the original run (`n = 1,201`), observed `R2_type = 0.138063` exceeds the `1,999`-permutation within-`(Name, Date)` null mean `0.128959` by `+0.009104` (`p = 0.2475` from `1,999` sampled permutations). In the attachment-screened run (`n = 1,176`), observed `R2_type = 0.143891` exceeds the `1,999`-permutation null mean `0.092314` by `+0.051576` (`p = 0.1105`). Neither run reaches the planned threshold, and `median_IPI` and non-overlap sensitivities remain non-significant under the same sampled permutation rule.

## 7. Reproducible Replay

```bash
python3 -I experiments/ipi-anatomical-invariance/score.py --self-test
python3 -I experiments/ipi-anatomical-invariance/score.py --data-dir "$D"
python3 -I experiments/ipi-anatomical-invariance/check.py --data-dir "$D"
```
