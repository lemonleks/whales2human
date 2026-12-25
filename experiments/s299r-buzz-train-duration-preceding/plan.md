# Frozen Plan · Does Preceding Search-Click Pace or Acceleration Forecast Ensuing Feeding-Buzz Duration? (`S299R`)

- **Branch:** `research/s299r-buzz-train-duration-preceding`
- **Stage:** Stage 3 (single-whale search-to-buzz duration forecast on Norway baseline tags; zero listener claim)
- **Source:** Pinned `S299R` supplement CSV verified by SHA-256 at runtime (never committed to Git):
  - `s299r_supplement.csv`: SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`
  - Reuses the strictly pre-exposure deduplicated baseline of [T-2472](../../theories/current/s299r-search-to-buzz.md) and [T-2674](../../theories/failed/s299r-post-buzz-recovery.md) to test a distinct target: the **duration of the ensuing feeding buzz (`ln buzz_dur`)**.
- **Question:** Among strictly pre-exposure Norwegian sperm whale foraging trains that immediately precede a feeding buzz (`RC -> BUZZ`), do the preceding regular search train's median click pace (`ln ICI_med`) and intra-train acceleration (`ln_accel = ln ICI_first - ln ICI_med`) improve Leave-One-Day-Cluster-Out (LODCO) forecasts of the ensuing buzz duration (`ln buzz_dur`) beyond preceding-train 3D kinematics and duration (`depth_last`, `vspeed_mean`, `pitch_mean`, `odba_rms`, `fluken`, `ln rc_dur`)?

## 1. Data Hygiene and Pair Extraction (Frozen)

1. Deduplicate exact `(ind, sfromtot)` pairs, keeping the first occurrence in file order.
2. For each tag `ind`, compute `t_sonar = min(sfromtot)` over rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (`+inf` if none). Strictly pre-exposure baseline rows satisfy `ExposureType == 'BP'`, `Focal == 'TRUE'`, and `sfromtot < t_sonar`.
3. Sort all deduplicated rows of each tag by ascending `sfromtot`. Retain consecutive pairs `(i, i+1)` where:
   - Row `i` has `label == 'RC'` and row `i+1` has `label == 'BUZZ'`, both satisfying the strictly pre-exposure baseline filter above.
   - `gap_to_buzz = sfromtot[i+1] - (sfromtot[i] + duration[i])` satisfies `-1.0 <= gap_to_buzz <= 60.0 s` (same-dive immediate transition).
   - Finite values with `duration[i] > 0`, `duration[i+1] > 0`, `ICI_first[i] > 0`, `ICI_med[i] > 0`, and finite `depth_last`, `vspeed_mean`, `pitch_mean`, `odba_rms`, `fluken` on row `i`.
4. **Day-cluster ID:** `cluster = ind[:8]` (grouping concurrent tags on the same deployment date into one LODCO fold).
5. **Features and outcome:**
   - `M0` (6 kinematic/duration features): `[depth_last, vspeed_mean, pitch_mean, odba_rms, fluken, ln(duration[i])]`.
   - Acoustic features: `[ln(ICI_med[i]), ln(ICI_first[i]) - ln(ICI_med[i])]`.
   - `M1`: `M0` + acoustic features (8 features total).
   - Outcome: `y = ln(duration[i+1])`.

## 2. Models, Inference, and Guards (Frozen)

1. **LODCO ridge (`lambda = 1.0`):** Training-fold z-standardization (`ddof = 0`, fallback `1.0` if `sd == 0`), unpenalized intercept, ridge normal equations.
2. **Primary (`P1`):** Equal-cluster mean out-of-fold MSE saving `dMSE = mean_c(MSE_M0(c) - MSE_M1(c))` and `%dMSE = 100 * dMSE / mean_c(MSE_M0(c))`.
3. **Inference (seed `20261224`):**
   - Exact `2^K` two-sided day-cluster sign-flip `p_cluster` (for `K <= 16`).
   - `500`-shift within-tag circular-shift null (`p_shift`, one-sided `(1 + count(dMSE_sh >= dMSE_obs)) / 501`), shifting the 2 acoustic features jointly across each tag's eligible pairs (`n >= 2`, random shift in `1..n-1`) while keeping `y` and `M0` fixed.
   - 95% cluster-bootstrap CI (`2,000` resamples, linear quantiles).
4. **Guards:**
   - **`G1` (deep foraging):** `depth_last >= 200.0 m`.
   - **`G2` (single-feature ablations):** `M0 + ln(ICI_med)` alone and `M0 + ln_accel` alone under LODCO.
   - **`G3` (all `BP` rows):** Remove the `sfromtot < t_sonar` cut (retaining `(ind, sfromtot)` deduplication).
5. **Verification:** `--self-test` (null gives `p_shift > 0.10`; planted acoustic signal gives `dMSE > 0`, `p_shift < 0.02`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `dMSE`, `%dMSE`, and exact `p_cluster` across `P1`, `G1`, `G2a`, `G2b`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`)

- **`ACOUSTICS_FORECAST_BUZZ_DUR`:** `dMSE > 0`, `%dMSE >= 1.0%`, `p_cluster <= 0.01`, `p_shift <= 0.01`, AND `G1` (`depth_last >= 200 m`) has `dMSE > 0` and `p_cluster <= 0.025`.
- **`NOT_SUPPORTED`:** `dMSE <= 0` OR `p_cluster > 0.05` OR `p_shift > 0.05` OR `%dMSE < 0.5%`.
- **`INCONCLUSIVE`:** Otherwise.
