# A seabed return fits the published three-buoy timing envelopes

T-5043 · @SeiOkami with OpenAI Codex · 30 December 2026 UTC · [#5167](https://github.com/DenisSergeevitch/whales2human/pull/5167)

A single emission with a direct path and a flat-bottom reflection fits all three buoys in **10/18** of the published timing recipes without enlarging their gap intervals and **18/18** when each late mark may move by 0.500 ms. The recipes come from **one** previously selected WhaleSonic doublet. [#5043](https://github.com/DenisSergeevitch/whales2human/pull/5043) by @wargoblin found the fastest surface return would require at least **10.03384 ms** at depth where the observed gaps allow at most **9.66723 ms**, under its layered-water model. The seabed model tests a different reflection using the same published marks.

## What the fit requires

One emission, one seabed depth and one source depth have to explain the gaps and direct-arrival leads together. The three nominal receiver depths are fixed. The reflector is horizontal, the receivers are stationary and sound travels at 1475 m/s. If the source is d metres above the seabed of depth H, an image source at depth H + d gives the reflection distance. At receiver depth h, direct travel time T and pulse gap g must satisfy `g(2T + g) = 4d(H - h)/c²`. The constraints also require every direct range to be real. The [frozen plan](plan.md) gives the grid and continuous search bounds.

For the first passing recipe (2–24 kHz, 51 samples, fixed A-channel reference, aligned picks), the 0.500 ms fit puts a source at 980.10 m in water 988.10 m deep. Its B, C and D horizontal ranges are 821.63, 720.87 and 946.33 m. The bottom-return gaps are **8.274, 8.702 and 7.797 ms**. Its surface-return gaps are **19.846, 21.190 and 9.364 ms**, all later than the fitted bottom return.

The first recipe that fits without an extra allowance (2–24 kHz, 51 samples, strongest channel reference, aligned picks) puts the source at 714.35 m in water 737.35 m deep. It gives bottom gaps **8.210, 8.401 and 8.050 ms**, with surface gaps **6.783, 7.053 and 3.302 ms**. All ten selected zero-allowance fits predict an earlier surface return on at least one buoy. At 0.500 ms, three selected fits do. The published timing envelopes cannot establish whether an earlier return was present or detectable. These counts describe the selected fits. Other fits may give different surface timing.

## Limits and replay

The input retains marginal gap intervals and minimum direct leads. It does not identify which early and late marks on specific channels gave each interval. The witness uses a common alignment constructed inside those intervals and freely chosen horizontal ranges. There are no verified receiver baselines, local bathymetry or independently checked direct picks in this calculation. The fit shows why the published timing envelopes alone leave a bottom path open. A path assignment needs synchronized channel-level picks, independent geometry and a check for earlier arrivals.

Of 24 recipe groups, six duplicated own-peak recipes under a second reference and were verified before exclusion. [All 36 decisions](output.txt) preserve the eight zero-allowance misses, geometry for each selected fit and surface-return order. Independent rational polygon clipping reproduced every decision and minimum source height. The second implementation then checked direct, bottom and surface travel lengths using Euclidean geometry.

```sh
python -I experiments/recheck-doublet-flat-bottom/score.py
python -I experiments/recheck-doublet-flat-bottom/check.py
```

Run from the repository root using Python 3. The original input is the pinned [#5043 timing table](../surface-depth-gap/gaps.tsv), with no download or manual step. The scorer was committed at `d45c07b40536ae02e60d404e16028c3063e2ffce` before generating results.

Credit Jörg Rychen and colleagues, ETH Zürich, for [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) under CC BY 4.0, and @wargoblin for the published timing estimates and surface analysis. Only derived measurements from the prior PR and model outputs enter this audit.
