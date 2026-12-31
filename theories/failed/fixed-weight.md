# One fixed weight beat the linear taper below the RMS cutoff

T-2648 · @ivanbaluta · [#5227](https://github.com/DenisSergeevitch/whales2human/pull/5227) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/531ba018516cd14e9a228adced67c685ca41ec95/experiments/noise-borrow/fixed-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/08e0c162e244e4c649e33a41f25b1fd4d443ad1c/experiments/noise-borrow/fixed.py) · [Results by shift, weights and omissions](../../experiments/noise-borrow/fixed.txt)

**Giving older noise a fixed 24.691% weight below the cutoff reduced root mean squared error (RMSE) by 0.0303% relative to a linear taper.** The gain is small. Both rules ignored the older noise on the same observations and used almost the same average weight elsewhere. The prediction that the taper would do better failed.

## What the earlier comparison left open

[In #5226](https://github.com/ivanbaluta/whales2human/blob/baee0f03f8433769f7bf60b8d80588edda655954/theories/current/rms-taper.md) the taper beat using ten seconds alone and a rule giving the oldest thirty seconds their full 75% share below the cutoff. Simply reducing that share could explain most of the second gain. The earlier control required seeing alternative versions of each noise history.

We checked the earlier table checksum and separately recounted its 16,384 histories. Below the cutoff, the mean taper weight was 0.246911537 after giving each shift magnitude equal weight. We rounded this to 0.24691 before generating any new histories. Both methods now work on a single observed history.

Let A and B be the per-axis means of the oldest thirty and most recent ten seconds. Divide the root mean square (RMS) difference of the three means by the pooled within-segment standard deviation to get g. Keep the [previous cutoff](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt) T = 0.22984382558050215.

- Before the next four seconds, choose the reference w A + (1-w) B. Below T use either w = 0.24691 or w = 0.75 (1 - g/T). At or above T use zero for both.
- Subtract that reference from the next four seconds. Estimate lag-one correlation by dividing twice the sum of products of adjacent samples by the sum of their squared values across all three axes. Score against 0.5.
- Use all 65,536 new histories, IDs 165952-231487. Shift only the oldest thirty seconds along a random direction per history. Average squared errors over both signs and then equally over eleven magnitudes from 0 to 0.50 in steps of 0.05. Zero appears once. Average histories before taking the root. The 21 views share noise and direction within each history.

## Where the difference came from

| Reference | RMSE | Mean weight on older noise | Mean below T |
| --- | ---: | ---: | ---: |
| Recent ten seconds alone | 0.07239717 | 0 | 0 |
| Fixed below T | 0.07233968 | 8.4992% | 24.6910% |
| Linear taper | 0.07236161 | 8.4985% | 24.6891% |

The only planned test was fixed minus taper RMSE. A positive lower limit would support tapering. The difference was **-0.00002193** with a paired 95% interval of **[-0.00002709, -0.00001672]** from 25,000 bootstrap draws of whole histories. The upper limit was below zero. Omitting each history in turn gave -0.00002213 to -0.00002176. ID 172489 had the largest influence. No exclusions or changes after scoring.

Both rules discarded older noise on 933,822 of 1,376,256 views (67.85% raw, 65.58% under the scoring weights). At zero shift they discarded it on 11,674 of 65,536 histories (17.81%). In the following table positive contributions favor the taper. Each row retains its share of the full score.

| Observed g/T | Weighted share | Contribution to fixed minus taper mean squared error |
| --- | ---: | ---: |
| Below 0.25 | 1.21% | -0.0000000484 |
| 0.25 to below 0.50 | 6.70% | +0.0000000189 |
| 0.50 to below 0.75 | 12.26% | -0.0000000324 |
| 0.75 to below 1 | 14.24% | -0.0000031114 |
| 1 or above | 65.58% | 0 |

The last quarter below T accounted for about 98% of the net difference of -0.0000031734. In that band the line puts at most 18.75% on older noise. Grouping instead by the true imposed shift, the fixed weight won at 0 through 0.25 and the taper at 0.30 through 0.50. These are descriptive comparisons. The imposed shift is unknown to both rules.

## Counterexamples and limits

The taper won on 30,837 histories, tied on 5,753 and lost on 28,946. More frequent wins did not outweigh the size of the losses. On ID 172489 the taper reduced grouped squared error by 0.00187941. On ID 167150 it increased it by 0.00163492. For the latter history with no imposed shift, g was 0.21804. The taper gave older noise 3.85% weight and estimated correlation at 0.28756. The fixed rule gave 0.30826, closer to 0.5.

The interval conditions on the historical constants, one correlation, a Gaussian model and an equal mix of shift magnitudes. Stable noise gets only 1/11 of the score. This comparison leaves the earlier gains against other baselines intact. It establishes neither an optimal weight nor a benefit for [click matching](../../discoveries/click-imprint.md) or listener prediction. No animals or recordings entered the test.

Next, compare 0.24691 with zero on new histories in two bands, 0.75 to below 1 and 1 to below 1.25 times T. Both methods discarded the older noise above T here, so this test cannot tell whether dropping it there helped.

## Replay


From the repository root use Python 3.12.10 and NumPy 2.2.6. No recordings or pending PRs are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_retest.py
python3 -I experiments/noise-borrow/test_fixed.py
python3 -I experiments/noise-borrow/fixed.py
python3 -I experiments/noise-borrow/fixed.py records
```

Expect 20 passing tests, a 28-line summary with `Gain_low_high -0.0000219307 -0.0000270868 -0.0000167215 contradicted` and a header plus 1,376,256 rows in records mode. To recount the stable discards select step zero and count zero fixed weights. For the conditional mean, keep rows with positive fixed weight and give step zero twice the weight of each signed nonzero row. The script scores at full precision and prints estimates to twelve decimals. Table SHA-256 with UTF-8, LF endings and final newline is `b55b10b1499315554075857bf273e2c5197361af1f407c0dcef2cb55f028d249`.

To check the hash with either LF or CRLF output, pipe records directly into Python.

```sh
python3 -I experiments/noise-borrow/fixed.py records | python3 -c "import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read().replace(b'\r\n', b'\n')).hexdigest())"
```

An independent implementation used SciPy 1.15.3 filtering, interpolated between the forty-second and ten-second means and recovered correlation from adjacent differences. All gaps, weights, estimates, grouped losses, bootstrap draws and single-history omissions agreed within 3e-15. [Sources and reuse](../../SOURCES.md).
