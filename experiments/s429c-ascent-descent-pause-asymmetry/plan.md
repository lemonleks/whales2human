# Frozen Plan · Ascent vs. Descent Transit Click-Pause Asymmetry Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-ascent-descent-pause-asymmetry`
- **Stage:** Stage 3 (within-dive transit acoustic duty-cycle asymmetry across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
  - Reuses the 118 listed `S429C` tags across 7 regions to test a distinct metric from [T-2463](../../theories/current/ascent-descent-click-pace.md) (which tested regular click pace `ln ICI`): here we test **click-pause fraction** (`gap > 2.50 s`, capturing silent glides and buzz/foraging interruptions) during strict transit (`z <= 0.75 * max_dive_z`).
- **Question:** During strict transit (`z <= 0.75 * max_dive_z`) of deep foraging dives (`max_dive_z >= 200 m`), do sperm whales spend a systematically higher (`+`) or lower (`−`) fraction of transit time in click pauses (`gap > 2.50 s`) on **ascent** compared with **descent** (`d_pause = pause_frac_asc - pause_frac_desc`) across all 7 global regions?

## 1. Dive Segmentation and Transit-Leg Pause Fraction (Frozen)

1. For each tag, sort finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`; retain dives with `max_dive_z >= 200.0 m`.
2. Let `i_max` be the first index in the dive achieving `max_dive_z`, dividing the dive into descent (`0..i_max`) and ascent (`i_max..n-1`).
3. **Strict transit descent (`P1`):** Clicks in `0..i_max` with `z <= 0.75 * max_dive_z`. Require `>= 20` clicks and span `t_desc[-1] - t_desc[0] >= 60.0 s`. Define `pause_frac_desc = sum(dt for dt in diff(t_desc) if dt > 2.50) / (t_desc[-1] - t_desc[0])`.
4. **Strict transit ascent (`P1`):** Clicks in `i_max..n-1` with `z <= 0.75 * max_dive_z`. Require `>= 20` clicks and span `t_asc[-1] - t_asc[0] >= 60.0 s`. Define `pause_frac_asc = sum(dt for dt in diff(t_asc) if dt > 2.50) / (t_asc[-1] - t_asc[0])`.
5. Within each qualifying dive, compute `d_pause = pause_frac_asc - pause_frac_desc`.
6. **Primary cohort:** Listed tags in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Average `d_pause` across qualifying dives within each tag, then take the **equal-tag mean `d_tag`** and **equal-region mean `d_region`** (7 regions).
2. **Inference (seed `20261224`):**
   - Two-sided tag sign-flip `p_tag` (`10,000` flips) and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
   - Exact `2^7` two-sided region sign-flip `p_region`.
3. **Guards:**
   - **`G1` (longer silences `gap > 5.0 s`):** Replace `2.50 s` threshold with `5.00 s`.
   - **`G2` (depth-matched mid-water transit `200.0 <= z <= 0.75 * max_dive_z`):** Require `max_dive_z >= 350.0 m`, `>= 15` clicks and span `>= 40.0 s` on both legs inside `[200.0, 0.75 * max_dive_z]`, removing shallow start/stop edge asymmetry.
   - **`G3` (all `clall.txt` tags):** Include unlisted tags.
4. **Verification:** `--self-test` (symmetric transit pauses give `p_tag > 0.10`; planted `+0.10` ascent pause fraction recovers `~+0.10`, `p_tag < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `d_tag`, and `d_region` across `P1`, `G1`, `G2`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`TRANSIT_PAUSE_ASYMMETRIC`:** `|d_tag| >= 0.02`, `p_tag <= 0.01`, same sign in `>= 5/7` regions, AND persists (same sign, `p_tag <= 0.025`) under both `G1` (`> 5.0 s`) and `G2` (depth-matched `200 <= z <= 0.75 z_max`).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `|d_tag| < 0.01`.
- **`INCONCLUSIVE`:** Otherwise.

## 4. Dated Post-Review Correction Note (2026-12-25)

After the first score (`2fcd1ba6d`), review by `@DenisSergeevitch` identified a bug in the initial implementation: filtering clicks by `z <= 0.75 * max_dive_z` *before* taking `diff(t)` turned deep excursions that crossed below `0.75 * max_dive_z` and returned within a leg into artificial "pauses" (affecting 229 of 507 dives). Both `score.py` and `check.py` were corrected post-review to compute gaps strictly between consecutive clicks in the full dive record whose endpoints both lie inside the transit depth band (used in both numerator and time base), and `--self-test` was extended with a boundary-crossing dive that dips below `0.75 * max_dive_z` twice with continuous clicking (`<= 0.7 s`). Original frozen thresholds and decision rules above are unchanged.
