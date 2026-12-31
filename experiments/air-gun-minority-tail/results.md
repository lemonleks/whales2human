# Upper-Tail and Reacting-Minority Audit of T-2565 Air-Gun Responses

- **Verdict:** `NO_TAIL_EXCESS` (zero of six primary upper-tail contrasts exceed nominal or Bonferroni thresholds; full-reaction power check passes for both delay and pause).
- **Frozen plan (before scoring):** [plan.md](plan.md)
- **Full machine-readable output:** [summary.txt](summary.txt)
- **Programs:** [analyze.py](analyze.py) (primary), [recount.py](recount.py) (independent verifier, zero shared imports)
- **Parent finding and source:** [T-2565](../../discoveries/air-guns.md) ([plan](../air-gun-pause/plan.md), [score](../air-gun-pause/score.txt), [limits](../air-gun-pause/limits.txt)), derived from [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) (JASCO ESRF recordings off eastern Canada, 2015 to 2017, stations `stn13`, `stn15`, `stn17`, `stn19`). Known-faults check on [known-faults.csv](../../tools/known-faults.csv): `0` entries for `S2184E` or `T-2565`.

## Key Findings

1. **Exact T-2565 replay passed.** Recomputing directly from the 9 pinned `.csv.gz` score tables matches all 28/28 contrasts in `score.txt` (14 primary + 14 louder half) within rounding (`max_val_err = 0.000049`, `max_se_err = 0.000049`, `max_z_err = 0.0044`) and matches all 9 `ruled_out` / `not_ruled_out` decisions in `limits.txt`.
2. **No excess mass in the right tail (`NO_TAIL_EXCESS`).** Across 7,965 eligible `heard` recordings (48 calendar weeks) and 5,221 `deaf` control pairs (`leak <= 0.1 dB`; 48 `deaf` shot weeks and 50 donor-whale weeks, giving 49 combined shot weeks for bootstrap/permutation and 50 calendar weeks in the two-way LOWO jackknife union), none of the six primary upper-tail contrasts (`Q90`, `Q95`, `E95` for `delay` and `pause`) passes even the unadjusted nominal screen (`z_jack > 2.24` and `p_boot < 0.0125`), let alone the five-gate Bonferroni rule (`z_jack > 2.64`, `p_boot < 0.00417`, `p_perm < 0.00417`, >= 3/4 stations, LOWO and asymmetry stability).
3. **The weighted mean excludes smaller reacting minorities than upper-tail quantiles.** Because week-clustered standard errors are much larger on tail quantiles than on the cohort mean, the T-2565 weighted `mean` sets tighter minority exclusion bounds than `Q90`, `Q95`, or `E95`:
   - **8 ms delay after every shot:** `mean` excludes a recording-level reacting minority down to **`p* = 0.35`** (`z_deaf = +2.55`, `z_zero = +4.93`; LOWO-stable across all 50 single-week deletions in the two-way union at `p* = 0.50`, `min z_deaf = +3.29`, while `p = 0.35` dips marginally to `min z_deaf = +2.22`). `E95` excludes `p >= 0.50` (`z_deaf = +2.24`), and `Q90`/`Q95` exclude only `p = 1.00`. **Still open:** any reacting minority of **`p <= 0.25`** (10% to 25% of recordings).
   - **1.5 to 5 s pause after 1 shot in 20:** `mean` excludes **`p* = 0.50`** (`z_deaf = +2.34`, `z_zero = +3.19`; LOWO-stable across all 50 two-way deletions only at `p = 1.00`). `Q95` excludes only `p = 1.00` (`z_deaf = +2.47`), while `Q90` and `E95` do not clear `2.24 SE` even at `p = 1.00`. **Still open:** any reacting minority of **`p <= 0.35`** (10% to 35% of recordings).
   - **Week-clustered minorities are harder to exclude:** When reactions are concentrated in a fraction `p` of the 48 `heard` calendar weeks rather than spread uniformly across recordings, between-week jackknife variance rises: for 8 ms delay, `mean` excludes `p = 0.35` (17/48 `heard` weeks) in only 40% of 50 draws (median `z_deaf = +2.08`) and `p = 0.50` (24/48 weeks) in 92% (median `z_deaf = +2.91`); for 1-in-20 pause, `mean` excludes `p = 0.50` in only 38% of draws (median `z_deaf = +2.19`).

---

## Module A: Exact T-2565 Replay

Primary clean cohort (`leak <= 0.1 dB`: 7,965 `heard` recordings across 48 calendar weeks; 5,221 `deaf` pairs across 48 shot weeks and 50 donor-whale weeks; 50 calendar weeks in the two-way jackknife union):

| Contrast (T-2565 weighted mean) | Delay (val +/- SE, z) | Pause (val +/- SE, z) |
| --- | ---: | ---: |
| Heard over nothing | `+0.000599 +/- 0.003831` (`+0.16`) | `-0.001457 +/- 0.004138` (`-0.35`) |
| Heard over deaf | `+0.001982 +/- 0.008860` (`+0.22`) | `-0.005198 +/- 0.007851` (`-0.66`) |
| Planted adds more than shots, over nothing | `+0.072165 +/- 0.007892` (`+9.14`) | `+0.028153 +/- 0.005369` (`+5.24`) |
| Planted adds more than shots, over deaf | `+0.070781 +/- 0.010655` (`+6.64`) | `+0.031894 +/- 0.008164` (`+3.91`) |
| Planted adds (8 ms / 1-in-20) | `+0.072763 +/- 0.005096` (`+14.28`) | `+0.026696 +/- 0.002351` (`+11.35`) |
| T-2565 verdict | `no` | `no` |

All 9 smaller-effect limits in `limits.txt` match identically: `8 ms`, `6 ms`, `5 ms`, `1-in-20`, and `1-in-25` are `ruled_out`; `4 ms`, `3 ms`, `1-in-30`, and `1-in-40` are `not_ruled_out`. The louder-half median cutoff is `18.800000 dB` (3,919 `heard`, 3,210 `deaf`), reproducing T-2565's `no` on both scores.

---

## Module B: Primary Upper-Tail Tests (`heard` vs `deaf`)

Unweighted per-recording scores (`d = s0 / s1` for delay; `p_score = s2` for pause) on the primary clean cohort (`leak <= 0.1 dB`; 48 `heard` calendar weeks), with two-way leave-one-week-out (LOWO) jackknife SE across all 50 union weeks, shot-week block bootstrap across 49 combined shot weeks (`B = 2,000`, `seed = 2026123101`), and within-week block-swap permutation across the same 49 combined shot weeks (`B_perm = 1,000`, `seed = 2026123102`):

| Score | Stat (tier) | Heard | Deaf | Diff (`H - D`) | `SE_jack` | `z_jack` | LOWO range | `95% Boot CI` | `p_boot` | `p_perm` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: |
| Delay | `Q90` (primary) | `+0.487138` | `+0.478506` | `+0.008632` | `0.015407` | `+0.56` | `+0.0039` to `+0.0153` | `[-0.0122, +0.0315]` | `0.2309` | `0.2438` |
| Delay | `Q95` (primary) | `+0.658231` | `+0.658310` | `-0.000080` | `0.021747` | `-0.00` | `-0.0063` to `+0.0054` | `[-0.0419, +0.0367]` | `0.5082` | `0.4995` |
| Delay | `E95` (primary) | `0.049843` | `0.049990` | `-0.000147` | `0.004827` | `-0.03` | `-0.0013` to `+0.0012` | `[-0.0078, +0.0073]` | `0.4953` | `0.5095` |
| Delay | `Q99` (secondary) | `+1.042511` | `+1.067425` | `-0.024914` | `0.030893` | `-0.81` | `-0.0360` to `-0.0130` | `[-0.1084, +0.0556]` | `0.7911` | - |
| Delay | `Q05` (control) | `-0.534199` | `-0.547618` | `+0.013419` | `0.009593` | `+1.40` | `+0.0105` to `+0.0169` | `[-0.0068, +0.0324]` | `0.0825` | - |
| Delay | `Q10` (control) | `-0.430467` | `-0.447483` | `+0.017016` | `0.012846` | `+1.32` | `+0.0138` to `+0.0205` | `[-0.0016, +0.0336]` | `0.0380` | - |
| Pause | `Q90` (primary) | `+0.439341` | `+0.408512` | `+0.030829` | `0.019436` | `+1.59` | `+0.0243` to `+0.0358` | `[-0.0090, +0.0686]` | `0.0705` | `0.1029` |
| Pause | `Q95` (primary) | `+0.635104` | `+0.629887` | `+0.005217` | `0.043859` | `+0.12` | `-0.0115` to `+0.0136` | `[-0.0527, +0.0481]` | `0.4933` | `0.4176` |
| Pause | `E95` (primary) | `0.051099` | `0.049990` | `+0.001108` | `0.009106` | `+0.12` | `-0.0023` to `+0.0025` | `[-0.0082, +0.0084]` | `0.4858` | `0.3886` |
| Pause | `Q99` (secondary) | `+1.139983` | `+1.169662` | `-0.029679` | `0.064128` | `-0.46` | `-0.0488` to `+0.0106` | `[-0.1571, +0.0941]` | `0.6892` | - |
| Pause | `Q05` (control) | `-0.521425` | `-0.511881` | `-0.009544` | `0.015386` | `-0.62` | `-0.0152` to `-0.0052` | `[-0.0263, +0.0137]` | `0.8026` | - |
| Pause | `Q10` (control) | `-0.427986` | `-0.412590` | `-0.015396` | `0.014535` | `-1.06` | `-0.0205` to `-0.0116` | `[-0.0337, +0.0045]` | `0.9410` | - |

**Why raw pause `Q90` is slightly positive (`+0.0308`, `z = +1.59`) without a real tail excess:** The pre-specified covariate diagnostic (`D_COV_ACTIVE_PAUSE`) shows that `heard` recordings contain >= 2 pauses more often than `deaf` recordings (`61.46%`, 4,895/7,965 vs `54.61%`, 2,851/5,221). Because recordings with < 2 pauses are pinned to `0.0`, `heard` has 6.85 percentage points fewer exact zeros than `deaf`. Consistent with reduced zero-inflation rather than a one-sided positive-tail shift, raw `Q90` is slightly higher (`+0.0308`) while lower-tail controls `Q10` (`-0.0154`) and `Q05` (`-0.0095`) are slightly lower; restricted to active-pause recordings (`n_pauses >= 2`), `heard` has **lower** upper quantiles than `deaf` (`Q90` diff `-0.035080`, `z = -1.96`; `Q95` diff `-0.057084`, `z = -1.16`). Similarly, for delay, interval-weighted quantiles (weighted by `w_d`) give `Q90` diff `-0.004594` (`z = -0.21`) and `Q95` diff `-0.003993` (`z = -0.19`).

---

## Module C: Minority-Mixture Exclusion Curve (`p*`)

### C1. Exact Deterministic Recording-Level Mixture (8 ms Delay and 1-in-20 Pause)

Values are `z_deaf` (and `z_zero` for `mean`/`E95`) under the T-2565 exclusion rule (`> 2.24` week-clustered SE):

| Reaction | `p` | `mean` (`z_zero` / `z_deaf`, excl) | `Q90` (`z_deaf`, excl) | `Q95` (`z_deaf`, excl) | `E95` (`z_zero` / `z_deaf`, excl) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8 ms delay | `0.10` | `+1.61` / `+0.59` (no) | `-0.06` (no) | `+0.68` (no) | `+0.52` / `+0.51` (no) |
| 8 ms delay | `0.15` | `+2.40` / `+1.00` (no) | `+0.15` (no) | `+0.95` (no) | `+0.76` / `+0.75` (no) |
| 8 ms delay | `0.20` | `+3.12` / `+1.39` (no) | `+0.38` (no) | `+1.12` (no) | `+0.99` / `+0.98` (no) |
| 8 ms delay | `0.25` | `+3.78` / `+1.79` (no) | `+0.66` (no) | `+1.26` (no) | `+1.22` / `+1.21` (no) |
| 8 ms delay | `0.35` | `+4.93` / `+2.55` (**yes**) | `+1.25` (no) | `+1.68` (no) | `+1.66` / `+1.64` (no) |
| 8 ms delay | `0.50` | `+6.33` / `+3.64` (**yes**, LOWO) | `+1.78` (no) | `+2.22` (no) | `+2.27` / `+2.24` (**yes**) |
| 8 ms delay | `1.00` | `+9.14` / `+6.64` (**yes**, LOWO) | `+3.40` (**yes**, LOWO) | `+3.55` (**yes**, LOWO) | `+3.82` / `+3.77` (**yes**, LOWO) |
| 1-in-20 pause | `0.10` | `+0.98` / `+1.00` (no) | `-1.24` (no) | `+0.10` (no) | `+0.12` / `+0.12` (no) |
| 1-in-20 pause | `0.15` | `+1.28` / `+1.17` (no) | `-0.92` (no) | `+0.28` (no) | `+0.22` / `+0.22` (no) |
| 1-in-20 pause | `0.20` | `+1.58` / `+1.34` (no) | `-0.76` (no) | `+0.41` (no) | `+0.32` / `+0.32` (no) |
| 1-in-20 pause | `0.25` | `+1.86` / `+1.51` (no) | `-0.67` (no) | `+0.57` (no) | `+0.42` / `+0.42` (no) |
| 1-in-20 pause | `0.35` | `+2.42` / `+1.84` (no) | `-0.27` (no) | `+0.91` (no) | `+0.61` / `+0.61` (no) |
| 1-in-20 pause | `0.50` | `+3.19` / `+2.34` (**yes**) | `+0.28` (no) | `+1.35` (no) | `+0.88` / `+0.88` (no) |
| 1-in-20 pause | `1.00` | `+5.24` / `+3.91` (**yes**, LOWO) | `+1.86` (no) | `+2.47` (**yes**) | `+1.68` / `+1.69` (no) |

Note why `mean` beats `Q90`/`Q95`/`E95` and why `p <= 0.25` stays open for 8 ms delay: for `mean`, `z_zero` already clears `2.24` at `p = 0.15` (`+2.40`) and reaches `+3.78` at `p = 0.25`, so the exclusion bottleneck is the `deaf`-control standard error (`se_deaf = 0.0091` vs `se_zero = 0.0047`).

### C2, C3, and C4: Finite-Sample MC, Week-Clustered Minorities, and Smaller Effects

- **C2 (Recording-level Bernoulli(`p`) MC, 50 reps):** Matches C1 closely. For 8 ms delay `mean`, pass rate is `0%` at `p <= 0.20`, `4%` at `p = 0.25` (`med z = +1.75`), `86%` at `p = 0.35` (`med z = +2.45`), and `100%` at `p >= 0.50`. For 1-in-20 pause `mean`, pass rate is `0%` at `p <= 0.25`, `6%` at `p = 0.35` (`med z = +1.77`), `56%` at `p = 0.50` (`med z = +2.33`), and `100%` at `p = 1.00`.
- **C3 (Week-clustered minority MC, 50 reps):** Clustering reactions into `round(48 * p)` calendar weeks inflates week-jackknife SE and lowers exclusion power: for 8 ms delay `mean`, pass rate drops to `40%` at `p = 0.35` (17 weeks, `med z = +2.08`) and `92%` at `p = 0.50` (24 weeks, `med z = +2.91`); for 1-in-20 pause `mean`, pass rate is `38%` at `p = 0.50` (`med z = +2.19`).
- **C4 (Smaller planted sizes from `scores/planted/`):**
  - `6 ms` delay: `p* = 0.50` via `mean` (`z_deaf = +2.50`), `1.00` via `Q95`/`E95`, `NONE` via `Q90`.
  - `5 ms` delay: `p* = 1.00` via `mean` (`z_deaf = +2.67`, LOWO-stable), `NONE` via all tail stats.
  - `1-in-25` pause: `p* = 1.00` via `mean` (`z_deaf = +2.78`, LOWO-stable), `NONE` via all tail stats.
  - `4 ms` delay and `1-in-30` pause: `NONE` across all stats.

---

## Module D: Secondary Strata and Negative Controls

- **By station (`stn13`, `stn15`, `stn17`, `stn19`):** No station shows an upper-tail excess above `2.24 SE` against either all-station `deaf` or station-matched `deaf`. The largest single-station tail z-scores are `stn19` pause `Q90` vs all `deaf` (`+2.14`, dropping to `+0.65` vs `stn19` `deaf`, while `stn19` pause `Q95` vs `stn19` `deaf` is `-0.27`) and `stn17` delay `Q95` vs `stn17` `deaf` (`+2.17`, vs all `deaf` `+1.16`).
- **Louder half (`>= 18.8 dB`, 3,919 `heard` across 48 weeks vs 3,210 `deaf` across 46 shot weeks; 48 combined shot weeks in bootstrap, 50 calendar weeks in two-way LOWO jackknife):** No upper-tail excess on either score. Primary upper-tail contrasts (`H - D`, `z_jack`, LOWO min to max, most influential week `wk_infl`):
  - `delay`: `Q90` `+0.012553` (`z = +0.47`, LOWO `+0.006817` to `+0.023155`, `wk_infl = 105175`), `Q95` `+0.004008` (`z = +0.12`, LOWO `-0.010783` to `+0.014734`, `wk_infl = 105216`), `E95` `+0.000878` (`z = +0.17`, LOWO `-0.002269` to `+0.001979`, `wk_infl = 105216`).
  - `pause`: `Q90` `+0.036191` (`z = +1.10`, LOWO `+0.024407` to `+0.044933`, `wk_infl = 105166`), `Q95` `+0.020015` (`z = +0.73`, LOWO `+0.010707` to `+0.028824`, `wk_infl = 105177`), `E95` `+0.004450` (`z = +0.96`, LOWO `+0.002254` to `+0.005163`, `wk_infl = 105166`).
  - Secondary `Q99`, `Q05`, `Q10` LOWO bounds and influential weeks are recorded in [summary.txt](summary.txt) (`D_LOUD_STAT`). Minority exclusion `p*` on the louder half: `delay mean = 0.35`, `pause mean = 1.00`.
- **Click-band leakage cohort (`leak > 0.1 dB`, 5,086 `heard` vs 4,252 `deaf`, non-verdict):** `heard - deaf` is negative across all upper-tail metrics (`delay`: `Q90 -0.008347`, `z = -0.51`; `Q95 -0.035659`, `z = -0.94`; `E95 -0.006838`, `z = -1.53`; `pause`: `Q90 -0.020675`, `z = -0.49`; `Q95 -0.020616`, `z = -0.58`; `E95 -0.003496`, `z = -0.68`). Relative to the clean cohort, `delay Q95` shifts slightly downward in `heard` (`+0.6582` to `+0.6492`) and upward in `deaf` (`+0.6583` to `+0.6848`), while `pause Q95` rises in both groups (`+0.6351` to `+0.7308` in `heard`; `+0.6299` to `+0.7514` in `deaf`), yielding no positive `heard` upper-tail surplus in the leakage stratum.
- **Negative Control D2 (`deaf`-vs-`deaf` week-split null check, 200 splits):** Across 200 random halves of `deaf` shot weeks, the observed two-way jackknife `z_jack` across the six primary tail statistics had mean `+0.012` to `+0.085`, empirical `sd(z_jack)` between `0.57` and `0.83`, and observed one-sided exceedance shares of `0.000` to `0.010` above `2.24` (0 to 2 of 200 splits) and `0.000` to `0.005` above `2.64` (0 to 1 of 200 splits). With 200 splits and donor-whale weeks shared across halves, these figures describe the observed finite-sample spread (no anti-conservative inflation observed here) rather than establishing exact asymptotic calibration.

---

## Limits and Scope

- **Whales that kept clicking only.** As in T-2565, recordings require at least 100 click intervals spanning at least 20 shots inside an 11-minute window. Whales that fell silent for more than 10 s or swam out of range are absent from these tables; this audit does not establish that air guns are harmless.
- **Repeating, phase-locked reactions only.** Reactions occurring once per 11 minutes, at varying lags, or with arrival-phase drift exceeding 1.2 s are attenuated in the T-2565 scores and planted reactions.
- **Model-dependent sensitivity.** In the uniform C1 mixture, the first tested fractions passing the mean criterion were 35% for the 8 ms delay and 50% for the one-in-20 pause. At 50% for pauses, the mean passed in 28 of 50 recording-level simulations (C2) and 19 of 50 week-clustered simulations (C3). These grid points do not establish an upper bound on the proportion of reacting whales.
- **Reproducing the primary gates.** Both programs apply the strict threshold 0.025 / 6 to (1 + count) / (1 + draws). With 2,000 bootstrap draws the largest passing count is 7. With 1,000 permutations it is 3. The parenthetical counts of 8 and 4 in the frozen plan omit the plus-one correction. This clarification leaves the scores and verdict unchanged.
- **Not an independent biological dataset.** This is a pre-specified distributional reanalysis of the already-published T-2565 score tables.

---

## Offline Reproduction

Standard library Python 3.11+ only, zero network access:

```sh
OMP_NUM_THREADS=1 nice -n 10 python3 -I -B experiments/air-gun-minority-tail/analyze.py --no-write
OMP_NUM_THREADS=1 nice -n 10 python3 -I -B experiments/air-gun-minority-tail/recount.py
```

Expect `NO_WRITE_CHECK PASS: 0 differences from summary.txt` and `RECOUNT PASS: verified 318/318 data lines (100.0%, 0 skipped, 0 mismatches)` (exact data-line count verified by `recount.py`).
