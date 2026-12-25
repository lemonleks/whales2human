# T-2951 · Does Preceding Search-Click Pace or Acceleration Forecast Ensuing Feeding-Buzz Duration? (`S299R`)

- **PR:** [#2951](https://github.com/DenisSergeevitch/whales2human/pull/2951) (`@kviz781`)
- **Stage:** Stage 3 (single-whale search-to-buzz duration forecast on Norway baseline tags; zero listener claim)
- **Frozen plan:** [`experiments/s299r-buzz-train-duration-preceding/plan.md`](../../experiments/s299r-buzz-train-duration-preceding/plan.md) (committed and pushed at `7c628dbfe` before scoring)
- **Verdict:** **`NOT_SUPPORTED`** — across `838` strictly pre-exposure `RC -> BUZZ` transitions from `13` tags (`12` day-clusters) in `S299R`, adding the preceding search train's `ln(ICI_med)` and `ln_accel = ln(ICI_first) - ln(ICI_med)` to preceding-train 3D kinematics and duration worsened out-of-day forecasts of ensuing feeding-buzz duration (`ln buzz_dur`) in `10/12` day-clusters (`P1 LODCO dMSE = -0.002984`, `-1.16%`, `p_shift = 0.8822`, `95% CI [-0.006021, -0.000884]`).

## 1. Motivation and Scope

On the strictly pre-exposure Norwegian `S299R` baseline, intra-train search-click acceleration (`ln_accel`) showed an exploratory lead for forecasting *whether* a search train transitions into a feeding buzz ([T-2472](../current/s299r-search-to-buzz.md)), whereas a preceding buzz did not improve forecasts of post-buzz search pace ([T-2674](s299r-post-buzz-recovery.md)). Here we tested whether, conditional on a buzz occurring immediately after a regular search train (`-1.0 <= gap_to_buzz <= 60.0 s`), the preceding search train's median pace (`ln ICI_med`) and acceleration (`ln_accel`) forecast the **duration** of the ensuing feeding buzz (`ln buzz_dur`) beyond preceding-train 3D kinematics and duration (`depth_last`, `vspeed_mean`, `pitch_mean`, `odba_rms`, `fluken`, `ln rc_dur`).

## 2. Dataset, Hygiene, and Verification

- **Source:** Pinned `S299R` `s299r_supplement.csv` (`SHA-256 6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, never committed).
- **Hygiene:** Deduplicated exact `(ind, sfromtot)` pairs (first occurrence kept); each tag cut strictly before its first `CAS`/`HPS`/`MPS` sonar row (`sfromtot < t_sonar`), requiring `ExposureType == 'BP'` and `Focal == 'TRUE'`; concurrent same-day tags grouped into `12` day-clusters (`ind[:8]`).
- **Self-test & independent verification:**
  - `score.py --self-test`: null gave `dMSE = -0.000369` (`-0.14%`, `p_sh = 0.2079`); planted `+0.30` acoustic signal gave `dMSE = +0.185405` (`+43.11%`, `p_cl = 0.0005`, `p_sh = 0.0099`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 5 LODCO evaluations and exact `2^12` `p_cluster` values to `max abs diff = 4.330e-14 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

| Evaluation | Clusters / Tags / Pairs | `MSE_M0` | `MSE_M1` | `dMSE` | `%dMSE` | Pos / 12 | Exact `p_cluster` | `p_shift` / 95% CI |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`P1` pre-sonar LODCO** | **12 / 13 / 838** | **0.256381** | **0.259364** | **`-0.002984`** | **`-1.16%`** | **2 / 12** | **`0.0068` (neg)** | **`p_sh = 0.8822`**, `[-0.006021, -0.000884]` |
| `G1` `depth_last >= 200 m` | 12 / 13 / 602 | 0.316604 | 0.321200 | `-0.004596` | `-1.45%` | 2 / 12 | `0.0605` | `p_sh = 0.7705` |
| `G2a` `+ln(ICI_med)` alone | 12 / 13 / 838 | 0.256381 | 0.258859 | `-0.002478` | `-0.97%` | 4 / 12 | `0.0103` | — |
| `G2b` `+ln_accel` alone | 12 / 13 / 838 | 0.256381 | 0.256800 | `-0.000419` | `-0.16%` | 5 / 12 | `0.0503` | — |
| `G3` all-`BP` LODCO | 12 / 13 / 1,285 | 0.273369 | 0.275326 | `-0.001958` | `-0.72%` | 2 / 12 | `0.0098` (neg) | `p_sh = 0.9561` |

## 4. What to Preserve

- Adding the preceding search train's median click interval (`ln ICI_med`) and intra-train acceleration (`ln_accel`) adds nothing beyond depth, 3D movement, and train duration when forecasting ensuing feeding-buzz duration out-of-day on `S299R`; every guard (`depth >= 200 m`, both single-feature ablations, and all-`BP` rows) is negative (`-0.16%` to `-1.45%`).
- Note that the six pre-buzz baseline features themselves already substantially reduce `ln(buzz_dur)` error relative to the training-day mean (MSE `0.256` vs. `0.432`, with `depth_last` alone at `0.289` as noted in review); what fails here is specifically the incremental addition of `ln(ICI_med)` and `ln_accel` beyond those kinematic and duration baselines. Any further test of buzz duration should use click-by-click terminal approach tracks or other acoustic features not captured by `ICI_med` and `ln_accel`.
