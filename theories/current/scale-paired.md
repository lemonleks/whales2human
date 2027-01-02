# Balancing noise scales widened the difference between matched groups

T-2648 · @ivanbaluta · [#5471](https://github.com/DenisSergeevitch/whales2human/pull/5471) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/e46bf8bb69363e43490d251b923029942b4da23d/experiments/noise-borrow/scale29-plan.md) · [Frozen weights](https://github.com/ivanbaluta/whales2human/blob/e46bf8bb69363e43490d251b923029942b4da23d/experiments/noise-borrow/refits-fit.txt) · [Code before the new test](https://github.com/ivanbaluta/whales2human/blob/e460d9fe032b731acad122dd0bf9fb7552ddce43/experiments/noise-borrow/scale29.py) · [Scores and intervals](../../experiments/noise-borrow/scale29.txt) · [Checks and replay](#checks-and-replay)

**Balancing the two observed noise scales within each pair increased the difference in gains from +112.572 to +120.463 millionths of a correlation unit.** The paired change was +7.891 [+6.021, +9.761]. The original distribution of scales masked part of the difference in this simulation. The 7.01% increase describes the contrast between groups. It does not measure an improvement in prediction accuracy.

![Balancing scales widened the difference in gains. Most of the change under a full exchange came from changing the center.](../../experiments/noise-borrow/scale29.svg)

## What is being balanced?

[In #5468](https://github.com/ivanbaluta/whales2human/blob/c7e14147796ca9e0ecf3b8c768654d88cf148bb8/theories/current/tight-paired.md) the two groups differed by +135.194 millionths of a correlation unit even after matching on the current normalized root mean square (RMS) gap. The same ratio can arise from a small change in means with quiet noise or a larger change with louder noise. We asked whether the denominator of that ratio could explain the difference.

We simulated 40 seconds of Gaussian noise on three independent axes at 12.5 Hz. Each axis has variance one and lag-one correlation 0.5. For two copies of the same history we shifted the older 30 seconds in the same direction by RMS 0.45 and 0.50. Let O and T be the older and recent means on each axis. The recent 10 seconds stay unchanged across shifts. Let S be the RMS of the 1,500 residuals after subtracting each segment's own mean on each axis. The normalized gap is RMS(O - T) / S.

At both shifts we required a gap of at least 0.475 and an angle over 60 degrees between the older minus recent differences measured in the two halves. Among histories at or above [0.580](gap-choice.md) at shift 0.50, **crossings (LH)** were below 0.580 at 0.45 and **histories that stayed high (HH)** reached it both times. We paired the two groups on the gap at 0.50 and froze their labels. We scored only at 0.50.

The [plan](https://github.com/ivanbaluta/whales2human/blob/e46bf8bb69363e43490d251b923029942b4da23d/experiments/noise-borrow/scale29-plan.md) predicts smaller S for crossings. For a given gap at 0.50, undoing the same 0.05 shift has a larger relative effect when S is smaller and the mean change points along the shift. A smaller raw difference between means also brings the two fitted centers closer together. We predicted that balancing S would **increase** the difference in gains. A simultaneous interval entirely below zero would refute this prediction. An interval touching zero would leave it unresolved.

| Condition | Center for weight w | Starting sample | How it enters the comparison |
| --- | --- | --- | --- |
| Original | T + w(O - T) | Last observed sample X | Paired reference |
| Exchange | T + wa(O - T) | T + a(X - T) | Give each history its partner's S using a = partner S / own S |
| Center only | T + wa(O - T) | X | Change the center with the original continuation |
| Balanced | Both original and exchange | Both corresponding starts | Average the two squared losses for each history before taking square roots |

For the exchange, scaling each sample about T keeps T, the direction of O - T, the angle and each history's normalized gap fixed. We kept the new noise innovations in their original units. If we scaled the entire continuation as well, the correlation would be invariant. A unit test checks this control.

## What do the scores measure?

We used the [30 training runs from #5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). In turn we omitted each run and averaged the remaining 29 sets of weights, without refitting. The constant weight L was trained across all eligible histories. B uses the weight trained in the upper group. Both weight the older 30 seconds, with the remainder on the recent 10 seconds. For example, omitting run 11 gives 14.772% and 22.405%, respectively.

Each paired history supplied 64 four-second continuations with the same fresh innovations across conditions, weights and training exclusions. We estimated lag-one correlation from adjacent samples after subtracting the center, averaging squared errors against 0.5 over continuations and histories before taking the square root. Each history counts equally within its group.

**Gain = RMSE(B) minus RMSE(L)**, so positive values favor the constant. **D = gain for LH minus gain for HH**. We averaged each contrast over the 30 exclusions. The primary change is D(balanced) minus D(original). All gains and changes below are in millionths of a correlation unit. RMSE columns use the original units.

## How many histories could we compare?

We screened **1,677,721,600 new candidates**, IDs 10569091136-12246812735, in 256 independent pools of 20 blocks of 327,680 each. Within each pool we matched mutual nearest neighbors across groups on the normalized gap at 0.50. Lower IDs broke ties. Of 11,746 mutual pairs, 6,451 met the tolerance of 0.00001. No history was reused. There were 825,728 scored continuations.

| Screen | Count |
| --- | ---: |
| Angle at 0.45 alone | 131,694,085 |
| Angle at 0.50 alone | 75,726,145 |
| Both angles | 75,725,940 |
| Both angles and gap at least 0.475 at 0.50 | 14,045,842 |
| Both angles and both gaps at least 0.475 | 5,592,971 |
| Below 0.580 at 0.50, set aside because the two rules agree | 4,264,967 |
| At least 0.580 at 0.50 | 1,328,004 |

| Group | Before pairing | Without a qualifying partner | Paired | Fraction paired | Paired mean gap | Paired mean S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LH | 1,035,157 | 1,028,706 | 6,451 | 0.62% | 0.627594056 | 0.985443 |
| HH | 292,847 | 286,396 | 6,451 | 2.20% | 0.627594184 | 1.006748 |

**Plan clarification.** [Step 4](https://github.com/ivanbaluta/whales2human/blob/e46bf8bb69363e43490d251b923029942b4da23d/experiments/noise-borrow/scale29-plan.md#L28) retained a reference to an unpaired comparison from #5468. The [matching rule](https://github.com/ivanbaluta/whales2human/blob/e46bf8bb69363e43490d251b923029942b4da23d/experiments/noise-borrow/scale29-plan.md#L32) says to abstain on unmatched histories. We followed that rule in the published code. All 1,328,004 high histories determined the matching pool and random stream positions. We report counts before matching and no separate unpaired score. All 498 comparisons use the strict pairs only.

Paired gaps ranged from 0.601330 to 0.633861. The median absolute distance was 0.000004044, the mean 0.000004345 and the maximum 0.000009998. The signed mean (LH minus HH) was -0.000000128.

S was smaller for crossings in **4,867 of 6,451 pairs (75.45%)**, with 1,584 reversals and no ties. The mean difference in S was -0.021305 [-0.022823, -0.019788]. The fraction with smaller S minus one half was +0.254457 [+0.232528, +0.276385]. For a counterexample, crossing 12242297125 had S = 1.060032 and partner 12246163334 had S = 0.955881 at gaps of 0.620792 and 0.620796.

## Results

| Condition | Group | RMSE(L) | RMSE(B) | Gain | Simultaneous 95% interval |
| --- | --- | ---: | ---: | ---: | ---: |
| Original | LH | 0.071604736 | 0.071624452 | +19.716 | [-25.729, +65.160] |
| Original | HH | 0.072414218 | 0.072321362 | -92.856 | [-143.020, -42.692] |
| Balanced | LH | 0.071601947 | 0.071625993 | +24.047 | [-21.928, +70.021] |
| Balanced | HH | 0.072418679 | 0.072322262 | -96.417 | [-146.050, -46.783] |
| Exchange | LH | 0.071599158 | 0.071627535 | +28.377 | [-18.153, +74.908] |
| Exchange | HH | 0.072423140 | 0.072323163 | -99.977 | [-149.111, -50.843] |
| Center only | LH | 0.071604621 | 0.071631659 | +27.038 | [-19.500, +73.575] |
| Center only | HH | 0.072419749 | 0.072319398 | -100.351 | [-149.540, -51.161] |

| Between-group difference or paired change | Estimate | Simultaneous 95% interval |
| --- | ---: | ---: |
| D, original | +112.572 | [+45.114, +180.029] |
| D, balanced | +120.463 | [+52.978, +187.949] |
| D, exchange | +128.355 | [+60.789, +195.920] |
| D, center only | +127.388 | [+59.798, +194.979] |
| **Balanced minus original (primary)** | +7.891 | [+6.021, +9.761] |
| Exchange minus original | +15.783 | [+12.043, +19.523] |
| Center only minus original | +14.817 | [+11.132, +18.501] |
| Exchange minus center only | +0.966 | [+0.527, +1.406] |

For histories that stayed high, the upper weight reduced mean RMSE by 0.128% originally and by 0.133% after balancing. For crossings every condition left the winner unresolved.

The **full exchange** changed D by +15.783. Changing the center on the original continuations accounted for +14.817 (93.88% of that point estimate). Changing the starting sample at the new center added +0.966. These two contributions sum to the full exchange. The primary balanced change averages losses before the square root, so it need not equal half that sum.

## Uncertainty and counterexamples

We removed one whole pool at a time, retaining the same weights and pairings elsewhere. The paired jackknife uses the same omission for every contrast. The approximate simultaneous 95% intervals use 3.952000404000467 standard errors (Student t with 255 degrees of freedom, Bonferroni correction for 16 contrasts across 30 exclusions and their mean plus two scale comparisons). The training sets overlap and share test histories. Inference is conditional on the frozen weights.

All 30 exclusions gave positive intervals for the primary change, with estimates from +7.413 to +8.364. Its mean estimate had a standard error of 0.473. Dropping any one pool left the change between +7.781 and +7.996. Dropping the largest (39 pairs, first ID 12233705536) gave +7.882.

The change was positive in 218 pools and negative in 38 when scored separately. Among pools with 28 pairs, the one starting at ID 11421059136 gave -16.966 and the one at ID 11480041536 gave +33.414. These are descriptive examples. The pooled result weights each history equally.

<details>
<summary>Pairs in each of the 256 pools in ID order, starting at pool 0</summary>

```text
27 24 21 24 23 27 26 18 24 18 27 27 22 22 35 30
19 26 26 18 24 27 25 31 30 24 21 25 28 34 35 24
25 25 23 17 33 27 17 38 17 32 29 35 15 20 19 34
26 30 29 17 21 30 20 29 25 27 25 26 29 20 19 20
23 21 27 25 31 22 23 28 38 24 21 18 31 27 27 22
23 24 32 20 26 22 32 23 24 25 20 20 22 24 24 22
28 35 26 27 33 26 17 21 22 25 31 23 14 23 27 21
22 14 25 29 27 19 23 30 21 23 25 21 28 24 28 20
25 24 28 27 22 30 33 22 18 23 29 28 23 34 27 22
28 25 30 34 31 14 36 24 29 23 30 18 32 25 33 24
18 33 29 24 23 24 22 19 28 21 25 27 22 25 27 31
22 21 23 32 31 31 23 32 29 20 38 31 19 23 22 18
36 21 17 32 24 30 27 31 28 16 17 24 27 27 23 19
27 17 26 15 25 26 25 24 19 22 18 25 20 28 21 24
30 23 27 35 31 25 25 17 25 22 26 25 25 23 29 24
30 29 26 23 26 26 23 19 34 27 21 28 28 25 39 30
```

</details>

## Limits and next test

At fixed normalized gap, changing S necessarily changes the raw distance between the means. We measured sensitivity to that joint transformation. We cannot isolate a causal effect of noise scale alone. The overlap covers less than 1% of the high histories, and the labels require both shifts. This synthetic [click matching](../../discoveries/click-imprint.md) calibration test uses no recordings and measures no click matches or whale behavior.

A follow-up could select the constant when S is below one and the upper weight otherwise. One is the background standard deviation in this simulation. Test this rule on fresh histories in the same gap range against both fixed choices, without using the 0.45 label for selection. A difference in gains between groups does not establish that such a rule helps.

## Checks and replay

The [source ledger](../../SOURCES.md) records all reuse. We published the plan before the old check and the scoring code before the new simulations. This branch contains [the #5464 matching code](https://github.com/ivanbaluta/whales2human/blob/26349bac538ef9bc52d2473ee4922555c35e7efd/experiments/noise-borrow/rms29.py) unchanged (Git blob `0c7471e5707ab5fb89a189ff28bbe017ec9d2c83`). The [fit table](https://github.com/ivanbaluta/whales2human/blob/e46bf8bb69363e43490d251b923029942b4da23d/experiments/noise-borrow/refits-fit.txt) has SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` with LF endings and the final newline.

For an [exploratory check](../../experiments/noise-borrow/scale29-old.txt), we reused pools 0, 64, 128 and 192 from #5468. All 103 strict pairs and the 480 original loss sums matched the earlier run. The scale difference was -0.012614. D rose from +85.968 to +88.589, a change of +2.622. None of these histories entered the new estimates or intervals.

We independently reconstructed the first old pool and new pools 0, 64, 128 and 192 using exhaustive distances, raw residuals, explicit deletion of training rows and direct adjacent products. The new checks agreed on 189 mutual and 111 strict pairs. IDs and counts matched exactly. Individual gaps and scales agreed within 4.5e-16, and the maximum discrepancy across 1,440 new loss sums was 8.33e-17. A separate calculation summed retained pools from scratch for every omission, reproduced all 498 interval decisions and matched 3,506 printed values within 5e-13.

Run from the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`. The simulation uses up to eight workers.

```sh
python3 -I experiments/noise-borrow/test_scale29.py
python3 -I experiments/noise-borrow/scale29.py --old
python3 -I experiments/noise-borrow/scale29.py
python3 -I experiments/noise-borrow/scale29_plot.py
```

Compare standard output from the two simulation commands to `scale29-old.txt` and `scale29.txt`, respectively. Pool counts go to standard error. The plot reads the committed table. For the underlying values, add `--blocks blocks.npy --pairs pairs.npy` to the fresh run with distinct unused paths. The pair columns are the two IDs, gaps and scales, always LH then HH. For distances take the absolute difference of columns 3 and 4 (one-based). The pool table starts with the first ID, nine screen counts, two gap sums, two scale sums and counts for smaller and equal S. The remaining 360 columns sum squared losses in order of original, exchange and center only, then LH and HH, L and B, and training exclusion 1 through 30.

The fresh run ends with `full prediction supported`. The SHA-256 of its 755 output lines with LF endings and the final newline is `857294d82667a41c26155213c97263c49d379d72f3577772ea091e3fe7743245`.

<details>
<summary>Reproduce the gap distances and descriptive pool examples from the optional outputs</summary>

```python
import numpy as np

pairs = np.load("pairs.npy", allow_pickle=False)
gap = pairs[:, 2:4]
d = gap[:, 0] - gap[:, 1]
print(gap.min(), gap.max(), np.median(abs(d)), abs(d).mean(), abs(d).max(), d.mean())
print((pairs[:, 4] < pairs[:, 5]).sum(), (pairs[:, 4] == pairs[:, 5]).sum())

rows = np.load("blocks.npy", allow_pickle=False)
n = rows[:, 9]
own, swap, _ = rows[:, 16:].reshape(-1, 3, 2, 2, 30).transpose(1, 0, 2, 3, 4)

def difference(sums):
    rmse = np.sqrt(sums / n[:, None, None, None])
    gain = (rmse[:, :, 1] - rmse[:, :, 0]).mean(-1)
    return (gain[:, 0] - gain[:, 1]) * 1e6

change = difference((own + swap) / 2) - difference(own)
print((change > 0).sum(), (change < 0).sum())
for i in (change.argmin(), change.argmax(), n.argmax()):
    print(int(rows[i, 0]), int(n[i]), change[i])
```

</details>
