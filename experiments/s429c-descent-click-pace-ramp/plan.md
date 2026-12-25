# Frozen Plan · Within-Dive Initial-Descent Depth–Click-Pace Scaling Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-descent-click-pace-ramp`
- **Stage:** Stage 3 (within-dive descent click-pace scaling with depth across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
  - Reuses the 118 listed `S429C` tags from [T-2463](../../theories/current/ascent-descent-click-pace.md) and [T-2677](../../theories/failed/s429c-bottom-depth-click-pace.md) to test initial-descent depth–pace coupling.
- **Question:** During the **initial descent** of deep foraging dives (`max_dive_z >= 200 m`, first `300 s` of regular clicking with net downward travel `z_last - z_first >= 50 m`), do sperm whales systematically slow down (`+`) or speed up (`−`) their regular search clicks with instantaneous depth (`slope(ln ICI ~ depth_km)`) across all 7 regions, and does this hold in strict transit (`z <= 0.75 * max_dive_z`)?

## 1. Click Filtering, Dive Segmentation, and Descent Window (Frozen)

1. Sort each tag's finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`; retain dives with `max_dive_z >= 200.0 m`.
2. Apply `usual()` uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`).
3. Between consecutive retained usual clicks `i` and `i+1` in the same dive, define `ici = sss[i+1] - sss[i]`, `t_mid = 0.5 * (sss[i] + sss[i+1])`, and `z_mid = 0.5 * (z[i] + z[i+1])`, requiring `z[i] >= 0`, `z[i+1] >= 0`, and `0.20 < ici <= 2.50 s`.
4. **Initial-descent window (primary):** Let `t_start` be the first valid interval midpoint time in the dive. Keep all valid intervals with `t_mid <= t_start + 300.0`. Require `>= 30` valid intervals and net downward descent `z_last - z_first >= 50.0 m` (`depth_km = z_mid / 1000.0`).
5. **Primary cohort:** Tags listed in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each eligible dive, compute OLS `b_d = slope(ln(ici) ~ depth_km)` (`+` = slower clicking deeper on descent, `−` = faster clicking deeper). Aggregate to **equal-tag mean `b_tag`** and **equal-region mean `b_region`**.
2. **Inference (seed `20261224`):**
   - Two-sided tag sign-flip `p_tag` (`10,000` flips) and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
   - `500`-shift within-dive circular-shift null (`p_shift`), shifting `ln(ici)` circularly against `depth_km` inside each dive's descent window.
3. **Guards:**
   - **`G1` (strict transit descent):** Additionally require `z_mid <= 0.75 * max_dive_z` (`>= 20` intervals, net descent `>= 50.0 m`) to exclude bottom-arrival shoulders.
   - **`G2` (Spearman rank `rho`):** Equal-tag mean within-dive Spearman `rho(depth_km, ln(ici))` (inputs rounded to `1e-12` for tie invariance).
   - **`G3` (all tags):** Include unlisted `clall.txt` tags.
4. **Verification:** `--self-test` (independent AR(1) depth & ICI gives `p_shift > 0.10`; planted `+0.40 / km` recovers `~+0.40`, `p_shift < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts and all 4 cohort slopes + equal-region mean to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`DESCENT_DEPTH_COUPLED`:** `|b_tag| >= 0.05` `ln ICI / km`, `p_tag <= 0.01`, `p_shift <= 0.01`, same sign in `>= 5/7` regions, AND persists (same sign, `p_tag <= 0.025`, `p_shift <= 0.025`) under `G1` (strict transit `z <= 0.75 z_max`).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `p_shift > 0.05` OR `|b_tag| < 0.02`.
- **`INCONCLUSIVE`:** Otherwise.
