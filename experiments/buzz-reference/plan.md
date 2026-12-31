# T-1444 · Would a different reference buoy change which positions qualify?

31 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit

Closest is [T-1444](../../theories/current/s09-buzz-approach.md) on the same four buzz-bearing S09 dates including [#5060's P15](../p15-influence/README.md) on 11 January. If the same position passes the precision screen under one reference buoy and fails under another, geometry alone does not decide eligibility under the published noise model.

[Movement and hunting](../../theories/current/listener-summary.md) asks whether another track B closes faster toward A's possible feeding buzz after modeled arrival than its pre-arrival velocity predicts (previous 40 s versus a point in +20 to +60 s). The published 0/15 usable pairs, rejection reasons, first example and P15 fit sensitivity are known. Test the precision prerequisite, never reopen exclusions or infer an absent response. No power or progress claim. No time shifts, new tracks, training, reservation or prospective prediction.

## Inputs

[WhaleSonic S09](../../SOURCES.md#s09-whalesonic), Rychen et al., ETH Zurich 2026, CC BY 4.0. Use only @meowfield's derived tables at 29747acc, all rows in experiments/, verify SHA-256 before scoring.

- s09-buzz-candidates.tsv 599534af35fa7531310e1cf401f6b631c07d4a674eaee52bef06c2ab7b4d0d2f
- s09-buzz-rejected-pairs.tsv b552a84d4d0314b7a7814df02e61a6a35e6009012dfb55e07b9c1618a3cd8d7d

Each row's file, track, anchor times and four local receiver coordinates define one view. Bind all channels and overlapping studies by recording start date, including midnight spill. All development.

| Date | Caller anchors | Neighbour pre-arrival anchors |
| --- | --- | --- |
| 2023-12-24 | B01–02 | P01–02 |
| 2023-12-29 | B03–09 | P03–07 |
| 2024-01-02 | B10 onward on this date | P08 |
| 2024-01-11 | remaining through B17 | P09–15 |

Exclude the six dates without candidates and 1 Jan calibration. No S09 entry found in known-faults.csv. Retain sparse estimates as diagnostics. Four-receiver 100 kHz arrival estimates include smoothing. Hold recorded timing, propagation at row c_med and track assignment fixed. Drift, missed direct paths, shared peaks, echoes and hearing unverified. No identified recipients.

## Rule

Reconstruct both sets of positions from four times and coordinates with [the original TRF fit](../s09_buzz_approach.py#L301) using A as reference. Minimize squared range-difference residuals minus c times arrival differences, SciPy least_squares trf, tolerances 1e-11, centroid plus (0,0,150) or (±550,±550,150) m all signs, least cost first tie, x/y within 4000 m of centroid and z 2–500 m. Hold fit fixed. Compare A-reference precision pass to published sigmas. Abstain on failed fits, singular matrices or disagreement in that binary check, list all.

For each reference subtract its receiver-to-fit unit vector from the other three to form J. Propagate independent 1 ms delay errors as (0.001 c)^2 J⁻¹ I J⁻ᵀ. Pass if sqrt of summed horizontal variances ≤50 m and vertical SD ≤60 m. Primary prediction is at least one mixed pass/fail among 32 anchors across the four references, zero refutes on complete replay, otherwise unresolved if missing and no flip. Count by date and omit largest date by anchors (earliest tie). Also report mixed pairs requiring both anchors pass for the same reference, holding all nonprecision gates outside this comparison.

Challenge with equal independent receiver errors of 1/√2 ms, preserving 1 ms marginal delay SD but replacing I by diagonal 1 and off-diagonal 0.5. Expect identical precision across references (relative tolerance 1e-6). Cross-check with four range gradients and a free common emission range via pseudoinverse, same tolerance. This tests a noise assumption, not measured calibration. Synthetic gradients along positive axes and negative vertical, scale c to straddle a screen and also test at low noise. Run python3 -I experiments/buzz-reference/check.py.

31 December, before loading tables. Synthetic scale 30000 gave 42.43 and 47.43 m, both passed and the test assertion stopped execution. Use 33000 for a straddle and 1500 for agreement. These are numerical fixtures only. B10–13 belong to 2 January and B14–17 to 11 January.
