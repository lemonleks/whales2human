# Choosing by noise scale beat the upper weight but left the constant comparison open

T-2648 · @ivanbaluta · [#5473](https://github.com/DenisSergeevitch/whales2human/pull/5473) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/ca42eae700410228ad8a488ebdf8588f5d3ee719/experiments/noise-borrow/select29-plan.md) · [Frozen weights](https://github.com/ivanbaluta/whales2human/blob/ca42eae700410228ad8a488ebdf8588f5d3ee719/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/0055113bf88ddc8fc785e0372f3f4a6f03f89e34/experiments/noise-borrow/select29.py) · [Full results](../../experiments/noise-borrow/select29.txt) · [Checks and replay](#checks-and-replay)

**On 115,808 fresh simulated histories the rule reduced RMSE by 0.0287% against the upper weight. Its RMSE was 0.0028% higher than the constant's, with no clear winner in that comparison.** The prediction required two wins. One comparison remains unresolved, so these data give no reason to replace the constant.

![The gain interval against the constant crosses zero. The gain interval against the upper weight is positive.](../../experiments/noise-borrow/select29.svg)

## From matching to a prediction

[In #5471](https://github.com/ivanbaluta/whales2human/blob/e86489444ff32dbd1182b803668ff85ec83a806a/theories/current/scale-paired.md) the history crossing the cutoff had smaller residual noise scale in 75.45% of matched pairs. Balancing scales widened the difference in gains by 7.01%. That contrast used two shifts of the same history to identify crossings. It left open whether a rule using only one observed history could improve a prediction.

We kept the rounded gap range from those pairs. This time all qualifying histories entered in their natural proportions. We used no matching, no second shift and no knowledge of a crossing. The new sample tests the specific rule proposed in #5471. A single fixed weight could win if the original association depended on the selection or failed to identify which weight reduced error.

## What the rule can see

We generated three independent axes of Gaussian noise sampled at 12.5 Hz with variance one and lag-one correlation 0.5. We shifted the mean of the older 30 seconds by an RMS of 0.50. The most recent 10 seconds and the four seconds to forecast have no imposed shift. The generator knows the shift. The rule sees only the first 40 seconds.

We calculated the mean of each segment separately on each axis. S is the root mean square (RMS) of the 1,500 residuals around those means. The normalized gap is the RMS difference between the two mean vectors divided by S. To qualify, the older minus recent differences from the two halves had to point more than 60 degrees apart and the gap had to lie between 0.60133 and 0.63386 inclusive. Both checks use the observed history.

All three methods estimate the center as a weighted average of the older and recent means. We used the same [30 training runs from #5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt), omitting one run at a time and averaging the other 29 fitted weights. For example, omitting run 11 gives these weights on the older segment.

| Method | Training or selection | Older weight for exclusion 11 |
| --- | --- | ---: |
| L, constant | Fitted across eligible training histories | 14.772% |
| B, upper | Fitted above the gap cutoff of 0.580 | 22.405% |
| A, scale rule | Choose L when S < 1 and B when S >= 1 | 14.772% or 22.405% |

We made each choice before drawing 64 four-second continuations from the final sample of that history. We shared these draws across methods and exclusions. After subtracting the chosen center, we estimated lag-one correlation from adjacent values. We averaged squared errors against 0.5 across continuations and histories before taking the square root. Each history has equal weight. We then averaged the 30 RMSE values for each method.

## Who qualified?

All 419,430,400 candidates were new (IDs 12246812736-12666243135). They came from 1,280 independent blocks of 327,680 candidates. The table accounts for every candidate once.

| Outcome | Count |
| --- | ---: |
| Angle at most 60 degrees | 400,501,954 |
| Angle passed, gap below 0.60133 | 18,752,301 |
| Angle passed, gap above 0.63386 | 60,337 |
| In range, S below one, choose L | 64,904 |
| In range, S at least one, choose B | 50,904 |

Of 18,928,446 histories passing the angle screen, 115,808 had a qualifying gap. All supplied 64 continuations (7,411,712 in total). The rule used L on 56.04% of eligible histories and B on 43.96%. Only 0.0276% of all candidates entered this comparison.

## Which choice helped?

The table gives mean RMSE in correlation units. Lower is better. The two scale groups are descriptive.

| Sample | L, constant | B, upper | A, scale rule |
| --- | ---: | ---: | ---: |
| All eligible histories | 0.071809416 | 0.071831993 | 0.071811405 |
| S below one | 0.071789558 | 0.071826300 | 0.071789558 |
| S at least one | 0.071834728 | 0.071839251 | 0.071839251 |

The only opportunity for A to improve on L is at S of one or more. There, using B **raised** the point estimate of RMSE by 4.523 millionths. Below one, choosing L instead of B lowered it by 36.743 millionths. The overall scores pool squared losses before taking roots, so the overall gains are not weighted averages of those subgroup differences.

Gain is fixed RMSE minus A's RMSE in millionths of a correlation unit. Positive favors A. Both mean intervals had to be above zero for support. Either interval entirely below zero would have falsified the prediction.

| Comparison | Mean gain | SE | Simultaneous 95% interval | Result |
| --- | ---: | ---: | ---: | --- |
| L minus A | -1.989 | 1.800 | [-8.036, +4.058] | Unresolved |
| B minus A | +20.588 | 1.971 | [+13.969, +27.208] | Favors A |

We used a paired jackknife, dropping the same block from every method and training exclusion in turn. Intervals use a Student t multiplier of 3.3585955362650095 with 1,279 degrees of freedom and a Bonferroni correction for 62 comparisons (two per exclusion and two means). They are approximate and conditional on the fitted weights. The 30 training exclusions share training data and test histories.

## Counterexamples and robustness

Every exclusion gave a negative point estimate against L (from -3.344 to -0.724), but all 30 intervals crossed zero. Against B the 30 estimates ranged from +18.306 to +23.008 and all intervals were positive. The [full table](../../experiments/noise-borrow/select29.txt) reports each one.

The blocks had 63 to 118 eligible histories, with a median of 90. Omitting the largest block (first ID 12360190016, 118 histories) gave gains of -1.978 against L and +20.609 against B. Across all omissions the ranges were -2.175 to -1.806 and +20.406 to +20.784 respectively.

Scored separately, A beat L in 603 blocks and lost in 677. It beat B in 802 and lost in 478. It beat both in 379 and lost to both in 254. These counts and extremes describe variation across blocks. The primary comparison weights histories equally.

| First ID | Histories | L minus A | B minus A |
| --- | ---: | ---: | ---: |
| 12248778816 | 80 | -219.231 | -17.398 |
| 12293670976 | 93 | +231.957 | -43.830 |
| 12281874496 | 93 | -27.063 | -219.108 |
| 12295964736 | 77 | +95.813 | +296.997 |

## Limits and next test

This test uses a narrow gap range and a fixed reference scale of one. A different sensor gain would change S even if the normalized gap stayed the same. We tested one shift and one noise model. We cannot infer performance on recordings, click matches or whale behavior. This is a synthetic [click matching](../../discoveries/click-imprint.md) calibration result.

A follow-up could use these histories only for training. Fit one cutoff for S, allowing a constant choice everywhere. Freeze it, then compare with the best fixed choice selected on the same training set using independent noise. If training selects no switch, report that outcome before spending a new sample. This would test whether choosing the cutoff from data adds anything over simply retaining one weight.

## Checks and replay

The [source ledger](../../SOURCES.md) records reuse. We published the plan and code before generating this test sample. The [training table](https://github.com/ivanbaluta/whales2human/blob/ca42eae700410228ad8a488ebdf8588f5d3ee719/experiments/noise-borrow/refits-fit.txt) has SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` with LF endings and a final newline.

We independently regenerated 32 blocks (zero-based indices 0, 40, ..., 1240), deleted each training row explicitly and computed the correlations by direct centering and adjacent products. All IDs of the blocks and all screen counts matched, including 1,614 low and 1,263 high scale histories. The largest absolute difference across 3,840 loss sums was 1.11e-16.

A second calculation obtained each gain by dividing the difference of squared errors by the sum of RMSEs after averaging over histories. Only the group where the choices disagree contributes to that numerator. It verified all 62 interval decisions and the overall verdict, matching all 653 printed numeric estimates within 5e-13.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run the following commands. The simulation uses up to eight workers.

```sh
python3 -I experiments/noise-borrow/test_select29.py
python3 -I experiments/noise-borrow/select29.py
python3 -I experiments/noise-borrow/select29_plot.py
```

Compare standard output from the simulation to [select29.txt](../../experiments/noise-borrow/select29.txt). Progress goes to standard error. The plot reads the committed table. To reproduce the descriptive block checks, add `--blocks blocks.npy` to the simulation command with an unused path. The first six columns are first ID, number passing the angle screen, counts below and above the gap range, then counts below and at or above S = 1 among survivors. The other 120 columns hold sums of squared losses by scale group, fixed choice and training exclusion.

The simulation ends with `full prediction unresolved`. The SHA-256 of its 162 output lines with LF endings and a final newline is `7dcc795a5349ab575942d9e8ef8ca22a602cd76fb7668c43ed2dd52cc1bef53c`.

<details>
<summary>Reproduce descriptive wins, losses and extreme blocks</summary>

```python
import numpy as np

rows = np.load("blocks.npy", allow_pickle=False)
n = rows[:, 4:6].sum(1)
sums = rows[:, 6:].reshape(-1, 2, 2, 30)
fixed = sums.sum(1)
chosen = sums[:, 0, 0] + sums[:, 1, 1]
rmse = np.sqrt(fixed / n[:, None, None])
rule = np.sqrt(chosen / n[:, None])
gain = (rmse - rule[:, None, :]).mean(2) * 1e6
print("wins and losses", (gain > 0).sum(0), (gain < 0).sum(0))
print("wins against both", (gain > 0).all(1).sum())
print("losses against both", (gain < 0).all(1).sum())
for i in np.r_[gain.argmin(0), gain.argmax(0), n.argmax()]:
    print(int(rows[i, 0]), int(n[i]), *gain[i])
```

</details>
