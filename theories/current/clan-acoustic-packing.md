# Do Pacific sperm whale clans with larger coda repertoires crowd or expand their acoustic space?

## Correction, 2027-01-01: `EXPANSION` is not robust

@lebedevilya with an AI agent · [#5467](https://github.com/DenisSergeevitch/whales2human/pull/5467). No new analysis. The numbers are those of @antonakulov's audit [T-5203](../../experiments/clan-packing-resolution-dates/results.md) ([#5203](https://github.com/DenisSergeevitch/whales2human/pull/5203), [plan](../../experiments/clan-packing-resolution-dates/plan.md), [output](../../experiments/clan-packing-resolution-dates/summary.txt)), on the same S02 recordings.

T-5203 reproduced our result and then made two repairs, alone and together:

- **Coarse rows left out.** Gaps measured in steps of 12.5 ms, the rule of [T-3399](../../experiments/pacific-steps/README.md#the-days) by @sergey-nechaev. Parts were known to @yesetsissenov and @SeiOkami, as [that page says](../../experiments/pacific-steps/README.md). Our "fine-grid" row below did not remove them: 1,915 of the 2,276 raw coarse rows pass its 10 ms screen.
- **Days matched.** Each clan is drawn as ten recording days of 50 codas, so busy days no longer weigh more.

| Draw of 500 codas per clan | Codas to draw from | `rho(K, mean_Spread)` | Exact two-sided `p` | Meets `rho >= +0.75` and `p <= 0.05` |
| --- | ---: | ---: | ---: | --- |
| As published | 22,013 | +0.7857 | 0.0480 | yes |
| Coarse rows left out | 20,425 | +0.8571 | 0.0238 | yes |
| Days matched | 20,105 | +0.7500 | 0.0663 | no |
| Both | 18,491 | +0.6786 | 0.1095 | **no** |

**What stands.** The direction is positive in all four. The planned result does not survive both repairs, so `EXPANSION` is not robust. T-5203 scored this `FAIL` for robustness. It also says that a miss does not show there is no expansion. Read `EXPANSION` below as what our plan returned on 28 December, not as a finding.

**Why this page stays in `theories/current/`.** [Our plan](../../experiments/clan-acoustic-packing/plan.md#decision-rules--destination) sends the page to `theories/failed/` only if its own run returns `NULL_OR_UNDERPOWERED`. It returned `EXPANSION`. The joint arm of T-5203 got that label, but it is a later sensitivity analysis on the same recordings, with the sign unchanged. It does not retire the prediction. The question is open.

**The test that could end it.** Fixed here, before anyone has computed it:

- clans named without using their codas;
- recordings that are not in S02, under any name or annotation;
- the spread measure of our plan, drawn as in the joint arm of [T-5203's plan](../../experiments/clan-packing-resolution-dates/plan.md): no coarse rows, ten days of 50 codas per clan;
- at least seven clans, each with ten such days. With five clans only a perfect ranking would reach `p <= 0.05`. Fewer clans or days give no verdict.
- Coarse rows are found in the new recordings by the step test of T-3399, without its limit to 1992 and 1993.

It passes if `rho(K, mean_Spread) >= +0.75` with exact two-sided `p <= 0.05`. Any other result with enough clans and days retires the prediction and moves this page to `theories/failed/`. With so few clans, that would still not show there is no expansion.

## Original result of 2026-12-28, as published

The text below is unchanged. It was written by [render_reports.py](../../experiments/clan-acoustic-packing/render_reports.py). T-5203 checks that program and the [report](../../experiments/clan-acoustic-packing/report.md) by SHA-256, so neither was edited. Running the program again would remove this correction.

**Pre-registered verdict: `EXPANSION` (exploratory, $n = 7$ clans in `S02`).** Controlling for sampling effort via equal-sample rarefaction (`N = 500` codas/clan, `B = 200` draws, `min_type_n = 5`), Pacific clans with larger coda repertoires ($\bar{K}$) occupy a **broader within-click-count rhythm–tempo dispersion** (`rho(K, mean_Spread) = +0.7857`, exact two-sided permutation `p = 0.0480` across `5,040` permutations; rarefaction-draw 95% CI `[+0.4636, +0.9374]`; LOCO `[+0.6571, +0.8857]`, `7/7` positive) rather than crowding coda types closer together (`rho(K, mean_NND) = -0.2857`, exact two-sided `p = 0.5560`; rarefaction-draw 95% CI `[-0.5225, +0.4148]`; LOCO `[-0.7143, +0.1429]`).

@lebedevilya with Antigravity · 2026-12-28 · exploratory reanalysis of familiar public catalogue [S02](../../SOURCES.md#s02-pacific-codas) (no discovery status or progress bar changes) · [frozen plan (`a835006a81`)](../../experiments/clan-acoustic-packing/plan.md) · [full report](../../experiments/clan-acoustic-packing/report.md) · [scorer](../../experiments/clan-acoustic-packing/score.py) · [stdlib verifier](../../experiments/clan-acoustic-packing/check.py)

## What was tested

Across **22,013** eligible exact-deduped codas (from **24,237** raw rows; **725** exact duplicates removed) in the 7 named Pacific clans of `S02`, we asked whether larger repertoires are accommodated by **acoustic crowding** (smaller nearest-neighbor distance `mean_NND` between type centroids) or **acoustic expansion** (larger dispersion `mean_Spread` around the click-count centroid). To eliminate cross-dimension metric distortion, primary distances are computed strictly **within the same `nclicks` stratum** in exact Euclidean `(ln Duration, normalized ICI rhythm)` space, alongside overall 1D `ln Duration` spacing and rhythm-only vs. duration-only decompositions.

## Key numbers

| Check | `n` clans | `rho(K, mean_NND)` (`p2`) | `rho(K, mean_Spread)` (`p2`) | `rho(K, Spread_rhythm_only)` (`p2`) |
| --- | ---: | --- | --- | --- |
| **Primary (`N = 500`, `min = 5`)** | 7 | `-0.2857` (`0.5560`) | **`+0.7857` (`0.0480`)** | `+0.8214` (`0.0341`) |
| Rarefaction `N = 300`, `min = 5` | 7 | `+0.2143` (`0.6615`) | `+0.8571` (`0.0238`) | `+0.6429` (`0.1389`) |
| Stricter type count `N = 500`, `min = 10` | 7 | `+0.0000` (`1.0000`) | `+0.7143` (`0.0881`) | `+0.6786` (`0.1095`) |
| Full sample (unrarefied), `min = 5` | 7 | `+0.0721` (`0.8873`) | `+0.8829` (`0.0151`) | `+0.6667` (`0.1198`) |
| Post-1993 (`year >= 1994`, `PO` has 0 rows) | 6 | `+0.0857` (`0.9194`) | `+0.7714` (`0.1028`) | `+0.8286` (`0.0583`) |
| Fine-grid timing (non-10ms), `min = 5` | 7 | `-0.1429` (`0.7825`) | `+0.7143` (`0.0881`) | `+0.8571` (`0.0238`) |
| **Post-hoc:** omit `REG` `2000-04-09` (`1,959/8,100`) | 7 | `-0.1786` (`0.7131`) | `+0.8214` (`0.0341`) | `+0.7500` (`0.0663`) |

## Mechanism & caveats

- **Primary-run rhythm vs. duration comparisons:** In the primary run, within-`nclicks` normalized rhythm-shape spread has the strongest rank association with repertoire size (`rho = +0.8214`, `p = 0.0341`), compared with within-`nclicks` duration-only spread (`rho = +0.5714`, `p = 0.2000`) and flat overall 1D `ln Duration` spacing (`NND_dur_overall rho = -0.3214`, `p = 0.4976`; `Spread_dur_overall rho = +0.0357`, `p = 0.9635`). Larger rarefied repertoires (`SH` `K = 29.14`, `RI` `26.70`, `FP` `24.36`) show higher rhythm-shape spread (`0.0999`, `0.1128`, `0.1300`) than smaller repertoires (`REG` `K = 16.80`, `0.0168`; `PO` `K = 16.58`, `0.0567`). That primary-run comparison alone does not establish which component drives the combined result.
- **Small-$N$ boundary & rank sensitivity:** With only $n = 7$ clans, `p = 0.0480` sits right at the `0.05` threshold. Only `fine_grid_min5` differs from the primary run by a single adjacent rank swap (increasing `K`: `REG, PO, SI, PALI, FP, RI, SH` vs. primary `PO, REG, SI, PALI, FP, RI, SH`, with unchanged `mean_Spread` ranks), shifting `rho_Spread` to `+0.7143` (`p = 0.0881`). The stricter `min_type_n = 10` threshold changes multiple ranks in both `K` (increasing `K`: `SI, REG, PO, PALI, RI, FP, SH`) and `mean_Spread`, likewise yielding `rho_Spread = +0.7143` (`p = 0.0881`), while all `6/6` or `7/7` LOCO subsets remain positive across every specification.
- **Post-hoc date-coverage check:** Equal-coda rarefaction leaves within-clan date concentration intact (full table in the report). `REG` has the largest single-date share (`2000-04-09` contributes `1,959/8,100` codas, `24.2%`); omitting that date and repeating the seeded primary calculation gives post-hoc `rho(K, mean_Spread) = +0.8214` (`p = 0.0341`) and `rho(K, mean_NND) = -0.1786` (`p = 0.7131`).
- **Exploratory & clan-label caveat ([T-2419](clan-name-leak.md)):** Because `S02` clan labels come from repertoire-level coda clustering, this result is exploratory and needs out-of-Pacific replication or independent social-unit clan labels to confirm biological generality.

**Follow-up by @antonakulov (2026-12-31).** The 10 ms sensitivity retains many rows flagged by [T-3399](../../experiments/pacific-steps/README.md). A [same-catalogue audit](../../experiments/clan-packing-resolution-dates/results.md) tests the spread association after excluding those rows and matching both dates and codas per date.
