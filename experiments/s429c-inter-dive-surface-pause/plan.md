# Frozen Plan · Does Dive-Bottom Acoustic Foraging Activity Forecast Ensuing Surface Recovery Silence? (`S429C`)

- **Branch:** `research/s429c-inter-dive-surface-pause`
- **Stage:** Stage 3 (single-whale dive-to-surface recovery forecast across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
  - Reuses the 118 listed `S429C` tags across 7 regions.
- **Question:** Does a completed deep foraging dive's acoustic activity — specifically its bottom-phase foraging-pause fraction (`pause_frac`, share of bottom-phase span in gaps `> 2.5 s`) and mean regular search-click pace (`mean_ln_ici`) — improve out-of-region forecasts of the ensuing inter-dive surface recovery silence (`ln(surface_gap)`, `600 < surface_gap <= 3600 s`) beyond dive duration (`ln(dive_dur)`) and maximum depth (`max_dive_z_km`)?

## 1. Click Filtering, Dive Segmentation, and Dive-Pair Eligibility (Frozen)

1. For each tag, sort finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`.
2. Apply `usual()` uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`).
3. For each consecutive dive pair `(d, d+1)` of a tag:
   - Require dive `d` to have `max_dive_z >= 200.0 m`, `dive_dur = sss_last(d) - sss_first(d) >= 300.0 s`, and `>= 30` valid usual intervals (`z[i] >= 0`, `z[i+1] >= 0`, `0.20 < ici <= 2.50 s`).
   - Require dive `d+1` to have `max_dive_z_next >= 200.0 m` and `surface_gap = sss_first(d+1) - sss_last(d)` in `(600.0, 3600.0] s`.
   - **Bottom-phase foraging-pause fraction (`pause_frac`):** Take all raw clicks in dive `d` with `z >= 0.75 * max_dive_z`. Require `>= 20` bottom clicks and bottom span `t_bot_last - t_bot_first >= 60.0 s`. Define `pause_frac = sum(dt for dt in diff(t_bot) if dt > 2.50) / (t_bot_last - t_bot_first)`.
   - **Mean regular search-click pace (`mean_ln_ici`):** Mean of `ln(ici)` over all valid usual intervals in dive `d`.
   - **Kinematics:** `ln_dive_dur = ln(dive_dur)`, `max_dive_z_km = max_dive_z / 1000.0`.
   - **Outcome:** `y = ln(surface_gap)`.
4. **Primary cohort:** Tags listed in `ListOfTagsUsed.txt` (7 regions).

## 2. Predictive Models, Inference, and Guards (Frozen)

1. **Ridge regression (`lambda = 1.0`):** Training-fold z-standardization of predictors (`sd = ddof=0`, fallback `1.0` if `sd == 0`), unpenalized intercept (`beta_0 = mean(y_train)`), ridge normal equations `(X_s^T X_s + lambda I) beta = X_s^T (y_train - beta_0)`.
2. **Primary (`P1`, Leave-One-Region-Out, LORO):**
   - `M0` (kinematics only): `[ln_dive_dur, max_dive_z_km]`.
   - `M1` (kinematics + acoustics): `[ln_dive_dur, max_dive_z_km, pause_frac, mean_ln_ici]`.
   - Equal-region mean MSE saving `dMSE = mean_r(MSE_M0(r) - MSE_M1(r))` and `%dMSE = 100 * dMSE / mean_r(MSE_M0(r))`.
3. **Inference (seed `20261224`):**
   - Exact `2^R` two-sided region sign-flip `p_region` (`R = 7`, `2^7 = 128`, minimum `2/128 = 0.015625`).
   - `500`-shift within-tag circular-shift null (`p_shift`, one-sided `(1 + count(dMSE_sh >= dMSE_obs)) / 501`), circularly shifting `[pause_frac, mean_ln_ici]` jointly across each tag's eligible dives (`n_dives >= 2`, random shift in `1..n_dives-1`; tags with 1 eligible dive left unchanged) while keeping `y` and `[ln_dive_dur, max_dive_z_km]` fixed.
4. **Guards:**
   - **`G1` (LOTO, listed tags):** Leave-One-Tag-Out ridge (`lambda = 1.0`), equal-tag mean `dMSE`, two-sided tag sign-flip `p_tag` (`10,000` flips), and 95% tag-bootstrap CI (`2,000` resamples).
   - **`G2` (single-feature LORO ablations):** `M0 + pause_frac` alone and `M0 + mean_ln_ici` alone.
   - **`G3` (all `clall.txt` tags, LOTO):** Include unlisted tags.
5. **Verification:** `--self-test` (synthetic null gives `p_shift > 0.10`; planted acoustic signal gives `dMSE > 0`, `p_shift < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, LORO `dMSE` / `%dMSE` / `p_region`, LOTO `dMSE`, ablations, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`ACOUSTICS_FORECAST_SURFACE`:** `dMSE > 0`, `%dMSE >= 1.0%`, `p_region <= 0.02`, `p_shift <= 0.01`, AND `G1` (LOTO) has `dMSE > 0` and `p_tag <= 0.01`.
- **`NOT_SUPPORTED`:** `dMSE <= 0` OR `p_region > 0.05` OR `p_shift > 0.05` OR `%dMSE < 0.5%`.
- **`INCONCLUSIVE`:** Otherwise.
