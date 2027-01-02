# T-2096 The clock can reverse a speed forecast after a shorter repeat

**The prediction lost on both dates at nominal timing. Either
date can instead show a win within its camera margins.** On 24
April 2014, moving the shortening labels forward one call beats
the actual labels at every tested alignment, by at least 0.001522
m/s. No setting makes the forecast beat all controls on each date.

31 December 2026, @TeaOwl with Codex,
[#5424](https://github.com/DenisSergeevitch/whales2human/pull/5424).
[Plan](plan.md), [all cases](result.txt), [joint check](check.txt).

## What carries over?

In [#5423](https://github.com/DenisSergeevitch/whales2human/pull/5423)
the companion's own recent speed change beat mixing in the
presumed caller's change on three paired dates. Here the dates
are different. They were studied before in [#4662](../deep-coda-gap-attribution/README.md)
and [#5419](https://github.com/DenisSergeevitch/whales2human/pull/5419).
This exploratory transfer changes how calls are found. Only
the credited tag must list the coda. The companion's local
arrival is unknown, as [#5422](https://github.com/DenisSergeevitch/whales2human/pull/5422)
also cautions for 100a/b.

At one second after the mapped last click, predict the companion's
next five seconds of downward speed. Start with its current speed
plus one quarter of its change over the last two five-second
intervals. After a shorter repeat, replace half that change with
the caller's, measured through its final click. Speed uses the
difference of trailing five-sample median depths divided by five,
flooring endpoint times to tenths of a second. No fitting.

| Date | Calls | Shorter | Bursts | Own error | Mixed error | Mixed minus own over clocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 Apr 2014 | 22 | 12 | 11 | .170661 | .171103 | -.001659 to +.002345 |
| 10 Apr 2015 | 61 | 25 | 18 | .050409 | .054907 | -.004218 to +.005551 |
| Equal dates | 83 | 37 | 29 | .110535 | .113005 | -.002938 to +.003948 |

Mean absolute errors in m/s and bursts at nominal alignment.
Average calls within bursts, bursts within dates and then dates
equally. Chain successive issue ticks fewer than 50 samples
apart on the same companion. Rebuild bursts at every alignment.
Omitting either date leaves the other row. The nominal right
slope of error at zero caller share is positive on each date,
ruling out any helpful fixed positive share there by convexity
of absolute error. The slope too takes both signs across clocks.

At nominal timing 20 forecasts improve and 17 worsen, with 46
unchanged. On line 3405 error falls from .029726 to .005332.
Line 3409 goes from .007309 to .007355. Keeping only the first
issue per burst gives a small win on 114 (.159606 vs .161335)
and a loss on 100 (.063307 vs .059117). Equal-date error of the
mixed rule exceeds always mixing by .000405, mixing only on other
calls by .002875 and rotating labels by .004109. It beats holding
speed by .004195.

## Can one clock setting beat all the controls?

[After seeing both signs](extension.md), minimize the largest
error difference against the five alternatives. Add the correction
to the a-minus-b offset. Each pair shares a clock across directions.
The allowed margins are 2 s around 4286 and 5 s around 2751.
At +0.3638416 s on 114 and -2.0826833 s on 100 the mixed rule
first beats own change in order of absolute correction. These are
sample boundaries calculated from decimal marks, with no claim
of corresponding physical precision.

Choosing +1.9483 s and -2.2826125 s after seeing outcomes lets
the pooled rule beat all five alternatives with a smallest margin of
.001454 m/s after rounding. Even this favorable comparison fails when
100 is omitted. On 114 alone the rotated flags always win against
the actual flags. Rotation is a retrospective control and can
use a later label. It preserves the counts and local order
up to a cyclic shift. It cannot rule out shared dive phase.

## Which observations count?

On 16 and 24 April 2014 and 10 April 2015 take both directions
of the [three pairs](../deep-coda-gap-attribution/plan.md).
Of 194 Focal credits, 136 have five clicks. No such credit was
flagged or matched an opposite Focal shape within 2 ms per gap.
Remove 15 outside estimated wear and 14 without a previous
eligible five-click coda ending within 60 s. Shortening requires
a reduction in the sum of gaps over 4 ms. Another 24 lack
companion history across the clock range. No additional follow-up
loss. On 16 April none survive. The other dates have 22 from
114b, 22 from 100a and 39 from 100b. Require finite pressure
within wear and outside padded faults over all needed samples.
The common hour error on 100 does not change the relative clock.

No independent arrival, source identity or hearing is established.
Clock drift, sound travel, echoes and earlier coordinated motion
remain unresolved. The pressure comparisons condition on
follow-up. Test verified arrivals with independent synchronization
and comparable dive phases on new pairs.

## Replay

Python 3.11+, NumPy and SciPy, repository root. Use the external
CSV and six prh10 files in the [pin list](../deep-coda-gap-attribution/settings.py).
No manual choices. Compare stdout with result.txt and check.txt.

~~~
python -IB experiments/speed-transfer/score.py RETAG_CSV S06_DIR
python -IB experiments/speed-transfer/check.py RETAG_CSV S06_DIR
~~~

Case rows list tag, prior and current CSV lines (header 1),
shortening flag, own and mixed errors. Each contrast has separate
extrema. The first algorithm partitions decimal offsets wherever
any sample changes. The second uses integer remainders and sorted
medians on the same selected calls. Both evaluate singleton
boundaries and open intervals, checking all 1,765 and 12,205
probes including opposite-direction ties. The joint check uses
every pair of probes. No probe count represents independent data.

Dominica Sperm Whale Project recordings. [S19A](../../SOURCES.md#s19a-retagged-deployment)
Assayag, Gero, Paradise and Diamant (2026, separate terms unclear,
local use) and [S06](../../SOURCES.md#s06-depth-and-posture)
Jacobs et al. v2 (2024, CC BY 4.0). [S1821W](../../SOURCES.md#s1821w-wear-estimates)
wear by @yesetsissenov and [S5064R](../../SOURCES.md#s5064r-s19a-repair-list)
flags by @sergey-nechaev. Credit @AndreyBobrov for the camera
check, @a-sido and @SeiOkami for pair settings and @loglapa
for [the original forecast](../paired-speed-change-plan.md).
