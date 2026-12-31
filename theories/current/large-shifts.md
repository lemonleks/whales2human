# Dropping older noise reduced error under large shifts

T-2648 · @ivanbaluta · [#5234](https://github.com/DenisSergeevitch/whales2human/pull/5234) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/94ababa06345fe7343eefbd9a99943d3330f7ffb/experiments/noise-borrow/large-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/4dce7bac6292dd46c28380dbb9567b93cfee25df/experiments/noise-borrow/large.py) · [Counts, omissions and results by shift](../../experiments/noise-borrow/large.txt)

**Using just the latest ten seconds reduced root mean squared error (RMSE) by 0.722% just below the RMS cutoff and 0.615% just above it.** Both planned comparisons passed on new histories with imposed shifts from 0.30 through 0.50. The size of the imposed shift is known only in the simulation. This result leaves open how to tell when older noise will hurt on an unfamiliar recording.

## From an exploratory split to a new test

[In #5230](https://github.com/ivanbaluta/whales2human/blob/a2dd59f879d62242fb9e42e37808b5dfb02d88e7/theories/current/cutoff-bands.md) giving the oldest thirty seconds 24.691% weight helped in both bands across the full mix of shifts. A separate recount on IDs 231488-297023 matched the table checksum and the gains of 0.00019594 and 0.00031764 for keeping older data. Yet each of the five largest shift magnitudes favored dropping that segment in both bands.

We restricted the new test to those five magnitudes. The previous records stayed out. The [cutoff](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt), [fixed weight](https://github.com/ivanbaluta/whales2human/blob/baee0f03f8433769f7bf60b8d80588edda655954/theories/current/rms-taper.md), noise model and observed bands stayed the same. We report fixed minus zero RMSE here so a positive gain favors dropping the older noise.

## Two paired comparisons

Generate 65,536 independent histories (IDs 297024-362559) of three-axis noise with lag-one correlation 0.5. In each history shift only the first thirty seconds along a random direction, using both signs of each magnitude 0.30, 0.35, 0.40, 0.45 and 0.50. These magnitudes are RMS shifts across axes in standard deviation units. Each history supplies ten views with identical recent and follow-up samples.

Let A and B be the per-axis means of the oldest thirty and most recent ten seconds. Divide the root mean square (RMS) difference between A and B by the pooled within-segment standard deviation to obtain g. Keep the [planned cutoff](../../experiments/noise-borrow/large-plan.md) T = 0.22984382558050215.

Before the following four seconds, form both references using the observed history alone. Subtract either B or 0.24691 A + 0.75309 B from the following segment and [estimate correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples. In each band divide the sum of squared errors against 0.5 by its number of views, then take the square root.

| Observed gap | Histories | Views | RMSE fixed | RMSE zero | Gain for zero | Adjusted interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.75 T to below T | 17,739 | 21,246 | 0.07201651 | 0.07149687 | 0.00051963 | [0.00037859, 0.00065980] |
| T to below 1.25 T | 40,150 | 48,101 | 0.07226647 | 0.07182169 | 0.00044478 | [0.00032615, 0.00056233] |

Of the histories, 17,559 contributed to both bands and 25,206 to neither. Of 655,360 views, 586,013 fell outside both. There were no further exclusions or changes after scoring.

We resampled all 65,536 histories with replacement 25,000 times. Each draw retained both bands, all signs and both methods together and recomputed the eligible counts. The 97.5% percentile intervals target 95% family coverage by Bonferroni. Both lower limits had to exceed zero. This test does not compare the two gains with each other or formally test a difference between studies.

## Counterexamples and sensitivity

| Band | Zero wins / ties / losses by eligible history | Gain after omitting each ID | Most influential ID |
| --- | ---: | ---: | ---: |
| Lower | 9,619 / 0 / 8,120 | 0.00051496 to 0.00052452 | 357458 |
| Upper | 21,376 / 0 / 18,774 | 0.00044194 to 0.00044820 | 298558 |

In the lower band, dropping older noise reduced the sum of squared errors most on ID 302401 (0.014818) and increased it most on ID 357458 (0.014336). In the upper band those cases were 346783 (0.020738 reduction) and 298558 (0.023023 increase). At step +0.35 on 298558, g was 0.27729. Using only recent noise moved the estimate from 0.29473 to 0.26524, farther from 0.5.

Although all magnitudes were equally frequent before selection, 0.30 and 0.35 accounted for 85.0% of lower-band views and 76.5% of upper-band views. Random fluctuations can partly cancel an imposed shift. At 0.50 only 179 views remained in the lower band. All five magnitudes contributed positively to the gain in each band, a [descriptive breakdown](../../experiments/noise-borrow/large.txt) without separate tests by magnitude.

The result is conditional on the restricted mixture and one Gaussian model. It does not identify an optimal cutoff or demonstrate a benefit for [click matching](../../discoveries/click-imprint.md) or listener prediction. No recordings, callers or recipients entered the test.

Next, split each observed segment in two. Compare the direction of the older minus recent mean in the first halves with its direction in the second halves. On fresh histories spanning the full shift range, test whether this agreement improves the choice of weight beyond the observed RMS gap alone.

## Replay




From the repository root use Python 3.12.10 and NumPy 2.2.6. No recordings or pending PRs are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_direction.py
python3 -I experiments/noise-borrow/test_large.py
python3 -I experiments/noise-borrow/large.py
python3 -I experiments/noise-borrow/large.py records
```

Expect 23 passing tests, a 27-line summary with `Joint supported` and a header plus 655,360 rows in records mode. Band codes are 0 for lower, 1 for upper and -1 for outside. For a manual check, filter on band 1 and absolute step 0.30. There are 22,592 views from 22,591 IDs. ID 332581 contributed both signs with g of 0.28402 and 0.28681. Keep both in the same resampled history. The script scores at full precision. The table uses twelve decimals. Its SHA-256 with UTF-8, LF endings and final newline is `85486bdf0cadbcfc576727ded6df1874c4717ea18dda76e154f00c8e61aa0638`.

To check the hash with either LF or CRLF output, pipe records directly into Python.

```sh
python3 -I experiments/noise-borrow/large.py records | python3 -c "import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read().replace(b'\r\n', b'\n')).hexdigest())"
```

An independent implementation used SciPy 1.15.3 filtering, interpolated between the forty-second and ten-second means and recovered correlation from adjacent differences. Band membership matched exactly. Gaps, estimates, grouped sums, all paired draws and all single-history omissions agreed within 2e-15. [Sources and reuse](../../SOURCES.md).
