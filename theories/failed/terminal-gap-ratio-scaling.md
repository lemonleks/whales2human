# T-5003 · Does the log terminal-gap ratio grow or shrink with click count (`n = 4..10`) across oceans?

**Not universal (`HETEROGENEOUS_OR_NULL`):** across the 12 non-overlapping cohorts (`31,381` unique codas), within-date scaling of the log terminal-gap ratio $R_{\text{term}} = \ln(\text{ICI}_{n-1} / \text{median}(\text{ICI}_1 \dots \text{ICI}_{n-2}))$ against $\ln(n - 1)$ fails the pre-registered cross-ocean consistency criteria (`mu_RE = +0.23982`, 95% CI `[+0.03494, +0.44471]`, `p_RE = 0.0218`, `Q = 241.54`, `I^2 = 95.4%`; `9/12` positive, `9` `GROWS`, `1` `SHRINKS`).

- **Owner:** @lebedevilya with Antigravity · **Date:** 2026-12-29 · **PR:** [#5003](https://github.com/DenisSergeevitch/whales2human/pull/5003) · **Frozen plan:** [`plan.md`](../../experiments/terminal-gap-ratio-scaling/plan.md) (`4bdceaae9` / `4bdceaae9da86d67936bad3948d347efc7a8c1eb`)
- **Report & code:** [`report.md`](../../experiments/terminal-gap-ratio-scaling/report.md) · [`results.json`](../../experiments/terminal-gap-ratio-scaling/results.json) · [`score.py`](../../experiments/terminal-gap-ratio-scaling/score.py) · [`check.py`](../../experiments/terminal-gap-ratio-scaling/check.py) · [`render_docs.py`](../../experiments/terminal-gap-ratio-scaling/render_docs.py)
- **Parents:** [T-1762](../current/rhythm-universals.md) (longest final gap across oceans), [T-2471](interior-coda-deceleration.md) (interior deceleration), [T-3551](gap-entropy-scaling.md) (gap-entropy scaling).
- **Stage / scope:** Stage 2 exploratory reanalysis of five familiar public catalogues ([S02](../../SOURCES.md#s02-pacific-codas) Hersh et al. 2022, [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Hersh et al. 2026, [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al. 2024 & DSWP, [S03](../../SOURCES.md#s03-galapagos-codas) Beguš 2026, and [S19A](../../SOURCES.md#s19a-retagged-deployment) **Assayag, Gero, Paradise & Diamant 2026**, *Bioacoustics* & DSWP). Zero listener or semantic claim; `README.md` discovery table and `assets/progress.json` unchanged.
- **Credit for `S782M`:** Hersh et al. 2026 with the Balearic and Hellenic survey teams, CC BY-SA 4.0.

## Correction in review: repeated Mediterranean codas

[T-3340](../../experiments/mediterranean-repeats/README.md) lists 33 codas that stand twice in `S782M`. The frozen filter removed exact duplicates only, so 12 of the listed second copies stayed in. All numbers on this page leave out every listed second copy. This change was made in review, after the outcomes were seen. The frozen run is kept here for comparison and in full in `results.json`.

| | Corrected (leads) | Frozen plan |
| --- | ---: | ---: |
| Codas in 12 cohorts | 31,381 | 31,393 |
| `S782M` codas | 4,439 | 4,451 |
| `S782M` second copies left out as listed | 27 | 0 |
| `S782M` exact duplicates removed | 0 | 15 |
| `S782M_BAL` codas, slope | 2,245, `-0.22162` | 2,256, `-0.22223` |
| `S782M_HEL` codas, slope | 2,194, `-1.00366` | 2,195, `-1.00377` |
| Pooled slope [95% CI] | `+0.23982` `[+0.03494, +0.44471]` | `+0.23977` `[+0.03489, +0.44466]` |
| Verdict | `HETEROGENEOUS_OR_NULL` | `HETEROGENEOUS_OR_NULL` |

## Cross-Ocean Meta-Analysis & Sensitivities

| Analysis | Cohorts (`k`) | Pos / Neg | Sig. (`GROWS` / `SHRINKS`) | RE mean [95% CI] | `p_RE` | `Q` (`I^2`) |
| --- | ---: | --- | --- | --- | ---: | ---: |
| Primary 12 cohorts (`n = 4..10`) | 12 | 9 / 3 | 9 / 1 | `+0.23982` `[+0.03494, +0.44471]` | `0.0218` | `241.54` (`95.4%`) |
| Sensitivity: `S02_FINE_GRID` | 12 | 9 / 3 | 9 / 1 | `+0.24047` `[+0.02902, +0.45193]` | `0.0258` | `239.78` (`95.4%`) |
| Sensitivity: `S02_POST1993` | 11 | 9 / 2 | 6 / 1 | `+0.25754` `[-0.01252, +0.52760]` | `0.0616` | `203.28` (`95.1%`) |
| Sensitivity: `NON_REGULAR_ONLY` (`max/min >= 1.3`) | 12 | 10 / 2 | 7 / 1 | `+0.27163` `[-0.02276, +0.56602]` | `0.0705` | `254.65` (`95.7%`) |

LOCO 12-cohort RE range: `[+0.18096, +0.34751]` (all 12 LOCO CIs strictly > 0: `False`; strictly < 0: `False`).

## Per-Cohort Primary Estimates & `S19A_FOCAL` Validation

| Cohort | Codas (`D` qual.) | Equal-date `beta` [95% CI] | `p_perm` | LODO [min, max] | Class |
| --- | ---: | --- | ---: | --- | --- |
| `S02_REG` | 8,037 (`50`) | `+0.11176` `[+0.05961, +0.17583]` | `0.0005` | `[+0.09438, +0.12831]` | `GROWS` |
| `S02_SH` | 2,449 (`49`) | `+0.46006` `[+0.28470, +0.64978]` | `0.0005` | `[+0.41644, +0.50071]` | `GROWS` |
| `S02_FP` | 2,182 (`26`) | `+0.87312` `[+0.47417, +1.32031]` | `0.0005` | `[+0.79686, +0.97372]` | `GROWS` |
| `S02_PALI` | 1,946 (`15`) | `+0.68958` `[+0.53441, +0.83534]` | `0.0005` | `[+0.65802, +0.74677]` | `GROWS` |
| `S02_PO` | 1,973 (`15`) | `-0.07814` `[-0.19721, +0.04193]` | `0.0080` | `[-0.11684, -0.05360]` | `NULL` |
| `S02_RI` | 1,484 (`19`) | `+0.30110` `[+0.05575, +0.58387]` | `0.0005` | `[+0.22460, +0.35707]` | `GROWS` |
| `S02_SI` | 735 (`16`) | `+0.12468` `[+0.04673, +0.21781]` | `0.0040` | `[+0.09250, +0.14083]` | `GROWS` |
| `S782M_BAL` | 2,245 (`24`) | `-0.22162` `[-0.60387, +0.15786]` | `0.0755` | `[-0.30765, -0.12316]` | `NULL` |
| `S782M_HEL` | 2,194 (`40`) | `-1.00366` `[-1.23069, -0.77447]` | `0.0005` | `[-1.04134, -0.95720]` | `SHRINKS` |
| `S01_EC1` | 6,756 (`74`) | `+0.83906` `[+0.63019, +1.01494]` | `0.0005` | `[+0.81781, +0.89354]` | `GROWS` |
| `S01_EC2` | 849 (`6`) | `+0.18566` `[+0.03916, +0.36477]` | `0.0005` | `[+0.10965, +0.21836]` | `GROWS` |
| `S03_GAL` | 531 (`23`) | `+0.70999` `[+0.33882, +1.10518]` | `0.0005` | `[+0.61027, +0.81377]` | `GROWS` |
| `S19A_FOCAL` *(validation, overlaps S01)* | 1,270 (`13`) | `+0.86545` `[+0.31533, +1.29773]` | `0.0005` | `[+0.79658, +1.10035]` | `GROWS` |
| `S19A_FOCAL_DROP_BOTH` *(sensitivity)* | 1,219 (`12`) | `+0.82566` `[+0.19834, +1.26598]` | `0.0005` | `[+0.74722, +1.07830]` | `GROWS` |

## What to Preserve & Next Decisive Test

- **What to preserve:** Across all 12 non-overlapping cohorts (`31,381` unique codas) plus separate `S19A_FOCAL` (`1,270` codas on 13 dates, from 14 source dates, with `sw106a < 30,625 s` and `tools/coda-pairs.csv` deduplication), scaling of $R_{\text{term}}$ with click count is strongly cohort- and repertoire-dependent (`I^2 = 95.4%`), not a uniform cross-ocean constant.
- **Next decisive test:** Test within-type and within-individual click-count scaling of $R_{\text{term}}$ on independent multi-ocean DTAG recordings with verified single-caller attribution and `n >= 11` click counts.

## Verification

- `python3 -I experiments/terminal-gap-ratio-scaling/score.py --self-test` -> `SELF_TEST PASS`
- `python3 -I experiments/terminal-gap-ratio-scaling/check.py --inputs-dir "$D"` -> `CHECK PASS` for the frozen and the corrected run (independent stdlib recomputation within `1e-9`)
- `python3 -I experiments/terminal-gap-ratio-scaling/render_docs.py --check` -> `RENDER CHECK PASS`
