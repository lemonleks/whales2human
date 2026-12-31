# Frozen Plan: Do Hunting Sperm Whales off Western Canada Follow or Forecast a Companion's Click Pace?

Written 2026-12-31. Owner: `@iegorov553` (analysis and verification by Antigravity / Gemini).

**Outcome-blind pledge before this commit:** Zero real click intervals, click counts per bin, click paces, pace changes, or cross-whale pace correlations in `S-ONC-BOX` (`experiments/pacific-boxes/gate/clicks-*.csv.gz`) have been computed or inspected before this plan commit and Draft PR. Only the blinded time-span and circular-mean-bearing skeleton `(place, stretch, track, min_second, max_second, bearing)` was read for [`power.py`](power.py) ([`power.txt`](power.txt)), and [`score.py`](score.py) was verified only in synthetic `--cutoff-check` mode (`400` synthetic cases, `future_leaks=0`, `past_sensitivity_misses=0`).

## One-sentence scope and progress check

This study tests the missing **Stage 4 · Listener (`found` / `held`)** behavioral-prediction check on 2024 Ocean Networks Canada seafloor array recordings (`S-ONC-BOX`) that have never been scored for click pace or listener pace forecasts (projected `76.8%`–`100.0%` family power for 10 s pace-following slopes of `0.05`–`0.08` and `89.2%` for closing `20%` of a pace gap per minute, dropping to `78.8%` without the dominant run and `47.6%` under `20%` random bin loss); because single-site seafloor box arrays lack verified individual identity and direct reception proof, even a supported result here would remain in `theories/current/` pending paired-tag verification rather than advancing the translation progress bar on its own.

## Closest results, shared encounters, and distinguishing observation

- **Closest studies:**
  - **T-1171** ([side-by-side hunting pace](../../theories/current/side-by-side.md), [beat-pace plan](../beat-pace-plan.md)) and its causal rebuild **T-3363** ([pace cutoff](../../theories/failed/pace-cutoff.md)) on three Hawaii multi-hydrophone encounters (`S08`): causal 10 s pace-following was `+0.014 ± 0.011` (`p = 0.19`) as planned and `+0.027 ± 0.013` (`p = 0.031`) without track ends (undetermined); 10 s convergence was `−0.009 ± 0.006` (`p = 0.15`); and a strictly causal 10 s forecast saved `−0.228%` beside own past.
  - **T-2331** ([neighbour forecast](../../discoveries/neighbour-forecast.md), [forecast plan](../forecast/plan.md)) and its follow-ups **T-4424** ([pace bearing scope](../pace-bearing-scope/README.md)) and **T-4429** ([own vs other on ADEON](../../theories/current/own-other-adeon.md)) in the western North Atlantic (`SADEON`, `S-AEON`): companion pace saved `+0.5%` alone against a place baseline and `−0.4%` beside own past using whole-track bearings, leaving moment-specific listening unresolved.
  - **T-1979** ([shared pace off California](../../discoveries/pacific-pace.md)) and **T-4020** ([shared pace off eastern Canada](../../discoveries/pace-hours-canada.md)): whales heard together share click pace (`+0.53` raw off California, `+0.20 [−0.13, +0.49]` controlling for crowd size; `+0.28` off eastern Canada), establishing shared foraging context as the dominant rival explanation.
  - **T-4259** ([shared course off western Canada](../../discoveries/shared-course-pacific.md)) and **T-4368** ([Pacific neighbours](../../discoveries/pacific-neighbours.md)): measured horizontal bearing drift on these exact 2024 `S-ONC-BOX` deployments without inspecting click intervals or click pace.
- **Shared encounters:** `100%` of the multi-whale stretches in `experiments/pacific-boxes/gate/clicks-*.csv.gz` are shared with T-4259 and T-4368 (for horizontal bearing drift only), and `0%` overlap with any prior click-pace or pace-listener dataset (`S08`, `SADEON`, `S-AEON`, `S285P`, `S279A`, `S2184E`). Two upstream provenance facts are fixed in advance: (1) `gate/` contains T-4259's planned 2024 scan prior to `refill.py`, so the `5`–`10%` most crowded files dropped by `detect` are absent; and (2) upstream track linking and `what == "kept"` machine/echo flags in `gate/` were built on finished 600-second blocks ([`together.py`](../pacific-boxes/together.py)). All downstream features, paces, bearings, angular gates, shared-click checks, prefix-echo screens, and hour-mate selections in this study are strictly causal (`second < t_s`).
- **Competing explanations and distinguishing observation:**
  - **H1 (Active real-time acoustic pace following or convergence):** Listener whale B shifts its next 10-second or 60-second click pace in response to simultaneous companion A's strictly earlier click pace or 10-second pace change (`second < t_s`).
  - **H0 (Shared foraging context / encounter pace without listening):** Whales foraging at the same observatory and hour share a common baseline click pace due to prey depth, dive stage, or local crowd size, and each whale mean-reverts independently toward that shared context without reacting to companion A's clicks.
  - **Distinguishing observation:** Under H0, a simultaneous companion A's pre-cutoff pace (`second < t_s`) cannot beat (1) a 1-to-1 single-bin **hour-mate** whale from another stretch `10`–`180 min` away at the same observatory (`>= 30°` from B), (2) a **within-track circularly shifted** bin of companion A, or (3) **future** clicks of companion A occurring after B's target window. Under H1, strictly pre-cutoff cues from simultaneous A beat all three controls and retain their sign when the heaviest multi-day run is removed.

## Data inputs and verification

All inputs are the `31` committed gzipped click tables in `experiments/pacific-boxes/gate/clicks-{BACNH,CQSH,CBCH,KEMFH}-*.csv.gz` (Ocean Networks Canada Society, `S-ONC-BOX`, CC BY 4.0, click extraction by `@abarsegov` in `#4259`). Every file is pinned by SHA-256 in [`inputs.sha256`](inputs.sha256) and verified before scoring. No raw audio is downloaded or redistributed.

| Setting | Frozen specification |
| --- | --- |
| Acoustic distinction | Companion A's strictly pre-cutoff 10-second log-ICI pace change (`Δp_A[b-1]`), 10-second log-ICI level (`p_A[b-1]`), and 60-second log-ICI level (`p_A[m-1]`). |
| Prediction time `t_s` | `t_s = 10b` seconds (`b = 2..59`) for 10-second tests `T1`–`T3`; `t_s = 60m` seconds (`m = 1..9`) for 60-second forecast `T4`. Every predictor uses clicks with `ms < t_s * 1000` only. |
| Caller and recipient | Direction-separated hunting-click tracks (`what == "kept"`, causal circular-mean azimuths separated by `>= 15°`, no shared click within `±5 ms`, passing causal prefix-echo screening). Track IDs are local to a 10-minute stretch, range is unknown, and acoustic reception at B is not directly measured. |
| Target behavior & horizon | Recipient B's next 10-second log-median regular ICI change `y_10 = p_B[b] - p_B[b-1]` on `[10b, 10(b+1))` (`T1`–`T3`), and next 60-second log-median regular ICI `y_60 = p_B[m]` on `[60m, 60(m+1))` (`T4`). |
| Unit of comparison | Merged cross-site consecutive UTC-date runs (`gap <= 1 day` across all four observatories, matching T-4368's conservative cross-site grouping). Site-specific runs and equal-run weighting are reported as sensitivities. |
| Expected directions | `T1`, `T2`, `T3`: two-sided (positive = pace following / convergence; negative = pace divergence / avoidance). `T4`: one-sided positive (lower out-of-sample MSE for `Own + A` than `Own + HourMate`). |

## Complete method, rules, and constants

A reader with this plan and the `31` files in [`inputs.sha256`](inputs.sha256) can reproduce every count without reading [`score.py`](score.py).

### 1. Click filtering and bin click pace
1. Keep only rows with `what == "kept"`. Group by `(place, stretch, int(track))`. Convert `second` to integer milliseconds via `int(round(float(second) * 1000))`.
2. **Multipath deduplication** (copied from [`together.py`](../pacific-boxes/together.py) `clicks()`): stably sort clicks by millisecond timestamp and retain the first click plus every click strictly more than `DEDUP_MS = 120` ms after the immediately preceding raw click (`ms[i] - ms[i-1] > 120`).
3. **Bin pace `bin_pace(ms, a_s, b_s, min_n)`** (adapted from [`beat-pace-plan.md`](../beat-pace-plan.md) with strictly within-bin regularization): select deduplicated clicks strictly inside half-open `[a_s * 1000, b_s * 1000)`. Require at least `min_n + 1` clicks so all intervals have both endpoints inside the bin. Form consecutive differences `dts = diff(ms) / 1000` and filter to hunting-click intervals `ICI_MIN_S = 0.30 <= dt <= ICI_MAX_S = 2.00` s. If fewer than `min_n` intervals remain, return `NaN` (abstain). Let `m0 = median(dts)`. Keep regular intervals within `±REG_BAND = ±25%` of `m0` (`0.75 * m0 <= dt <= 1.25 * m0`). If fewer than `min_n` regular intervals remain, return `NaN`; otherwise return `ln(median(reg))`.
   - 10-second bins `[10b, 10(b+1))`, `b = 0..59`: `MIN_N_10S = 5` (matching T-1171).
   - 60-second bins `[60m, 60(m+1))`, `m = 0..9`: `MIN_N_60S = 10` (matching T-2331's `>= 5` per 30 s).

### 2. Strictly causal pair eligibility and source-separation guards at cutoff `t_s`
For a target track B at cutoff `t_s`:
1. **Causal azimuth:** `causal_azimuth(ms, az, t_s - W, t_s)` computes the circular mean `atan2(mean(sin), mean(cos))` of deduplicated clicks strictly inside `[max(0, t_s - W) * 1000, t_s * 1000)`, requiring at least `MIN_AZ_CLICKS = 5` clicks (`W = 20` s for 10 s tests, `W = 120` s for 60 s tests).
2. **Angular separation:** Exclude companion A if `|turn(az_A - az_B)| < SEP_SIMUL_DEG = 15.0°` (matching T-2331), where `turn(d) = (d + 180) mod 360 - 180`.
3. **Shared-click guard:** Exclude pair `(A, B)` at cutoff `t_s` if any deduplicated click of A and any deduplicated click of B inside `[max(0, t_s - W), t_s)` lie within `±SHARED_CLICK_MS = 5` ms.
4. **Causal prefix-echo guard** (causal version of [`shared_clicks.py`](../pacific-boxes/shared_clicks.py)): using ONLY deduplicated clicks with `ms < t_s * 1000`, let `start = max(pa[0], pb[0])`. If both tracks have at least `ECHO_MIN_CLICKS = 12` clicks before `t_s`, partition `[start, t_s * 1000)` into completed 60-second slices `(s, s + 60000)` (or a single slice `(start, t_s * 1000)` if overlap `< 60 s`). For each slice where both tracks have `>= 12` clicks, compare `p = pa in [s0, s1)` against `q = pb in [s0 - 8000, min(t_s * 1000, s1 + 8000))`, scanning 11 linear delay drift slopes `{-5..+5} * 3e-4` over delays `|d| < ECHO_LAG_MS = 8000` ms and counting the maximum number of pairs falling within `ECHO_WIN_MS = 20` ms. Flag a slice if `best >= ECHO_SHARE * min(|p|, |q_in|)` (`ECHO_SHARE = 0.40`). Exclude `(A, B)` at `t_s` if at least `max(1, n_slices / 2)` slices flag.
5. **10-second glitch filter** (matching T-1171): require finite `p_B[b-2], p_B[b-1], p_B[b], p_A[b-2], p_A[b-1]` and require `|p_B[b-1] - p_B[b-2]| <= 0.30`, `|p_A[b-1] - p_A[b-2]| <= 0.30`, and `|p_B[b] - p_B[b-1]| <= 0.30` (`MAX_STEP_10S = 0.30`). An unclipped sensitivity without this `0.30` filter is reported alongside.
6. **60-second eligibility:** require finite `p_B[m-1], p_B[m], p_A[m-1]`. Define `has_m2 = 1` if `m >= 2` and `p_B[m-2]` is finite (with `dp_B = p_B[m-1] - p_B[m-2]`), else `has_m2 = 0, dp_B = 0`.
7. **Target-moment weighting:** If `k >= 1` companions qualify for `(B, t_s)`, each `(B, A, t_s)` row receives weight `w = 1 / k` so every target whale-moment contributes total weight `1`. All exclusions and missing targets (`B_missing_target_10s`, `B_missing_target_60s`) are counted and reported.

### 3. Noise-matched controls
1. **1-to-1 single-bin hour-mate (`p_H`):** Among all other multi-whale stretches `st2 != st` at the same observatory whose start time lies `HOUR_MIN_M = 10.0` to `HOUR_MAX_M = 180.0` minutes before or after `st`, ordered nearest in time first, select the first stretch containing at least one kept track `H` with `>= 1` valid bin at that scale (`10 s` or `60 s`) whose full-track circular mean azimuth differs from B's causal azimuth `az_B` by at least `SEP_HOUR_DEG = 30.0°` (matching T-4259's same-whale separation limit). Break ties by largest count of valid bins, then lowest `track` number. Pick the single deterministic bin `vb[(b - 1) mod len(vb)]` (or `vb[(m - 1) mod len(vb)]` at 60 s). Using a **single bin of a single track** rather than a multi-track average matches the measurement-noise variance of `p_A`; blinded simulation confirmed this reduces null bias from `−0.017` to `0.000`.
2. **Within-track circular shift (`p_A_shift`):** For each track A with `L >= 2` valid 10-second bins `vb`, define shift `sh = max(3, L // 2)` if `L >= 6` else `L // 2`, and map bin `vb[pos]` to `vb[(pos + sh) mod L]`.
3. **Run-clustered circular shift permutation for `T1` (`N_SHIFT_REPS = 2000`, `PERM_SEED = 20261231`):** Within each merged run, draw one random shift offset and circularly shift every companion A's valid `Δp_A` sequence by `3 + (offset mod (L - 5))` when `L >= 6` (else `1 + (offset mod (L - 1))`), recomputing the FWL-partialled slope on the exact same rows and weights.
4. **Future-cue asymmetry controls:** On rows where A also has finite `p_A[b]` (and `p_A[b+1]` with `|Δ| <= 0.30`), compare past `Δp_A[b-1]` against future `Δp_A[b+1] = p_A[b+1] - p_A[b]` (and report simultaneous `Δp_A[b] = p_A[b] - p_A[b-1]`), and compare past `p_A[b-1]` against future `p_A[b]`.

### 4. Grouping, uncertainty, and the 4-test primary family
Group all UTC dates appearing in the dataset into merged runs (`gap <= 1 day` across all four sites). For any weighted regression or out-of-sample CV statistic across `G` merged runs with per-run weight totals `W_g`, compute:
- **Leave-one-merged-run-out jackknife SE:** `SE = sqrt(((G - 1) / G) * sum((theta_{-g} - mean(theta_{-g}))^2))`.
- **Kish effective degrees of freedom:** `G_eff = (sum W_g)^2 / sum(W_g^2)`, `df_eff = max(2.0, G_eff - 1.0)`.
- **Familywise error control:** Bonferroni across the 4 primary tests (`ALPHA_EACH = 0.0125`), giving two-sided threshold `p <= 0.0125` for `T1`–`T3` and one-sided positive threshold `p_1 <= 0.00625` for `T4` (exact family alpha budget `<= 0.04375 < 0.05`).

| Primary test | Model / Contrast | Passes primary gate if | Rival guards required for `LISTENER_SUPPORTED` |
| --- | --- | --- | --- |
| **T1 · 10 s Follow** | Weighted OLS of `y_10` on `[1, Δp_B[b-1], p_B[b-1], Δp_A[b-1]]`; estimate `β(Δp_A[b-1])`. | Two-sided `p <= 0.0125` | `p_shift <= 0.0125`; same sign without dominant run; `|β_past| > |β_future|` with `p(β_past - β_future) < 0.05`. |
| **T2 · 10 s Converge (moment)** | Paired slope difference `β(p_A[b-1]) - β(p_H)` in `[1, Δp_B[b-1], p_B[b-1], X]` on hour-matched rows. | Two-sided `p <= 0.0125` | `β(p_A)` has same sign as `T2`; same sign without dominant run; `β(p_A[b-1]) - β(p_A[b])` has same sign as `T2`. |
| **T3 · 10 s Converge (dynamic)** | Paired slope difference `β(p_A[b-1]) - β(p_A_shift)` in `[1, Δp_B[b-1], p_B[b-1], X]`. | Two-sided `p <= 0.0125` | `β(p_A)` has same sign as `T3`; same sign without dominant run; `β(p_A[b-1]) - β(p_A[b])` has same sign as `T3`. |
| **T4 · 60 s Forecast (moment)** | Leave-one-merged-run-out OLS CV MSE reduction `(MSE(Own+H) - MSE(Own+A)) / MSE(Own)` on hour-matched rows, where `Own = [1, p_B[m-1], dp_B, has_m2]`. | One-sided positive `p_1 <= 0.00625` | Positive skill without dominant run AND positive `Own + A` vs `Own` skill (`> 0`). |

### 5. Decision rule and sample floors
- **Sample floors:** Require `G >= 16` merged runs, `df_eff >= 6.0`, `>= 500` distinct 10-second target moments (`T1`), and `G >= 16`, `df_eff >= 6.0`, `>= 200` distinct 60-second target moments (`T4`).
- **Verdicts:**
  1. `INCONCLUSIVE_UNDERPOWERED` if any sample floor fails.
  2. `LISTENER_SUPPORTED` if sample floors pass AND at least one primary test passes both its Bonferroni gate and its prespecified rival guards.
  3. `INCONCLUSIVE_RIVAL_NOT_EXCLUDED` if sample floors pass AND at least one primary test passes its Bonferroni gate, but none passes its rival guards.
  4. `NOT_SUPPORTED` if sample floors pass AND zero of the four primary tests pass their Bonferroni gates.

### 6. Secondary & context benchmarks (NO VOTE)
Reported transparently beside `T1`–`T4` without voting on the verdict: raw 10 s `Converge` (T-1171 form), 60 s CV `Own` vs training mean, `Companion-alone` vs training mean, `Own + A` vs `Own` (both relative to `Own` and on T-2331's training-mean denominator), `Own + GroupMean(A)` vs `Own`, equal-run-weighted / site-run / unclipped `T1` sensitivities, per-site (`BACNH`, `CQSH`, `CBCH`, `KEMFH`) estimates, largest single 60 s miss, and the `S-ONC-BOX` track-level shared-pace benchmark (`CONTEXT_MIN_REG = 20` regular intervals; intraclass likeness `1 - E[(p_1 - p_2)^2] / (2 * Var(p))` across simultaneous pairs, `15°–45°` vs `> 45°`, `2` vs `3+` tracks, `10 min – 3 h` hour-mates `>= 30°`, `1–3 d`, and `> 3 d`).

## What could this study detect?

Before inspecting any real click interval, [`power.py`](power.py) simulated `N_MC = 250` synthetic whole-year encounter realizations (`SEED = 20261231`) directly on the blinded `S-ONC-BOX` skeleton (`1,040` kept tracks, `45` total merged runs, `21,184` candidate 10 s rows, `3,788` candidate 60 s rows, dominant run accounting for `21.1%` of 10 s rows, Kish `df_eff = 10.1`), generating correlated run-level and track-level baselines (`sigma_tr = 0.14`, AR(1) `rho = 0.80`, stationary `sigma = 0.08`, bin measurement noise `sigma_meas = 0.025`), re-running selection, glitch clipping, 1-to-1 hour-mate matching, circular shifting, leave-one-run-out CV, jackknife SEs, Kish `df_eff`, and the full 4-test Bonferroni decision rule (`ALPHA_EACH = 0.0125`) in every draw ([`power.txt`](power.txt)). Zero draws failed or fell below sample floors (`0 / 250` in all 11 scenarios; all proportions divide by all `250` draws). Under three no-listening nulls spanning zero (`r = 0.00`), moderate (`r ≈ 0.43`), and strong (`r ≈ 0.68`) shared encounter pace, null estimates centered at `0.000` and the 4-test familywise false-alarm rate stayed below `5%` in every case (`2.8%`, `4.8%`, and `3.2%`, respectively; naive raw convergence and `Own + A` vs `Own` were rejected during design calibration because they triggered up to `94.8%` and `35.2%` false alarms under shared-pace H0). Under active listening, the 4-test family detected a 10 s follow coupling of `0.05` (attenuated observable slope `+0.028`) in **`76.8%`** of draws, `0.06` (`+0.034`) in **`93.6%`**, and `0.08` (`+0.044`) in **`100.0%`**; 10 s pace convergence of `0.03` per 10 s in **`69.2%`** and `0.04` per 10 s in **`93.6%`**; and T-2331-scale gap-closing of `20%` per 60 s in **`89.2%`** overall and **`78.8%`** even after dropping the dominant `21.1%` run. Under a `20%` random 10 s bin-drop stress test, power at `Follow = 0.06` declined to **`47.6%`** because consecutive 3-bin triples drop by `0.8^3 ≈ 51%`. **Pre-scoring decision:** **proceed.** This design controls false alarms strictly under strong shared encounter pace and reliably detects modest 10 s following (`>= 0.05`–`0.06`) and convergence (`>= 0.04/10 s` or `20%/60 s`). Any `NOT_SUPPORTED` outcome will therefore rule out effects above the observed `98.75%` uncertainty bounds for hunting-click pace at `10 s` and `60 s` on these `S-ONC-BOX` tracks, while explicitly leaving open smaller effects, coda responses, range-restricted close-range reactions, and behavior during the `5`–`10%` omitted crowded files.

## Verification and replay plan

Run from repository root:

```sh
python3 experiments/pacific-pace-follow/score.py --cutoff-check
python3 experiments/pacific-pace-follow/power.py
python3 experiments/pacific-pace-follow/score.py --json experiments/pacific-pace-follow/results.json
```

After scoring once, an independent from-scratch verifier (`experiments/pacific-pace-follow/check.py`) will be written from this plan and [`inputs.sha256`](inputs.sha256) alone (without importing `score.py`) to confirm exact agreement on all counts, exclusions, `T1`–`T4` estimates, jackknife SEs, Kish `df_eff`, p-values, and context benchmarks.
