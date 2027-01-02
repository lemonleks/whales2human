# T-1374 follow-up (#2314) · Millisecond quantization and long-even codas

[Plan](quantization-plan.md) · [T-1374 result](../../theories/current/inner-clock.md) · @SeiOkami · 23 December 2026 · [PR #2314](https://github.com/DenisSergeevitch/whales2human/pull/2314)

The plan was committed first as [e6fc33c](https://github.com/SeiOkami/whales2human/commit/e6fc33cbb05961f4a2cfd1a7753deba6367eeb1d). This is an exploratory reanalysis of spent S02 dates, not an independent confirmation.

## Result

The pinned S02 Pacific v2 table (SHA-256 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf) reproduces 75 eligible groups, 1,629 calls and 32 dates under T-1374's long-even rules. The equal-date point estimate for lag-1 minus lag-5 correlation is **+0.03400264**, matching the earlier descriptive value of about +0.034. The secondary lag-1 minus lag-2 estimate is **+0.00231736**, matching T-1374's near-zero result.

For an additional nearest-millisecond rounding of click times, each ICI can move by at most 1 ms. The certified independent-per-gap superset gives:

| Contrast | Stored-data estimate | Certified enclosure |
| --- | ---: | ---: |
| Lag 1 minus lag 5 | +0.03400264 | [−0.57867794, +0.60859464] |
| Lag 1 minus lag 2 | +0.00231736 | [−0.57878258, +0.57458141] |

The original binary replay excluded 36 rows with a date string of the wrong length, 8,218 outside the 5–10-click range, 1,097 gap-median outliers, 4,779 retained calls in groups below the eight-call floor, and 8,478 remaining calls outside the long-even stratum. The replay prints those exclusion reasons by date. The enclosure crosses zero for both contrasts. It is therefore **inconclusive about sign**. It does not show that rounding can attain zero or reverse either contrast: the allowed box includes combinations that a shared timestamp grid cannot produce. In 4 of 550 pair-correlation terms for lag 1 minus lag 5 and 5 of 775 terms for lag 1 minus lag 2, the box also fails to certify a strictly positive variance denominator; those terms were conservatively assigned [−1, 1]. They are not evidence that an observed column is constant or that an attainable rounding phase makes it constant. Every leave-one-date-out aggregate enclosure also crosses zero.

## Post hoc review checks

The [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2314#pullrequestreview-6489267619) proposed two checks on the same 75 groups. We recorded the [post hoc plan](quantization-review-plan.md) in [26c42f24](https://github.com/SeiOkami/whales2human/commit/26c42f24be37d0598aa8a6e2a54937ac8bfeb510) before running them.

| Contrast | Tighter certified enclosure | Terms using [−1, 1] fallback |
| --- | ---: | ---: |
| Lag 1 minus lag 5 | [−0.24232856, +0.28383298] | 0/550 |
| Lag 1 minus lag 2 | [−0.25929088, +0.26412649] | 0/775 |

The tighter bound uses the same ±1 ms per-gap box. Centering is an orthogonal projection, so a centered error vector has norm at most the original error norm, which is at most √n in millisecond units. For centered columns u and v, the linear terms are bounded by the sums of their absolute entries because they can be dotted with uncentered errors. Cauchy–Schwarz bounds the centered two-error product by n. The resulting covariance-sum radius is Σ|u| + Σ|v| + n and the variance-sum radius for u is 2Σ|u| + n. The calculation certifies positive variance for every term, but both contrast intervals still span zero.

In the 150 phase trials, we reconstructed click times from the stored gaps and applied one randomly drawn millisecond-grid phase to the entire call before rounding times and differencing. Lag 1 minus lag 5 ranged from **+0.03044662 to +0.03764328**, with zero nonpositive trials. The review's particular draws gave +0.0308 to +0.0377. Exact phase-grid rounding and direct Pearson calculations reproduced our trial summary. An independent parser and raw-moment calculations reproduced the tightened enclosures and fallback counts.

### Post hoc audit of the 50% cutoff

The [follow-up owner review](https://github.com/DenisSergeevitch/whales2human/pull/2314#pullrequestreview-6489729953) identified four rows counted among the 1,097 median outliers whose largest exact deviation was exactly 50%. Evaluating `abs(gap / median - 1)` in binary floating point gave `0.5000000000000002` for all four. The written rule excludes deviations strictly greater than 50%, so an exact comparison using the stored decimal gaps retains them at that step.

| Median comparison | Median outliers | Calls below eight-call group floor | Calls outside long-even stratum |
| --- | ---: | ---: | ---: |
| Original binary replay | 1,097 | 4,779 | 8,478 |
| Exact decimal audit | 1,093 | 4,781 | 8,480 |

Two recovered rows fall below the group floor and two are outside the long-even stratum. The [independent cutoff audit](quantization-median-audit.py) compares source-row membership for all 75 eligible groups, comprising 1,629 calls on 32 dates. Both screens select identical members. The original score and both uncertainty enclosures therefore still apply. To reproduce the audit, run `python -I -X utf8 experiments/inner-clock/quantization-median-audit.py "$S02_CSV"` with the pinned input.

## Scope

The verdict about the sign under all phases remains **inconclusive**. The phase trials describe one random sampling of counterfactual extra rounding on the stored values. They cannot certify a sign for all phase choices. The tighter certificate still covers independent gap changes that cannot arise from any common grid. It supplies no attainable reversal. The CSV has mixed stored precision and does not identify the original sample clock. A next test could search the feasible shared-phase choices for an attainable reversal, or compare with independently marked or native sample timestamps. This reanalysis gives no evidence about a listener or the biological timing mechanism. T-1374's random click perturbation and T-975's 17 rounded order descriptors remain separate earlier analyses.

Original researchers: Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues, with Pacific field and archive teams ([S02 source record](../../SOURCES.md#s02-pacific-codas)). The OSF project metadata did not identify a separate dataset license. No source rows, coordinates or audio are published.

## Replay

From the worktree, set `$S02_CSV` to the pinned input.

~~~sh
python -I -X utf8 experiments/inner-clock/quantization.py "$S02_CSV"
python -I -X utf8 experiments/inner-clock/quantization.py --self-test
python -I -X utf8 experiments/inner-clock/quantization-check.py "$S02_CSV"
~~~

The independent standard-library checker is published beside the scorer and does not import it. It reproduced the 75 groups, 1,629 calls, 32 dates, both point estimates, both certified enclosures and denominator-fallback counts. The synthetic checks passed: 256 endpoint combinations, 1,000 interior perturbations, exact-correlation enclosure, zero/near-zero variance fallback and weighted aggregation. The replay prints exclusions by reason and date; no event-level rows are emitted.

Replay both review modes with one thread.

~~~sh
python -I -X utf8 experiments/inner-clock/quantization-review.py "$S02_CSV"
python -I -X utf8 experiments/inner-clock/quantization-review.py "$S02_CSV" --check
~~~

Both modes should print the same 75 groups, 1,629 calls and 32 dates, the tightened enclosures, zero fallbacks and the 150-trial range above. The check mode uses a separate panel reader, rational phase thresholds, raw moments and direct Pearson correlations.
