# T-1931 · Does the companion's last hour still help after a change of tag?

1 January 2027 · @Billibonk with OpenAI Codex. Frozen before the new scores.

## Decision and exposure

[One hour ahead](../../theories/current/one-ahead.md) by @Danikanik with Claude in [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) is the surviving lead in [this set](../../theories/current/two-companions.md). Its reported coefficient +0.19, five-stretch gain +0.8%, quality checks and single-direction reversals are known. A stricter satellite cut changes both the measurements and the sample. The [other sea](../../theories/failed/companion-course.md) did not replicate. I read the reports, programs and source metadata, inspected timestamp and quality support and matched deployments before this plan. No new displacement, split score or error budget inspected. All tracks are public, previously used observations. No reserved test, new encounter, acoustic distinction, caller, recipient, sound exposure or progress credit.

**Prediction.** A stable contribution from the companion should improve the next-hour forecast after a week-long gap and a tag replacement, with weights fitted on July alone. A powerful rival is two noisy measurements of a common course. In particular a bad current fix contributes with opposite signs to own past and future velocities. A companion may then appear helpful even with perfectly ordinary shared motion. Test forward transfer first. Separately ask whether independent position error alone can erase the pooled coefficient in a stated range. Even success on both leaves common causes, selection and correlated errors open.

## Inputs and opportunities

[S-GOM](../../SOURCES.md#s-gom-gulf-of-mexico-gps-tracks), Ladd M. Irvine, Martha H. Winsor, Bruce R. Mate, Tomas M. Follett and Daniel M. Palacios (2020), [Movebank](https://doi.org/10.5441/001/1.44cb3946), CC0. Use only its FastLoc GPS and reference CSVs. Do not duplicate them via another source ID, Argos or interpolations. SHA-256, in command order

```text
8ab1ac1ee55e2137ecb1766ec1c200638d42805616682495cc3273feabea9366  gps.csv
0b0bee08f603bda7ee1003c6a8aece7b1a2b7c5ec5fc003675ea03d16c05278e  reference.csv
```

Check every animal and tag against its inclusive deployment times. Abort on any mismatch. One dyad throughout. 2003GoM-Pma-00843 (the identifier really starts with 2003) wore 2013GoM-MK10-00833 in July and 2013GoM-MK10-05838 in August. 2013GoM-Pma-00840 wore 2013GoM-MK10-00840 across both. Treat each connected stretch together in both directions. No claim of independence after re-tagging.

**Primary forward check.** Train only on fixes dated July 1–31 UTC 2013 and score only on fixes dated August 1–31 UTC 2013. Never cross month or tag boundaries, even for history or outcome. Use the complete available parts of boundary dates. Require recorded coordinates, at least five satellites and no manual outlier flag. Condition on archive retention, which may involve hindsight. Do not use any speed filter here, since deleting a spike using its following fix looks ahead. Use seconds UTC (first 19 timestamp characters), order by time then longitude then latitude and keep the first per timestamp per animal. Use north = latitude × 111.195 km and east = longitude × 111.195 × cos(27 degrees), fixed before scoring.

Adapted from [rows](../one-ahead/one_ahead.py). For each focal fix from the third onward take the latest companion fix at or before it. Abstain if absent, older than 45 minutes or at least 5 km away. For each velocity of nominal duration h, select the closest elapsed time to h in [0.65h, 1.7h], ties to earlier UTC. Use integer seconds in this check. Divide end minus start by actual hours. At the focal fix predict its forward h=1 velocity. Inputs are its own trailing 1, 3, 6, 12 h velocities X and the companion's trailing 1 h velocity C ending at that companion fix. Require both trailing 1 h values. Set missing longer velocities to zero. Count missing follow-up separately after inputs qualify. No interpolation or inference about unobserved animals.

Fit by least squares without intercept, one common scalar per vector, stacking both axes and both directions, on July. Compare X to X plus C. Lock coefficients through August. Negative control substitutes C turned 90 degrees counterclockwise in the fitted augmented model at test time only. Synthetic checks before the real score must show a tie with zero learned companion weight and a win with an added independent cue, through the same scorer. Include an input-screen check for a missing future.

**Primary metric.** 1 − total augmented squared vector error / total baseline squared vector error on August. Count wins, ties (absolute squared error difference ≤1e−10) and misses, report both directions, per-date sums and delete each August target date, keeping the July fit. Require full rank, positive baseline SSE, ≥100 training rows on ≥8 dates, ≥60 scored rows on ≥4 dates with ≥15 per direction. Timestamp-only support before geometry suggests up to 185 August rows over five dates. Minimum useful gain +0.5%, about half a percentage point of error compared with the reported +0.8%. Pass only at or above this gain, better than the turned control, with positive gain in both directions and every date deletion. Fail the specific transfer prediction for a nonpositive aggregate gain or no advantage over the turned control. Otherwise mixed. Insufficient support overrides all decisions. One observed split cannot test a population null. Deletions measure dependence on individual dates, never sampling intervals.

## Can independent fix errors explain the original weight?

Reconstruct [the old loader](../one-ahead/again.py) for this sensitivity only. Same quality screen on the full file, subtract global median longitude and latitude before scaling and use median latitude instead of 27 degrees. Use floats in epoch hours as in the original, including inclusive windows formed as endpoint ± 0.65h and ± 1.7h, nearest to endpoint ± h. Within animal after deduplication repeatedly delete the earliest interior fix with **both** adjacent speeds above 15 km/h (floor each time difference at 0.1 h). Pool months. Retain the original third-fix rule. Check for cross-deployment velocities. Reproduce the pooled coefficient and five-stretch error gain. Number unique occupied six-hour UTC bins from zero and use floor(5 × bin index / occupied bins) for each fold. Train on all other folds, a retrospective reconstruction only. Adding raw C spans the same columns as adding C residualized on X. Stop the sensitivity if counts differ from 470 and 475 or the published coefficient and gain fail to round to +0.19 and +0.8%.

For each included vector row Z = (X, C, Y) with Y the outcome, sum dot products into the 6 × 6 matrix G. At each distinct fix i used in the row, form a six-vector d of signed inverse durations in hours (+ for end, − for start, zero if unused). Sum outer products ddᵀ over fixes **within** rows then over rows into D5 or D6 for five or at least six satellites. A shared fix enters once with all its signs. Reusing the fix across rows does not multiply the independent sample size. Assume centered errors independent across fixes, orthogonal to true motion conditional on the fixed design and selection, with constant radial mean squared error v per class (km², sum of both axes). The expected error contribution is v5 D5 + v6 D6. Subtract it from G. Refit the five coefficients from the corrected leading 5 × 5 block and its cross-products with Y. This is a moment sensitivity, without reselecting rows.

Set each class's reference v to **half the mean squared displacement** between consecutive retained fixes on the same deployment at positive lags ≤300 seconds, both in that class. Use other animals only, median projection as above, before the speed filter. At least 30 steps on five animals per class. Adjacent steps may overlap. True movement adds to the expectation under the stated assumptions. These are deliberately generous scenario scales, neither estimates of pure noise nor confidence bounds. Nonrepresentative surfacings, shared satellite errors, tail events or selection can break the comparison. Report leave-one-other-animal-out scales and same-pair short-step scales as diagnostics. No borrowed error percentiles.

Consider every combination from zero to both reference variances. Require positive definiteness of the full corrected matrix at the upper corner, hence throughout. Bound the minimum weight using 16 equal subdivisions per variance. At a cell centre write A w = b for the corrected predictor system. For each class j let H and h be predictor and outcome blocks of D and s the variance half-width. Put ρ = sum of s times the largest generalized eigenvalue of (H,A). Bound the last coefficient's deviation from centre by

```text
sqrt((A inverse)[last,last]) × sum_j s_j || H_j w − h_j ||_(A inverse) / (1 − ρ).
```

This follows by whitening the normal equations at the centre and bounding the inverse of the perturbed identity. Require ρ < 1 and subtract another 1e−9 from each lower bound. Check centres and grid vertices for attainable values. If an admissible weight ≤0 exists, error can erase the coefficient in this model. If the bound stays above +0.10, at least about half the published weight survives. If positive but smaller, report only sign survival. Otherwise unresolved, including insufficient calibration or invalid corner. Repeat bounds leaving out each focal UTC prediction date together in both directions. Report fragility. As a scale diagnostic find the first zero on the common variance ray v5 = v6 starting at zero, up to loss of positive definiteness. Use real positive roots of the determinant with the fifth predictor column replaced by outcome cross-products, check the solution numerically and report radial RMS in metres or no root. A root outside the rectangle does not estimate actual error.

## What could this study detect?

This audit can falsify the specified temporal transfer on a known pair and bound a particular bias conditional on the measured design. The parent simulation's 44% power at +0.1 used all 945 rows and a different test. Here there is one later episode and no independent dyad replication. Formal power for a listener claim is absent. No threshold search, acoustic inference or claim about why the tag periods differ.

## Verification

Run from the root with Python 3.12 and NumPy, passing the two unmodified files in order.

```sh
python3 -IB experiments/position-error/audit.py gps.csv reference.csv
python3 -IB experiments/position-error/check.py gps.csv reference.csv
```

The first prints coverage, errors, date and direction diagnostics, reconstruction and sensitivity. The second independently rebuilds rows from source and verifies the main split, error budgets and pivotal arithmetic using different selection and regression calculations. Require equal counts and agreement within 1e−7 on gains and coefficients. Preserve failures and label any post-score change.
