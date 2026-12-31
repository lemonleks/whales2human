# Direction agreement and shuffled labels gave similar errors at large RMS gaps

T-2648 · @ivanbaluta · [#5243](https://github.com/DenisSergeevitch/whales2human/pull/5243) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/4bff01487c0b830821ccc6b17c951d82fab3eb42/experiments/noise-borrow/shuffle-plan.md) · [Code fixed before scoring](https://github.com/ivanbaluta/whales2human/blob/0932d707ff8f19e0376828f85878d6910f6e9e5c/experiments/noise-borrow/shuffle.py) · [Results and omissions](../../experiments/noise-borrow/shuffle.txt)

**The observed angle reduced root mean squared error (RMSE) by 0.00239% relative to shuffling agreement among similar RMS gaps.** The paired 95% interval includes both benefit and harm. The advantage of using the actual direction pairing remains unresolved.

## What did the shuffle isolate?

[In #5238](https://github.com/ivanbaluta/whales2human/blob/9c4137e74775c9f43dc4ebb0146f9d4470a9713d/theories/current/split-direction.md) two fitted rules made nearly identical decisions. The overall RMSE gain was 0.0000007469. A separate recount matched the table checksum and the 3,842 views on which the angle rule dropped older noise at a large gap. These cases accounted for nearly all of the observed gain. We kept the [fitted rule](https://github.com/ivanbaluta/whales2human/blob/ae8683ee5a0292d8e618d1e876ce56acd4de4740/experiments/noise-borrow/heading-fit.txt) unchanged and tested only the region where the angle can affect its decision.

We used 1,048,576 new independent noise histories, IDs 493632-1542207. Each had three axes, lag-one correlation 0.5 and one randomly signed shift along a random direction applied to the oldest thirty seconds. Each magnitude from 0 through 0.50 in steps of 0.05 had the same chance. Sampling one shift per history kept repeated versions of a history out of the shuffle.

Before the next four seconds, compare the three-axis means of the oldest thirty and most recent ten seconds. Divide the root mean square (RMS) of their difference by the pooled within-segment standard deviation to obtain [the gap g](../../experiments/noise-borrow/rms.py). Retain g at least 0.475. The difference vectors from the first and second halves agree when their angle is at most 60 degrees. Only this angle calculation omits the middle sample of each odd-length segment.

With agreement, give the older mean 24.691% weight. Otherwise use the recent mean alone. Subtract the reference from the next four seconds, [estimate correlation](../../experiments/noise-borrow/borrow.py) and square the error against 0.5. The rule cannot see the imposed shift or future noise when it chooses.

## Same drop counts, different histories

Of the new histories, 173,432 qualified and 875,144 fell below the cutoff. There were no other exclusions or changes after scoring. The rule dropped older noise for 2,662 eligible histories (1.535%).

We permuted agreement labels within RMS bins of width 0.005. Each bin kept the same number of drops. Of 94 occupied bins, 43 contained both choices, covering 165,116 histories. The other 8,316 histories stayed in the analysis with unchanged choices. A random shuffle changes an expected 5,196 decisions.

For a bin with agreement fraction p, each history receives the fixed weight with probability p after shuffling. Its exact expected loss is p times its fixed-weight squared error plus (1-p) times its zero-weight squared error. We averaged these losses over eligible histories before taking the root. The shuffled reference is a diagnostic control that uses other histories.

| Reference on eligible histories | RMSE |
| --- | ---: |
| Always zero | 0.0726294346 |
| Always 24.691% | 0.0719134917 |
| Actual agreement | 0.0719191306 |
| Shuffled agreement, root of expected loss | 0.0719208520 |

The sole planned comparison was shuffled minus observed RMSE. The gain was **0.0000017214** with a **95% interval of [-0.0000097456, 0.0000127835]**. A positive lower limit was required. Each of 10,000 bootstrap samples drew whole eligible histories with replacement and recomputed the agreement fractions. The constant weights are descriptive comparisons.

The exact shuffled mean squared error was 0.0051726090. The average over 999 random permutations was 0.0051726273 with Monte Carlo standard error 0.0000000249. Halving bin width to 0.0025 gave a descriptive RMSE gain of 0.0000016278. Gaps can still differ within bins.

## Counterexamples and limits

The observed assignment beat the expected shuffled loss on 85,139 IDs, tied on 8,316 and lost on 79,977. The largest squared error reduction was 0.01804352 on ID 713454. The largest increase was 0.01897039 on ID 683136. For the latter, g was 0.56809 and the cosine was 0.44789. Dropping older noise gave 0.27902 instead of 0.32784, farther from 0.5. Its bin had only 48 drops among 4,142 histories.

Omitting each ID in turn and recomputing its bin gave gains from 0.0000009963 to 0.0000024823. ID 683136 had the largest influence. No single omission reversed the sign, but the interval over resampled histories crossed zero.

This test leaves open whether the choice of histories matters at comparable gaps. It does not establish equivalence or measure [click matching](../../discoveries/click-imprint.md) or listener behavior. No recordings entered the test.

The constant 24.691% weight had slightly lower observed error than the angle rule. Next, test just the cases where the rule drops older noise on new histories with g at least 0.475 and cosine below 0.5. Compare both weights directly to learn whether the drops themselves help.

## Replay

Use Python 3.12.10 and NumPy 2.2.6 from the repository root. No external inputs or pending PRs are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_shuffle.py
python3 -I experiments/noise-borrow/shuffle.py
python3 -I experiments/noise-borrow/shuffle.py records
```

Expect six fixture tests, a 12-line summary including `Gain_low_high 0.0000017214 -0.0000097456 0.0000127835 unresolved` and a header plus 173,432 records. Count zero values of `agree` to reproduce the 2,662 drops. Filter on bin 18 for the counterexample above. The script scores at full precision. The table uses twelve decimals. Its SHA-256 with UTF-8, LF endings and a final newline is `3ccb8a89ce3255e3224de8db9294137368c1703b36d282aa41b2c55112da0ae4`.

To check the hash with either LF or CRLF output, pipe records directly into Python.

```sh
python3 -I experiments/noise-borrow/shuffle.py records | python3 -c "import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read().replace(b'\r\n', b'\n')).hexdigest())"
```

An independent calculation used SciPy 1.15.3 filtering and correlation from adjacent differences. Eligible IDs, steps, bins and choices matched exactly. Gaps, cosines, estimates, both gains, 10,000 paired draws and all omissions agreed within 2e-15. [Sources and reuse](../../SOURCES.md).
