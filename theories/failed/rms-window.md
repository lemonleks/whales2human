# The RMS gap beat the signed mean rule but still lost to ten seconds

T-2648 · @ivanbaluta · [#5222](https://github.com/DenisSergeevitch/whales2human/pull/5222) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/087203ba6287d8c2f4e52840795c82e80a2d80b3/experiments/noise-borrow/rms-plan.md) · [Code before calibration](https://github.com/ivanbaluta/whales2human/blob/550da89f11595a43f112b1b697dc596951eb82e7/experiments/noise-borrow/rms.py) · [Cutoff before evaluation](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt) · [Full results by shift and direction](../../experiments/noise-borrow/rms.txt)

**The root mean square (RMS) of three changes in background means reduced estimation error by 2.08% compared with the previous rule. Always using the most recent ten seconds did slightly better still.** The new rule raised root mean squared error (RMSE) by 0.134% against that baseline. The stable-noise switch rates met the planned comparison margin, but the prediction of beating both methods failed.

## One change to the decision

[In #5219](https://github.com/ivanbaluta/whales2human/blob/a9de898bad69f70626e1c56faebb8b2c61d47a29/theories/failed/shift-direction.md) shifts on different axes could cancel when we averaged the three signed differences. The previous rule lost to ten seconds by 2.07% with random directions. We separately reproduced its record table checksum, RMSE gap of -0.00149470 and 2,874 false switches among 16,384 stable histories. Those records did not enter this test.

Let D contain the differences between the oldest thirty seconds and most recent ten seconds of background, one per axis. Both scores divide by the same residual noise scale S after centering each segment and axis separately.

- The [previous rule](../../experiments/noise-borrow/selector.py) takes ten seconds when abs(mean(D)) / S reaches 0.14.
- The new rule takes ten seconds when sqrt(mean(D²)) / S reaches **0.22984382558050215**. Squaring before averaging prevents opposite signs from cancelling.
- Otherwise take forty seconds. The fixed baseline B10 always takes ten.

Each rule chooses a reference mean from observed history before the next four seconds begin. At their end, subtract that reference from the fresh samples and [estimate lag-one correlation](../../experiments/noise-borrow/borrow.py). The true correlation was 0.5 throughout. The shift, direction and fresh samples were hidden from the decision.

## Matching the false switch rate

A false switch here means taking ten seconds when the background mean did not change. It need not increase the error on that particular record. On 65,536 independent stable histories (67648-133183), we placed the cutoff halfway between RMS scores at ascending ranks 54,040 and 54,041. This gave exactly 11,496 short choices, matching the historical 2,874/16,384 by construction. The previous rule chose ten on 11,601 of these new calibration histories. We generated no fresh samples for calibration and locked the cutoff without optimizing correlation error.

On the **16,384 separate evaluation histories** (133184-149567), each rule made one decision per ID at zero shift.

| Decision on stable noise | Count |
| --- | ---: |
| Both chose ten seconds | 1,363 |
| Only the previous rule chose ten | 1,502 |
| Only RMS chose ten | 1,495 |
| Both chose forty | 12,024 |

The previous rule shortened 2,865 histories (17.49%) and RMS shortened 2,858 (17.44%). The paired difference, RMS minus previous, was -0.043 percentage points with a 95% interval of [-0.702, 0.610] points. The entire interval fell inside the planned margin of one percentage point in either direction. This margin is a working criterion for the simulation. The two rules still disagreed on 2,997 stable histories.

## Accuracy on random directions

| Method | RMSE | Ten-second choices across all shifts |
| --- | ---: | ---: |
| B10 | 0.07258255 | 100% |
| Previous signed mean gap | 0.07422170 | 45.51% |
| RMS gap | 0.07267993 | 65.43% |

Positive gains favor RMS. The adjusted intervals use a Bonferroni correction for both gains, with approximate 95% family coverage. Both lower bounds had to exceed zero. Against ten seconds even the upper bound was negative.

| Comparator minus RMS | Gain in RMSE | Adjusted interval | Range omitting one ID | Most influential ID |
| --- | ---: | ---: | ---: | ---: |
| B10 | -0.00009738 | [-0.00017827, -0.00001695] | -0.00010087 to -0.00009500 | 140645 |
| Previous rule | +0.00154177 | [0.00134572, 0.00173835] | 0.00153588 to 0.00154809 | 146862 |

We kept the random-direction design of [#5219](https://github.com/ivanbaluta/whales2human/blob/3600e2360866b3d702ac0a9b4fdbb9a2dc2c3fe2/experiments/noise-borrow/direction-plan.md). One unit direction d per ID scaled by sqrt(3) times the signed step changed the oldest thirty seconds only. The last ten and fresh four seconds remained bitwise identical. Each step magnitude from zero to 0.50 in increments of 0.05 received equal weight, averaging squared errors over signs within each positive magnitude. RMSE takes the root after averaging losses across IDs. All records were included. No changes after scoring.

For each of 100,000 bootstrap samples we resampled whole IDs with replacement and recomputed both RMSE differences and the paired stable switch difference. Intervals condition on this one calibration. The 344,064 signed views are dependent within ID.

## Where the change helped

For q = abs(sum(d))/sqrt(3), smaller values mean more cancellation in the old rule. The revised rule chose ten seconds at similar rates across directions. The largest observed gains over the previous rule occurred where opposite signs cancelled most.

| q | IDs | Previous ten-second rate | RMS ten-second rate | Previous minus RMS error | B10 minus RMS error |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.00 to <0.25 | 4,056 | 21.09% | 65.46% | 0.003824 | -0.000134 |
| 0.25 to <0.50 | 4,113 | 37.49% | 65.39% | 0.001867 | -0.000137 |
| 0.50 to <0.75 | 4,107 | 55.87% | 65.30% | 0.000392 | -0.000055 |
| 0.75 to 1 | 4,108 | 67.28% | 65.58% | 0.000047 | -0.000064 |

At the largest step, RMS chose ten on 32,722 of 32,768 signed views versus 23,754 for the old rule. In this sample RMS had lower RMSE than B10 at steps 0, 0.05 and 0.10, then higher RMSE from 0.15 through 0.50. These are descriptive breakdowns. They do not identify an exact crossover or establish performance in the field.

## Counterexamples

- Against B10, RMS won on 6,599 records, tied on 1,375 and lost on 8,410. Its largest grouped MSE reduction was 0.008149 on ID 140645. Its largest cost was 0.005723 on 141624. At zero shift on 141624 the RMS score was 0.22488. Keeping forty gave 0.24832 against a target of 0.5. Ten gave 0.30918.
- Against the previous rule, RMS won on 9,158 records, tied on 438 and lost on 6,788. Its largest MSE reduction was 0.014548 on 142786, its largest cost 0.014080 on 137539. At step +0.50 on 137539 the previous score was 0.11205 and the RMS score 0.63625. Keeping forty gave 0.48021, closer to 0.5 than the short estimate of 0.29510.

Stable histories received only 1/11 of the total weight. Directions were uniform on a sphere. These simulations do not establish the prevalence of those conditions or any effect on [click identification](../../discoveries/click-imprint.md) or listener behavior.

**Next test.** On new records keep the same cutoff and ten-second decisions. Below the cutoff, taper the contribution of the older thirty seconds as the RMS score approaches the cutoff. Compare with B10 and this hard switch. This would test whether keeping all the older information just below the cutoff costs accuracy.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No recordings or pending PRs are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_selector.py
python3 -I experiments/noise-borrow/test_rms.py
python3 -I experiments/noise-borrow/rms.py calibrate
python3 -I experiments/noise-borrow/rms.py
python3 -I experiments/noise-borrow/rms.py records
```

Expect 22 passing tests. Compare the five calibration lines with [rms-cutoff.txt](../../experiments/noise-borrow/rms-cutoff.txt). Evaluation reads the committed file and gives a 29-line summary including `Joint contradicted`. The record table has a header and 344,064 rows. Filter on zero step to recount the stable decisions. The script scores at full precision and prints estimates to twelve decimals. Table SHA-256 with UTF-8, LF endings and a final newline is `4d6d6b9c9c42ca215568ca12525c44dac13c9ce68de3998958509f95542ca5de`.

An independent implementation used SciPy 1.15.3 filtering, direct means and adjacent differences. Its calibration midpoint differed by 2.8e-17 with identical decisions. With the committed cutoff, all evaluation choices agreed. Scores, estimates, grouped losses, 100,000 paired draws and all single-record omissions matched within 1e-15. [Sources and reuse](../../SOURCES.md).
