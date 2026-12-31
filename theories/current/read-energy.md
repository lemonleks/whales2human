# The pulse-noise cross term carried most of the signal normalization change

T-2648 · @ivanbaluta · [#5109](https://github.com/DenisSergeevitch/whales2human/pull/5109) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/e662a83627358ab61f7f9524091d70ca78f77382/experiments/read-energy/plan.md) · [Program](../../experiments/read-energy/energy.py) · [Tests](../../experiments/read-energy/test_energy.py) · [Results by record](../../experiments/read-energy/results.txt)

**The pulse and noise energy contributions nearly canceled.** After subtracting eight control rhythms, the pulse term added +0.0004849 and the noise term contributed -0.0004357. The remaining term measures how the pulses line up with the background in the read window. It contributed +0.0071621 of the +0.0072113 change attributed to the noisy signal length.

[In #5107](https://github.com/ivanbaluta/whales2human/blob/0199d59adea35e134f7e48720a918ba49c1cc7fc/theories/current/read-values.md) we separated changes in the interpolated samples from changes in two normalization lengths. The noisy signal length made the largest contribution. This follow-up splits just that contribution on **128 new synthetic records**. The complete adjusted read change was +0.0087588 on these records.

## Why three terms?

Read the same waveform at two nearby positions, N and F. The nearest sample stays fixed. The linear interpolation weights and the edges of the window change. At each read let P be the pulse vector, Z the noise vector and X their sum. All three have 15 components after applying the read operator.

The squared length of X is the sum of pulse energy, noise energy and twice the inner product of P and Z. The last term can have either sign. It is positive when the two vectors point in similar directions and negative when they point in opposite directions.

The [score](../../experiments/read-energy/plan.md#signed-score) uses the **reciprocal** length. Write sN and sF for the two lengths of X. The identity

```text
1/sN - 1/sF = (sF² - sN²) / (sN * sF * (sN + sF))
```

lets us split the numerator without changing either read. For each of the three terms below, we took its F minus N difference, divided by the common denominator above and multiplied by the midpoint of the two X vectors.

| Term | Quantity before differencing | Adjusted contribution | Simultaneous 95% interval |
| --- | --- | ---: | ---: |
| A, pulse energy | P dot P | +0.0004849 | +0.0003164 to +0.0006535 |
| Q, noise energy | Z dot Z | -0.0004357 | -0.0006378 to -0.0002336 |
| C, interaction | 2 times P dot Z | +0.0071621 | +0.0062185 to +0.0081056 |

These are signed contributions to the score. A negative Q is possible even though energy itself is nonnegative. Q enters through the length of **pulses plus noise**. The separate noise-only divisor B in #5107 is outside this split.

The table uses a secondary family of six comparisons. Before subtracting the controls the same three intervals also excluded zero. A was +0.0004832 [+0.0003149, +0.0006516], Q was -0.0004397 [-0.0006132, -0.0002662] and C was +0.0071598 [+0.0062277, +0.0080920]. The adjusted sum A+Q was +0.0000492 with a descriptive 95% interval of -0.0001360 to +0.0002345.

## Did the interaction outweigh the two energies together?

We predicted a positive contribution S from the noisy signal length and a positive gap G between C and the sum A+Q. Both had to hold on the listed rhythm and after subtracting the mean of eight control rhythms (Net8).

| Primary outcome | Mean | Simultaneous 95% interval | Positive records |
| --- | ---: | ---: | ---: |
| S, listed | +0.0072034 | +0.0063446 to +0.0080622 | 125/128 |
| S, Net8 | +0.0072113 | +0.0063182 to +0.0081044 | 125/128 |
| G, listed | +0.0071163 | +0.0061591 to +0.0080735 | 127/128 |
| G, Net8 | +0.0071128 | +0.0061608 to +0.0080648 | 124/128 |

All four lower bounds exceeded zero. The decision held on every single-record omission. We used two-sided t intervals with Bonferroni adjustment within each family. We averaged matched pairs within records and weighted records equally. The control rhythms add no independent records.

**Counterexamples.** The adjusted gap was negative in runs 1737, 1746, 1796 and 1802. In run 1796, across 51 pairs, the interaction contributed -0.0029819 and the two energies together contributed -0.0000278. The adjusted S was -0.0030097. All four primary quantities went against the prediction in this record.

## What stayed fixed?

We kept the [#5106 phase construction](https://github.com/ivanbaluta/whales2human/blob/8be0267d257b174a717f25ca0e0e7625bcb1ee5e/theories/current/switch-contact.md). In rendering N the closer neighbor touches the center after second differences. In F the farther neighbor does. For each rendering separately, we kept the waveform, training, noise array, probes and matched partner fixed while changing the read. We used the same 40 ms early and late probes of each neighbor, the same comparison of second differences with raw samples and the same 16 mask placements as in #5107. We applied the split before projection and averaging, then checked the sum against the six switching orders from #5107 for every pair and stream.

| Fixed rendering | Adjusted A | Adjusted Q | Adjusted C | Adjusted S |
| --- | ---: | ---: | ---: | ---: |
| N | +0.0004706 | -0.0004724 | +0.0073091 | +0.0073072 |
| F | +0.0004993 | -0.0003989 | +0.0070150 | +0.0071154 |

Of 24,576 eligible centers, 6,250 had contact at both original rates (R) and 18,326 only at 10 Hz (W). No gaps tied. [Matching](gap-match.md) without replacement by closer side and gap within 0.5 ms yielded 5,977 pairs, leaving 273 R and 12,349 W unmatched. The four original groups had 2,209, 1,770, 1,112 and 886 pairs. All 128 records contributed 32 to 63 pairs each. The [full output](../../experiments/read-energy/results.txt) includes the three streams, both renderings, all records, sign counts and omission ranges.

## Interpretation and next test

The same noise appears in the inner product, the projected midpoint and the denominator. Even zero-mean noise can therefore give a nonzero weighted contribution. Reversing the noise reversed the raw cross term and left the two energy increments unchanged. In the noise-only control A and C vanished and Q canceled the separate noise-only divisor contribution.

The split is an algebraic identity for a [synthetic](../../SOURCES.md) offline score. It cannot tell us how a whale perceives background noise or whether another animal responds.

**Next test.** Split the midpoint multiplying C into its pulse and noise vectors. Then replace the noise in the projected midpoint alone with independent noise, keeping C and its denominator fixed. This tests how much of the score depends on reusing the same noise in both places.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No other branches, downloads or field recordings are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/read-energy/test_energy.py
python3 -I experiments/read-energy/energy.py
```

Expect 19 tests. The program checks 5,854 pairs and 18 means from #5107 on 1600-1727 before opening 1728-1855. Look for `R W ties pairs unmatched R W 6250 18326 0 5977 273 12349`, `Decision supported stable True` and `Omissions supported 128`.

An initial replay stopped on an array axis mismatch before scoring the new batch in this implementation. The corrected vector layout has a regression test. We also restored an explicit check of the #5107 product identity. No eligibility, score or decision rule changed. A separate implementation read the pulse-only taps directly and confirmed all pairs, phases, contributions across nine streams (largest absolute discrepancy below 1.7e-14), intervals and omissions. All 221 output lines reproduced.
