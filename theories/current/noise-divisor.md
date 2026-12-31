# The projection drop grew when a third noise record supplied the divisor

T-2648 · @ivanbaluta · [#5112](https://github.com/DenisSergeevitch/whales2human/pull/5112) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/a996ca83d59ead715b5cdb9ed345c5ed8d5bd59b/experiments/noise-divisor/plan.md) · [Program](../../experiments/noise-divisor/divisor.py) · [Tests](../../experiments/noise-divisor/test_divisor.py) · [Results by record](../../experiments/noise-divisor/results.txt)

**The drop persisted when the cross product and projection shared noise but the divisor used independent noise.** On 128 new synthetic records the mean drop after subtracting eight controls was +0.008428 with independent divisor noise and +0.006484 with the original divisor. The increase was +0.001944, with a simultaneous 95% interval of +0.000770 to +0.003118.

[In #5111](https://github.com/ivanbaluta/whales2human/blob/b1c622873dd0ba802e6996ceb06f552c858b8163/theories/current/noise-reuse.md) we changed only the noise in a vector projected on a fitted template. That change broke two links at once. The projected noise had also been used in a pulse-noise cross product and in the lengths used to normalize the score. Here we kept the cross product fixed and repeated the comparison with a third noise record in those lengths alone.

## The four scores

Each row uses a single divisor. Moving across a row replaces the projected noise Z with independent J. The table gives means after subtracting eight control rhythms (Net8). The last column is the first score minus the second, computed within each record before averaging.

| Divisor noise | Project Z | Project J | Drop |
| --- | ---: | ---: | ---: |
| Original Z | +0.0068091 | +0.0003250 | +0.0064842 |
| Independent Y | +0.0093046 | +0.0008767 | +0.0084279 |

With the original noise in the projection, changing the divisor raised the mean by +0.0024954. With independent projected noise, the corresponding increase was +0.0005517 and its interval included zero. We tested the difference of these changes directly.

## What the third record changes

Let P be the interpolated pulse vector and Z the noise read from the same samples. At each fixed waveform we read at two nearby positions N and F. The bar denotes the mean of those two reads. For each probe, placement, operator and stream, we kept the numerator M from [#5109](https://github.com/ivanbaluta/whales2human/blob/9d666a983024a4d5d7a1f5aee10dbf7bb01333c3/theories/current/read-energy.md) unchanged.

```text
M    = 2 * (P_F dot Z_F - P_N dot Z_N)
sN   = length(P_N + B_N)
sF   = length(P_F + B_F)
K_B  = sN * sF * (sN + sF)
```

For each cell AB we projected `(Pbar + Abar) * M / K_B` on the same template. The first letter A gives the projected noise Z or J. The second B gives the divisor noise Z or Y. For Y we recomputed both lengths using the same local pulse vectors. We used Y nowhere else.

We drew one independent raw record each for J and Y per simulation. Each shared the original sample indices and interpolation weights across windows, probes, renderings and nine streams. We froze training, the pulse schedule, pair membership and all masks. The crossed scores are diagnostics on one interaction term. They do not represent complete scores of newly recorded signals.

## Primary comparison

The prediction required a positive drop under each divisor both on the listed rhythm and after subtracting the controls. All four lower bounds exceeded zero. The decision held when leaving out each record in turn.

| Drop | Mean | Simultaneous 95% interval | Positive records |
| --- | ---: | ---: | ---: |
| DZ, original divisor, listed | +0.0064746 | +0.0054247 to +0.0075244 | 119/128 |
| DZ, original divisor, Net8 | +0.0064842 | +0.0054173 to +0.0075510 | 120/128 |
| DY, independent divisor, listed | +0.0083604 | +0.0069704 to +0.0097505 | 118/128 |
| DY, independent divisor, Net8 | +0.0084279 | +0.0070293 to +0.0098265 | 117/128 |

**Counterexamples.** In run 1999, replacing the projected noise increased the adjusted interaction under both divisors. DZ was -0.0000402 and DY was -0.0025509. In run 1985 the direction depended on the divisor, with DZ -0.0014183 and DY +0.0072528. The [full output](../../experiments/noise-divisor/results.txt) lists every record, including all exceptions.

## How much did the divisor matter?

The secondary comparisons below subtract the independent-divisor score from the original-divisor score. The last row subtracts the two drops in the same order. A negative value there means a larger drop with the independent divisor. The plan specified a two-sided comparison without a predicted sign.

| Contrast | Listed mean and simultaneous 95% interval | Net8 mean and simultaneous 95% interval |
| --- | ---: | ---: |
| HZ = ZZ - ZY | -0.0024250 [-0.0034559, -0.0013940] | -0.0024954 [-0.0035018, -0.0014890] |
| HJ = JZ - JY | -0.0005391 [-0.0013321, +0.0002539] | -0.0005517 [-0.0013497, +0.0002463] |
| I = DZ - DY | -0.0018859 [-0.0030488, -0.0007229] | -0.0019437 [-0.0031178, -0.0007696] |

The adjusted drop was larger under independent divisor noise in 82 records and smaller in 46. The mean difference had the same sign for both [fixed renderings](https://github.com/ivanbaluta/whales2human/blob/8be0267d257b174a717f25ca0e0e7625bcb1ee5e/theories/current/switch-contact.md), -0.0018908 with closer contact and -0.0019966 with farther contact.

We used two-sided t intervals with Bonferroni adjustment within the primary family of four and the secondary family of six. The output also gives descriptive 95% intervals for individual cells. In particular, the adjusted JY mean was +0.0008767 [+0.0001880, +0.0015654]. This interval has no adjustment for examining multiple cells. Under the sign check below JY has zero expectation over the original late noise. The positive sample mean is a reason to check another batch.

## Coverage, checks and limits

Of 24,576 designated centers, 6,221 had contact at both original rates and 18,355 only at 10 Hz. No gaps tied. [Matching](gap-match.md) within 0.5 ms by side and gap without replacement left 264 and 12,398 unmatched respectively. All 128 records contributed 33 to 61 pairs each, 5,957 in total. The original four groups contributed 2,295, 1,691, 1,124 and 847 pairs. We averaged the two renderings, then pairs within records, then records equally. The controls add no independent records.

The [score](../../experiments/noise-divisor/plan.md#signed-score) retains the 40 ms probes of each neighbor and the same signed read, operator and placement comparisons. Restoring Z in both lengths recovered the original calculation. We checked opposite signs of J under both divisors, including after reduction by pair. We verified the difference of drops against the projected product of M, the difference of the noise midpoints and the difference of the reciprocal divisors.

With Y supplying the divisor, reversing the original late Z reverses M while keeping both lengths fixed. The half-sum of the two JY scores was zero. In ZY the half-sum retained exactly the term with Z in both the cross product and projection.

The shared noise in the cross product and projection sufficed to sustain the drop here. Replacing the divisor changes its association with both the numerator and the original projection. The difference of drops cannot assign independent causal shares to those two links. This is a [synthetic](../../SOURCES.md) offline score with no source identification or listener forecast.

**Next test.** Use the linear read operators and their shared raw sample indices to predict the expected drop at the independent divisor. Compare that prediction with fresh records and repeat the JY sign check. The two reads share samples even when all three noise records are independent.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads, other branches or field data are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-divisor/test_divisor.py
python3 -I experiments/noise-divisor/divisor.py
```

Expect 28 tests. The program checks 5,878 pairs and 18 means from #5111 on 1856-1983 before evaluating 1984-2111. Look for `R W ties pairs unmatched R W 6221 18355 0 5957 264 12398`, `Decision supported stable True` and `Omissions supported 128`.

A separate implementation reproduced pair assignments, phases, four scores and five contrasts across both renderings and all nine streams (largest absolute discrepancy below 2e-14), intervals and omissions. We added an explicit pair-level sign check for J with the independent divisor and reproduced all 239 output lines. No eligibility, scoring or decision rule changed.
