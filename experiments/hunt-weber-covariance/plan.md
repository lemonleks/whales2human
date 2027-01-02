# Plan · Does covariance change the Weber-like scaling of hunting-click intervals?

Owner: @SeiOkami. Slot 07; agent contribution: frozen plan and, after clearance, a covariance-aware reanalysis. This is one exploratory analysis of the same S429C click-time table used in T-1842; it is not a new encounter or biological replication.

## Question and closest result

T-1842 found a slope of 0.86 (95% tag-bootstrap interval 0.76–0.96) for the spread of a gap around its two neighbors, and 1.01 (0.91–1.11) in a ratio-based check. It also reported adjacent gaps alike (r=.66) and a weaker slope in its steadiest places. T-1374 tested neighboring-gap dependence in codas, while #2080 tested slow passive clicks across two arrays; neither asks whether covariance in this same hunting-click interval stream changes T-1842's scaling estimate. The discriminating observation is whether a covariance-aware estimate of single-gap local innovation spread retains the Weber slope after accounting for lag-one and lag-two covariance. All S429C tags and recordings are previously exposed; no encounter is held out or reserved.

## Claim and rival

An intrinsic scalar-timing account predicts that local single-gap innovation SD grows in proportion to typical gap length (slope beta = 1) even after serial covariance is measured. A correlated local-tempo or target-steering account predicts that T-1842's neighbor-difference spread and its Weber-like slope can be produced or materially changed by covariance between adjacent gaps. This is a timing-pattern question only: a tag-associated interval does not identify which animal emitted the click, a receiver, what it heard, or why the interval changed.

## Input, rights, and prior exposure

Use only `clall.txt` from Marques et al. S429C, pinned SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, revision `f35af43` (25 October 2024). Use only `tag` and `sss` (seconds since that tag record began); no site or region metadata and no depth. Input is outside the public tree at `../private/clall.txt`. The ledger says local analysis only, no separate license identified, link only, and no source rows redistributed. Publish code and aggregate estimates only.

All tags have prior exposure, especially T-1842 and other S429C interval or click-timing analyses (including T-1894, T-1793 and T-1833); this is a reanalysis, not confirmation. The source table contains sonar-exposed `sw19_241a/b` omitted by the cue-rate study and two tags `sw19_248a/b` on one whale. Keep these rows in the primary input, flag the known exposures, and report a sensitivity omitting `sw19_241a/b`; do not count tags as independent animals. Source assignment for clicks in the table is unknown. Results describe timing in the tagged recordings, not whale-level timing or behavior.

## Eligibility and construction

Parse the headered whitespace table; group by exact `tag`, sort `sss` ascending, and form `g_i = sss[i+1] - sss[i]` in seconds. Keep a tag only if it has at least 200 gaps (at least 201 click times), matching T-1842 `errors()`. Duplicate/non-increasing times produce a zero or negative gap; do not silently drop or repair them. Count and report these; if any occur, exclude windows containing them and label that an unresolved data-quality limitation.

For each centered gap `i`, require a complete 13-gap window `g[i-6:i+7]` with every gap in inclusive `[0.1, 4]` seconds. A residual `u_i` exists only at centers whose full window passes; `e_i` exists only when `u_{i-1},u_i,u_{i+1}` all exist. Define local scale `m_i` as the median of the ten gaps at window offsets `-6,-5,-4,-3,-2,+2,+3,+4,+5,+6` (exclude the center and its two immediate neighbors). Define locally centered gap residual `u_i = g_i - m_i` on the same windows and signed neighbor innovation `e_i = u_i - (u_{i-1}+u_{i+1})/2`.

Use fixed scale-bin edges `exp(arange(log(.25), log(2.2), log(1.15)))` seconds, left-closed/right-open. Within each tag and bin require at least 60 eligible centers for the primary estimates. A tag qualifies for a slope if it has at least four qualifying bins spanning a factor of 1.6 or more in median `m`. No gap is discarded for being far from its neighbors. Show the fraction of original intervals/windows removed by the `[0.1,4]` window rule and the known exposure sensitivity; do not select a new cutoff from the results.

## Frozen estimands and comparison

Within each tag/bin, center `u` by its bin mean and calculate population moments `gamma_k = mean((u_i-mean(u))(u_{i+k}-mean(u)))` for `k=0,1,2`, using only pairs for which both centers meet the same local-scale bin rule. Report `rho1=gamma1/gamma0`, `rho2=gamma2/gamma0`, and `q=1.5 - 2*rho1 + 0.5*rho2`. Under locally stationary gap deviations, `q*gamma0` is the variance implied for `e_i`; independent gap deviations give `rho1=rho2=0` and `q=1.5`. A non-positive `gamma0`, `q`, or implied variance makes that bin unusable and is counted.

Primary covariance-aware scale is `sqrt(gamma0)`. The matched no-covariance comparator is `sqrt(max(mean((e_i-mean(e))^2)/1.5, 0))` on the same tag/bin windows. For each scale, fit an unweighted least-squares slope of `log(scale)` on `log(median(m))` across qualifying bins within each tag. The primary comparison is equal-tag mean beta for the covariance-aware scale versus the matched no-covariance beta; show their paired difference. Also compare covariance-aware beta with 1 (Weber), .5 (counter) and 0 (fixed-ms error). Do not use the historical robust-MAD slope as a replacement score.

Uncertainty: 5,000 bootstrap draws of eligible tags, with replacement, from `numpy.random.default_rng(1)`; report central 95% percentile intervals for each mean and paired difference. This follows T-1842's tag-level convention but is not a population interval because tags can share whales/deployments. Keep per-tag estimates and leave-one-tag-out values in the private audit output; publish aggregate estimates, tag counts and the leave-one-tag-out range without tag identifiers. Rerun the primary summaries excluding known sonar-exposed `sw19_241a/b`. No site split, new encounter group, or inferential claim about independent animals.

## Decision and failure rules

Call the covariance-aware result Weber-compatible only if its 95% interval is wholly within `[0.8,1.2]`. Call covariance a material explanation of the apparent scaling only if the paired mean beta difference has absolute value at least 0.20 and its 95% interval excludes zero. If neither rule is met, or estimates fail their support requirements, report inconclusive. A non-positive/non-finite bin, failed planted recovery, or disagreement between independent implementations is a computational or identification failure to resolve before interpreting the real estimate. These thresholds and rules cannot be changed after scoring.

## Validation, versions, and commands

Before real scoring, use NumPy seed 7007 to generate 100 independent finite sequences per combination of beta `{0,.5,1}` and covariance `{independent, AR(1) phi=.4, AR(2) phi1=.4 phi2=.2}`. Each has 8 equally populated local scales log-spaced from .25 to 2.2 s and 1,000 centers/scale; set residual SD to `.01*(m/.6)**beta`. Require the fitted covariance-aware slope within .05 of its planted beta and the algebraic identity `Var(e)=1.5*gamma0-2*gamma1+.5*gamma2` within relative error `1e-8` on each constructed sequence using circular lag moments. The second implementation will parse the raw file independently and recompute tag/bin moments and bootstrap summaries without importing scorer code. It must match counts exactly and estimates to `1e-8`.

Pinned input and baseline: S429C `clall.txt`, SHA-256 above; T-1842 plan/result and its `score.py`, `check.py`, `attack.py`, `floor.py` as read before this plan. Python 3.11+, NumPy and pandas already used by T-1842; no install. Planned replay from the repository root after implementation: `python -I experiments/hunt-weber-covariance/score.py ../private/clall.txt`; independent check: `python -I experiments/hunt-weber-covariance/check.py ../private/clall.txt`. Expected counts/estimates are intentionally not written before clearance and scoring.

### Pre-score clarification — 2026-12-23

Before running any new calculation, the coordinator identified the broader sonar-exposed set documented in [#1953's published tag list](https://github.com/boris-timofeenko/whales2human/blob/2b90d12f63c618b9533e124f4f0fb28057d05e9e/experiments/unlisted-tags/results/sonar.txt). This set has 32 unique S429C tag IDs (count checked): `sw05_199a`, `sw05_199b`, `sw05_199c`, `sw08_152a`, `sw09_141a`, `sw09_142a`, `sw09_160a`, `sw16_126a`, `sw16_130a`, `sw16_134b`, `sw16_135a`, `sw16_136a`, `sw17_180a`, `sw17_182a`, `sw17_182b`, `sw17_184a`, `sw17_186a`, `sw17_186b`, `sw17_188a`, `sw17_191a`, `sw19_241a`, `sw19_241b`, `sw19_243a`, `sw19_245a`, `sw19_248a`, `sw19_248b`, `sw19_250a`, `sw19_253c`, `sw19_254a`, `sw19_255b`, `sw19_255c`, and `sw19_259b`. The original all-tag analysis remains primary, and the planned `sw19_241a/b` sensitivity remains. Add a second sensitivity omitting all 32 IDs, holding every other gate and estimator fixed. This is a sensitivity to known exposure, not an independent sample or evidence of source identity; report only aggregate results and counts. No site or behavior claim follows from the tags.
### Pre-score input-format clarification — 2026-12-23

The pinned file has a quoted `sss tag z` header but each data row carries one extra leading field. T-1842's pandas loader correctly exposes the named `sss` and `tag` columns. The independent checker strips the quoted tokens, confirms a uniform extra leading field, skips that unnamed field, and reads only the named time and tag positions. No rule or outcome changes; all 32 listed sonar IDs are present in the pinned file.
