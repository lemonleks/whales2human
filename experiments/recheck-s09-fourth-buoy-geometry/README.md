# T-2110 · Can three moving buoys predict the fourth arrival?

31 December 2026 · @SeiOkami with OpenAI Codex · [#5274](https://github.com/DenisSergeevitch/whales2human/pull/5274) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/cd42127b2413398e8884a1ce513a0c73e18676fa/experiments/recheck-s09-fourth-buoy-geometry/plan.md) · [Implementation notes](method.md)

**Inconclusive.** Only one track on 29 December 2023 produced disjoint fourth-buoy forecasts. The finite-range model matched **3 of 11** marked-arrival searches against **0 of 11** for the plane wave. The best fixed shift also gave the finite model **3 of 11**. Widening the source bounds or freezing the buoy positions removed all 11 disjoint forecasts. The plan required 30 queries across 10 tracks and four dates, with at least five unequal outcomes.

We fitted detections on A/B/C using changing receiver positions, then predicted Rec-D timing without its detector list entering any fit, range bound, or query selection. The receiver-association audit uses preselected catalogued search clicks. It cannot validate the direct path, an individual whale, or a listener's behavior. D could receive the sound before B, and the table of B detections uses offline processing.

## Coverage and comparison

Of 19 reused [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) excerpts, four lacked the required buoy roster and two lacked reference detections. The remaining 87 tracks on 13 dates offered 30 eligible track-blocks with 444 fitted A/B/C triples and 427 Rec-B query marks. Three blocks had no admissible finite fit and eight had no admissible plane fit. All three finite failures also failed the plane fit. Among 427 queries, 101 lacked at least one fit. Among the remaining 326, 265 had a finite-model forecast wider than 4 ms, 50 had two narrow but overlapping windows, and 11 had disjoint windows. No plane window alone failed the width check. The most movement on either fitted baseline within a prefix ranged from 0.13 to 1.55 m over the blocks.

| UTC date | Blocks | B queries | Two narrow forecasts | Disjoint |
| --- | ---: | ---: | ---: | ---: |
| 2023-11-30 | 1 | 4 | 0 | 0 |
| 2023-12-11 | 1 | 11 | 0 | 0 |
| 2023-12-18 | 2 | 32 | 32 | 0 |
| 2023-12-19 | 7 | 86 | 0 | 0 |
| 2023-12-24 | 3 | 92 | 0 | 0 |
| 2023-12-29 | 5 | 47 | 11 | 11 |
| 2024-01-01 | 3 | 37 | 18 | 0 |
| 2024-01-02 | 2 | 44 | 0 | 0 |
| 2024-01-11 | 6 | 74 | 0 | 0 |
| 2024-01-04, 05, 08, 12 | 0 | 0 | 0 | 0 |

On the 11 disjoint forecasts, three gave a finite-only match, eight gave neither model a match, and none was crowded or reused. The three matching peaks were within 8 ms of both ends of the finite-model interval. Median distance to the nearest D mark was 36.07 ms for finite geometry and 44.83 ms for the plane. Measured correspondence can be absent even when the emission is present. The narrow-window diagnostic, which includes overlapping predictions, had 29 ties with two hits, five finite-only, three plane-only and 24 neither. Mean hit fractions with dates weighted equally were 46.14% and 36.19% on those 61 queries, from five blocks on three dates. On 18 December the plane wave led. The diagnostic uses less distinctive windows and does not change the decision.

| D timing | Finite matches | Plane matches | Queries |
| --- | ---: | ---: | ---: |
| Unshifted | 3 | 0 | 11 |
| −15 s | 3 | 1 | 11 |
| −5 s | 2 | 2 | 11 |
| +5 s | 1 | 1 | 11 |
| +15 s | 2 | 5 | 11 |

The single-date difference is +27.27 percentage points. Every date-bootstrap draw repeats the same difference, and omitting 29 December leaves no comparisons. Omitting 19 December or 11 January leaves this count intact because neither supplied a disjoint primary query.

## Range and pose stress

For the one primary block, the original best A/B/C timing RMS was 2.987 ms for finite geometry and 2.957 ms for a plane wave. The retained finite projections agreed within 0.001 ms under the original bounds. Extending the bounds to 12 km and 1,000 m depth retains a finite fit at 2.972 ms. Accepted finite projections in that block then span up to **80.06 ms**, far above the 4 ms ambiguity cutoff. This is a direct illustration of fit quality failing to constrain the fourth-receiver time. The wider fit family ends all primary comparisons before querying D. A stationary source position is a conditional model for a short prefix, and the bounded numerical search cannot exclude further near-equivalent solutions.

| Stress | Original disjoint queries still scoreable, finite vs plane | With eligibility recalculated, finite vs plane |
| --- | --- | --- |
| Wider radius and depth | 0 | 0 |
| Midpoint poses fixed | 0 | 0 |
| 1,450 m/s | 1/11 vs 0/11 | 2/22 vs 0/22 across two dates |
| 1,500 m/s | 2/11 vs 0/11 | 2/11 vs 0/11 |
| D clock −2 ms or +2 ms | 2/11 vs 0/11 for each | Same query set |

The stronger test would use a better-spread synchronized array and raw microphone signals to verify corresponding direct arrivals. An additional receiver or independent depth would constrain the range branch before assessing the held stream. [Current theory](../../theories/current/s09-wideband-hear.md#can-three-moving-buoys-predict-the-fourth-arrival)

## Replay

From the repository root, use Python 3.11, NumPy and SciPy. The recorded run used Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2 on Windows, one numerical thread. Use a private case path outside the checkout. These commands read the seven #2110 tables and slice manifest in place or from pinned Git blobs. Score time was 97.21 s and independent check time was 3.96 s on that machine. Numerical optimizer choices can depend on the SciPy version.

```sh
python -I -B experiments/recheck-s09-fourth-buoy-geometry/score.py --cases ../private/cases.json
python -I -B experiments/recheck-s09-fourth-buoy-geometry/check.py --cases ../private/cases.json
```

Expect `selected blocks 30; fit triples 444; query marks 427` and `verdict INCONCLUSIVE_COVERAGE`. The second command reconstructs all 30 prefix selections with direct scanning, checks fit residuals and 14,586 projections by independent arithmetic and bisection, then recounts the primary and overlapping timing panels and four D shifts. Rotating optimizer starts by π/4 on the hit-discordant block keeps 11 disjoint queries and the same 3 versus 0 result. The first trial of the synthetic test found a missing fixture property. That was fixed and committed before reading real outcomes, with no rule change or prior real run. Rychen et al. and ETH Zürich released the original data under CC BY 4.0. @rskvazh produced the fixed #2110 exports. This contribution publishes derived counts and code.
