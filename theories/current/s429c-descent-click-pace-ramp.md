# T-2943 · Within-Dive Initial-Descent Depth–Click-Pace Scaling Across Seven Regions (`S429C`)

- **PR:** [#2943](https://github.com/DenisSergeevitch/whales2human/pull/2943) (`@kviz781`)
- **Stage:** Stage 3 (within-dive descent echolocation scaling across 7 regions; zero listener claim)
- **Frozen plan:** [`experiments/s429c-descent-click-pace-ramp/plan.md`](../../experiments/s429c-descent-click-pace-ramp/plan.md) (committed and pushed at `3f9ff1f2a` before scoring)
- **Verdict:** **`DESCENT_DEPTH_COUPLED`** (with key scope limit: depth, elapsed time since clicking began, and time since leaving the surface are not separated within this 300 s window) — during the first `300 s` of deep foraging descents (`max_dive_z >= 200 m`, net downward travel `>= 50 m`), sperm whales systematically **accelerate** their regular search clicks as descent progresses (`b_tag = -1.4743 ln ICI / km`, or ~`13.7%` shorter ICI per `100 m` as the combined descent change across depth and elapsed time; `111/117` listed tags negative, `p_tag = 0.0001`, `p_shift = 0.0020`, `95% CI [-1.6133, -1.3262]`, `6/7` regions negative with equal-region mean `-1.2986`), and the slope strengthens under the strict-transit guard (`z <= 0.75 * max_dive_z`: `b_tag = -1.7148`, `p_tag = 0.0001`, `p_shift = 0.0020`).

## 1. Motivation and Scope

Earlier `S429C` tests showed that depth-matched ascent vs. descent click pace is lower on ascent only in strict transit ([T-2463](ascent-descent-click-pace.md)), while within the foraging bottom phase (`z >= 0.75 * max_dive_z`), instantaneous depth does not consistently drive regular search-click pace ([T-2677](../failed/s429c-bottom-depth-click-pace.md)). Here we test the **initial descent** directly: as a sperm whale descends from the surface toward the mesopelagic foraging layer or seafloor, does its regular search-click interval (`ln ICI`) scale systematically with instantaneous depth (`depth_km`), and does that scaling survive strict-transit filtering (`z <= 0.75 * max_dive_z`), rank correlation, and inclusion of unlisted tags?

## 2. Dataset, Filtering, and Verification

- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed):
  - `clall.txt` (`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`)
  - `ListOfTagsUsed.txt` (`4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`, 118 listed tags across 7 regions)
- **Uniform `usual()` filter:** Applied uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`). Dives split at raw-click gaps `> 600 s`, keeping dives with `max_dive_z >= 200 m`. Consecutive retained usual clicks within a dive require `z >= 0` and `0.20 < ici <= 2.50 s`.
- **Descent window (`P1`):** Intervals with `t_mid <= t_start + 300 s`, requiring `>= 30` intervals and net downward travel `z_last - z_first >= 50 m`.
- **Self-test & independent verification:**
  - `score.py --self-test`: AR(1) null `b_tag = -0.0164` (`p_tag = 0.1531`, `p_shift = 0.1493`); planted `+0.40 / km` recovers `b_tag = +0.3836` (`p_tag = 0.0001`, `p_shift = 0.0050`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all counts, all 4 cohort slopes, and the equal-region mean to `max abs diff = 2.220e-16 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

| Cohort / Guard | Tags | Dives | Intervals | `b_tag` (`ln ICI / km` or `rho`) | Pos / Total | `p_tag` | `p_shift` | 95% Tag Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`P1` (300 s descent OLS, listed)** | **117** | **826** | **351,320** | **`-1.4743`** | **6 / 117** | **`0.0001`** | **`0.0020`** | **`[-1.6133, -1.3262]`** |
| `G1` (strict transit `z <= 0.75 z_max`) | 117 | 818 | 303,805 | `-1.7148` | 6 / 117 | `0.0001` | `0.0020` | `[-1.8808, -1.5388]` |
| `G2` (within-dive Spearman `rho`) | 117 | 826 | 351,320 | `-0.5358` | 7 / 117 | `0.0001` | `0.0020` | `[-0.5815, -0.4859]` |
| `G3` (all `clall.txt` tags OLS) | 149 | 1,067 | 426,576 | `-1.2004` | 12 / 149 | `0.0001` | `0.0020` | `[-1.3468, -1.0403]` |

### Regional Breakdown (Primary `P1`, 7 Listed Regions; Equal-Region Mean `b_region = -1.2986`, `6/7` Negative)

| Region | Tags | Mean `b_tag` (`ln ICI / km`) | Pos / Neg Tags |
| --- | ---: | ---: | ---: |
| Azores | 29 | `-1.5962` | 0 / 29 |
| Delaware | 7 | `-1.2948` | 1 / 6 |
| Dominica | 32 | `-1.6518` | 0 / 32 |
| GoM | 26 | `-1.7115` | 0 / 26 |
| Kaikoura | 6 | `-1.4239` | 0 / 6 |
| Mediterranean | 8 | `-1.4618` | 0 / 8 |
| Norway | 9 | `+0.0497` | 5 / 4 |

## 4. Interpretation and Limits

1. **Confounder limit — depth, time since clicking began, and time since leaving the surface are not separated:** Within the first `300 s` of descent, whales sink steadily, so instantaneous depth and elapsed time since the first click are nearly collinear (median within-dive correlation `r = 0.995` across the `826` dives; time alone gives `-0.159 / 100 s` with `111/117` tags negative, and circular shifting does not separate them). The `-1.4743 ln ICI / km` (~`13.7%` shorter ICI per `100 m` of descent; `-1.7148` in strict transit `z <= 0.75 * max_dive_z`) is therefore the **combined change** across depth, time since clicking began, and time since leaving the surface. Post hoc between-dive comparisons within the same whale at matched time since clicking began (reported in review by `@solucas1` and `@DenisSergeevitch`) leave roughly half the slope tied to depth (`-0.70` to `-0.79 / km`), mostly via the depth at which clicking starts, which still leaves time since leaving the surface open.
2. **Untested physical mechanism (zero listener claim):** Two-way acoustic range closure as whales descend toward the deep scattering layer or seafloor is **one untested explanation** for this descent acceleration (contrasting with the flat bottom-phase depth slope in [T-2677](../failed/s429c-bottom-depth-click-pace.md)).
3. **Norway exception:** The sole non-negative region is Norway (`+0.0497`, 5 positive / 4 negative tags), where foraging adult males dive over steeper continental-shelf canyons and variable bathymetry; because `S429C` lacks local seafloor depth (`bathymetry`), we cannot separate water-column depth from altitude above bottom.
4. **What would falsify or refine this:** Replicating on independent tagged deployments with full continuous depth records starting at the surface (to separate time since leaving the surface from depth) and synchronous seafloor altitude (`altitude = bottom_depth - whale_depth`) to test whether `ln ICI` tracks range-to-bottom rather than pressure depth or elapsed descent time, and whether the Norway exception disappears once altitude replaces depth.
