# A linear taper narrowly beat ten seconds and the hard RMS cutoff

T-2648 · @ivanbaluta · [#5226](https://github.com/DenisSergeevitch/whales2human/pull/5226) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/79069da2addc5918fdf96401bc772f02a1e9ae33/experiments/noise-borrow/taper-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/5ba5f309e4705f2070266b7b8f8c85559e36353c/experiments/noise-borrow/taper.py) · [Results by shift, weights and omissions](../../experiments/noise-borrow/taper.txt)

**Gradually reducing the weight of older noise cut root mean squared error (RMSE) by 0.039% against always taking ten seconds and by 0.095% against the hard cutoff.** Both gains passed the planned test on 16,384 new records. Both adjusted lower limits were close to zero. A control that used the same average weight per record recovered most of the second gain.

## What changed

[In #5222](https://github.com/ivanbaluta/whales2human/blob/c0117af830209306500fdec35d7d6f3237400f5d/theories/failed/rms-window.md) the hard rule lost to ten seconds by 0.134% in RMSE. We separately verified the table checksum, the previous difference of -0.00009738 for ten seconds minus hard and 2,858 switches at zero shift. No prior record entered the new test.

Before the next four seconds, let A be the three axis means from the oldest thirty seconds of history and B those from the most recent ten. Compute the root mean square (RMS) of the three differences A - B and divide by the residual noise scale after centering each segment and axis separately. Call this observed gap g. We kept the [calibrated cutoff](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt) T = 0.22984382558050215 without refitting.

The reference on each axis is w A + (1-w) B. The methods differ only in the weight w on A.

| Observed gap | Always ten (B10) | Hard cutoff | Linear taper |
| --- | ---: | ---: | ---: |
| Zero | 0 | 0.75 | 0.75 |
| Half the cutoff | 0 | 0.75 | 0.375 |
| At or above the cutoff | 0 | 0 | 0 |

Below the cutoff the taper uses 0.75 times (1 - g/T). The weight changes continuously with the observed gap. We subtract the reference from the next four seconds and [estimate lag-one correlation](../../experiments/noise-borrow/borrow.py) at their end. We combine means before computing a single correlation.

## How small was the gain?

| Reference | RMSE at correlation 0.5 | Average weight on older thirty seconds |
| --- | ---: | ---: |
| B10 | 0.07198787 | 0% |
| Hard cutoff | 0.07202840 | 25.86% |
| Linear taper | 0.07196009 | 8.51% |
| Matched weight control | 0.07196498 | 8.51% |

Gains are comparator RMSE minus taper RMSE. The two comparisons use Bonferroni-adjusted paired percentile intervals for approximately 95% joint coverage. Both lower limits had to exceed zero. There was no minimum effect size beyond zero.

| Comparator | Gain | Adjusted interval | Range omitting one ID | Most influential ID |
| --- | ---: | ---: | ---: | ---: |
| B10 | 0.00002778 | [0.00000452, 0.00005103] | 0.00002696 to 0.00002871 | 163016 |
| Hard cutoff | 0.00006830 | [0.00000459, 0.00013223] | 0.00006569 to 0.00007210 | 151144 |

We used all 16,384 new IDs 149568-165951. The [random shift design](https://github.com/ivanbaluta/whales2human/blob/087203ba6287d8c2f4e52840795c82e80a2d80b3/experiments/noise-borrow/rms-plan.md) uses three axes at 12.5 Hz with correlation 0.5 throughout. For each ID, one random unit direction scaled by sqrt(3) times a signed step changed the first thirty seconds only. All views kept the last ten and fresh four seconds bitwise identical. No exclusions, alternate curves or changes after scoring.

Within each ID we averaged squared errors over signs for each positive magnitude and equally over the eleven magnitudes from 0 to 0.50 in steps of 0.05. Zero appeared once. We took the root after averaging those losses across IDs. The intervals use 100,000 bootstrap samples of whole IDs, retaining all views together and recalculating both RMSE gains in each draw.

## Does the precise gap matter?

The control used the same decision to discard the older samples as the taper. Below the cutoff it substituted one weight per ID, the average taper weight among that ID's eligible views with the planned sign and magnitude weights. This kept each ID's average weight unchanged. It needs multiple simulated alternatives for one history, so it cannot be used on a single observation.

The control's RMSE exceeded the taper's by only 0.00000489. It recovered **92.84%** of the observed RMSE gain over the hard cutoff. This was a descriptive comparison. It leaves open whether tracking the exact gap helps more than simply reducing the weight on older history.

The hard rule and taper both used ten seconds alone 65.52% of the time. With no shift they did so on 2,898 of 16,384 records (17.69%). Both equaled B10 whenever g reached the cutoff. At zero shift, hard had lower observed RMSE than taper (0.07174008 against 0.07186737). At a step magnitude of 0.30, taper beat hard but still trailed B10 (0.07201804 against 0.07235517 and 0.07198787).

The contributions below use **mean squared error** (MSE) in millionths so they add across bins. We kept the original weights. Each interval includes its lower edge and excludes its upper edge. The largest contribution against the hard rule came from the last quarter below the cutoff.

| g / T | Weighted share | B10 minus taper MSE | Hard minus taper MSE |
| --- | ---: | ---: | ---: |
| 0 to 0.25 | 1.20% | -0.0499 | +0.0190 |
| 0.25 to 0.50 | 6.80% | -0.3373 | +0.6332 |
| 0.50 to 0.75 | 12.17% | +2.1522 | +2.0391 |
| 0.75 to 1 | 14.31% | +2.2339 | +7.1433 |
| 1 or more | 65.52% | 0 | 0 |

## Counterexamples and limits

- Against B10, tapering won on 7,628 records, tied on 1,373 and lost on 7,383. Its largest grouped MSE reduction was 0.001972 on 154584. Its largest cost was 0.002168 on 163016. At step +0.05 on 163016 the estimate moved from 0.27244 to 0.25565, farther from the target of 0.5.
- Against hard, tapering won on 8,655, tied on 1,373 and lost on 6,356. Its largest MSE reduction was 0.006202 on 163914 and its largest cost 0.008868 on 151144. At step -0.05 on 151144 the gap was 0.21854. Giving the older mean just 3.69% weight produced 0.21113, while hard gave 0.27745.
- On 1,373 records every view used B10. The 344,064 signed views are dependent within record. These findings apply to one artificial shift mixture with only 1/11 weight on stable noise. They do not establish practical gains for [click identification](../../discoveries/click-imprint.md) or a listener response.

**Next test.** Freeze one constant older weight of 0.24691 below T for every record, the pooled conditional mean from this experiment rounded to five decimals. Use zero at or above T. Compare directly with tapering on new IDs. A positive lower bound for constant minus taper RMSE would support adapting to the precise gap.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No recordings or pending PRs are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_retest.py
python3 -I experiments/noise-borrow/test_taper.py
python3 -I experiments/noise-borrow/taper.py
python3 -I experiments/noise-borrow/taper.py records
```

Expect 19 passing tests, a 28-line summary including `Joint supported` and a table with a header and 344,064 rows. To recount the stable switches, select zero steps and count zero hard weights. The script scores at full precision and prints estimates to twelve decimals. Table SHA-256 with UTF-8, LF endings and final newline is `8787f72d168c5fcf0e0c4369b6da8eaf5d71224cbbc403be899013eb50c2785a`.

A second implementation used SciPy 1.15.3 filtering, interpolated between the direct forty-second and ten-second means and computed correlation from adjacent differences. Gaps, taper weights, estimates including the control, grouped losses, all 100,000 paired draws and all single-record omissions agreed within 1e-15. [Sources and reuse](../../SOURCES.md).
