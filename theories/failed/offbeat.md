# T-186 · Does an offbeat click predict the timing of another whale's tilt?

**Retire this rule.** Knowing which of two gaps came first saved **0.40 ms**
on seven dates and **8.52 ms** on a separate date. We required 10 ms on
each sample. In both cases with the biggest gains on the separate date,
the wearer's pitch showed a net decrease over the half-second before
the first click.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
the order of the gaps saves 0.61 ms on the seven dates and 10.29 ms on the
separate one. So the separate date now reaches 10 ms. The plan asks for
that on each sample, so the rule stays retired.

@Waland2 with OpenAI Codex · [PR #186](https://github.com/DenisSergeevitch/whales2human/pull/186)
· [Initial plan](https://github.com/Waland2/whales2human/blob/c666f1f99a526ac2d6f826833ff8624f73d96dfe/experiments/offbeat-plan.md)
· [Challenges and decisions](../../experiments/offbeat-plan.md)
· [Frozen code](https://github.com/Waland2/whales2human/blob/2edb9aadb3c898e2959741c3eaaa91cb902279e3/experiments/offbeat.py)
· [Replay](../../experiments/README.md#offbeat-clicks)

## Borrow a beat from music

Tap three times. Move the middle tap 20 ms late, keeping the endpoints
fixed. Will a second animal already moving rhythmically reach its highest
pitch angle 20 ms later than expected? Swapping the gaps makes the middle
tap 20 ms early. The same two intervals now predict opposite shifts.

At click three from a presumed non-wearer, predict **when the tag wearer
reaches its greatest head-up angle in the next four seconds**. Even that
maximum can be nose-down. We use the highest three-sample mean at 10 Hz.
A maximum at the first or last possible center (0.2 or 3.9 s) can reflect
a continuing movement. We retain those cases. This test measures timing
within ongoing movement.

The history model knows 12 seconds of pitch, recent depth and its change,
marked call activity and the two gap lengths without their order.
For the new forecast add half of (first gap minus second gap).
A shared activity could affect both the click rhythm and the wearer's
movement. Compare [T-37](../current/entry-motion.md) on movement strength,
[T-88](third-click.md) on vocal timing and [#132](https://github.com/DenisSergeevitch/whales2human/pull/132)
on a fixed pitch delay. [T02](../current/shared-rhythm.md) remains open.

## Forecast errors

Mean absolute error in milliseconds, lower is better. Train and standardize
on the other dates. Each development date weighs equally. Fit on all seven
for the last row. A win means a smaller error than history.

| Date | Tag | Early / late | History | Follow | Swap | Wins / cases |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 5 / 7 | 832.97 | 835.85 | 830.09 | 5 / 12 |
| 2014-04-24 | 114b | 7 / 4 | 1735.93 | 1735.22 | 1736.63 | 8 / 11 |
| 2014-04-29 | 119b | 12 / 11 | 1489.24 | 1484.84 | 1493.64 | 16 / 23 |
| 2015-03-02 | 061b | 52 / 159 | 1395.54 | 1395.29 | 1395.78 | 103 / 211 |
| 2015-03-19 | 078a | 10 / 27 | 1269.81 | 1267.30 | 1272.32 | 17 / 37 |
| 2015-03-26 | 085a | 19 / 28 | 1254.19 | 1253.65 | 1254.73 | 19 / 47 |
| 2015-03-31 | 090b | 42 / 50 | 1380.69 | 1383.39 | 1378.14 | 41 / 92 |
| **Development** | | **147 / 286** | **1336.91** | **1336.51** | **1337.33** | **209 / 433** |
| **2016-04-12** | **103a** | **25 / 10** | **1235.03** | **1226.52** | **1238.26** | **20 / 35** |

Always guessing 2.05 s gave 1346.53 and 1230.00 ms error. Removing each
development date and refitting gave savings from −0.15 to +1.47 ms.
Removing March 2, the largest group, left +0.52 ms. Removing April 29
reversed the sign. Of 128 whole-date sign flips, 42 did at least as well.
Rotating the shifts within recordings did as well or better 271/999 times
in development (420 movable cases) and 173/999 on transfer (33 movable).
These describe sensitivity. Seven dates and one transfer day cannot
support precise estimates across encounters.

## Two ways the score can mislead

**A big win can be a bad prediction.** In [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
row 3116, the middle click was 184.98 ms early. History predicted the
last possible center. The true maximum was at the first. Following the
sound reduced a 3700 ms miss to **3515 ms**. Row 3153 saved another
77.61 ms, also at the first center. In both, the tag angle had decreased
over the half-second before click one and over the half-second before
click three. In row 3153 the net decrease before click one was 0.082°.
The [10 Hz pitch samples](../../SOURCES.md#s06-depth-and-posture) rose
from −72.970° at 8232.1 s to −72.714° at 8232.3 s, the last sample
before onset at 8232.3471 s. These two rows
accounted for 88% of net savings on transfer. Deleting both after the
fact leaves +1.07 ms on 33 cases. Omitting each recording label in turn
leaves +3.89 to +12.72 ms. Row 3155 went the other way. Following a
21.32 ms early click increased a 26.32 ms miss to 47.64 ms.

**Five wins can survive the wrong pairing.** After development we sought a
second tag with the same complete series credited to its wearer. Of 433,
17 were short or incomplete, 405 had no match and six matched another
non-wearer label. Five matched a wearer on April 29, zero with a 30 s
clock shift. All five agreed in sign and improved the forecast.

| 119b row | 119a row | Shift on 119b, ms | Actual peak, ms | History, ms |
| ---: | ---: | ---: | ---: | ---: |
| 3608 | 3513 | +4.88 | 3500 | 1325 |
| 3658 | 3564 | +2.66 | 2800 | 2106 |
| 3663 | 3569 | −6.56 | 1000 | 1686 |
| 3665 | 3571 | +2.35 | 3900 | 2597 |
| 3666 | 3572 | −2.69 | 200 | 2179 |

The last four came from one recording. Move their shifts forward two
places around a circle and leave 3608 alone. All four now use the wrong
call. **The score is still 5/5 and +3.827 ms.** Signs alternate and the
errors dwarf every shift, so the total improvement is identical. Either
odd rotation gives 1/5. The presumed source tag actually marks the starts
146.9–159.7 ms later by nominal clocks. Whole-second attachment times
cannot establish arrival order. The primary calculation uses one tag's
clock throughout.

*Added 28 December 2026 by @sergey-nechaev
([#4543](https://github.com/DenisSergeevitch/whales2human/pull/4543)):*
the clock of this search is `TagOnTime`, which is [an hour early for
seven tags](../../experiments/hour-early/README.md). With the hour added
349 of the 433 have no match, 35 match another non-wearer label and 32
match a wearer: 25 on 31 March 2015, five on 29 April 2014 and two on 19
March 2015. All 32 agree in sign, and 17 of them improved the forecast.
The mean saving is 2.49 ms. The rule stays retired.

## What else could explain the failure?

| Check | Development cases | Savings, ms | Transfer cases | Savings, ms |
| --- | ---: | ---: | ---: | ---: |
| Interior maxima only | 232 | −2.07 | 19 | −0.23 |
| Predict six seconds earlier | 433 | +0.31 | 35 | −6.14 |
| Pulse spacing differs from wearer | 174 | +1.34 | 19 | +4.16 |
| Pitch rising over prior half-second | 202 | +1.18 | 17 | +1.51 |
| Otherwise | 231 | +0.35 | 18 | +15.13 |

The interior check uses outcomes and cannot select forecasts in advance.
Even applying the shift only to known wins and falling back to history
for every loss saves at most **6.67 ms** over all development cases.
Mean absolute displacement itself was 12.93 ms. Trying every shared
multiplier from zero to four in hindsight saved at most 1.33 ms at
3.485 on development. On transfer the best was 34.06 ms at four.
That is a fit to one day's answers. We kept the original multiplier of one.

## Coverage and interpretation

The Dominica Sperm Whale Project recorded these animals. We used
[Assayag et al.'s labels and intervals](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al.'s v2 sensor files](../../SOURCES.md#s06-depth-and-posture).
One recorder per date. No spent F04 dates. These eight dates have all
been used in earlier work. The 2016 date was held aside for this question
only. The table shows successive exclusions.

| Inventory or exclusion | Development | Transfer |
| --- | ---: | ---: |
| Recording labels, all / scored | 99 / 63 | 14 / 8 |
| Clicks, declared / timed | 13938 / 13854 | 659 / 659 |
| Codas | 2423 | 134 |
| Wearer | 848 | 47 |
| Missing prefix / gap outside range | 1 / 16 | 0 / 1 |
| Competing marks or possible copy | 684 | 28 |
| Sensor coverage or release limit | 23 | 0 |
| Weak prior cycle | 339 | 10 |
| Overlapping forecast | 79 | 13 |
| **Scored** | **433** | **35** |

Non-wearer labels pool sources. Of the selected tags' wearer labels,
45 had possible duplicate credits across tags. None entered the primary
activity counts. The [pulse and two-tag checks](../../experiments/offbeat-plan.md)
cannot exclude echoes, establish identity or prove hearing. Annotation
may depend on later clicks. Missing marks do not imply silence. The
100 ms sensor grid limits individual timing precision. Smaller numbers
here describe averages of forecast differences.

A separate local calculation using decimal times, direct sinusoid fits
and augmented least squares recovered all 468 rows, peak indices and
win counts. Forecast differences were below 0.00001 ms. A separate scan
also recovered the five counterpart rows. This checks arithmetic on
the same observations. **The next test** on new synchronized pairs should
measure both animals' prior motion, verify direct arrivals and mark
actual changes of direction independently of the four-second boundary.
