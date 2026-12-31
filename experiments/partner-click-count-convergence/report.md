# Partner Click-Count Convergence (`Delta_n_focal` vs `Delta_n_partner`) in Dominica `S19A`

**Verdict:** **`NULL_OR_NO_ANSWER_ARTIFACT`**  
**Track:** `T-5001` ([#5001](https://github.com/DenisSergeevitch/whales2human/pull/5001)) · Listener frontier (reused Dominica `S19A`, Assayag et al. 2026)  
**Owner:** `@lebedevilya`  
**Pre-registered plan:** [plan.md](plan.md) · **Scorer:** [score.py](score.py) · **Independent verifier:** [check.py](check.py) · **Results JSON:** [results.json](results.json)

---

## 1. Summary

Across `N = 244` prospective focal transitions (`18` `(Date, Tag)` sessions over `13` canonical calendar dates from `14` total normalized `S19A` days), controlling for focal mean reversion (`beta_rev = −0.545212`, 95% date-cluster CI `[−0.919434, +0.104978]`), the partner click-count shift slope is **`beta_conv = +0.065940`** with 95% date-cluster refit bootstrap CI **`[−0.019689, +0.187627]`** (crosses zero), within-session partner permutation **`p_perm_one = 0.118881`** (`p_perm_two = 0.216783`), and leave-one-date-out (LODO) `Delta_MSE = −0.010606` (`4/13` dates improved over reversion-only baseline `M0`).

On pre-calibration across `40` whole-voice shifted `tools/no_answer.py` null worlds (`20` `turned` + `20` `family`), false alarms under the primary gate were **`2/20`** (`turned`) and **`0/20`** (`family`), passing the pre-registered `<= 2/20` calibration gate. However, real `S19A` (`beta_conv = +0.065940`, `p_perm_one = 0.118881`) fails every pre-registered real-data criterion (`CI_low > 0`, `p_perm_one < 0.025`, LODO `Delta_MSE > 0`, and sensitivity `p_perm_one < 0.05` under dual-focal / second-tag exclusions) and sits squarely inside the `turned` null distribution (`median beta_conv = +0.031253`, `median p_perm_one = 0.129870`).

---

## 2. Corpus Filtering & Prospective Eligibility Counts

| Stage | Count |
| --- | ---: |
| Raw `S19A` rows (`14` canonical ISO dates, 1-tag-to-1-day verified) | 3,933 |
| Excluded by `tools/s06.py:31` attachment cutoff (`sw106a` `TsTo >= 30,625 s`) | 59 |
| Excluded for invalid/missing required fields | 157 |
| Excluded by `tools/coda-pairs.csv` dual-focal keep-one dedup (`51` pairs) | 51 |
| Excluded by within-`(Date, Tag)` single-tag duplicate check (`<= 2 ms`, same `nClicks` & `Focal`) | 2 |
| Cross-role near-coincident rows (`<= 2 ms`, different `Focal`; retained for audit) | 6 |
| Surviving clean rows (`Focal == 1`: 1,347; `Focal == 0`: 2,317) | 3,664 |
| Consecutive within-bout focal pairs `(prev, next)` | 1,182 |
| Excluded for `gap > 20 s` (or non-positive gap: 0) | 11 |
| Eligible-gap focal pairs (`0 < gap <= 20 s`) | 1,171 |
| Abstained (no non-focal partner with `onset_partner > offset_prev` and `offset_partner < onset_next`) | 925 |
| Pairs with `>= 1` prospective partner (`1` partner: 192; `>= 2` partners: 54) | 246 |
| Excluded singleton `(Date, Tag)` sessions (`< 2` transitions) | 2 |
| **Primary scored transitions (`18` sessions, `13` dates)** | **244** |

---

## 3. Pre-Calibration on 40 `tools/no_answer.py` Null Worlds

Using the identical canonical calendar-date normalization (`14` days), `sw106a < 30,625 s` cutoff, dual-focal dedup, and `statistics.median` for even-length (`20`-world) medians:

| Null World Family | Worlds | Primary Gate FA | Nominal 1-sided `p < 0.05` FA | Nominal 2-sided `p < 0.05` FA | Median `N` | Median `beta_conv` | Median `beta_rev` | Median `p_perm_one` | Median LODO `Delta_MSE` | Gate (`<= 2/20`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `turned` | 20 | 2/20 | 7/20 | 5/20 | 450.5 | +0.031253 | −0.447730 | 0.129870 | −0.006714 | PASS |
| `family` | 20 | 0/20 | 3/20 | 3/20 | 415.0 | −0.008815 | −0.506185 | 0.561938 | −0.004731 | PASS |

Note that in `--world turned` (where partner voices stay inside the same exchange but are rotated in time), a naive one-sided `p < 0.05` test yields `7/20` false alarms (`35%`), confirming why multi-criterion gating (`CI_low > 0`, `p_perm_one < 0.025`, and LODO `Delta_MSE > 0`) and `no_answer.py` pre-calibration are essential.

---

## 4. Primary Real-Data Estimates & Pre-Registered Sensitivities

| Specification | `N` | `beta_conv` | 95% Date-Bootstrap CI | `beta_rev` | `p_perm_one` | LODO `Delta_MSE` | LODO Dates Won |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| **Primary (`KEEP_ONE_DUAL_FOCAL`, latest partner)** | 244 | +0.065940 | `[−0.019689, +0.187627]` | −0.545212 | 0.118881 | −0.010606 | 4/13 |
| Drop both rows of 51 dual-focal pairs (`S_DROP_BOTH_DUAL_FOCAL`) | 243 | +0.065940 | `[−0.019703, +0.187627]` | −0.545216 | 0.139860 | −0.010919 | 4/13 |
| Drop all 454 second-tag rows (`coda_pairs.second`) (`S_DROP_ALL_SECOND_TAG`) | 231 | +0.069570 | `[−0.020254, +0.195507]` | −0.541354 | 0.134865 | −0.011480 | 4/13 |
| One primary tag per canonical date (`S_ONE_TAG_PER_DATE`) | 218 | +0.082553 | `[−0.031750, +0.261918]` | −0.529629 | 0.155844 | −0.012736 | 4/13 |
| Exclude `sw133b` (`S_NO_SW133B`) | 244 | +0.065940 | `[−0.019689, +0.187627]` | −0.545212 | 0.118881 | −0.010606 | 4/13 |
| Select earliest eligible partner coda (`S_FIRST_PARTNER`) | 244 | +0.145079 | `[−0.031534, +0.278011]` | −0.462191 | 0.027972 | −0.099576 | 3/13 |
| Require exactly one eligible partner coda (`S_SINGLE_PARTNER`) | 190 | +0.054116 | `[−0.032388, +0.207352]` | −0.608107 | 0.162837 | −0.029932 | 3/13 |

### Verdict Gate Checklist

| Pre-Registered Criterion | Result | Status |
| --- | --- | --- |
| 40-world `no_answer.py` calibration (`FA <= 2/20` in both families) | `turned` `2/20`, `family` `0/20` | PASS |
| Primary `beta_conv > 0` and 95% bootstrap CI lower bound `> 0` | `beta_conv = +0.065940`, CI `[−0.019689, +0.187627]` | FAIL |
| Primary within-session permutation `p_perm_one < 0.025` | `p_perm_one = 0.118881` | FAIL |
| Primary LODO equal-date `Delta_MSE > 0` | `Delta_MSE = −0.010606` (`4/13` dates) | FAIL |
| Drop-both 51 dual-focal pairs retains `beta_conv > 0` and `p_perm_one < 0.05` | `p_perm_one = 0.139860` | FAIL |
| Drop-all 454 second-tag rows retains `beta_conv > 0` and `p_perm_one < 0.05` | `p_perm_one = 0.134865` | FAIL |

---

## 5. Leave-One-Date-Out (LODO) & Per-Session Breakdown

### LODO Per-Date Results

| Held-Out Date | Transitions | Train `beta_conv` | Train `beta_rev` | `MSE_0` (`M0`) | `MSE_1` (`M1`) | `Delta_MSE` | `Delta_MAE` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 8 | +0.077895 | −0.535160 | 1.273869 | 1.420089 | −0.146219 | −0.098289 |
| 2014-04-24 | 4 | +0.065940 | −0.545212 | 0.000000 | 0.000000 | +0.000000 | +0.000000 |
| 2014-04-29 | 5 | +0.065932 | −0.545386 | 0.412068 | 0.411896 | +0.000172 | +0.000386 |
| 2015-03-02 | 104 | +0.036070 | −0.574638 | 9.374318 | 9.351676 | +0.022642 | +0.009570 |
| 2015-03-19 | 18 | +0.068938 | −0.543234 | 1.066667 | 1.031442 | +0.035226 | +0.015449 |
| 2015-03-26 | 26 | +0.091727 | −0.519112 | 1.457101 | 1.547632 | −0.090531 | −0.005156 |
| 2015-03-31 | 17 | +0.082820 | −0.526142 | 0.259943 | 0.328791 | −0.068848 | −0.109688 |
| 2015-04-01 | 34 | +0.066443 | −0.544703 | 0.027864 | 0.028888 | −0.001025 | −0.004059 |
| 2015-04-07 | 5 | +0.065981 | −0.544299 | 0.217808 | 0.218709 | −0.000902 | −0.000772 |
| 2015-04-10 | 12 | +0.040320 | −0.571143 | 12.533333 | 12.387074 | +0.146259 | +0.012096 |
| 2016-04-12 | 4 | +0.066580 | −0.544298 | 0.375342 | 0.390841 | −0.015499 | −0.000208 |
| 2016-04-24 | 4 | +0.066178 | −0.544971 | 0.000000 | 0.003285 | −0.003285 | −0.049634 |
| 2016-05-13 | 3 | +0.066796 | −0.544346 | 0.000000 | 0.015864 | −0.015864 | −0.118748 |
| **Equal-date mean (13 dates)** | **244** | — | — | **2.076793** | **2.087399** | **−0.010606** | **−0.026850** |

### `(Date, Tag)` Session Breakdown

| Date | Tag | Transitions | Session Mean `n_focal` | Within-Session `beta_conv` | Within-Session `beta_rev` | Collinear / Degenerate |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 2014-04-16 | `sw106a` | 3 | 5.840 | +4.500000 | +6.000000 | no |
| 2014-04-16 | `sw106b` | 5 | 5.057 | +0.000000 | +0.000000 | no |
| 2014-04-24 | `sw114b` | 4 | 5.071 | +0.000000 | +0.000000 | yes |
| 2014-04-29 | `sw119a` | 5 | 5.068 | +0.000000 | +0.000000 | yes |
| 2015-03-02 | `sw061b` | 104 | 6.464 | +0.187549 | −0.422680 | no |
| 2015-03-19 | `sw078a` | 16 | 5.914 | +0.085349 | +1.445946 | no |
| 2015-03-19 | `sw078c` | 2 | 5.318 | +0.000000 | +0.000000 | yes |
| 2015-03-26 | `sw085a` | 26 | 5.462 | +0.000000 | +0.000000 | yes |
| 2015-03-31 | `sw090a` | 13 | 5.211 | +0.000000 | +0.000000 | yes |
| 2015-03-31 | `sw090b` | 4 | 5.656 | +0.000000 | +0.000000 | yes |
| 2015-04-01 | `sw091a` | 15 | 6.232 | +0.000000 | +0.000000 | yes |
| 2015-04-01 | `sw091b` | 19 | 5.104 | +0.000000 | +0.000000 | yes |
| 2015-04-07 | `sw097a` | 5 | 5.333 | +0.000000 | +0.000000 | yes |
| 2015-04-10 | `sw100a` | 2 | 5.000 | +0.000000 | +0.000000 | yes |
| 2015-04-10 | `sw100b` | 10 | 5.909 | +0.000000 | +0.000000 | yes |
| 2016-04-12 | `sw103a` | 4 | 5.596 | +1.000000 | −2.000000 | no |
| 2016-04-24 | `sw115b` | 4 | 3.000 | +0.000000 | +0.000000 | yes |
| 2016-05-13 | `sw134a` | 3 | 5.706 | +0.000000 | +0.000000 | yes |

---

## 6. Annotation-Role Scope, Limitations, and Next Test

1. **Annotation-role framing:** `Focal == 1` and `Focal == 0` are table-level annotation labels in `S19A` (Assayag et al. 2026). Neither **listener identity** (that one animal produced all `Focal == 1` codas and one partner produced all `Focal == 0` codas) nor **acoustic arrival / reception** (whether the focal animal heard `partner` before `next` started) is independently verified.
2. **Concentration and sparse variance:** `sw061b` (`2015-03-02`) supplies `104` of `244` transitions, and `13/18` sessions lack full within-session `(x1, x2)` rank (largely because `n_prev` is almost invariant at `5` clicks).
3. **Power limit for small/moderate copying (noted in `@cheack`'s independent recount on `#5001`):** In `155` of the `244` scored transitions, the partner's click count already equals the focal whale's previous click count (`n_partner == n_prev`), leaving `89` informative transitions with non-zero partner difference. Accordingly, this test rules out strong copying well (e.g., ~`90/100` gate passes at `50%` planted copying), whereas a modest effect such as copying in `1` of `5` turns (`20%`) would usually be missed on `S19A`. The result should therefore be read as linear partner click-count convergence **not detected on `S19A`** (power-bounded against weak/moderate copying), not as proof that weak copying is impossible.
4. **What this excludes and leaves open:** Under mean-reversion-controlled linear FE-OLS on `S19A`, partner click-count convergence (`beta_conv`) does not distinguish real exchanges from `no_answer.py` rotations (`p_perm_one = 0.118881`, LODO `Delta_MSE = −0.010606`). Testing weaker or coda-type-specific acoustic matching requires new multi-tag or localized-array deployments with verified caller identities, verified direct arrivals, and higher click-count diversity.

---

## 7. Exact Replay Commands

Keep `S19A` and `S01` outside the repository (let `$D` point to the inputs directory):

```sh
NULL_DIR="$(mktemp -d)"
python3 -I experiments/partner-click-count-convergence/score.py --self-test
python3 tools/no_answer.py "$NULL_DIR" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" --world turned --tables 20 --first 1
python3 tools/no_answer.py "$NULL_DIR" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" --world family --tables 20 --first 1
python3 -I experiments/partner-click-count-convergence/score.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --null-dir "$NULL_DIR" --out experiments/partner-click-count-convergence/results.json
python3 -I experiments/partner-click-count-convergence/check.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --null-dir "$NULL_DIR"
python3 -I experiments/partner-click-count-convergence/render_docs.py --check
```
