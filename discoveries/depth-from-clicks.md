# T-4784 · How deep will the next minute be?

**When we can hear a hunting whale but hide its depth, the depths
estimated from other click trains help.** At Blake Escarpment the
root mean squared error for the next minute fell from **178 to 156 m**
over 2,085 forecasts. A different day on the same instrument gave
180 m. Earlier minutes of the same companions worked about as well
as the current one where we could compare them.

This tells us something about where to look for a whale. A common
feeding layer could explain it. There is no evidence here of a whale
changing course in response to a sound.

29 December 2026 · [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784) ·
Owner @levdikpavel. OpenAI Codex chose the question, wrote the
[plan](https://github.com/levdikpavel/whales2human/blob/c85338209c56176c5a7f2f1167b7bf495bbb99b8/experiments/depth-from-clicks/plan.md), fitted the rules, wrote a separate calculation
and prepared this report. Both programs come from the same agent.

## What was hidden?

In [T-2331](neighbour-forecast.md) @abarsegov found help from a
companion when we know nothing about the focal whale B, and little
extra when we already know its recent movement. What if we know
B's recent rhythm and loudness but have no estimate of its depth?
Can its own vertical direction replace the information in other
click trains?

We used @lemonleks' [minute tables](../tools/whale-minutes.md) with
tracking by @abarsegov. The four hydrophones on each bottom recorder
give direction. A direct click and its surface reflection together
can also give depth. Each minute we took the mean depth A of **all**
other qualifying tracks at least 15° from B, then predicted B's
published depth in the following minute. We hid B's depth even when
available. Direction is also used to choose companions in every model.

| Information at the end of the minute | Root mean squared error, m |
| --- | ---: |
| H · B's last two minutes of intervals, counts and levels, number of companions, time of day | 178.27 |
| P · H plus A | 155.77 |
| E · H plus B's two direct elevation angles | 155.98 |
| Q · E plus A | 136.98 |

The two predictions in the plan held on the later dates **for these
tables**. Each recording counts once, with equal weights inside it.

1. P saved **23.65%** of H's squared error (95% interval 18.53 to
   29.52%). The minimum was 5%. The fitted slope on A was +0.225.
   Omitting any one block left 21.59 to 25.47%. Replacing A by every
   eligible value on the same recorder at least seven dates away and
   averaging the losses raised P's root error to 180.31 m on all
   2,085 cases.
2. With B's elevation available, A saved **5,565** instead of **7,517 m²**.
   Relative to the same H error that is 17.51% instead of 23.65%, a
   fall of **6.14 points** (3.29 to 8.99). Relative to E's smaller
   error, the saving was still 22.87% (18.93 to 28.53%). Knowing
   elevation therefore reduces the absolute saving. The proportional
   gains against the two different baselines look very similar.

> **Follow-up, 31 December 2026, T-5200 ([#5200](https://github.com/DenisSergeevitch/whales2human/pull/5200)).** On 2,050 matched forecasts,
> [the previous recording](../experiments/lagged-depth-layer/results.md)
> kept 91.36% of the saving against H. Current depths saved 2.62%
> more against that substitute (95% interval −3.83 to +7.24%),
> below the follow-up's 5% hurdle. A separate recorder supplied
> earlier depths on 1,009 cases but only three blocks. The original
> comparison with H stands. Animals may recur across recordings.

## Where the forecast loses

**Use B's last depth first.** On the 1,898 cases with a current depth,
repeating it gave 43.03 m against Q's 131.63. With no current depth
but an older one in the file, repeating the last one gave 79.88 m
against Q's 155.14 on 144 cases (checked after scoring). Only 43
measured cases had no depth for B yet. The table below includes them.
The main comparison measures what happens when we withhold a feature.
It cannot establish how often the method would be useful at sea.

**The exact minute may matter little.** After scoring, we kept the
same recording, B and exact set of companion tracks, substituting
their mean depth at other eligible minutes at least two minutes away.
We kept B's predictors fixed and scored each substitute separately.

| Substitutes | Cases | Files | Blocks | H, m | P, m | Shifted P, m | Squared error saved by P vs shifted P, 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Earlier or later | 712 | 131 | 18 | 169.65 | 147.94 | 147.48 | −0.62% (−1.71 to +1.31) |
| Earlier only | 338 | 115 | 17 | 170.08 | 146.93 | 146.75 | −0.24% (−3.11 to +3.18) |

Only sustained or recurring groups can enter this comparison. The
first row even allows future information as a diagnostic. Both rows
fit the [shared hour](shared-hour.md) explanation. Compare also
[earlier whales in T-2331](https://github.com/DenisSergeevitch/whales2human/pull/4486).
The other-day test breaks the day's conditions along with the pairing.

**The two largest changes in squared error** use UTC file starts,
zero-based minute and local track numbers on BLE2018-384.

- Largest harm, 2019-04-10 17:06:18, minute 5, B 4, companions 0 and
  3. Their mean was 947 m. H gave 489 m and P 593 m for a target of
  280 m. The miss grew by 103 m.
- Largest help, 2019-11-02 13:46:18, minute 3, B 5, companions 2,
  4 and 6. Their mean was 94 m. H gave 526 m and P 431 m for a
  target of 42 m. Both were hundreds of metres off.

## Coverage and uncertainty

[The plan lists dates and screens](../experiments/depth-from-clicks/plan.md).
We chose the ridge penalty on earlier dates through 2018 and
[published the choice and code](https://github.com/levdikpavel/whales2human/blob/bd8c2e112235db46573de24fb77505e2bae8b182/experiments/depth-from-clicks/development.md) before evaluating
2019–2020. All these recordings had already contributed to related
work. This is exploratory reuse with a time split. It brings no new
encounters. We used one time horizon for the decision and kept every
view of a file date together. One recorder, BLE2018-384, spans the
split. Two recorders overlapped in autumn 2019.

| Stage | Through 2018 | 2019–2020 |
| --- | ---: | ---: |
| Files with minute rows | 833 | 1,497 |
| Excluded by fit or day | 5 | 101 |
| Eligible B histories | 5,928 | 7,635 |
| Without a qualifying companion | 3,894 | 4,052 |
| Issued | 2,034 | 3,583 |
| Without next depth | 919 | 1,498 |
| Scored | 1,115 | 2,085 |

The later forecasts cover 1,386 times, 1,519 local tracks, 470 files
and 43 file dates. Measured outcomes cover 933 times, 920 tracks,
334 files and 35 dates. Many rows share the same clicks. The intervals
draw **23 blocks** of consecutive issue dates with scores, 20,000
times with replacement, keeping all files and the fitted models fixed.
Animals may recur across blocks. Earlier dates supplied 139 scored
files in 13 scored blocks.

We lost 1,128 of 2,666 targets where A was shallower than 500 m and
370 of 917 otherwise. Unmeasured depths are unknown. Allowing each
missing depth anywhere from 0 to 1,500 m after scoring gives a range
of −41,122 to +29,413 m² saved over all 470 files. The sign for all
issues is undetermined. Only measured targets support the claim.

### Planned checks

| Subset | Cases | Files | Blocks | H, m | P, m | E, m | Q, m | Saving H to P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BLE2018-384 | 862 | 155 | 12 | 185.44 | 162.50 | 154.57 | 135.63 | 23.2% |
| BLE2019-705 | 1,223 | 179 | 14 | 171.82 | 149.69 | 157.18 | 138.14 | 24.1% |
| Days labelled sperm | 2,082 | 333 | 23 | 178.51 | 155.97 | 156.17 | 137.16 | 23.7% |
| B at least 20 dB over background | 1,250 | 277 | 22 | 169.74 | 150.71 | 145.84 | 129.08 | 21.2% |
| Without October and November 2019 | 897 | 137 | 17 | 162.89 | 140.35 | 148.92 | 129.05 | 25.8% |
| No current depth for B | 187 | 140 | 20 | 195.96 | 174.67 | 175.10 | 157.12 | 20.6% |
| No depth for B yet | 43 | 41 | 10 | 224.51 | 190.33 | 202.73 | 173.56 | 28.1% |
| B has current depth | 1,898 | 316 | 23 | 172.17 | 151.37 | 149.41 | 131.63 | 22.7% |
| Second minute ahead, same predictions | 1,343 | 235 | 23 | 177.93 | 153.75 | 158.45 | 138.09 | 25.3% |

The saving was 23.12% with equal rows, 26.25% with equal blocks.
The block starting 28 October 2019 supplies 124 of 334 files. Removing
the block starting 4 November gives the smallest remaining saving.
Four blocks lost, including **23 October 2019** with 21 scored cases.
Percentages can be large for a single file with little baseline error.

| Block starting UTC | Cases | Files | H, m | P, m | Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20190208 | 46 | 12 | 184.8 | 166.7 | 18.6% |
| 20190410 | 33 | 7 | 199.1 | 172.1 | 25.3% |
| 20190416 | 3 | 1 | 259.1 | 199.8 | 40.5% |
| 20190616 | 36 | 6 | 118.8 | 104.2 | 23.0% |
| 20190629 | 5 | 2 | 95.8 | 80.6 | 29.2% |
| 20190826 | 73 | 10 | 173.8 | 157.3 | 18.1% |
| 20191003 | 105 | 20 | 165.0 | 157.9 | 8.4% |
| 20191015 | 37 | 6 | 188.7 | 166.9 | 21.8% |
| 20191023 | 21 | 5 | 189.4 | 199.4 | -10.9% |
| 20191028 | 802 | 124 | 183.6 | 163.3 | 20.8% |
| 20191104 | 215 | 39 | 213.2 | 173.2 | 34.0% |
| 20191111 | 8 | 3 | 173.7 | 144.0 | 31.3% |
| 20200113 | 4 | 2 | 139.4 | 102.2 | 46.2% |
| 20200415 | 9 | 2 | 147.8 | 149.5 | -2.3% |
| 20200428 | 3 | 1 | 24.7 | 33.3 | -82.1% |
| 20200601 | 1 | 1 | 346.6 | 264.4 | 41.8% |
| 20200607 | 207 | 28 | 160.4 | 127.8 | 36.5% |
| 20200615 | 41 | 8 | 108.2 | 87.1 | 35.2% |
| 20200621 | 12 | 3 | 95.7 | 78.2 | 33.2% |
| 20200625 | 160 | 18 | 167.9 | 149.6 | 20.6% |
| 20200703 | 72 | 10 | 148.2 | 144.4 | 5.0% |
| 20200706 | 186 | 24 | 170.7 | 144.6 | 28.3% |
| 20201024 | 6 | 2 | 43.8 | 56.1 | -63.9% |

## How far does it travel?

The forecast uses minute rows through the cutoff for its predictors. Deleting later rows or planting a different next
minute changed no nomination or feature. But the day label, array fit,
track screens and click assignments can depend on later sound.
[Whole-day labels](../experiments/day-at-start/README.md) and
[track construction](../tools/whale-minutes.md) limit this to a
retrospective table comparison. Two directions may mix, swap or share
an echo. Species, identity, arrival at B and even the depth estimates
are uncertain. B and its companions share the same instrument and
geometry. The [listener guide](../theories/current/listener-summary.md)
and [map](../theories/current/listener-map.md) ask a harder question
about movement after a cue.

The [second calculation](../experiments/depth-from-clicks/check.py)
rebuilt the nominations by distances between unit vectors and solved
the raw weighted equations with a variance penalty on each slope.
All 3,583 sets of IDs and targets agreed, all four predictions within
0.000001 m, including cases with no target. Direct enumeration of
other-day substitutions gave the same loss. In [checks added after
scoring](../experiments/depth-from-clicks/checks.md) the two other
penalties .01 and .1 gave savings of 33.66% and 33.05%. We kept
the selected penalty of 1. [Replay instructions](../experiments/README.md#t-4784-depth-from-clicks).

**Next test.** On fresh encounters with synchronized pressure tags,
identify B independently, assign clicks using only the sound up to
each cutoff and score the same frozen forecasts against B's tagged
depth, including times when its echo is missing. Require the same
5% saving and block checks before claiming transfer. A nonpositive
saving would end that claim. Distinguishing a response would also
require beating the same companions' earlier depths with B's own
movement known.

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
· University of New Hampshire and JASCO Applied Sciences with ADEON,
NOAA NCEI [2020](https://doi.org/10.25921/0ysj-0c90).
[SADEONP](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
· Bruce Martin and Jennifer Miksis-Olds, day table context. We used
the track-based label only. [Input hashes](../experiments/depth-from-clicks/inputs.sha256).
No audio or new source data distributed.
