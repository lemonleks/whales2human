# Minimum ICI compresses beyond i.i.d. order-statistic chance across multi-ocean coda catalogues (with high tempo-linked heterogeneity)

- **Status:** `COMPRESSES_BEYOND_IID` (exploratory reanalysis of five familiar public catalogues; no discovery or progress bar changed).
- **Evidence:** [Plan](../../experiments/min-ici-refractory-floor/plan.md) · [Report](../../experiments/min-ici-refractory-floor/report.md) · [Scorer](../../experiments/min-ici-refractory-floor/score.py) · [Independent verifier](../../experiments/min-ici-refractory-floor/check.py) · [Doc generator](../../experiments/min-ici-refractory-floor/render_docs.py) · [Results JSON](../../experiments/min-ici-refractory-floor/results.json).

## Summary

Across **12 non-overlapping cohorts** (`S02` 7 Pacific clans, `S782M` Balearic & Hellenic Mediterranean, `S01` Dominica `EC1`/`EC2`, `S03` Galápagos 2023; `31,374` retained `4..10`-click codas across `360` effective dates), the within-date slope of exact order-statistic-adjusted minimum ICI ($\Delta_{\min} = \ln(\min\text{ICI}) - E_{\text{iid}}(n - 1)$) on $\ln(n - 1)$ is:

- **Primary 12-cohort random-effects slope:** `-0.3387` (95% CI `[-0.5699, -0.1076]`, `p = 0.0041`, **9/12** cohorts negative with 8/9 negative CIs strictly below 0, LOCO `[-0.4399, -0.2758]`).
- **Raw `ln(min_ICI)` slope:** `-0.7248` (95% CI `[-0.9522, -0.4974]`, `p = 4.184e-10`, `11/12` negative) — roughly half is pure i.i.d. order-statistic scaling and `-0.3387` is excess compression.
- **Sensitivities & validation:**
  - Terminal-excluded `min_ICI_no_last`: pooled RE slope `-0.2092` (`[-0.4262, +0.0077]`, `p = 0.0587`, `9/12` negative — attenuated, CI narrowly crosses zero).
  - `S02` fine-grid (T-3399 coarse rows excluded): `-0.2955` vs full `S02` `-0.2773` (post-1993: `-0.3501`).
  - Separate `S19A_FOCAL` DTAG validation (`1,224` codas, `13` tag-days): `-1.0467` (`[-1.5336, -0.6137]`, `p = 0.0068`; `no_last` `-0.7958`).

## Key Caveat

Cross-cohort heterogeneity is very high (`Q = 279.19`, `I^2 = 96.1%`). The fastest-click cohorts — `S782M_HEL` (median `min_ICI = 34.2 ms`, `beta_delta = +0.8473`) and `S02_RI` (median `47.0 ms`, `beta_delta = +0.0061`) — do not compress beyond i.i.d. chance, suggesting that a local refractory floor near `30–45 ms` may cap compression in fast dialects even while slower-baseline cohorts compress strongly with click count.

## Next

Test whether cohort-level excess compression scales with baseline `min_ICI` headroom above `30–45 ms` in independent multi-whale coda catalogues with known caller identities.

## T-5199, 31 December 2026, tempo sensitivity

The [tempo audit](../../experiments/min-ici-tempo-norm/results.md) reproduces the original slope. After dividing each gap by its own coda mean and rebuilding the reference, the pooled interval excludes a negative slope half as large as the original estimate. The shortest, average and longest gaps often shorten together. A test of a physiological floor still needs a comparison that preserves whole-call tempo and applies the same normalization to simulated calls.
