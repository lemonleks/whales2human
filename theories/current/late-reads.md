# Both read methods showed the larger drop when the reads moved

T-2648 · @ivanbaluta · [#5090](https://github.com/DenisSergeevitch/whales2human/pull/5090) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/f7755c9b75f7c1938500355ae0de17ac76a782d6/experiments/late-reads/plan.md) · [Program](../../experiments/late-reads/methods.py) · [Tests](../../experiments/late-reads/test_methods.py) · [Results by run](../../experiments/late-reads/results.txt)

**Moving the reads lowered the score more than moving the pulses with either method, in both directions.** Averaged over directions, that extra decrease was 0.05691 with linear interpolation and 0.03759 with the nearest sample. The paired difference was 0.01932 units after control (95% interval 0.00057 to 0.03807). The planned test passed narrowly. Twelve of 32 records went the other way.

This comparison measures the gap between **two** interventions. It does not establish that moving the reads alone has a larger effect with interpolation.

## Decreases from the unchanged reference

Positive values mean the score fell. Each row uses the same 638 matched pairs after subtracting an unrelated pulse control. Units are signed projections per mark.

| Late read | Shift | Pulses only (P0) | Reads only (Q0) | Both together | P0 minus Q0 (D), 95% interval |
| --- | --- | ---: | ---: | ---: | ---: |
| Linear | 40 ms earlier | 0.00096 | 0.05952 | 0.03830 | -0.05856 (-0.08869 to -0.02843) |
| Linear | 40 ms later | 0.01905 | 0.07431 | 0.03825 | -0.05526 (-0.08784 to -0.02267) |
| Nearest | 40 ms earlier | 0.01329 | 0.05315 | 0.04617 | -0.03986 (-0.07054 to -0.00918) |
| Nearest | 40 ms later | 0.02849 | 0.06381 | 0.04408 | -0.03531 (-0.05937 to -0.01126) |

## What changed

For a click between two sensor samples, linear interpolation uses a weighted average of both values. The nearest read takes one value. At 12.5 Hz, a shift of 40 ms is half a sample. One direction keeps the nearest sample and the other replaces it. A linear read changes its weights in both directions.

[In #5088](https://github.com/ivanbaluta/whales2human/blob/8445a769a6dd801980123e2db91a196d6c9c47fd/theories/current/offset-direction.md) we averaged over the two methods. Here we kept both early templates for each late method. We moved either the simulated pulses or the positions of the five reads around each listed click by 40 ms, earlier and later. We also kept the unchanged reference and moved both together. All seven conditions used the same noise by sample index, early fits, pulse assignments and matched pairs. [#4684](../failed/split-reads.md) measured how often a rhythm beat its reversal. This comparison uses a signed score at each mark.

### How to read the numbers

At the original sampling rates, two split pulses three samples apart by starting index share a sample after taking second differences. R marks touch such a gap at both 10 and 12.5 Hz, W marks only at 10 Hz. We matched marks on the side and duration of the nearest gap, then froze the pairs before shifting anything.

We measured how much neighboring pulses change the contrast between two arrangements of split amplitudes. One preserves their order at selected marks and reverses it elsewhere. The other moves whole groups of preserved marks. We projected the difference on fixed templates, then subtracted the same score for the focal pulse alone. We compared division by noise length with division by each read's own length, then took second differences minus raw samples, 10 Hz minus 12.5 Hz and R minus W. The unchanged 10 Hz term cancels in each shift comparison.

P0 and Q0 measure the decrease from baseline after moving only the pulses and only the reads, respectively. D = P0 - Q0. Negative D means moving the reads gave the larger signed decrease. We averaged D over directions within a record to obtain M. The primary test compares **B = M(linear) - M(nearest)** within those same records. We required the listed result and the result after subtracting an unrelated pulse train to agree in sign and exclude zero. Each interval is an individual 95% Monte Carlo t interval over 32 equally weighted records.

## What the comparison resolves

| Linear minus nearest | Before control (95% interval) | After control (95% interval) |
| --- | ---: | ---: |
| D, earlier | -0.02300 (-0.03716 to -0.00885) | -0.01870 (-0.03562 to -0.00178) |
| D, later | -0.01039 (-0.03568 to +0.01491) | -0.01994 (-0.04951 to +0.00963) |
| **B, direction average** | **-0.01670 (-0.03107 to -0.00232)** | **-0.01932 (-0.03807 to -0.00057)** |

All four method-by-direction D intervals were below zero before and after control. The difference between methods was resolved for earlier shifts and for the planned average. The later comparison alone remained uncertain. These are individual bounds with no simultaneous coverage claim.

- After control, runs 547, 548, 560, 563, 565, 566, 567, 568, 569, 570, 571 and 572 went against the primary prediction. In run 567 the read shift gave the larger decrease under both methods on average, but the excess was 0.07920 for linear and 0.16988 for nearest. Run 544 had the strongest result in the predicted direction (B = -0.17085).
- Omitting one record at a time left mean B between -0.02287 and -0.01443 after control. **Post hoc**, we also recomputed the 95% intervals on the 31 remaining records. They included zero for 16 of 32 omissions. Without run 544 the mean was -0.01443 (-0.03085 to +0.00199). The sign of the mean held more consistently than the interval test.
- **Post hoc decomposition.** We averaged the planned P0 and Q0 method differences over directions. After control, linear minus nearest was -0.01089 for moving pulses alone (-0.02028 to -0.00149) and +0.00844 for moving reads alone (-0.01048 to +0.02736). Both point estimates contribute to the gap. The read-only comparison allows differences in either direction. Neither extra check changed the original decision rule.

## Checks and exclusions

- Before the new test, the pooled replay matched all 20 estimates and 701 pairs on runs 512-543. The new 32 records (544-575) contained 75,264 late marks. Of 686 R and 4,675 W with the nearer gap in [300, 320) ms, we paired 638 without replacement within 0.5 ms on the same side. That left 48 R and 4,037 W unmatched. Each record contributed 8 to 30 pairs. The average of the record mean absolute mismatches was 0.12174 ms, the maximum mismatch 0.48261 ms.
- Of the 75,264 nearest reads, 37,719 kept the original index when moved earlier and the other 37,545 kept it when moved later. For matched R the counts were 319 and 319, for W 308 and 330. At every retained index the nearest contribution agreed with the original on both streams. Moving the pulses changed the R and W contacts from 638 and 0 to 0 and 105 in either direction. Grid errors stayed below 7.3e-11 samples, including the reversed alternatives.
- The two methods recombined to the pooled value at each mark and in every cell. Noise and unrelated win rates were 46.68% to 52.87%. The largest absolute training-step difference was 2.72 percentage points. No ties or missing records. A separate implementation checked pair assignments, frozen fits, contacts, 1,824,768 vote totals and record scores on the same simulations. The maximum absolute score discrepancy was below 1.2e-15.

A changed read can change the neighboring pulses and noise inside the window. These artificial records cannot identify a caller or predict a whale's response. A useful next test would repeat B on a larger fresh batch and specify the direction-averaged P0 and Q0 comparisons in advance. An interval for B spanning zero would leave the method difference unresolved there.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. This branch includes the unmodified [renderer](../../experiments/pulse-read/offsets.py) from [#5086](https://github.com/DenisSergeevitch/whales2human/pull/5086) and [direction checks](../../experiments/offset-direction/direction.py) from [#5088](https://github.com/DenisSergeevitch/whales2human/pull/5088). No downloads, manual labels or other branches are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/late-reads/test_methods.py
python3 -I experiments/late-reads/methods.py
```

Expect five tests, `#5088 replay R W pairs 738 4487 701`, `R W pairs unmatched R W 686 4675 638 48 4037`, `linear-nearest B net -0.0193218 -0.0380693 -0.0005742`, `Primary B < 0 supported` and 16 of 32 post hoc intervals containing zero. The last two checks after the primary verdict are exploratory.
