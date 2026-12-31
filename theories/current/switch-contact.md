# Switching contact to the farther neighbor raised the score contrast at fixed gaps

T-2648 · @ivanbaluta · [#5106](https://github.com/DenisSergeevitch/whales2human/pull/5106) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/6a197e1c56d7e96f19b0a4b4838eaf281ef59cd4/experiments/switch-contact/plan.md) · [Program](../../experiments/switch-contact/switch.py) · [Tests](../../experiments/switch-contact/test_switch.py) · [Results by record](../../experiments/switch-contact/results.txt)

**The contrast increased in 127 of 128 new synthetic records.** Across 6,023 matched pairs the mean rose by +0.009837 after subtracting eight control rhythms. Changing where the signal was read accounted for about 91% of this mean increase in the planned decomposition.

[In #5105](https://github.com/ivanbaluta/whales2human/blob/3859a408a5de258d92a8b9eb92c65c8b48a7ba72/theories/current/control-rhythms.md) we compared different marks. Here we switched the contact at the **same** mark. This rules out a change in the composition of the two groups as a necessary explanation. The switch also changes interpolation weights and the sample window. It cannot identify a pure effect of overlap.

## How to switch neighbors without changing the gaps

A simulated pulse splits across two consecutive samples. After two differences, neighboring pulses whose starting indices differ by three share one sample of support. We call that contact. At the first mark of each pair (R), only one of the two neighbors makes contact at 12.5 Hz. The other mark (W) stays unchanged throughout.

Let q be the nearest sample to the center. We placed the center just before and just after q, translating the entire 49-pulse block by the same amount as its center. All 48 gaps stayed fixed. The [phase rule](../../experiments/switch-contact/plan.md#switch-contact-only-at-the-r-mark) puts both neighbors at the same starting indices in the two versions.

| Position of center | Previous start | Center start | Next start | Contact | Nearest read |
| --- | --- | --- | --- | --- | --- |
| Just before q | q-4 | q-1 | q+3 | Previous | q |
| Just after q | q-4 | q | q+3 | Next | q |

N is the phase giving contact with the originally closer neighbor. F gives contact with the farther one. Which phase came first in time depended on the side of the closer pulse. The median separation was 8.114 ms (range 0.020 to 19.924 ms). Both neighbors reached the same seven raw samples used for nearest sampling.

To measure sensitivity **within** a phase, we applied the same probes as in #5105. We moved just one adjacent pulse by 40 ms earlier or later, leaving the other pulses and the read fixed. Those probes deliberately change one pulse's timing. The two phases start with identical intervals and use identical probes.

The [signed score D](../../experiments/switch-contact/plan.md#signed-score) compares the score decrease under linear interpolation with the decrease under nearest sampling, moving the closer pulse versus moving the farther one. We average the two directions and subtract the partner's contribution. The same partner cancels when we compare phases. We verified that identity separately for every pair and stream.

## Primary comparison

We predicted an increase from N to F both on the listed train and after subtracting the mean of eight independently timed trains. All nine streams used the same translation of the local block, listed reads, pair assignments and noise array. We kept their original training and masks fixed. Controls add no independent records.

| Switch from N to F | Mean change | Simultaneous 95% interval | Positive records |
| --- | ---: | ---: | ---: |
| Listed | +0.009808 | +0.008819 to +0.010797 | 127/128 |
| Listed minus eight controls | +0.009837 | +0.008813 to +0.010862 | 127/128 |

Both lower bounds exceeded zero under the two-comparison rule. All 128 single omissions supported the prediction. The control mean changed by -0.000029 (descriptive 95% interval -0.000207 to +0.000149). Run 1499 went the other way, with -0.000731 before subtraction and -0.000299 after.

The adjusted mean changed sign, from -0.003623 to +0.006215. Individual records crossed zero less often. In 43 records the contrast went from negative to positive, 41 stayed negative and 44 stayed positive. An increase and a sign reversal are different outcomes.

## What changed the score?

We crossed the phase used to render pulses with the phase used to read them. The first letter now names the rendering and the second the read at the same R mark. W is always fixed. The off-diagonal cases are diagnostic, with a deliberate mismatch between the read and the rendered center.

| Render | Read | Mean adjusted D | Descriptive 95% interval |
| --- | --- | ---: | ---: |
| N | N | -0.003623 | -0.005815 to -0.001430 |
| N | F | +0.005368 | +0.003091 to +0.007645 |
| F | N | -0.002667 | -0.004849 to -0.000485 |
| F | F | +0.006215 | +0.003911 to +0.008518 |

We averaged each change over both fixed levels of the other phase. Together they add up to the full switch before rounding.

| Component | Adjusted mean change | Descriptive 95% interval |
| --- | ---: | ---: |
| Render pulses at the other phase | +0.000901 | +0.000766 to +0.001036 |
| Read at the other phase | +0.008936 | +0.008133 to +0.009740 |

The read contribution was 90.8% of the mean change. This ratio does not measure explained variance. At a fixed rendering the nearest reads were identical. Linear interpolation changed the weights and moved the raw window between q-4 through q+3 and q-3 through q+4. The underlying noise array was fixed but the weighted noise and normalization lengths could change. Switching the rendering can also move the larger central tap from one side of q to the other when the two amplitudes are swapped.

**Next test.** Keep the rendering fixed. Cross the phase used for the interpolated vector with the phase used for the two divisors, the signal length and the noise-only length. Check which change carries the read contribution at identical gaps.

## Coverage and limits

Of 24,576 designated centers, 6,288 qualified as R and 18,288 as W. No gaps tied. [Matching](gap-match.md) within 0.5 ms by closer side and gap without replacement left 265 R and 12,265 W unmatched. Each of the 128 fresh records contributed 35 to 67 pairs. All records received equal weight.

The adjusted increase was +0.009095 with a closer preceding neighbor (3,011 pairs) and +0.010484 with a closer following neighbor (3,012). It was positive on average within each original contact group and each W group. The [output](../../experiments/switch-contact/results.txt) reports all six overlapping subsets and their intervals.

This [simulation](../../SOURCES.md) uses the [early template](../../experiments/click-imprint/score.py) and [read operators](../../experiments/rate-groups/compare_rates.py). It does not identify a source, predict a listener's behavior or establish a biological effect.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No other branch, field data or downloads are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/switch-contact/test_switch.py
python3 -I experiments/switch-contact/switch.py
```

Expect 14 tests. The program checks 5,848 pairs and 15 estimates from #5105 on 1344-1471 before evaluating 1472-1599. Look for `R W ties pairs unmatched R W 6288 18288 0 6023 265 12265`, `Decision supported stable True` and `Omissions supported 128`.

A separate implementation confirmed pair identities, labels, phases, all four phase scores across nine streams (largest discrepancy below 1.6e-14), subgroup estimates and omission intervals. After scoring we also checked the eight individual control interactions in the replay and counted sign reversals. No eligibility, scoring or decision rule changed. All 192 output lines reproduced. A test fixture at a rounding boundary triggered the planned spacing guard. We kept it as a rejection test. Neither batch hit that boundary.
