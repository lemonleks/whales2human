# How much depth information survives from the previous recording?

31 December 2026, T-5200, [#5200](https://github.com/DenisSergeevitch/whales2human/pull/5200), @antonakulov with OpenAI Codex.
[Plan](plan.md) frozen in `cc6eb20b018d144601469ae39298b2896c7a058e`
before scoring. [Full output](summary.txt), [parent finding](../../discoveries/depth-from-clicks.md),
[listener guide](../../theories/current/listener-summary.md).

**The earlier file kept 91.36% of the saving on matched forecasts.**
Using current companions' depths instead cut the remaining squared
error by **2.62%** (95% block interval −3.83 to +7.24%).
That misses the planned 5% hurdle for this comparison (**FAIL**).
The interval allows both a disadvantage and an advantage above 5%.
The magnitude remains uncertain.

**T-4784 reproduces.** With the focal track B's own depth hidden,
H uses its last two minutes of click intervals, counts and levels,
current companion count and time of day. P adds the current mean depth
A of qualifying companions. Across all 2,085 measured forecasts, P
reduced H's mean squared error by **23.6527%** (18.5312 to 29.5208%).
The original other-day comparison removed local conditions along with
the pairing. Its earlier-only shift kept the same companions for 338
cases. Here a whole earlier file can supply depths even if no identity
carries across the gap.

## Paired forecasts

The target is B's published depth in the next minute. Fit H and P once
on the original 1,115 measured cases through 2018. Keep P's slope
+0.22459852 and all other coefficients. Replace only A by the average
of qualifying tracks' median depths from the latest usable completed
recording starting 10–60 minutes before the focal file. Current company
still determines eligibility and count. No donor contains a current
track record. A returning animal, including B, could contribute again.

| Focal sample in 2019–20 | Scores | Files | Blocks | H RMSE, m | P RMSE, m | Earlier RMSE, m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent | 2,085 | 334 | 23 | 178.2705 | 155.7672 | n/a |
| Same recorder, P_prev | 2,050 | 326 | 22 | 179.2266 | 156.5214 | 158.6118 |
| Opposite recorder, P_cross | 1,009 | 164 | 3 | 191.8509 | 166.2902 | 170.7156 |

Each focal recording has equal weight, split equally across its measured
rows. Each comparison uses its own matched H and P. For mean squared
errors h, p and l, the earlier file retains (h−l)/(h−p). Current depths
save (l−p)/h more of H's error and (l−p)/l of the earlier model's error.
Only the last quantity on the same recorder decides the test.

| Quantity, % unless marked | Same recorder, 95% interval | Opposite recorder, 95% interval |
| --- | ---: | ---: |
| P saving vs H | 23.7319 (18.4789 to 29.5256) | 24.8713 (20.8700 to 33.9645) |
| Earlier saving vs H | 21.6812 (15.5209 to 29.5621) | 20.8194 (−16.9591 to 36.0780) |
| Fraction retained, % | 91.3587 (73.6535 to 112.4803) | 83.7083 (−54.2024 to 106.2225) |
| Difference, percentage points | 2.0507 (−2.8374 to 6.0005) | 4.0520 (−2.1134 to 48.2476) |
| Current saving vs earlier | **2.6185 (−3.8316 to 7.2372)** | **5.1174 (−3.3063 to 41.2517)** |

We drew whole blocks of consecutive issue dates, 20,000 resamples
with seed 2331, keeping the fits fixed. Intervals on the retained
fraction and percentage-point difference were added after scoring
using those same draws. A fraction above 100% means the earlier model
did better when P beat H. Ratios are unstable when P and H nearly tie.
See [all blocks and the largest individual reversals](summary.txt).

## What sets the uncertainty?

- The parent issued 3,583 forecasts, 1,498 without a measured target.
  Same-recorder donors covered 3,479 issues, including 1,429 without
  targets. The 2,050 matches cover 98.32% of measurable rows, 913
  forecast times, 899 local tracks and 34 dates. The 35 unmatched
  scores include all of 16 April 2019. Omitting one scored block at a
  time left a current advantage of 0.50 to 3.41%. The smallest was
  without 28 October 2019's block (122 files). Current depths won
  in nine of 22 blocks.
- The two arrays share no hydrophones. The opposite recorder supplied
  1,813 issues, 804 without targets, leaving 454 times, 459 local
  tracks and nine dates. Of the original measured cases 1,076 had no
  match. All matches come from the autumn 2019 overlap. Current gains
  were +6.73%, −3.31% and +41.25% in blocks starting 28 October,
  4 November and 11 November, with 786, 215 and **eight** scores.
  Removing 28 October's block left +0.50%. Three blocks give very
  coarse intervals even with many draws. This control cannot establish
  transfer. On the 996 cases common to both comparisons P saved
  4.52% against the same recorder and 5.22% against the other.
- Examples on 384 use file stamps in UTC and zero-based minutes.
  On 10 April 2019 at 17:06:18, minute 5, track 3 went to an estimated
  998 m. Current depths gave 674 m against 549 m from the earlier
  file. On 3 October at 18:06:18, minute 6, track 5's estimate was
  940 m. Current depths gave 564 m against 674 m from the earlier file.

## Secondary checks

The table gives P's percentage saving against each substitute. Negative
means the earlier predictor won. Each row rematches or subsets as specified
in the [plan](plan.md). The windows select different files and animals.

| Change | Same scores | Same gain | Cross scores | Cross gain |
| --- | ---: | ---: | ---: | ---: |
| Focal BLE2018-384 | 833 | 5.44% | 502 | 11.74% |
| Focal BLE2019-705 | 1,217 | −0.38% | 507 | −2.99% |
| B at least 20 dB over background | 1,235 | −0.32% | 602 | 2.32% |
| Start age 10–30 min | 2,008 | 2.99% | 993 | 5.30% |
| Over 30 through 60 min | 1,970 | 6.03% | 979 | 6.47% |
| Over one through three hours | 1,927 | 14.49% | 976 | 14.35% |
| Gap from end 10–60 min | 2,050 | 2.62% | 1,002 | 7.56% |
| Exclude 384 files touching minute 52 | 1,650 | 3.41% | 735 | 3.05% |
| 705 offset to 867 m | 2,050 | 2.60% | 1,009 | 5.08% |
| 705 offset to 900 m | 2,050 | 3.10% | 1,009 | 6.91% |

**Timing matters.** Same-recorder file starts were 1,198–3,600 seconds
apart and all donors ended at least 661 seconds before the focal start.
Cross starts were 869–3,269 seconds apart, with end gaps as short as
330 seconds. Requiring a full ten-minute gap gave cross RMSE 174.31 m
against P's 167.60 m, retaining 75.35%. Its current advantage was
7.5565% (additional interval calculated after scoring, 1.0428 to
45.6754%, still only three blocks). Removing the [51 s correction](../whale-minutes/two.txt)
for 384 left the main cross scores unchanged.

**Instrument limits.** We used [T-2986's verticals](../../tools/whale-minutes.md)
including 384's changing lean, and the original 868 m setting. As the
[fault log](../../tools/known-faults.csv) explains, 867 m was reported
near 705 and 900 m for 705. The offset checks shift its target and
predictor depths together where applicable. Echoes cannot be refitted
from these summaries. The minute-52 exclusion removes entire affected
time windows whether or not the hum occurred. The arrays can hear the
same animals and share acoustic conditions. Faint or slow tracks may
be lost. The analysis conditions on measurable depths in selected
hours, and whole-day labels and track assignment may use later sound.

**Separate slope experiment.** On 1,108 development rows in 137 files,
freeing only the earlier-depth slope about the original training mean
gave +0.56453169. On the 2,050 later matches this gave 143.99 m RMSE
and 35.45% saving against H. P's saving against that fit was −18.16%.
Only the earlier model received this extra calibration. This comparison
cannot rank the information in the two features under equal tuning.

## Interpretation and replay

Much of the gain survives across recordings and the advantage of fresh
depths grows against older files. This fits a slowly changing feeding
layer, [shared hour](../../discoveries/shared-hour.md) and
[T-4486](../../theories/current/depth-companion-hour.md). No prey was
measured. Repeated animals, stable geometry and detection bias remain
possible. The test does not isolate what current depths add when both
features are fitted together or demonstrate a response to clicks.
A next test would compare earlier alone with earlier plus current at
equal tuning on fresh encounters, using synchronized pressure tags for
B's depth and tracks available at each cutoff.

Both programs were written by the same agent. [Analysis](analyze.py)
uses the pinned parent nominations and ridge fit, then searches sorted
file times. [Recount](recount.py) rebuilds from individual track
histories, uses chord distance for the angle screen, solves raw
variance-penalized equations and searches donors directly. Both check
the frozen plan and 16 input hashes. The issue digest includes all
training and evaluation nominations, peers, targets and H/P predictions
to six decimals. Match digests include all issued focal files with a
donor. This is a calculation check on reused recordings.

From the root, Python 3.11+ standard library, no downloads or manual steps.

```sh
OMP_NUM_THREADS=1 nice -n 10 python3 -I -B experiments/lagged-depth-layer/analyze.py | cmp - experiments/lagged-depth-layer/summary.txt
OMP_NUM_THREADS=1 nice -n 10 python3 -I -B experiments/lagged-depth-layer/recount.py | cmp - experiments/lagged-depth-layer/summary.txt
```

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences with ADEON,
NOAA NCEI [2020](https://doi.org/10.25921/0ysj-0c90). Tables by
@lemonleks, tracking by @abarsegov, parent by @levdikpavel.
[SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
by Bruce Martin and Jennifer Miksis-Olds is day-table context only.
Original access and citation terms apply. No audio redistributed.
