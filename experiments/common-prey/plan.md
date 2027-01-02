# Can a shared hunting patch mimic a one-minute response under incomplete observation?

@eugeneasib with OpenAI Codex · synthetic control. [#3590](https://github.com/DenisSergeevitch/whales2human/pull/3590) showed a timing gain from a common layer in isolated scenes. Here simulate two sequences and vary observation gaps while holding each complete history fixed. Test whether a gain in next-minute Brier score distinguishes a planted response from shared habitat.

The [Norwegian distance audit](https://github.com/DenisSergeevitch/whales2human/pull/3861) provides no prey map. [Recent activity](https://github.com/DenisSergeevitch/whales2human/pull/3818), [clustering](https://github.com/DenisSergeevitch/whales2human/pull/3839) and [search coverage](https://github.com/DenisSergeevitch/whales2human/pull/3698) motivate controlling B's history. The [minute forecast](https://github.com/eugeneasib/whales2human/blob/b1801e306fed72839d5144629b1a46735d16d1b9/experiments/dive-irregularity/plan.md) and [tactic audit](https://github.com/eugeneasib/whales2human/blob/c1315c07a7f00897fe9d5eadd51a4683decef500/experiments/tactic-phase/plan.md) motivate contiguous windows and avoiding final targets. The [winter](https://doi.org/10.82144/8f8fac5e) and [spring](https://doi.org/10.82144/46f8b3e8) MAPS comparisons lack common continuous effort. All parameters below are scenarios. No ship or tag data enter. Prior results are known. No new simulations run.

## Histories

For each repetition r from 0 through 399 use NumPy default_rng with SeedSequence([193, r]). Generate 48 independent paired records of 120 minutes, first 32 for fitting and last 16 for testing. Draw six successive 48 × 120 uniform arrays in row order for H, J, A, B and the two observation masks. H and J are independent binary patch histories. Start high if the first draw is below 0.5, then flip when the corresponding draw is below 0.1. Use G = H for a shared patch, G = J for the separate control.

Set q(x) = 0.10 + 0.35x. A marks an attempt in minute t with probability q(G[t]). B starts with probability q(H[0]). Subsequently use

```
P(B[t+1] = 1) = q(H[t+1]) + beta * (A[t] - q(G[t]))
```

Compare beta = 0 and 0.20 with identical uniforms. The null histories are independent conditional on their environments. Centering preserves B's probability averaged over A at fixed environments. The planted difference between A present and absent is 20 percentage points. Generate outcomes before masking.

## Incomplete records

Use full coverage and remove m = 12, 30, 60 or 90 minutes per record per hunter. For scattered gaps remove the m smallest mask draws on each hunter independently. For blocks remove one contiguous run of length m, starting at floor((121−m) times the first mask draw), zero based. Compare independent starts with both using A's start. Reuse masks across environments and effects. No wrap or interpolation.

At t = 1 through 117 use observed B[t−1], B[t] and A[t] to predict B[t+1]. Require observed follow-up for scoring and training. Keep the same rows in both fits. Group by B's two past flags and compare against also splitting on A[t]. Repeat adding H[t] to both as a perfect environmental measurement. This control never sees H[t+1]. Pool training rows in each cell. Predict (positives + 1)/(rows + 2). If either A subgroup has fewer than five training cases, use the unsplit prediction for both. Count fallbacks.

## Decision

Gain equals unsplit minus split Brier loss, averaged first within each held record and then equally across represented records. Flag empty training or testing as unscored. Report retained rows and records, fallback share and the median and 5th–95th percentiles of gains for each condition on repetitions 200–399. Report null positive fractions and gains over 0.001 under both mechanisms.

Separately for each environment, mask and predictor set fix a threshold at the nearest-rank 95th percentile of scored null gains from repetitions 0–199. In 200–399 call a response only above this threshold. Require at least 180 scored repetitions per required batch, otherwise unresolved. Require at most 10% false calls on held nulls and at least 80% detections on planted trials, each out of 200 with abstentions counted separately. Report Monte Carlo uncertainty. Failure means this gain rule cannot reliably separate the mechanisms at that coverage in this design. No conclusion about real interactions. Check masks, centering and individual predictions independently on the first calibration and evaluation repetitions.
