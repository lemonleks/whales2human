# T-2947 · Does Dive-Bottom Acoustic Foraging Activity Forecast Ensuing Surface Recovery Silence? (`S429C`)

- **PR:** [#2947](https://github.com/DenisSergeevitch/whales2human/pull/2947) (`@kviz781`)
- **Stage:** Stage 3 (single-whale dive-to-surface recovery forecast across 7 regions; zero listener claim)
- **Frozen plan:** [`experiments/s429c-inter-dive-surface-pause/plan.md`](../../experiments/s429c-inter-dive-surface-pause/plan.md) (committed and pushed at `fc5a4647b` before scoring)
- **Verdict:** **`NOT_SUPPORTED`** — across `665` consecutive deep-dive pairs from `102` listed `S429C` tags across `7` regions, adding bottom-phase foraging-pause fraction (`pause_frac`) and mean regular search-click pace (`mean_ln_ici`) to dive duration (`ln(dive_dur)`) and maximum depth (`max_dive_z_km`) worsened out-of-region forecasts of the ensuing **inter-dive silence between clicks** (`ln(surface_gap)`, which includes ascent/descent transit since the last click occurs at a median depth of ~`515 m`; `P1 LORO dMSE = -0.001036`, `-1.15%`, `4/7` regions positive, exact `p_region = 0.8125`, `p_shift = 0.8403`).

## 1. Motivation and Scope

Consecutive deep foraging dives in `S429C` are separated by inter-dive silences between clicks (`600 < surface_gap <= 3600 s`). Note that this interval is a **silence between clicks, not time at the surface**: because whales stop clicking at depth (median last-click depth ~`515 m`) and resume clicking during descent, the interval includes both ascent/descent transit and surface time. Earlier work on the same table ([T-1862](breath-ahead.md)) showed that this inter-dive silence grows with the depth of the preceding hunt rather than its length. Here we tested whether dive-level acoustic summaries — bottom-phase click pauses (`> 2.5 s`) and regular search-click pace (`mean_ln_ici`) — improve out-of-region (`LORO`) forecasts of the ensuing inter-dive silence beyond dive duration and maximum depth.

## 2. Dataset, Filtering, and Verification

- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed):
  - `clall.txt` (`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`)
  - `ListOfTagsUsed.txt` (`4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`)
- **Uniform `usual()` filter:** Applied uniformly to every tag. Dives split at raw-click gaps `> 600 s`, keeping consecutive deep-dive pairs (`max_dive_z >= 200 m`, `max_dive_z_next >= 200 m`, `dive_dur >= 300 s`, `600 < surface_gap <= 3600 s`, `>= 30` usual intervals in `(0.20, 2.50] s`, `>= 20` bottom clicks at `z >= 0.75 * max_dive_z` spanning `>= 60 s`).
- **Self-test & independent verification:**
  - `score.py --self-test`: synthetic null gave `dMSE = -0.000717` (`-0.70%`, `p_shift = 0.7624`); planted `+0.25` acoustic effect gave `dMSE = +0.114266` (`+55.34%`, `p_shift = 0.0099`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 5 CV evaluations and exact `p_region` values to `max abs diff = 1.092e-13 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

| Evaluation | Groups / Pairs | `MSE_M0` | `MSE_M1` | `dMSE` | `%dMSE` | Pos / Total | `p_region` / `p_tag` | `p_shift` / 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`P1` LORO (listed)** | **7 reg / 665** | **0.090326** | **0.091363** | **`-0.001036`** | **`-1.15%`** | **4 / 7** | **`p_reg = 0.8125`** | **`p_sh = 0.8403`** |
| `G1` LOTO (listed) | 102 tags / 665 | 0.073849 | 0.071793 | `+0.002057` | `+2.78%` | 54 / 102 | `p_tag = 0.1722` | `[-0.000740, +0.004902]` |
| `G2a` LORO (`+pause_frac`) | 7 reg / 665 | 0.090326 | 0.090294 | `+0.000032` | `+0.04%` | 4 / 7 | `p_reg = 0.9688` | — |
| `G2b` LORO (`+mean_ln_ici`) | 7 reg / 665 | 0.090326 | 0.090596 | `-0.000270` | `-0.30%` | 4 / 7 | `p_reg = 0.9688` | — |
| `G3` LOTO (all `clall.txt`, incl. 29 sonar-exposed unlisted tags) | 131 tags / 869 | 0.087788 | 0.083516 | `+0.004272` | `+4.87%` | 73 / 131 | `p_tag = 0.0307` | `[+0.000457, +0.007992]` |

### Per-Region LORO `dMSE` (`P1`, Listed Tags)

| Region | Dive Pairs | `dMSE` |
| --- | ---: | ---: |
| Azores | 255 | `-0.008653` |
| Delaware | 13 | `-0.002107` |
| Dominica | 177 | `+0.003122` |
| GoM | 109 | `+0.000740` |
| Kaikoura | 18 | `+0.017585` |
| Mediterranean | 41 | `+0.000800` |
| Norway | 52 | `-0.018742` |

## 4. What to Preserve

- Across 7 global regions, neither dive-bottom foraging-pause fraction (`G2a +0.04%`) nor mean regular search-click pace (`G2b -0.30%`) generalizes out-of-region to forecast the ensuing inter-dive silence between clicks beyond dive duration and max depth (`P1 -1.15%`, `p_reg = 0.8125`, `p_sh = 0.8403`), nor does the listed-tag LOTO gain reach significance (`G1 +2.78%`, `p_tag = 0.1722`).
- All `29` unlisted tags added in `G3` (`+4.87%`, `p_tag = 0.0307`) are among the [32 sonar-exposed tags](../../experiments/unlisted-tags/README.md) excluded from `ListOfTagsUsed.txt`, and `G3` was evaluated by LOTO rather than LORO, so regional baseline differences or sonar-exposure effects are possible explanations rather than a universal undisturbed acoustic-to-silence coupling.
- Because `S429C` measures silence between clicks (including transit from ~`515 m` median last-click depth) rather than true time at the surface, any future physiological recovery test should use direct surface-time / breath counts and stroke-rate/ODBA energy expenditure rather than inter-dive click-gap proxies (cf. [T-1862](breath-ahead.md), which showed on this same table that inter-dive click silence grows with dive depth rather than dive length).
