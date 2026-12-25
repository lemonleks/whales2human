# Plan: Does the last hunting buzz of a dive open slower off the Azores and Norway? (Cross-ocean replication of T-2660)

**Status:** Frozen before downloading or scoring any external data file.  
**Owner:** @QuiltyVal  
**Parent tracks:** [T-2660](../../theories/current/last-tactic.md) (`#2660`, merged 2026-12-24) and [T-1176](../../theories/failed/last-buzz.md) (`#1176`)  
**Branch:** `research/last-buzz-opening`

## 1. Question, closest result, shared encounters, and distinguishing observation

In `T-2660`, Zaffina et al.'s Dominica feeding buzzes (`S590Z`, 2014–2018 DSWP, 20 whales, 243 dives) showed a strong excess of long build-ups ("ramp-ups") on the last buzz of a dive even after controlling pre-buzz and post-buzz vertical motion (`+11.2 pts, p = .0026`). However, a post-score check (`review.py`) found that the entire excess sat in the **slow opening clicks before the buzz passed 15 Hz** (median first 5 gaps: `0.156 s` on last buzzes vs `0.125 s` on others; `+8.3 pts` before 15 Hz vs `+3.8 pts, p = .184` after 15 Hz). `T-2660` §Next explicitly specifies the decisive replication test:

> *"On tags in neither release, with the raw clicks at hand: fix where a buzz begins, for example at the first three gaps faster than 15 clicks a second, and ask whether its opening is slower before the end of a dive, with the motion before and after known. If the last buzz shows no excess there, or the second to last shows the same one, the lead is gone."*

**Closest result, shared encounters, and distinguishing observation:** The closest results are `T-2660` (`last-tactic.md`) and `T-1176` (`last-buzz.md`); **this test shares zero encounters with either release** (`S590Z` Dominica 2014–2018 and CETI 2024 are completely excluded). Comparing the fixed `15 Hz`-onset opening (`open_gap_15`) and post-`15 Hz` build-up (`ramp_15_s`) against pre-`15 Hz` lead-in (`leadin_15_s`), under **both pre-buzz and post-buzz vertical motion**, and side by side with the **penultimate buzz placebo (`left == 1`)** separates four explanations:

1. **Genuine terminal-buzz slowing/tactic:** `open_gap_15` (and/or `ramp_15_s`) is slower/longer on `LAST` buzzes beyond pre+post vertical motion, persists in complete/multi-buzz dives, and does **not** appear on the penultimate buzz (`left == 1`).
2. **Detector-cut / pre-15 Hz lead-in artifact:** `leadin_15_s` (or `open_gap_cut` from the `0.2785 s` cut) is longer on `LAST` buzzes, while `open_gap_15` and `ramp_15_s` after the objective `15 Hz` onset are null.
3. **Terminal ascent confound:** `open_gap_15` appears slower under pre-buzz motion only, then collapses once post-buzz vertical motion (`vz_after`, `vz_after^2`, `heading_down_after`) is added.
4. **Slow dive-end drift:** `open_gap_15` is slower on the penultimate buzz (`left == 1`) at a similar size and significance as on the last buzz (`left == 0`).

Note on scope: Feeding buzzes are echolocation prey-pursuit signals, and the outcome is the caller's own end of foraging in that dive. No listener claim is tested, and neither `README.md` nor `assets/progress.json` is edited.

## 2. Pinned external inputs (zero overlap with `S590Z`)

All 5 files stay outside Git and are verified against [inputs.sha256](inputs.sha256) before scoring:

- **Cohort 1 (Primary) — `S429C` clean non-Dominica baseline tags** (Marques et al. 2024 supplement `f35af43`):
  - `ListOfTagsUsed.txt` — SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` (118 unexposed tags; filter strictly to `location != "Dominica"` = 86 tags, excluding all sonar-exposed tags and all Dominica tags).
  - `clall.txt` — SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` (per-click `sss` time and depth `z`, positive downward).
- **Cohort 2 (Secondary cross-ocean replication) — `S101B` + `S243C` Northern Norway males** (Isojunno & Miller 2018, *Frontiers in Ecology and Evolution*, 28 tags):
  - `Data_Sheet_1.ZIP` — SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5` (internal `IsojunnoMiller_2018_btab.csv` SHA-256 `23bf8dd42abd08d3535e000504d25b77a7b0f4cd8f226d878baa098356c44c57` and `IsojunnoMiller_2018_ltab.csv`).
  - `data_sheet_2.zip` — SHA-256 `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` (`C_table_sw05_*.mat` raw click times `sfromtot`).
  - `data_sheet_3.zip` — SHA-256 `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` (`C_table_sw17_*.mat` raw click times `sfromtot`).

## 3. Cohort definitions, features, and motion covariates

### Cohort 1: `S429C` non-Dominica (`location != "Dominica"`)
1. Sort clicks per tag stably by `sss`, dropping exact/non-increasing timestamps (`t[i] <= t[i-1]`).
2. Segment dives at silence gaps `>= 480.0 s`. Keep foraging dives with `>= 100` clicks and `max(z) >= 250.0 m`.
3. Partition clicks within each dive into contiguous rapid runs separated by gaps `g >= 0.2785 s` (Tønnesen 2018 / Zaffina cut). Keep runs `[a, b]` (inclusive click indices) with `>= 20` clicks and mean depth `>= 100.0 m` as the dive's buzz list (`k = 1, 2, ...`, `LAST` = final buzz of the dive, `left` = number of later buzzes in the dive).
4. Within each qualifying run `[a, b]`, locate the first index `i_hz` where **3 consecutive gaps are `< 1/hz` seconds** (for `hz = 15` primary; `10` and `20` sensitivity) and `b - i_hz >= 5`. Define:
   - **`open_gap_15` (Primary `P1`):** `median(g[i15 : i15 + 5])` (median of the first 5 gaps starting at the fixed 15 Hz onset; larger = slower opening).
   - **`ramp_15_s` (`S1`):** `t[i_peak] - t[i15]`, where `i_peak` is the first index `i in [i15, b - 5]` minimizing the 5-gap rolling median `median(g[i : i + 5])`.
   - **`leadin_15_s` (`S2a`):** `t[i15] - t[a]` (pre-15 Hz lead-in inside the `0.2785 s` run).
   - **`open_gap_cut` (`S2b`):** `median(g[a : a + 5])` (opening directly from the `0.2785 s` cut).
   - **`dur_15_s` (`S3a`):** `t[b] - t[i15]`; **`dur_cut_s` (`S3b`):** `t[b] - t[a]`.
   - `10 Hz` and `20 Hz` onset sensitivities: `open_gap_10`, `ramp_10_s`, `open_gap_20`, `ramp_20_s`.
5. Motion covariates (`z` positive downward, rising = negative `vz`):
   - `vz_before`: `(z_hi - z_lo) / (t_hi - t_lo)` using the earliest and latest clicks in `[t[a] - 30.0, t[a] - 2.0]` within the same dive (requiring `>= 2` clicks and `t_hi - t_lo >= 5.0 s`; if unsatisfied, fallback to `[t[a] - 60.0, t[a] - 2.0]`, else `NaN`).
   - `vz_after`: `(z_hi - z_lo) / (t_hi - t_lo)` using the earliest and latest clicks in `[t[b] + 2.0, t[b] + 30.0]` within the same dive (requiring `>= 2` clicks and `t_hi - t_lo >= 5.0 s`; if unsatisfied, fallback to `[t[b] + 2.0, t[b] + 60.0]`, else `NaN`). Buzzes with zero later clicks in the dive are flagged `silent_terminal = True` and counted separately.
   - `vz_inside`: `(z[b] - z[a]) / (t[b] - t[a])` (descriptive sensitivity).
   - **Pre-only covariate set (7, verbatim `T-2660`):** `ln(k)`, `time_in_dive = t[a] - t_dive_start`, `depth = mean(z[a:b+1])`, `depth_rel = depth - max_earlier_buzz_depth` (`0` for `k = 1`), `vz_before`, `vz_before^2`, `heading_down_before = (vz_before > 0)`.
   - **Pre+post covariate set (10, PRIMARY baseline, verbatim `T-2660`):** the 7 pre-only covariates + `vz_after`, `vz_after^2`, `heading_down_after = (vz_after > 0)`.
6. Eligibility: retain tags with `>= 10` total qualifying `>= 20`-click buzzes before motion filtering; for each scored model/subset, retain tags with `>= 1` scored `LAST` (or target placebo) buzz, `>= 2` scored non-target buzzes, and `>= 2` dives with scored buzzes. Clean-dive guard: dive's last click ends `>= 60.0 s` before the tag's final click. Multi-buzz-dive guard: dives with `>= 2` buzzes in the dive's buzz list.

### Cohort 2: `S101B` + `S243C` Northern Norway males (28 tags)
1. Parse raw click times `sfromtot` (sorted unique) from `C_table_<tag>.mat` inside `data_sheet_2.zip` and `data_sheet_3.zip`. Segment dives at silence gaps `>= 480.0 s`.
2. Load audited buzzes from `IsojunnoMiller_2018_btab.csv` (skip blank/`NA` `ind`; require finite `sfromtot`, `duration > 0`, `depth_mean`, `vspeed_mean`). Assign each buzz to its containing dive (midpoint inside `[t_start, t_end]`, or within `±5.0 s`). Define `k`, `time_in_dive`, `depth_rel`, `LAST`, and `left` on all matched audited buzzes in the dive (sorted by `sfromtot`) before click-run matching.
3. Partition each dive's raw clicks at `g >= 0.2785 s` and match each `btab` buzz `[s, s+d]` to the run overlapping `[s - 0.5, s + d + 0.5]` with the largest overlap duration (require `>= 20` clicks and valid `15 Hz` onset with `b - i15 >= 5`). Compute exact same features (`open_gap_15`, `ramp_15_s`, `leadin_15_s`, `open_gap_cut`, `dur_15_s`, `dur_cut_s`, `10/20 Hz` sensitivities) plus audited `btab_duration` and `btab_rMax`.
4. Covariates:
   - **Core (7, `T-2660`-analogous):** `ln(k)`, `time_in_dive`, `depth_mean`, `depth_rel`, `vspeed_mean`, `vspeed_mean^2`, `heading_down = (vspeed_mean > 0)`.
   - **Enhanced motion (11, primary Norway model):** Core + `ltab` first-half vertical velocity `vz_h1`, second-half vertical velocity `vz_h2` (endpoint slope of 0.5-s `duration == 0.5` bins whose center falls inside `[s, s+d/2)` and `[s+d/2, s+d]`, requiring `>= 2` bins per half), `log1p(odba_rms)`, and `sqrt(pitch_var)`.
   - Clean-dive guard: dive's last click ends `>= 60.0 s` before the tag's final click. Date-cluster sensitivity groups tags by `tag[:8]`.

## 4. Statistical model (exact `T-2660` score test + excess)

- Binary target `y = (feature > median(feature))` across the scored table (for `btab_rMax`, report both `> median` and `< median` since faster = lower gap).
- Standardize continuous covariates `(x - mean) / std` (`ddof = 0`; constant columns set to `0.0`); prepend tag one-hot indicators `A = [I_tag, z]`.
- Fit Newton-Raphson logistic regression (`ridge = 1e-6 * N` on all coefficients, step cap `max(|step|) <= 5.0`, tolerance `1e-9`).
- WLS residualization of `LAST` on `A` with weights `v = p * (1 - p)` and ridge `1e-9 * I`: `U_u = sum_{i in tag u} (LAST[i] - (A @ gamma)[i]) * (y[i] - p[i])`.
- One-sided sign-flip `p` (`sum U >= obs`, testing slower/longer opening): exact `2^K` enumeration if `K <= 22`, else `100,000` Monte Carlo sign flips (`seed = 20261225`). Two-sided `p` reported alongside.
- Excess in percentage points: refit logistic on `~LAST` rows only (keeping the full-table standardization), predict `e = P(y = 1 | A[LAST])`, `excess = 100 * sum(y[LAST] - e) / count(LAST)`. Tag-cluster bootstrap 95% CI (`10,000` resamples, `seed = 20261225`) and leave-one-tag-out minimum excess (`loo`).
- Continuous check: WLS/OLS regression of `ln(feature)` on `[I_tag, z, LAST]` (reported as `pct_shift = (exp(beta_last) - 1) * 100%`, tag sign-flip `p`, bootstrap 95% CI).
- **Mandatory penultimate placebo (`left == 1`):** exclude `left == 0` rows, restrict to dives with `>= 2` buzzes (`left >= 1`), treat `left == 1` as the target event, and run the identical model.

## 5. Frozen verdict rules

Coverage gate on Primary Cohort 1 (`S429C` non-Dominica, `P1` pre+post motion): `>= 10` qualifying tags AND `>= 80` qualifying `LAST` buzzes. (If Cohort 1 misses this gate, Cohort 2 Norway with `>= 15` tags and `>= 150` `LAST` buzzes is reported as primary-available with the caveat that `ltab` covers within-buzz `vz_h1`/`vz_h2` rather than post-buzz search clicks.)

- **`SUPPORTED`:** Primary `P1` (`open_gap_15 > median`, pre+post motion) satisfies ALL of:
  1. `excess >= +5.0` pts, one-sided `p <= 0.025`, `loo >= +2.5` pts, and `> 50%` of tags with `U_u > 0`;
  2. persists in clean dives (`>= +4.0` pts) and multi-buzz dives (`>= +4.0` pts);
  3. penultimate placebo does NOT replicate it (`penult_excess < 0.5 * last_excess` OR `penult_p > 0.05`).
- **`FAIL`:** Primary `P1` fails the support gates (`excess < +5.0` pts OR `p > 0.05` OR fails penultimate placebo with `penult_excess >= 0.5 * last_excess` and `penult_p <= 0.05`) AND (`95% CI upper bound < +11.2` pts OR `excess <= 0` with `p > 0.20`).
- **`INCONCLUSIVE`:** Any other outcome (missed coverage gate, wide CI spanning both `0` and `+11.2` pts, or sharp statistically significant disagreement between Cohort 1 and Cohort 2).

## 6. Verification

- `experiments/last-buzz-opening/score.py --self-test`: synthetic ascent-confound trap, detector-cut trap, planted true signal (with null penultimate), and 200-world null/power calibration.
- `experiments/last-buzz-opening/check.py`: zero-shared-code pure-Python stdlib verifier (no NumPy, no SciPy) that re-reads all 5 inputs from disk (including pure `struct`+`zlib` MATLAB v5 parsing), verifies all SHA-256 digests, re-runs Cohort 1 and Cohort 2 models via Gaussian elimination, and confirms exact count agreement and `< 1e-6` numerical match on `expected`, `excess`, and `sum(U_u)`.
