# Replacing the projected noise reduced the pulse-noise interaction in 120 of 128 records

T-2648 · @ivanbaluta · [#5111](https://github.com/DenisSergeevitch/whales2human/pull/5111) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/a1874a08879143f4e366d32c16f10d22cafb5689/experiments/noise-reuse/plan.md) · [Program](../../experiments/noise-reuse/reuse.py) · [Tests](../../experiments/noise-reuse/test_reuse.py) · [Results by record](../../experiments/noise-reuse/results.txt)

**After subtracting eight control rhythms, the mean interaction fell from +0.0069788 to -0.0001856.** The paired drop was +0.0071644 with a simultaneous 95% interval of +0.0060242 to +0.0083046. Reusing the same background in two parts of the calculation accounted for the positive mean in this simulation.

The interval for the score with one independent replacement per record included zero. We could also calculate its expected value across all possible replacements. That estimate was slightly negative. There is evidence of a drop, but the experiment does not establish a zero residual.

## What changed in the calculation?

[In #5109](https://github.com/ivanbaluta/whales2human/blob/9d666a983024a4d5d7a1f5aee10dbf7bb01333c3/theories/current/read-energy.md) the pulse-noise interaction contributed +0.007162 to the change in signal normalization after subtracting eight control rhythms. The same background noise appeared in the weight of the interaction and in the vector being projected. The two appearances can reinforce each other even when the noise has zero mean.

We repeated that calculation twice on each new record. The two versions used identical pulses, probe times, interpolation windows, training, noise in the weight and normalization lengths. We changed just the background in the vector projected on the template for the interaction.

Let P be a read of the pulses alone and Z the corresponding read of the original noise. At the two read positions N and F the noisy signal has lengths sN and sF. We used the [same weight as before](../../experiments/noise-reuse/plan.md#split-only-the-noisy-signal-length-contribution).

```text
u = 2 * (P_F dot Z_F - P_N dot Z_N) / (sN * sF * (sN + sF))
```

A bar denotes the average of the two reads. We projected each of the following vectors and applied the same signed differences.

| Quantity | Vector | Interpretation |
| --- | --- | --- |
| C | u times (Pbar + Zbar) | Original interaction |
| CI | u times (Pbar + Jbar) | Independent noise in the projection only |
| CP | u times Pbar | Contribution from projecting the pulses |
| CZ | u times Zbar | Contribution from projecting the original noise |
| CJ | u times Jbar | Contribution from projecting independent noise |

We generated one independent raw noise record per simulation and read it at the original indices to obtain J. This preserved the shared samples across windows, phases, probes and control rhythms. We kept both original signal lengths even when projecting Pbar + Jbar. Only the interaction contribution was recomputed this way. CI does not represent the entire score of a new recording.

**Two checks.** Putting Z back recovered C. Flipping the sign of J and averaging the two replacement scores recovered CP for every pair and stream. Only the positive J draw entered the main comparison. Because J is independent and centered, CP is also the exact expected replacement score conditional on the original record. CZ is the expected reduction. This gives a way to check how much a single replacement draw matters.

## Paired test on 128 new records

We predicted a positive original interaction C and a positive difference C minus CI, called Rdrop. Both had to hold for the listed rhythm and after control subtraction (Net8).

| Primary outcome | Mean | Simultaneous 95% interval | Positive records |
| --- | ---: | ---: | ---: |
| C, listed | +0.0069600 | +0.0060828 to +0.0078373 | 124/128 |
| C, Net8 | +0.0069788 | +0.0061024 to +0.0078552 | 124/128 |
| Rdrop, listed | +0.0071700 | +0.0060363 to +0.0083038 | 120/128 |
| Rdrop, Net8 | +0.0071644 | +0.0060242 to +0.0083046 | 120/128 |

All four lower bounds exceeded zero. Repeating the decision after omitting each record in turn gave the same result on all 128 omissions. The adjusted mean drop ranged from +0.0070523 to +0.0072773 under these omissions.

**Where it went the other way.** In record 1883 the adjusted interaction rose from +0.0036616 to +0.0059035. In record 1908 it changed sign from -0.0029712 to +0.0041949. The other six increases occurred in 1897, 1907, 1921, 1945, 1961 and 1969. The [output](../../experiments/noise-reuse/results.txt) gives every record and both fixed renderings.

## How much remained?

We used a separate family of eight comparisons for the four contributions below. Both families use two-sided t intervals over records with Bonferroni adjustment within the family.

| Component | Listed mean and simultaneous 95% interval | Net8 mean and simultaneous 95% interval |
| --- | ---: | ---: |
| Projected pulses CP | -0.0001868 [-0.0003398, -0.0000338] | -0.0001790 [-0.0003392, -0.0000188] |
| Original projected noise CZ | +0.0071469 [+0.0061794, +0.0081143] | +0.0071578 [+0.0061874, +0.0081282] |
| Independent projected noise CJ | -0.0000232 [-0.0008659, +0.0008196] | -0.0000066 [-0.0008594, +0.0008462] |
| Replacement interaction CI | -0.0002100 [-0.0010577, +0.0006377] | -0.0001856 [-0.0010498, +0.0006786] |

The original projected noise contributed more than the original total on average because the pulse projection offset it slightly. The independent projection added sampling variability. Its mean contribution was close to zero. The interval for CI is wider than that for CP because CI includes the random draw of J.

| Fixed rendering | Original Net8 | Replacement Net8 | Paired drop |
| --- | ---: | ---: | ---: |
| N | +0.0070256 | -0.0001656 | +0.0071911 |
| F | +0.0069321 | -0.0002056 | +0.0071377 |

## What counts as one observation?

The unit is a synthetic record. We averaged both fixed renderings and the matched pairs within each record. We gave each record equal weight. Net8 is the listed rhythm minus the mean of eight independently timed control rhythms. All nine streams shared the two noise arrays. The controls and sign checks add no independent observations.

The [two renderings](https://github.com/ivanbaluta/whales2human/blob/8be0267d257b174a717f25ca0e0e7625bcb1ee5e/theories/current/switch-contact.md) place the center in contact with the nearer (N) or farther (F) neighbor after second differences at 12.5 Hz. We held each rendering fixed while comparing the two read positions. The [score](../../experiments/noise-reuse/plan.md#signed-score) uses the same 40 ms early and late probes of each neighbor, the same linear and nearest reads and the same comparison of second differences with raw samples as #5109.

Of the 24,576 designated centers, 6,088 had contact at both original rates and 18,488 only at 10 Hz. No gaps tied. [Matching](gap-match.md) without replacement by closer side and gap within 0.5 ms left 210 and 12,610 centers unmatched respectively. We used 5,878 pairs across all 128 records, with 30 to 59 pairs in each. The four original groups contributed 2,197, 1,718, 1,124 and 839 pairs.

## Remaining ambiguity

The substitution breaks the link between the projected noise and the noise in **both** the cross product and the divisor. The result concerns a [synthetic](../../SOURCES.md) offline score. It cannot establish a biological response, identify a source or show how whales hear background noise.

**Next test.** Keep Z in the cross product and compute both lengths in the divisor using a third, independent noise record. Compare projecting Z with projecting J under that same divisor. This would preserve the shared noise in the cross product alone and test whether the drop persists.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads, field recordings or other branches are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-reuse/test_reuse.py
python3 -I experiments/noise-reuse/reuse.py
```

Expect 23 tests. The program checks 5,977 pairs and 21 means from #5109 on 1728-1855 before scoring 1856-1983. Look for `R W ties pairs unmatched R W 6088 18488 0 5878 210 12610`, `Decision supported stable True` and `Omissions supported 128`.

A separate implementation reproduced pair assignments, phases and all six contributions for both renderings across all nine streams (largest absolute discrepancy below 4e-15), intervals and omissions. All 214 lines of output reproduced. No eligibility, scoring or decision rule changed.
