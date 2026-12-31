# T-5100 · What the bounds mean

All probabilities below concern resampling recorded blocks, conditional on the chosen fits. A bound for a fixed scoring rule can be sharp even when its relevance to another instrument or a physical animal remains unknown. [Decision history](plan.md#when-decisions-were-made) · [Data](sources.md) · [Results](../../theories/failed/depth-and-identity.md).

## Separating a common level from individual variation

An occasion is one recorder, file and issue minute. Let hᵢ and pᵢ be the two forecasts of yᵢ, and wᵢ the scoring weights. Within an occasion all wᵢ are equal. For residual eᵢ = yᵢ − hᵢ,

~~~text
Σ wᵢ eᵢ² = Σ Wg ēg² + Σ wᵢ (eᵢ − ēg)².
~~~

Here ēg is the occasion mean and Wg is the total weight of that occasion. Expand the square and sum the zero-mean deviations. Subtract the same decomposition for p. Report both terms as percentage points of the **same** original reference MSE. A second scale divides the within contribution by the reference within MSE itself. An occasion with one outcome contributes zero to both within sums. When restricting to two or more, recompute the file weights from the retained observations. Neither group mean is available to the forecasting program at issue. The split describes loss.

In the model with the extra feature, subtracting β(Aᵢ − Āg) from pᵢ preserves the fitted occasion mean. This separates the direct within contribution of A from changes to the fitted coefficients of the other features, in the stated order. There is no causal attribution. If B and C have k sources each and the same other sources apart from one another, then

~~~text
k (A_B − A_C) = depth_C − depth_B.
~~~

If the current depth order persists, a positive β points the A component in the wrong direction for the future difference. Other predictors can offset it. The premise must be tested, since the 15° gate varies between targets. This is a finite-sample identity related to [exclusion bias, S5100E](../../SOURCES.md#s5100e-exclusion-bias). A one-target forecast is allowed to use other tracks. A contrast between two hidden targets imposes a different constraint.

## Assignment, with both losses recomputed

Keep all entries and their weights. Permute the measured future depths within each occasion. With L the squared error and q a trial fraction, the sign of

~~~text
D(q) = (1−q)L(h) − L(p)
~~~

compares the fractional saving 1−L(p)/L(h) with q, provided L(h)>0. When expanded, the sum of y² is permutation invariant. The varying part has coefficients 2wᵢ[pᵢ−(1−q)hᵢ] on y. To minimize D, order targets oppositely to these coefficients. For every pair exchange the change is twice the product of the two differences times the common weight. Equal order maximizes D. The minimum L(h) can also be checked by sorting h and y in the same order. This denominator stays positive in every reported panel.

[Program](identity.py) updates q to the attained ratio and verifies the extremal margin at the solution, a finite fractional-programming calculation. [Second calculation](recheck.py) solves the linear assignment problem on full loss matrices at both sides of each reported value. General references include [Dinkelbach 1967, S3814F](../../SOURCES.md#s3814f-ratios-of-sums) and the rearrangement inequality. No mathematical priority is claimed.

The first [cross-lander check](plans/PLAN.md) held the original reference MSE fixed. Its 11.4651-point minimum on 82 rows differs from the 11.4709% ratio minimum. Use the recomputed denominator when stating a fractional saving. Assignments can cross an observed companion or be inconsistent across minutes. Treat this exercise as a test of what the score itself can distinguish, never as an inference that alternative assignments are equally plausible.

## Linked time control

For a frozen correction p−h, on the same rows the difference in saved m² between later and earlier observations equals

~~~text
[(y₂−h)²−(y₂−p)²] − [(y₀−h)²−(y₀−p)²] = 2 (p−h)(y₂−y₀).
~~~

A constant additive bias in those two outcomes cancels. Time-varying errors, spurious links, changing behaviour and bias in forecasts remain possible. Different percentage denominators do not cancel. Observation on the first instrument can overlap the earlier window on the second. This is a deliberately stringent diagnostic.

## An oracle and a pair contrast

For a nondecreasing adjustment on A, allow a different function on each occasion, even after observing all outcomes. Pool tied values of A and adjacent decreasing residual means. The solution gives a [least-squares nondecreasing fit](../../SOURCES.md#s804m-monotone-regression) to y−h. Its free intercept matches the mean residual, so it minimizes the within loss too. [challenge.py](challenge.py) checks prefix optimality and [recheck.py](recheck.py) recomputes the H and E optima with SciPy. The oracle can improve on the reference in these tables, so these data do not exclude every monotone update.

The actual second task uses differences between simultaneously issued targets i,j. Require each remaining set of neighbours after deleting both i and j to be nonempty. The sets can overlap with each other. Include one unordered pair, with the lower local ID first. Use a zero intercept and signed covariate differences, preserving exchange symmetry. Fit on earlier rows with both next depths measured. For the main contrast the preceding depth pair must exist for each target at both m−1 and m. At issue the model sees only the original table features, with their limitations. No centring on scored targets is used in this fit.

Root-mean-square feature scaling with ridge penalty 1 yields

~~~text
(G + diag(G)) β = Xᵀ W y,     G = Xᵀ W X.
~~~

All within-pair time-of-day differences are zero. Other differences are integers or rational decimals, including the means of depths. Ignore zero columns. [rebuild.py](rebuild.py) uses exact rational elimination after the angular gate. The primary implementation instead solves an augmented floating-point least-squares problem. The 15° eligibility test itself uses floating point. Two implementations agree and the nearest screened cosine is over 0.0000103 from the cutoff.

## Missing labels shared across pairs

Let r be the vector of true pair differences minus baseline predictions. Let d be the signed difference between the enhanced and baseline predictions. Scale coordinates by the square root of their scoring weights. The observed squared loss saved is 2⟨r,d⟩−‖d‖². Assign one free coordinate to each missing depth in a recorder/file/minute. If the same track is in several pairs, all its appearances must agree. The columns of the signed incidence matrix M for the missing tracks describe exactly how r can move.

For fixed selection, decompose r=z+u with z perpendicular to U=im M and u∈U. Write w=proj_U d, a=2⟨z,d⟩−‖d‖², b=‖z‖² and c=‖w‖². Then the fractional saving is

~~~text
(a + 2⟨u,w⟩) / (b + ‖u‖²).
~~~

On these panels b>0 because some mandatory measured differences have nonzero residual. For q≠0,

~~~text
q · (saving in m² − q · baseline MSE)
    = q a − q² b + c − ‖q u − w‖².
~~~

Thus the sign of the maximum left side decides feasibility of a gain ≥q for positive q and ≤q for negative q. The two roots of bq²−aq−c=0 give the endpoints when nonzero. For selective recovery optimize the signed margin separately in each file at a common q. For q < 0 the multiplication by q reverses the inequality. At either endpoint choose u=w/q. Since w∈U it has a simultaneous preimage. A component with no measured vertex may have a free additive offset. This leaves the pair differences unchanged. Our [first solver](completion.py) constructs actual attaining completions over the reals. Many such values can be physically unreasonable. Widening the feasible set makes an impossibility result conservative.

For selective recovery every file keeps all its observed pairs. Choose which missing **vertices** to restore. An edge is included exactly when both endpoints are known. Divide by the resulting count in the file. A file with none may contribute zero to the sum of margins since the additional division by the number of included files cannot change its sign. The feasible ranges across different selections need not form one interval. We report extrema.

* [selective.py](selective.py) enumerates recovery options per minute, then their products within each file. It solves both roots and scores an attaining assignment. The counts of alternatives are sums over files, with one for a file without missing values.
* [exact.py](exact.py) solves graph normal equations exactly. For a given trial q it retains the largest cumulative q-scaled margin for each count, combines successive minutes, divides by the final file count and maximizes within each file. The global test is the sum over files. Integer bisection brackets each endpoint to one billionth of a fraction. Input labels eligible at other issue minutes stay fixed. Revealing an outcome never changes a later predictor or triggers new training.
* A looser check lets each ungraded pair be included independently with an independent residual. The best positive margin for one such pair is (1/q−1)d² in unweighted units. Sort those contributions within each file and try every retained count. This is related to [FL36b](https://github.com/abarsegov/whales2human/blob/d703c9cc94b7c0fdfc49eab3227d24273fb88cfc/experiments/depth-step/completion.md).

## What Lean checks

With q=131/4000, multiply the preceding identity by 4000². Each coordinate contributes a discarded nonnegative square (131u−4000w)². For each file, the Python certificate maximizes 524000a−17161b+16000000c **after** dividing by the selected count, then rounds upward to an integer. The 167 sorted integers sum to −608482. Matching the integers to actual file options and computing the extrema over unobserved labels are tasks of the numerical verifier.

[Depth.lean](Depth.lean) proves the time identity, exclusion identity, assignment swap, square inequality and aggregation over any linearly ordered field using Std. Conditional on each chosen file having the supplied cap, it proves 4000 times total saving is strictly less than 131 times total reference loss. With the positive loss established on the data, this gives the 3.275% ceiling. The axiom and type checks do not certify the animal labels, file selection or biological interpretation.

## Missingness and uncertainty

For the centred score the coefficient of each outcome is twice the centred update times its weight. A common shift cancels. Allowing separate shifts up to r in either direction changes the score by at most r times the sum of absolute coefficients, attained by taking the corresponding signs. The 81.88 m tipping radius uses **only** outcome error, with no physical clipping or simultaneous input error. Missingness differs from uncertainty on measured rows. Across the 3,583 issued targets, centring on all issues with unavailable labels allowed anywhere from 0 to 1500 m yields both signs.

Bootstrap intervals describe variation across observed date blocks at frozen predictions. Each occurrence of a sampled block contributes its files, maintaining file weights within the draw. Intervals use 20,000 resamples and linear percentile interpolation. The separate chronology for resampling the linked sample appears in [the first plan](plans/PLAN.md). Recurrent animals and shared instruments may make even these units dependent. Intervals are descriptive, with no correction for multiple exploratory analyses.
