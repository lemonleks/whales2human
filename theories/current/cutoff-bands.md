# Keeping older noise reduced error on both sides of the RMS cutoff

T-2648 · @ivanbaluta · [#5230](https://github.com/DenisSergeevitch/whales2human/pull/5230) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/42d93c15f59d14daf9c26e7859951f4ed3644ec0/experiments/noise-borrow/bands-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/67d28ffda3fcf3e34d5e217e7de48dfa39a54463/experiments/noise-borrow/bands.py) · [Counts, omissions and results by shift](../../experiments/noise-borrow/bands.txt)

**Giving the oldest thirty seconds 24.691% weight reduced root mean squared error (RMSE) by 0.271% just below the cutoff and 0.437% just above it.** Both gains passed the planned test. The earlier rule discarded useful information in the upper band for this simulated mix of shifts. Keeping that information still increased squared error on most individual histories.

## What the previous test could not tell us

[In #5227](https://github.com/ivanbaluta/whales2human/blob/57b1b386fa8c65974df4817840b9cd912d6ea55d/theories/failed/fixed-weight.md) a fixed weight beat a linear taper. A separate recount on IDs 165952-231487 matched the table checksum and the RMSE difference of -0.00002193. The last quarter below the cutoff accounted for 98.05% of the net difference in mean squared error. On all 933,822 views at or above it, both weights were zero. That left the cost of discarding older data unmeasured.

Here the two choices apply to exactly the same observations on each side. The cutoff came from [stable noise](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt). The fixed weight came from [earlier simulations](https://github.com/ivanbaluta/whales2human/blob/baee0f03f8433769f7bf60b8d80588edda655954/theories/current/rms-taper.md). Neither was fitted on the new sample.

## Test on 65,536 new histories

Each history contains forty seconds of simulated noise on three axes followed by four more seconds with the same lag-one correlation of 0.5. Shift only the first thirty seconds along one random direction per history. Keep the last ten seconds and the following four identical across all 21 views.

Let A and B be the per-axis means of the first thirty and last ten seconds. Divide the root mean square (RMS) difference between A and B by the pooled within-segment standard deviation to get g. The [plan](../../experiments/noise-borrow/bands-plan.md) fixes T = 0.22984382558050215.

Before the four seconds begin, form two references, B alone and 0.24691 A + 0.75309 B. Subtract each from the following four seconds and [estimate correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples. Neither reference uses the imposed shift or the true correlation.

| Observed gap | Histories | Views | RMSE zero | RMSE fixed | Zero minus fixed RMSE | Adjusted interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.75 T to below T | 59,936 | 188,855 | 0.07220455 | 0.07200861 | 0.00019594 | [0.00013256, 0.00025798] |
| T to below 1.25 T | 64,107 | 187,159 | 0.07264048 | 0.07232283 | 0.00031764 | [0.00024199, 0.00039255] |

Of IDs 231488-297023, 59,936 contributed to both bands and 1,429 to neither. Of 1,376,256 views, 1,000,242 lay outside both. There were no additional exclusions, replacements or changes after scoring.

Each unshifted view counted twice and each signed nonzero view once. That gave equal weight to the eleven shift magnitudes before selecting by gap. Within each band divide the weighted sum of squared errors by the total eligible weight, then take the root. The two denominators were 205,139 and 195,287, or 14.23% and 13.54% of the full weight. A history with more eligible weight contributes more to this conditional score.

We resampled 65,536 whole histories together across methods and bands 25,000 times, retaining empty histories and recalculating both denominators. The two 97.5% percentile intervals target 95% family coverage with a Bonferroni correction. Both lower limits had to exceed zero. We did not test a difference between the two gains.

## How often did it hurt?

| Band | Fixed wins / ties / losses by eligible history | Gain after omitting each ID | Most influential ID |
| --- | ---: | ---: | ---: |
| Lower | 28,653 / 0 / 31,283 | 0.00019466 to 0.00019778 | 290051 |
| Upper | 29,346 / 0 / 34,761 | 0.00031608 to 0.00032063 | 238675 |

Wins outweighed losses in total squared error despite being less frequent. In the lower band the largest reduction in the weighted sum of squared errors was 0.038979 on ID 282364. The largest increase was 0.053649 on ID 290051. In the upper band the corresponding cases were 253060 (0.045574 reduction) and 238675 (0.082551 increase). For ID 238675 at step +0.10, g was 0.27432. Keeping the older segment moved the estimate from 0.27334 to 0.24301, farther from 0.5.

## What changes with the mix of shifts?

The true shift is hidden from the rules. Zero shift accounted for 15.88% of the lower band's weight and 8.32% of the upper band's. In the [breakdown by imposed shift](../../experiments/noise-borrow/bands.txt), magnitudes 0 through 0.20 favored keeping older noise in both bands. Magnitude 0.25 split the two bands. Every magnitude from 0.30 through 0.50 favored dropping it in both. This breakdown is descriptive.

These results depend on the shift distribution, one Gaussian noise model and one correlation. They establish neither an optimal cutoff nor any benefit for [click matching](../../discoveries/click-imprint.md) or listener prediction. No field recordings, callers or recipients entered this test. Next, repeat both comparisons on fresh histories restricted to the five larger shifts from 0.30 to 0.50 to test the apparent reversal.

## Replay



From the repository root use Python 3.12.10 and NumPy 2.2.6. No recordings or pending PRs are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_direction.py
python3 -I experiments/noise-borrow/test_bands.py
python3 -I experiments/noise-borrow/bands.py
python3 -I experiments/noise-borrow/bands.py records
```

Expect 22 passing tests, a 39-line summary with `Joint supported` and a header plus 1,376,256 rows in records mode. Band codes are 0 for lower, 1 for upper and -1 for outside. For a manual check, filter on band 1, count the 187,159 rows and add one extra count for each of the 8,128 zero steps to recover 195,287. Score with unrounded values. The printed table uses twelve decimals. Its SHA-256 with UTF-8, LF endings and final newline is `d18dbb00388cb222cad4cdc0956903cd843f08549caeda05a9fc516ee248e736`.

To check the hash with either LF or CRLF output, pipe records directly into Python.

```sh
python3 -I experiments/noise-borrow/bands.py records | python3 -c "import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read().replace(b'\r\n', b'\n')).hexdigest())"
```

An independent implementation used SciPy 1.15.3 filtering, interpolated between the forty-second and ten-second means and recovered correlation from adjacent differences. Band membership matched exactly. Gaps, estimates, grouped sums, all paired draws and all single-history omissions agreed within 2e-15. [Sources and reuse](../../SOURCES.md).
