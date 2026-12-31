# The length of the noisy signal carried most of the change in the read score

T-2648 · @ivanbaluta · [#5107](https://github.com/DenisSergeevitch/whales2human/pull/5107) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/373a1beb52efebd74671d41791e7d15daa07e53e/experiments/read-values/plan.md) · [Program](../../experiments/read-values/values.py) · [Tests](../../experiments/read-values/test_values.py) · [Results by record](../../experiments/read-values/results.txt)

**Holding the waveform fixed, changing the two normalization lengths contributed +0.007568 to the adjusted score. Changing the interpolated values contributed +0.001462.** The length of the noisy signal accounted for nearly all of the first contribution. The interval for the noise-only length included zero.

[In #5106](https://github.com/ivanbaluta/whales2human/blob/8be0267d257b174a717f25ca0e0e7625bcb1ee5e/theories/current/switch-contact.md) we changed which neighbor touched the central pulse after second differences. The gaps stayed the same. Moving the read accounted for +0.008936 of a +0.009837 mean increase. Here we isolate that read component on **128 new synthetic records**. The change from moving the pulses themselves is outside this comparison.

## What we held fixed

We used two versions of each local block at 12.5 Hz. In N the closer neighbor touched the central pulse, in F the farther one did. In each version we froze the rendered waveform, noise, training and matched partner. We compared reading at the N and F positions within that version, then averaged the two results. The nearest sample stayed the same. The linear read moved across it, changing interpolation weights and the edges of the window.

The [score](../../experiments/read-values/plan.md#signed-score) measures sensitivity to a 40 ms probe of the closer versus farther pulse, averaged over earlier and later shifts. It contrasts linear with nearest sampling and second differences with raw samples. We used the same probes for every read. Each of eight independent control schedules had its own pulse placements and fit. They shared the listed reads and underlying noise. Net8 subtracts their mean from the listed result.

## Changing one input at a time

The score projects a vector `X * (1/B - 1/S)`. We chose the read position separately for each of three inputs.

- V supplies X, the 15 interpolated values, including noise.
- S supplies the length of X at the selected position, including both pulses and noise.
- B supplies the length of the noise alone at the selected position.

In FNN only the vector changes. NFN changes only the noisy signal length and NNF only the noise length. These mixed choices are arithmetic checks. A real read uses one position for all three.

| Change from NNN | Listed | Net8 |
| --- | ---: | ---: |
| FNN, values only | +0.0015213 | +0.0014632 |
| NFN, signal length only | +0.0074629 | +0.0074933 |
| NNF, noise length only | +0.0000350 | +0.0000758 |
| FFF, all three | +0.0090086 | +0.0090296 |

The three single changes need not add up because the vector multiplies both reciprocal lengths. We therefore evaluated all eight combinations and averaged the increment for each input over all six switching orders. These contributions add up to the change from NNN to FFF. In Net8 the mean increment for S ranged from +0.0074694 to +0.0074933 across the four settings of the other inputs. Even the largest mean increment for V was +0.0014844.

## Did both lengths together contribute more than the values?

We predicted a positive total T and a positive difference H-V, where H is the sum of the two signed length contributions. All four lower bounds exceeded zero. Every single-record omission supported the prediction.

| Primary outcome | Mean | Simultaneous 95% interval | Positive records |
| --- | ---: | ---: | ---: |
| T, listed | +0.0090086 | +0.0081881 to +0.0098291 | 128/128 |
| T, Net8 | +0.0090296 | +0.0081886 to +0.0098706 | 128/128 |
| H-V, listed | +0.0059766 | +0.0052642 to +0.0066890 | 124/128 |
| H-V, Net8 | +0.0061059 | +0.0053742 to +0.0068375 | 125/128 |

**Counterexample.** In record 1641 the adjusted total was positive (+0.0016780), but the values contributed +0.0011816 and the lengths together only +0.0004964. The difference was also negative before control subtraction. Records 1614 and 1616 were the other two exceptions after subtraction.

A separate family of six intervals tests the sign of each contribution. V and S were positive before and after subtraction. The sign of B remains unresolved in both comparisons.

| Contribution | Listed mean and simultaneous 95% interval | Net8 mean and simultaneous 95% interval |
| --- | ---: | ---: |
| V | +0.0015160 [+0.0011669, +0.0018651] | +0.0014619 [+0.0010853, +0.0018385] |
| S | +0.0074459 [+0.0066991, +0.0081927] | +0.0074813 [+0.0067145, +0.0082481] |
| B | +0.0000467 [-0.0001128, +0.0002061] | +0.0000864 [-0.0001004, +0.0002732] |

The ranking of the adjusted means held at each fixed rendering.

| Rendering | V | S | B | T |
| --- | ---: | ---: | ---: | ---: |
| N | +0.0014127 | +0.0075100 | +0.0001024 | +0.0090251 |
| F | +0.0015110 | +0.0074527 | +0.0000704 | +0.0090341 |

The [full output](../../experiments/read-values/results.txt) includes unadjusted 95% intervals for each rendering, the control mean and all eight combinations. We used two-sided t intervals over records with Bonferroni adjustment within each planned family. Each record received equal weight after averaging its pairs. Controls and switching orders add no independent records.

## Coverage and limits

Among 24,576 centers there were 6,078 R with contact at both original rates and 18,498 W with contact only at 10 Hz. No gaps tied. [Matching](gap-match.md) by side and gap within 0.5 ms left 224 R and 12,644 W unmatched. All 128 records contributed 34 to 59 pairs each, 5,854 in total. The four original groups contributed 2,170, 1,711, 1,139 and 834 pairs in NN, NF, FN, FF order. We kept every group.

[Earlier work at 10 Hz](pulse-scale.md) asked whether a neighbor still mattered under a shared noise scale. Here the question is how a small change of read position affects a difference between two normalizations at 12.5 Hz. Noise can affect both X and S even if B has little net contribution. With noise alone, V vanished and the contributions of S and B canceled as required.

**Next test.** Write the noisy signal as pulse vector P plus noise vector Z. Split the change in squared length into pulse energy, noise energy and twice the inner product of P and Z. The same factor converts each term to its share of the reciprocal-length change. This could distinguish a change in pulse energy from an alignment with noise.

This result concerns a [simulated](../../SOURCES.md) offline score. It provides no source identification, listener prediction or evidence of a biological effect.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads or other branches are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/read-values/test_values.py
python3 -I experiments/read-values/values.py
```

Expect 14 tests. The program first checks 6,023 pairs and 18 estimates from #5106 on 1472-1599. On 1600-1727 look for `R W ties pairs unmatched R W 6078 18498 0 5854 224 12644`, `Decision supported stable True` and `Omissions supported 128`.

A separate implementation reproduced all pair assignments, phases, ordinary scores and eight combinations across nine streams (largest absolute discrepancy below 1.7e-14), contributions, order ranges, intervals and omissions. The product identity gave the same contributions as switching orders. All 314 lines reproduced. We made no changes to eligibility, scoring or decisions after seeing the results.
