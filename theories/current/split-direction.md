# Direction agreement changed few choices and left the gain unresolved

T-2648 · @ivanbaluta · [#5238](https://github.com/DenisSergeevitch/whales2human/pull/5238) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/33a9f46239ba0ef6032dbbddf2338ead0ac83e36/experiments/noise-borrow/heading-plan.md) · [Code before training](https://github.com/ivanbaluta/whales2human/blob/697c501765d0e437ae3b7fecfe4981ecb784ca60/experiments/noise-borrow/heading.py) · [Rules fixed before evaluation](https://github.com/ivanbaluta/whales2human/blob/ae8683ee5a0292d8e618d1e876ce56acd4de4740/experiments/noise-borrow/heading-fit.txt) · [Test summary](../../experiments/noise-borrow/heading.txt)

**Using direction agreement alongside the RMS gap changed 7,265 of 1,376,256 choices.** The test root mean squared error (RMSE) fell by 0.00104% relative to RMS alone. The paired 95% interval included both harm and benefit. This test leaves the gain unresolved.

## Why compare directions?

[In #5230](https://github.com/ivanbaluta/whales2human/blob/a2dd59f879d62242fb9e42e37808b5dfb02d88e7/theories/current/cutoff-bands.md) retaining some older noise helped near the RMS cutoff. [In #5234](https://github.com/ivanbaluta/whales2human/blob/f91d9d6afd06b27a089203e9a0999167d70b681e/theories/current/large-shifts.md) dropping it helped with large imposed shifts. A separate recount matched both table checksums. Fixed minus zero RMSE was -0.00019594 and -0.00031764 in the two bands of the first study, then +0.00051963 and +0.00044478 in the second.

The imposed shift is hidden on an unfamiliar recording. If the difference between the older and more recent means persists, its direction might agree across two parts of the history. But a large overall difference can itself make agreement more likely. We tested whether allowing a separate threshold by direction improved the choice on new histories.

## What the rules saw

Each simulation has three axes of Gaussian noise with lag-one correlation 0.5. Shift the oldest thirty seconds in a random direction. The eleven magnitudes range from 0 to 0.50 in steps of 0.05. Each magnitude has both signs except zero. All 21 views share a history and direction. The last ten seconds and the four seconds that follow stay the same.

Before those four seconds begin, take the means A of the oldest thirty and B of the most recent ten seconds on each axis. The [RMS gap](../../experiments/noise-borrow/rms.py) g is the root mean square of A minus B across axes divided by the pooled within-segment standard deviation. For the angle only, omit the middle sample of each segment. Compare the older minus recent mean vector from the first halves with its counterpart from the second halves. Agreement means an angle of at most 60 degrees. A zero vector counts as no agreement.

Use either B alone or 0.24691 A + 0.75309 B as the reference. Subtract it from the next four seconds and [estimate correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples. Neither rule sees the imposed shift, fresh samples or true correlation when choosing.

## What training selected

On the earlier #5230 data, a preliminary search that could keep older noise only below a threshold chose to keep it everywhere. We therefore allowed both orientations and constant choices in both methods. The [plan](../../experiments/noise-borrow/heading-plan.md) specified the same 304 candidates for each search.

We trained once on 65,536 new histories, IDs 362560-428095. The [fitted indices](../../experiments/noise-borrow/heading-fit.txt) minimize the weighted sum of squared errors in each training group. They were committed before generating the test histories.

| Rule | Index | When to give older noise 24.691% weight |
| --- | ---: | --- |
| RMS alone | 159 | g at least 0.035 |
| Directions agree | 151 | Always |
| Other directions | 95 | g below 0.475 |

In every other case use the recent ten seconds alone.

## Held-out result

Use all 65,536 test histories, IDs 428096-493631. Give zero shift weight 2 and each signed nonzero view weight 1. Divide each history's weighted squared error by 22, average histories and take the square root. No exclusions, refitting or changes after training.

| Reference choice | Test RMSE |
| --- | ---: |
| Recent ten seconds alone | 0.0720464298 |
| Always retain 24.691% | 0.0717234617 |
| RMS alone | 0.0717234565 |
| RMS with direction agreement | 0.0717227097 |

Only the last two rows entered the planned comparison. RMS alone minus the direction rule was **0.0000007469** with a paired 95% interval of **[-0.0000012870, 0.0000027712]**. We resampled whole test histories 25,000 times, keeping all views and both choices together. The lower limit had to exceed zero. This interval conditions on the fitted rules.

Directions agreed on 852,920 views, or 60.30% under the scoring weights. RMS alone kept older noise 99.717% of the time and the direction rule 99.734%. Only 0.549% of the scoring weight changed choice.

| Change from RMS alone | Views | Histories | Weighted share | Contribution to the difference in mean squared error |
| --- | ---: | ---: | ---: | ---: |
| Drop older noise | 3,842 | 2,102 | 0.2665% | +0.0000001079 |
| Keep older noise | 3,423 | 3,036 | 0.2830% | -0.0000000007 |

The two changes shared 76 histories. All newly dropped views had g at least 0.475 and lacked agreement. All newly retained views had g below 0.035 regardless of angle. The first row accounts for nearly all of the observed gain. These contributions are descriptive.

## Counterexamples and limits

The direction rule won on 2,547 histories, tied on 60,474 and lost on 2,515. Its largest reduction in grouped squared error was 0.00142957 on ID 454702. Its largest increase was 0.00148950 on ID 474890. At step -0.25 on 474890, g was 0.58308 and the cosine was 0.48646. Dropping older noise moved the estimate from 0.59661 to 0.64484, farther from 0.5.

Omitting each ID once gave gains from 0.0000005948 to 0.0000009053. ID 474890 had the largest influence. These omissions measure sensitivity to one history. The paired interval captures broader sampling uncertainty.

Both rules nearly always retained the same weight. This test does not establish equivalence, identify a true noise change or show a gain for [click matching](../../discoveries/click-imprint.md). No field recordings, clicks, callers or listener outcomes entered the study.

Next, keep the fitted choices and compare observed agreement with agreement shuffled among similar RMS gaps on new histories. Restrict that test to g at least 0.475, where the angle can change the decision. This would test the information in the pairing while preserving how often the rule drops older noise.

## Replay

Use Python 3.12.10 and NumPy 2.2.6 from the repository root. No external files or pending PRs are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_heading.py
python3 -I experiments/noise-borrow/heading.py fit
python3 -I experiments/noise-borrow/heading.py
python3 -I experiments/noise-borrow/heading.py records
```

Expect six fixture tests to pass. Compare the two training lines to the committed fit file, ending in `159 151 95`. The evaluation commands read that file. The summary has 13 lines including `Gain_low_high 0.0000007469 -0.0000012870 0.0000027712 unresolved`. The records table has a header and 1,376,256 rows. Count rows where the last two columns differ to recover 7,265 views from 5,062 distinct IDs. Scoring uses full precision. The UTF-8 table with twelve decimals, LF endings and a final newline has SHA-256 `c26a00612b4e53b35c2db577dcbdc0c8d4fe5b19310364a9943b3f3575fc2dff`.

To check the hash with either LF or CRLF output, pipe records directly into Python.

```sh
python3 -I experiments/noise-borrow/heading.py records | python3 -c "import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read().replace(b'\r\n', b'\n')).hexdigest())"
```

An independent calculation used SciPy 1.15.3 filtering and correlation from adjacent differences. All 912 training scores agreed within 3e-12. The three selected indices, agreement flags and test decisions matched exactly. Gaps, cosines, estimates, grouped losses, all paired draws and all omissions agreed within 3e-14. [Sources and reuse](../../SOURCES.md).
