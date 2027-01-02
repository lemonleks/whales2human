# Plan · Can 1 ms timestamp quantization explain the long-even lag profile?

[T-1374 follow-up] · Owner: @SeiOkami · OpenAI Codex, slot 18 · exploratory reuse.

## Question and rival

In T-1374's long-even Pacific calls, gap correlation fell slightly from lag 1 to lag 5. Could millisecond rounding of click timestamps create or erase that pattern? The alternative is a real persistence of pace across nearby gaps. A negative lag-1-minus-lag-2 contrast would instead be the local compensation expected from a steady beat. This is a measurement sensitivity test; no receiver, hearing, or biological timing claim is made.

Closest work is [T-1374](../../theories/current/inner-clock.md), which reported the lag profile and tested random click-time perturbations, and [T-975](../../theories/current/round-order.md), which tested 17 order descriptors under gap and click-time rounding. This test bounds the correlation contrasts themselves under a deterministic worst-case millisecond perturbation; it does not repeat either simulation or descriptor family. Both used the same spent S02 dates, so this is exploratory, not confirmation.

## Frozen input and eligibility

Use only `../private/pacific_coda_data.csv`, pinned S02 Pacific v2, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` (SOURCES.md, S02). The table contains `date`, `loc`, `clan_name`, `coda_type`, `nclicks` and `ICI1` onward. The ICI text has mixed decimal precision (the inspected 5–10-click rows use 1–7 or 9 fractional digits), so the test is explicitly about a counterfactual additional 1 ms quantization of the published values. It cannot recover the source's original sample clock or earlier rounding. Structural inspection used Python 3.11.9, NumPy 1.26.4 and pandas 2.2.3; no score was computed.

Reproduce T-1374's S02 filters exactly. Keep rows whose `date` string has length 10 and `nclicks` is 5–10. Group by `loc`, `date`, `clan_name`, `coda_type` and `nclicks`, retaining missing labels as their own group. Convert the first `nclicks-1` ICI fields to milliseconds. Remove rows with any nonfinite or nonpositive gap. Within each group, remove a row if any gap differs by more than 50% from that position's group median. Require at least 8 remaining calls and nonzero sample standard deviation at every gap position. The long-even stratum is groups with at least 6 gaps (7+ clicks) and maximum/minimum of group-mean gaps strictly below 1.3. Freeze this eligibility and all group membership before applying perturbations; do not refilter on quantized values. Report exclusions by reason and date.

## Quantization model and certified bound

A click timestamp rounded to the nearest millisecond moves by at most 0.5 ms. The difference of two such timestamp errors moves an ICI by at most 1 ms. For each retained ICI `x` (ms), allow any perturbed value in `[x-1, x+1]` ms. This independent per-gap box is a superset of all patterns attainable by rounding a shared sequence of click timestamps at any clock phase. It is deliberately conservative and makes no probability or phase assumption. It tests additional 1 ms quantization of the stored values, not original acquisition precision.

For each group and each gap-position pair, enclose Pearson correlation by interval arithmetic. For centered columns `u=x-mean(x)` and `v=y-mean(y)`, with `n` calls and each gap perturbation at most 1 ms, centered perturbations have absolute value at most 2 ms. Bound covariance-sum movement by `4*(sum(abs(u))+sum(abs(v)))+4*n`; bound each variance-sum movement by `4*sum(abs(u))+4*n` (or the corresponding `v` expression). Use those numerator and variance intervals to enclose `cov/sqrt(var_x*var_y)`, clipped to [-1,1]. Keep decimal input and all sums as exact `Fraction` values. Enclose each positive square root by integer-square-root bounds on a fixed scale of 10^30, then divide as rational bounds; no floating-point tolerance is allowed in the certificate. If either variance lower bound is not strictly positive, use [-1,1] for that pair. These are rigorous but possibly loose bounds; do not tighten them after seeing the result.

For lag `k`, a group's correlation is the mean of all pair correlations `corr(ICI[j], ICI[j+k])`. A date's lag value is the call-count-weighted mean over its eligible groups, matching T-1374. Date means are then equally weighted. Primary contrast is date-mean lag-1 minus lag-5; secondary is lag-1 minus lag-2. Propagate interval endpoints by subtraction and the frozen weights to obtain catalogue-average bounds. Report point estimates from unperturbed stored values alongside the certified bounds, each date's bounds, and the leave-one-date-out catalogue-bound range. Do not use a p value or interpret dates as independent confirmation.

## Decision and failure conditions

If the primary lower bound is above zero, the observed positive lag decay cannot be erased by any allowed 1 ms timestamp quantization under this model. If its upper bound is below zero, the direction is robustly reversed. If the interval includes zero, the result is **inconclusive about sign**; it does not show that rounding can attain zero or reverse the result, because the box includes impossible error combinations and no witness is searched. Apply the same sign rule descriptively to the secondary contrast. A sign robust to this bound still does not establish a clock, drift, biological cause, or generalization beyond these spent dates.

Stop without a verdict if the input checksum differs, the frozen T-1374 grouping cannot be reconstructed, any interval calculation is uncertified, or a synthetic check fails. If any variance interval cannot guarantee a positive denominator, retain [-1,1] for that pair rather than dropping it. If the conservative catalogue bound is too wide, report inconclusive; do not replace it with a probabilistic perturbation model.

## Checks and reproducibility

After plan approval, implement a small standard-library/numpy script in `experiments/inner-clock/quantization.py`. Replay from the worktree with:

```sh
python -I experiments/inner-clock/quantization.py ../private/pacific_coda_data.csv
python -I experiments/inner-clock/quantization.py --self-test
```

The synthetic self-test must verify: exact unperturbed correlations lie inside the certificate; all 2^8 endpoint combinations for a 4-row, 2-column example lie inside the derived bounds; 1,000 interior perturbations from `random.Random(1374)` do too; constant/near-constant columns return [-1,1] when positivity cannot be certified; and date/group weighting preserves enclosure. Test analytical bounds only, not real-data outcomes. Independently recount the final group/date inclusion lists and the endpoint arithmetic in a separate standard-library checker. Publish no source rows or location coordinates. The S02 OSF record has no apparent standalone dataset license; link to the source and publish only aggregate derived values if permitted.
