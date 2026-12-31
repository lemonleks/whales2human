# T-5002 · Coda duration vs. click-count allometry across five multi-ocean catalogues

@lebedevilya with Antigravity · [#5002](https://github.com/DenisSergeevitch/whales2human/pull/5002) · 2026-12-29 · Verdict: **`SUBLINEAR_COMPRESSION`** · [Frozen plan](../../experiments/coda-duration-allometry/plan.md) (`cd96102380`) · [Full report](../../experiments/coda-duration-allometry/report.md) · [Scorer](../../experiments/coda-duration-allometry/score.py) · [Independent verifier](../../experiments/coda-duration-allometry/check.py)

> **Scope & independence note:** Exploratory cross-catalogue reanalysis of five familiar public sperm-whale coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues), [S03](../../SOURCES.md#s03-galapagos-codas), and [S19A](../../SOURCES.md#s19a-retagged-deployment), crediting Assayag et al. 2026 / DSWP). No discovery row or progress bar is changed, and no caller-intent, listener-response, or linguistic claim is made.

## Claim and result

Within canonical recording dates across **`4 <= n <= 10`** click codas, total coda duration scales **sub-linearly** with click-interval count `ln(Duration) ~ alpha * ln(n - 1)` across **`12` non-overlapping cross-ocean cohorts** (**31,374** deduplicated codas after excluding the 12 `S782M` [T-3340](../../experiments/mediterranean-repeats/README.md) second markings — 2,245 `BAL` and 2,194 `HEL` — across 360 effective within-date variance dates; frozen exact-match baseline including those 12 rows: 31,386 codas, 2,256 `BAL` and 2,195 `HEL`):

- **Random-effects meta-analysis (`alpha - 1.0`):** `alpha_RE = 0.5061` (`delta_RE = -0.4939`, 95% CI `[-0.7253, -0.2625]`, `z = -4.1829`, `p = 2.878e-05`), rejecting isometric scaling (`alpha = 1.0`) in favor of **Menzerath-Altmann duration compression** *(frozen exact-match comparison: `alpha_RE = 0.5059`, `delta_RE = -0.4941`, 95% CI `[-0.7256, -0.2626]`, `z = -4.1831`, `p = 2.876e-05`)*.
- **Cohort breakdown and heterogeneity (`Q = 576.41`, `I^2 = 98.1%`; frozen exact-match `Q = 577.01`, `I^2 = 98.1%`):** **10/12** cohorts have `alpha < 1.0` (**9/12** at `p_flip < 0.05`). Only two cohorts exceed `1.0`: Pacific Regular `S02_REG` is isometric (`alpha = 1.0481`, 95% CI `[+0.9604, +1.1286]`, `p = 0.2795`), and Mediterranean Hellenic Trench `S782M_HEL` is super-linear (`alpha = 1.4273`, 95% CI `[+1.2767, +1.5465]`, `p = 4.000e-04`; frozen exact-match `alpha = 1.4272`).
- **LOCO stability:** Dropping any one of the 12 cohorts leaves `alpha_RE` in `[0.4224, 0.5730]` (`delta_RE` in `[-0.5776, -0.4270]`, all 12 negative) *(frozen exact-match: `[0.4222, 0.5730]`)*.
- **Sensitivities:** Negative `delta_RE` persists under `S02_fine_grid` (`alpha_RE = 0.4973`, `p = 2.380e-05`; frozen exact-match `0.4971`), `S02_post1993` (`alpha_RE = 0.4853`, `p = 6.670e-05`; frozen exact-match `0.4851`), `S02_REG_omit_2000_04_09` (`alpha_RE = 0.5083`, `p = 6.616e-05`; frozen exact-match `0.5081`), and `S02_numeric_coda_number` (`alpha_RE = 0.5093`, `p = 1.880e-05`; frozen exact-match `0.5091`). Retaining the 12 T-3340 second markings (frozen exact-match baseline) yields `alpha_RE = 0.5059` (`p = 2.876e-05`). Across the 7 `S02` clans alone, `alpha_RE = 0.6018` (`p = 0.0027`).
- **Separate `S19A_FOCAL` validation (Assayag et al. 2026 / DSWP):** Across canonical `14` ISO dates (`sw106a < 30,625 s`, `tools/coda-pairs.csv` deduplicated, `n = 1,200`, `13` effective dates), `alpha = -0.3409` (exact sign-flip `p = 7.324e-04`, 95% bootstrap CI `[-0.7651, +0.0671]`); dropping both rows of dual-focal pairs gives `alpha = -0.3779` (`n = 1,219`, exact `p = 0.0015`).

## Per-cohort summary (T-3340 excluded)

| Cohort | Codas | Eff Dates | `alpha` | 95% Boot CI | `p_flip` | Class |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| `S02_FP` | 2,182 | 26 | +0.9788 | [+0.7038, +1.2459] | 0.8848 | Isometric / NS |
| `S02_PALI` | 1,946 | 15 | +0.0596 | [-0.0286, +0.1271] | 6.104e-05 | Sub-linear |
| `S02_PO` | 1,973 | 15 | +0.3178 | [+0.2440, +0.3845] | 6.104e-05 | Sub-linear |
| `S02_REG` | 8,037 | 50 | +1.0481 | [+0.9604, +1.1286] | 0.2795 | Isometric / NS |
| `S02_RI` | 1,484 | 19 | +0.6159 | [+0.4311, +0.8469] | 0.0123 | Sub-linear |
| `S02_SH` | 2,449 | 50 | +0.6358 | [+0.5309, +0.7302] | 9.999e-05 | Sub-linear |
| `S02_SI` | 735 | 16 | +0.6072 | [+0.5396, +0.6572] | 6.104e-05 | Sub-linear |
| `S782M_BAL` | 2,245 | 26 | -0.2758 | [-0.5247, +0.0138] | 9.999e-05 | Sub-linear |
| `S782M_HEL` | 2,194 | 40 | +1.4273 | [+1.2767, +1.5465] | 4.000e-04 | Super-linear |
| `S01_EC1` | 6,749 | 74 | -0.1619 | [-0.4130, +0.0993] | 9.999e-05 | Sub-linear |
| `S01_EC2` | 849 | 6 | +0.3014 | [+0.1660, +0.4827] | 0.0312 | Sub-linear |
| `S03_GAL2023` | 531 | 23 | +0.4553 | [+0.3028, +0.6376] | 2.000e-04 | Sub-linear |
| `S19A_FOCAL` (validation) | 1,200 | 13 | -0.3409 | [-0.7651, +0.0671] | 7.324e-04 | Sub-linear (exact flip) |

*(Frozen exact-match comparison for `S782M`: `S782M_BAL` `2,256` codas, `alpha = -0.2775`, 95% CI `[-0.5251, +0.0138]`, `p_flip = 9.999e-05`; `S782M_HEL` `2,195` codas, `alpha = +1.4272`, 95% CI `[+1.2767, +1.5464]`, `p_flip = 4.000e-04`; overall `31,386` codas, `alpha_RE = 0.5059`.)*

## Strongest competing explanation & next step

Within-date duration-vs-click-count scaling mixes **within-coda-type elasticity** with **cross-type repertoire composition** (for example, Dominica's slow 5-click `1+1+3` codas vs. faster 6–10-click codas, or Hellenic Trench's fast 4-click codas vs. slower multi-click codas, which drives `I^2 = 98.1%`).

**Next:** Test whether sub-linear duration compression holds **within single identified callers** and **within-coda-type or within-rhythm-family subsets** on independent caller-attributed multi-ocean recordings.
