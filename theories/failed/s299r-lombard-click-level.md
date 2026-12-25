# T-2743 · Within-Whale Lombard Effect in First-Click Apparent Level vs. Pre-Train Tag Noise (`S299R` Strictly Pre-Exposure Baseline)

- **Verdict:** **`NOT_SUPPORTED`** (frozen decision rule, limited to tag-measured pre-train RMS noise and the first click's apparent received level `zpeak0`: across `3,242` strictly pre-exposure baseline `RC` trains on `15` Norway tags / `12` day-clusters, no Lombard slope was detected: within-tag partial OLS `b = −0.0316 dB/dB`, `5/12` positive clusters, exact `p_cluster = 0.7725`, circular `p_shift = 0.4271`, 95% CI `[−0.2164, +0.1629] dB/dB`; post hoc right-censored Tobit MLE at `187.9 dB`: `+0.0855 dB/dB`, `6/12` positive, `p_cluster = 0.6172`, 95% CI `[−0.1825, +0.4168] dB/dB`; strictly causal first-difference LODCO ridge `+0.134%`, `beta = −0.1984 dB/dB`, `p_cluster = 0.8940`)
- **Stage & Reuse:** Stage 3 (within-whale acoustic level vs. pre-train tag noise; zero listener claim). Reuses the same `15` Norway tags / `12` day-clusters from [T-2472](../current/s299r-search-to-buzz.md) and [T-2674](s299r-post-buzz-recovery.md) on `zpeak0` vs. `rms2_25` / `rms1_25`.
- **Frozen plan:** [experiments/s299r-lombard-click-level/plan.md](../../experiments/s299r-lombard-click-level/plan.md) (committed at `3452aaecb` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s299r-lombard-click-level/score.py) (`--self-test` PASS: AR(1) null `b = +0.0093`, `p_shift = 0.5298`, `P2 +0.012%`; planted `+0.40 dB/dB` recovers `+0.4093`, `p_shift = 0.0066`, `P2 +11.976%`) · [check.py](../../experiments/s299r-lombard-click-level/check.py) (pure-Python stdlib Gaussian elimination + Olsen Tobit Newton-Raphson, 9/9 evaluations verified, max abs diff `4.665e-13 < 1e-7`)

## 1. Motivation, Measurements & Relation to Isojunno et al. (2021)

In `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, Isojunno et al. 2021):
- **`zpeak0`** is the **apparent received peak level of the first click** of each regular search train (`RC`), **not** the entire train's search-click level, and is **right-censored (clipped) at `187.9 dB`** (as noted on the `T-316` page; `751` of `3,242` pre-exposure trains, `23.2%`, are at or above `187.9 dB`).
- **`rms2_25`** (2–25 kHz) and **`rms1_25`** (1–25 kHz) are tag-measured RMS noise levels taken in **short windows immediately before each train**. Isojunno et al. (2021, Section 3.3) found these short pre-train tag noise measures to be only weakly related to ambient conditions and instead tested the Lombard effect against **sea state**, reporting a tentative `2` to `7 dB` rise in click level with sea state.
- Here we test strictly whether `zpeak0` covaries with tag-measured pre-train `rms2_25` (and `rms1_25`) within strictly pre-exposure baseline rows (cutting every tag strictly before its first `CAS`/`HPS`/`MPS` sonar row, `ExposureType == 'BP'`, `label == 'RC'`, `duration > 0`, `0.20 <= ICI_med <= 2.50 s`, `>= 20` trains/tag), controlling for concurrent 3D body kinematics, click pace, and train duration (`X0 = [depth_first, vspeed_mean, pitch_mean, odba_rms, fluken, ln(ICI_med), ln(duration)]`).

## 2. Results

### `P1`, Secondary Band, Guards & Post Hoc Censored / Deduplicated Checks

| Analysis | Trains | Tags | Clusters | Equal-Cluster `b` (`dB/dB`) | Positive Clusters | Exact `p_cluster` | Circular `p_shift` | 95% Cluster CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary `P1: zpeak0 ~ rms2_25` (unclipped OLS)** | 3,242 | 15 | 12 | **−0.0316** | 5/12 | 0.7725 | 0.4271 | `[−0.2164, +0.1629]` |
| Secondary `S1: zpeak0 ~ rms1_25` | 3,242 | 15 | 12 | −0.0188 | 5/12 | 0.8452 | 0.6128 | `[−0.1744, +0.1459]` |
| Guard `G1`: low `odba_rms` (`<= median`) | 1,625 | 15 | 12 | −0.1109 | 3/12 | 0.2998 | 0.0160 | `[−0.2886, +0.0895]` |
| Guard `G2`: lag-1 causal `rms2_25[i-1]` | 2,751 | 15 | 12 | −0.0477 | 6/12 | 0.4282 | 0.2236 | `[−0.1510, +0.0398]` |
| Guard `G2`: future placebo `rms2_25[i+1]` | 2,751 | 15 | 12 | +0.0104 | 7/12 | 0.8135 | 0.8124 | `[−0.0690, +0.0907]` |
| Guard `G3`: within-dive demeaned | 3,006 | 15 | 12 | −0.0248 | 5/12 | 0.8208 | 0.6248 | `[−0.2217, +0.1697]` |
| *Post hoc: Tobit right-censored at `187.9 dB` (all 15 tags)* | *3,242 (751 clipped)* | *15* | *12* | *+0.0855* | *6/12* | *0.6172* | *—* | *`[−0.1825, +0.4168]`* |
| *Post hoc: Tobit excl. `sw17_182b` (`143/155` clipped)* | *3,087 (608 clipped)* | *14* | *12* | *−0.1004* | *5/12* | *0.4634* | *—* | *`[−0.3558, +0.1403]`* |
| *Post hoc: deduplicated `(ind, sfromtot)` (`10` dups removed)* | *3,232* | *15* | *12* | *−0.0313* | *5/12* | *0.7739* | *0.4152* | *`[−0.2164, +0.1636]`* |

### `P2`: Strictly Causal First-Difference LODCO Ridge (`lambda = 1.0`, `dzpeak0 ~ drms2_25`)

| Consecutive Pairs | Clusters | `M0` MSE | `M1` MSE | Equal-Cluster `rel_gain` | Pooled `rel_gain` | Positive Clusters | Mean `beta` (`dB/dB`) | Exact `p_cluster` (`ΔMSE`) | Circular `p_shift` | 95% Cluster CI |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2,980 | 12 | 65.662762 | 65.544428 | **+0.134%** | +0.962% | 7/12 | −0.1984 | 0.8940 | 0.0479 | `[−1.993%, +2.313%]` |

*(Note: `P2` exact sign-flip `p_cluster = 0.8940` flips per-cluster `ΔMSE`; flipping `rel_gain` directly gives `p = 0.9111`.)*

### Per-Tag Clipping Audit (`zpeak0 >= 187.9 dB`) & Post Hoc Tobit Slopes

| Tag | Clipped / Total | Clipped % | Post Hoc Tobit `b` (`dB/dB`) | Tag | Clipped / Total | Clipped % | Post Hoc Tobit `b` (`dB/dB`) |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| `sw16_126a` | 0 / 130 | 0.0% | +0.8117 | `sw17_182a` | 72 / 160 | 45.0% | −0.9178 |
| `sw16_130a` | 0 / 140 | 0.0% | +0.0951 | `sw17_182b` | 143 / 155 | 92.3% | +3.5443 |
| `sw16_131a` | 0 / 261 | 0.0% | −0.0124 | `sw17_184a` | 141 / 229 | 61.6% | −0.6561 |
| `sw16_134a` | 0 / 66 | 0.0% | +0.2722 | `sw17_186a` | 0 / 521 | 0.0% | −0.0623 |
| `sw16_134b` | 9 / 139 | 6.5% | −0.2163 | `sw17_186b` | 107 / 285 | 37.5% | −0.5408 |
| `sw16_135a` | 9 / 246 | 3.7% | −0.0973 | `sw17_188a` | 10 / 243 | 4.1% | −0.5222 |
| `sw16_136a` | 0 / 148 | 0.0% | +0.0767 | `sw17_191a` | 222 / 390 | 56.9% | −0.1183 |
| `sw17_180a` | 38 / 129 | 29.5% | +0.4090 | **Total** | **751 / 3,242** | **23.2%** | **+0.0855 (cluster mean)** |

## 3. Interpretation & Scope

No Lombard effect was detected between **tag-measured pre-train RMS noise (`rms2_25` / `rms1_25`)** and the **first click's apparent received level (`zpeak0`)** on strictly pre-exposure `S299R` trains, both in the frozen OLS test (`−0.0316 dB/dB`, `p_cluster = 0.7725`) and in the post hoc right-censored Tobit MLE at `187.9 dB` (`+0.0855 dB/dB`, `p_cluster = 0.6172`, 95% CI `[−0.1825, +0.4168] dB/dB`; `−0.1004 dB/dB` excluding `92.3%`-clipped `sw17_182b`). Because the censored 95% CI spans `−0.18` to `+0.42 dB/dB`, modest positive slopes are **not** excluded. Moreover, this null is consistent with Isojunno et al.'s (2021, Section 3.3) observation that short pre-train tag noise windows are only weakly tied to ambient conditions — unlike their tentative `2` to `7 dB` rise with sea state — and does not test click-level compensation during sonar, vessel passes, or on calibrated off-body arrays.
