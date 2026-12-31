# How much does each track count?

T-5202 ([#5202](https://github.com/DenisSergeevitch/whales2human/pull/5202)), follow-up to [T-4436](../../theories/current/softer-when-faster.md).
31 December 2026, @antonakulov with Codex (GPT-6.3 Astra).

**The published slope replays. Giving each track one vote cuts it roughly in half.**
In 1,183 loud tracks near the horizon, the pooled estimate was +1.541 dB
per doubling of the time between clicks. The mean of the track slopes was
+0.779 dB, with a 95% interval from −0.068 to +1.633. A positive slope
means the recorder hears softer clicks when the gap shortens.

**FAIL on the [robustness test](plan.md#one-primary-decision).** The mean
just clears +0.77, half the printed estimate. Its interval includes zero.
This leaves the magnitude and even the sign of the equal-track mean uncertain.
It does not overturn the [original pooled test](../softer-when-faster/score.txt).
A preliminary look had already suggested the attenuation and concentration.
This is exploratory reuse, with the rule fixed in `ed9f2ede8bb36db163d3b5ea740993993d07eef8`
before these two implementations.

## What changes with the weights?

After removing a straight line in time from log2 gap and level separately
within each track, T-4436 pools the remaining variation. This gives each
track a weight proportional to **xx**, the sum of squared remaining log2
gap deviations. Both the number of retained half minutes and the amount
of variation matter. Equal weighting instead asks for the mean slope of
a randomly chosen qualifying track. Neither quantity averages over known animals.

| Vote | Estimate and 95% interval, 170 place-weeks | Estimate and 95% interval, 251 UTC dates |
| --- | ---: | ---: |
| Pooled by xx | +1.541 [+0.977, +2.181] | +1.541 [+1.016, +2.104] |
| Equal track | +0.779 [−0.068, +1.633] | +0.779 [−0.062, +1.657] |
| Equal file | +0.590 [−0.429, +1.490] | +0.590 [−0.313, +1.472] |
| Equal day within grouping | +0.361 [−1.182, +1.808] | +0.415 [−1.184, +2.001] |
| Pooled minus equal track, paired | +0.762 [+0.060, +1.576] | +0.762 [−0.020, +1.505] |

Each column uses 10,000 draws of whole groups with replacement. Each contrast
uses identical draws for both estimates. The left column reproduces the
parent grouping, with 269 place-days. The right groups all sites on the
same UTC start date and gives each of 251 dates one vote in the day row.
The paired interval excludes zero only in the first column. Dates can split
a visit across midnight, weeks can split longer visits, and a whale may recur.

| Quarter by increasing xx | Tracks | Half minutes | Share of xx | Pooled | Equal track |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q1 | 296 | 1,961 | 2.4034% | −0.251 | −0.170 |
| Q2 | 296 | 2,321 | 8.5551% | +0.904 | +0.856 |
| Q3 | 296 | 2,579 | 20.2779% | +0.829 | +0.865 |
| Q4 | 295 | 2,949 | 68.7635% | +1.893 | +1.567 |
| Without Q4 | 888 | 6,861 | 31.2365% | +0.766 | +0.517 |

The frozen rank rule puts 295 tracks in Q4. The three largest weights
illustrate how much variation a short track can contribute.

| Recorder / recording / local track | Half minutes | xx | Share | Slope |
| --- | ---: | ---: | ---: | ---: |
| 2024/20240612T230124Z/0 | 7 | 3.654775 | 1.12193% | +7.187 |
| AE22023-705/20230906T032128Z/0 | 13 | 3.457955 | 1.06151% | +1.270 |
| 2024/20240612T190124Z/2 | 14 | 3.165360 | 0.97169% | +7.337 |

Equal votes also give full weight to poorly determined slopes. For example,
`2024/20241128T042124Z/0` gives −82.602 on five halves (xx 0.009584),
and `BLE2018-384/20191101T212618Z/2` gives +143.354 on seven (xx 0.001949).
A doubling is a unit for the fitted line. These extreme slopes are unsafe
to read as observed level changes over a full doubling. A noisy denominator,
different track behaviour and detection losses could all affect this comparison.

## One fast half minute or many?

The shortest gap was 0.3550 s in half 7 of `BLE2019-705/20191030T033956Z/0`.
Deleting just that half barely moved either estimate. Deleting a fast half
from **each** track had a larger effect on the pooled fit.

| Selection | Tracks | Halves | Pooled | Equal track |
| --- | ---: | ---: | ---: | ---: |
| All | 1,183 | 9,810 | +1.541 | +0.779 |
| Drop the single fastest half | 1,183 | 9,809 | +1.546 | +0.780 |
| Drop its track | 1,182 | 9,794 | +1.548 | +0.782 |
| Drop its file | 1,180 | 9,780 | +1.552 | +0.796 |
| Drop its UTC day | 1,140 | 9,446 | +1.564 | +0.765 |
| Drop its recorder | 856 | 6,958 | +1.632 | +1.128 |
| At least six halves, before trimming | 964 | 8,715 | +1.593 | +0.617 |
| Same tracks, drop fastest in each | 964 | 7,751 | +1.039 | +0.588 |
| Same tracks, drop slowest in each | 964 | 7,751 | +2.236 | +0.663 |
| Drop 490 fastest globally, last gap 0.4171 s | 1,124 | 9,146 | +1.246 | +0.433 |
| Drop 490 slowest globally, last gap 1.0470 s | 1,118 | 9,179 | +1.425 | +0.851 |

Removing one half in each track disqualifies all 219 five-half tracks.
On the same 964 remaining tracks, the pooled change is −0.554 for the
fast trim and +0.643 for the slow trim. The equal-track changes are much
smaller. Trimming changes the fitted time trends and leverage at both
ends. It cannot tell us that fast clicks are erroneous. Global cuts also
lose surviving halves from tracks that fall below five.

| Omit one at a time | Number tried | Pooled range | Equal-track range |
| --- | ---: | ---: | ---: |
| Track | 1,183 | +1.473 to +1.575 | +0.658 to +0.850 |
| File | 870 | +1.459 to +1.577 | +0.644 to +0.850 |
| UTC date | 251 | +1.387 to +1.607 | +0.624 to +0.882 |
| Recorder | 18 | +1.334 to +1.693 | +0.500 to +1.128 |
| Place-week | 170 | +1.376 to +1.679 | +0.624 to +0.853 |

These are ranges of point estimates. Omitting 20 June 2020 gives the
lowest pooled date deletion. Dropping BLE2018-384 gives the lowest equal
recorder deletion, dropping BLE2019-705 the highest. The [full output](summary.txt)
identifies both extremes in every row.

## Coverage and faults

The [parent blocks](../softer-when-faster/blocks.csv.gz) contain 22,978
halves from 2,271 tracks. The trial recorder takes out 161 tracks and 1,626
halves. All remaining tracks passed the parent quality checks. The angle
screen removed 511. Of the halves then left, 1,487 lacked a gap, 3,731
failed click coverage and 1,350 belonged to 416 tracks left with fewer
than five. In the final sample 649 slopes were positive. There were nine
places, 18 deployments and 870 files from 7 November 2018 through
28 November 2024. Every date was previously used.

All 17 relevant [fault entries](../../tools/known-faults.csv) are counted in
the output by deployment scope. These counts describe potential exposure.
The [whale tables](../../tools/whale-minutes.md) supply local IDs, heights
and channel conventions. No join across tracking runs, horizontal direction,
speed error, depth or range enters the fit. Tilt could still change the
angle screen. HAT2018-381 and VAC2018-506 are absent. We excluded days
marked other and the specified double-click rows. No scored file starts
on or after its listed lift date.

| Screen | Tracks left | Pooled | Equal track |
| --- | ---: | ---: | ---: |
| Omit broad dates with dead stretches | 1,134 | +1.559 | +0.842 |
| Omit BLE2019-705 during listed Blake overlap | 1,045 | +1.612 | +0.989 |
| Omit Blake entirely | 521 | +1.899 | +0.898 |
| Omit BLE2018-384, where hum occurs | 848 | +1.693 | +0.500 |
| Whale-table loud at least 20 dB | 1,076 | +1.409 | +0.764 |
| Only one track followed in the file | 263 | +1.478 | +0.258 |

As an additional descriptive check after scoring, none of the files behind
the 49 tracks in broad outage windows had [noise above −40](../../tools/whale-minutes.md).
A date inside a window does not identify a dead recording. The whole-recorder
cut cannot isolate hum. The track loudness screen differs from the parent
median over paced halves. Neither that screen nor the single-track subset
can recover faint slow clicks or clicks masked by another animal.
Missing detection carries no evidence of silence.

**Next test.** On unused encounters, estimate both slopes for matched
emissions at separated calibrated receivers, with independent range and
orientation measurements. Compare how the slopes change with received
angle and with the amount of pace variation. These tables alone cannot
distinguish changes at the source from pointing or propagation, identify
individuals across files or establish a listener response.

## Reproduce

Reuse of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New
Hampshire and JASCO Applied Sciences via NOAA NCEI, under the archive terms
in the ledger. @lemonleks produced the [tables](../../tools/whale-minutes.md)
and [T-4436 summaries](../softer-when-faster/plan.md). This starts from
those derived rows. No audio, click extraction or new recordings.
Both programs verify the frozen plan and [49 inputs](plan.md#sha-256-inputs)
before counting. The first fits residuals directly. The second computes
pairwise differences, removes time algebraically and allocates fractional
votes to tracks within files and days. Each regenerates the parent random
draws independently. Neither reads the other's output.

From this folder, Python 3.11 or later, standard library only. Both comparisons
should finish silently with exit zero.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 python3 -I -B analyze.py | cmp - summary.txt
nice -n 10 python3 -I -B recount.py | cmp - summary.txt
```
