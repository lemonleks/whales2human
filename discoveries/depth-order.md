# T-2331 · How much of the depth forecast needs the right minute?

Clicks from one hunting whale help estimate another's depth one to three minutes later on these recordings. **Almost all the saving survives even the worst mismatch of minutes within each pair.** The companion's depth, estimated from its clicks, cut squared error by **21.28%** against the usual depth at the recorder. The worst order still saved **20.41%**. This fits whales sharing a hunting layer. Shared errors in the depth estimates could also contribute.

Knowing the target's own recent depth and vertical speed mattered much more. With that information, adding the companion cut root mean squared error from **47.36 to 47.10 m**. We cannot tell from these tracks whether one whale heard the other or changed depth because of it.

@ivan-magda with OpenAI Codex · [#5065](https://github.com/DenisSergeevitch/whales2human/pull/5065) · 29 December 2026 UTC · [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/04601a60c1a6287762a03fc25c4bcaef4dc86b75/experiments/depth-order/plan.md) · [All dates and results](../experiments/depth-order/scores.txt) · [Replay](#replay)

## What can timing explain?

This is an exploratory audit of [@abarsegov's corrected depth forecast](neighbour-forecast.md) on the same recordings. [T-4486](../theories/current/depth-companion-hour.md) compared the companion with a whale heard 20 to 90 minutes earlier. Here we keep the same companion in the same recording. The only change is which of its depth estimates goes with each forecast.

At the start of a minute take the companion's mean estimated depth over the two preceding minutes. Predict the target's mean depth in the second and third minutes ahead. One measured minute on each side suffices. A companion 100 m deeper than usual shifts the forecast about 48 m deeper. The coefficient comes from the middle season alone.

| Same 3,439 rows | Squared error saved against usual depth | Root mean squared error |
| --- | ---: | ---: |
| Usual depth from preceding recordings | 0% | 201.90 m |
| Companion, recorded order | 21.28% | 179.14 m |
| Companion, independent pairing of minutes within each track pair | 21.13% | 179.31 m |
| Companion, worst pairing | 20.41% | 180.13 m |
| Target's recent depth and vertical speed | 94.50% | 47.36 m |
| Target history plus companion | 94.56% | 47.10 m |

**How the worst pairing works.** Give the deepest predictions to the shallowest outcomes and continue in opposite orders. Swapping two forecasts that are in the same order as their outcomes increases total squared loss by twice the product of the two gaps, for equal weights. Repeating this gives the largest possible loss. With unequal weights we can split a row between several destinations, preserving the weight of each value on each side. Each ordered pair gets its own worst arrangement, even if two targets would require different orders for the same companion. This gives timing every opportunity to matter.

For the history model, hold the target part of the fitted forecast fixed and match the companion contribution to the remaining error. For independent pairing, average the loss over all pairs of minutes with their original weights. Both controls can use later observations. They bound or describe the contributions to a **retrospective score**. A new depth estimate outside that pair's measured distribution, a different pairing of whales or a different predictor could give a different result.

## How hard was it to break?

The planned test required a positive saving and more than half of it surviving the worst pairing, including at the lower uncertainty limits and after removing each block in turn. **It passed.** The margin over half was 9.77 percentage points (95% interval 2.72 to 18.53), at least 7.48 after each deletion. Original saving 7.25 to 38.27% and worst saving 6.41 to 37.69% across the central 95% of draws. The largest possible loss from rearrangement was 0.87 points (0.40 to 1.29).

| Challenge | Recorded | Worst | Worst minus half the recorded saving, points |
| --- | ---: | ---: | ---: |
| 2017–18 only | 23.06% | 22.12% | +10.59 |
| 2019–20 only | 19.20% | 18.42% | +8.82 |
| Every block equal | 33.97% | 33.43% | +16.45 |
| Variable pairs spanning at least five minutes | 38.05% | 34.62% | +15.60 |
| Stricter measurement and species screens | 30.87% | 30.15% | +14.72 |

* Of 1,093 ordered track pairs, 275 had a single comparison and 69 repeated an identical companion estimate. Together those immovable pairs carried 30.3% of the weight. The long comparison keeps 189 variable pairs with two disjoint five-minute windows, 1,354 rows in just eight blocks. Its margin interval was 0.29 to 24.17 points.
* The stricter calculation removed days flagged for other species, required complete windows, and checked both past minutes separately for range and angular separation. It refit on 391 rows and scored 1,096 rows on 14 dates. Its long comparison has only three blocks.
* After accounting for the target's movement, the companion saved **0.0615 points** of the original error, or **1.12% of the remaining error**. Independent pairing saved 0.0604 points, worst pairing 0.0447. The margin over half ranges from −0.0021 to +0.0305 points. The main verdict does not extend to this small increment.
* The recorded order beat the usual-depth forecast on 2,027 rows and lost on 1,412. On AMAR705, 15 June 2020 at 18:19:56 UTC, track 3 → 1, minute 2, it moved the estimate from 362 to 595 m toward an observed 847 m. On AMAR508, 11 September 2018 at 00:09:34, track 9 → 3, minute 4, it moved from 564 to 338 m when the target was at 852 m. Over the whole date, error fell 64.50% in the first example and rose 14.19% in the second.

## Can we just remember the first estimate?

**That costs accuracy.** After seeing the bound we [specified a further check](https://github.com/ivan-magda/whales2human/blob/5ea78656f2bd69c1ecef5bc52752a4afd50fc8cb/experiments/depth-order/hold-plan.md), prompted by [T-1789](../theories/current/depth-refresh.md) and [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784). Hold the first available companion estimate for that pair, even if the target lacked follow-up at that first decision. This changes the distribution by giving one early value all the weight. It can therefore cost more than any rearrangement.

* On all rows, 2,271 inputs changed. Holding the first value saved 17.03% against 21.28% for updating. The difference was 4.25 points (1.97 to 6.70).
* At least two minutes later the input windows no longer overlap. On these 1,533 rows the savings were 19.30% and 34.83%. **With the target's movement included**, updating gained only 0.0025 points (−0.0080 to +0.0195) over memory. Under the stricter screens it gained 0.0044 points (−0.0393 to +0.0359) on 435 rows.

This diagnostic cannot establish a response. The [hunting](../theories/current/together-summary.md) and [listener](../theories/current/listener-summary.md) guides explain why sharing a feeding area matters.

## What was measured

University of New Hampshire, JASCO Applied Sciences and the ADEON team collected the [2017–20 recordings archived by NOAA NCEI](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). We reused @abarsegov's [S2576 minute tables](../SOURCES.md#s2576-adeon-minute-tables), plus @lemonleks' day classifications via [T-3035](../experiments/which-animal/README.md), which use [Martin and Miksis-Olds' hourly lists](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata). See the [archive terms](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [day-label credits and terms](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata). No audio, source rows or new encounters are supplied here.

* Fit on 1,449 pair rows in 107 recordings in 2018–19. On the other two [seasons](../experiments/depth-order/dates.csv), 7,039 target minutes had some prior depth. Of these, 475 lacked a usual depth, 3,129 lacked a qualifying companion and 1,824 lacked follow-up. Missing data do not imply silence. This left 1,611 target minutes in 149 recordings on 30 dates. Each file weighs one, split equally across target minutes, then across companions. Of 3,439 resulting pair rows, 3,437 came from Blake Escarpment.
* Intervals resample 24 runs of consecutive scored dates 10,000 times. Deletions and intervals vary the scored blocks with the fitted model and preceding 30-day histories fixed. Animals may recur. These are sensitivity estimates conditional on observation. The [plan](../experiments/depth-order/plan.md) gives all thresholds, weights and clock conventions.
* Each track follows clicks from a direction at the recorder. A 15° gap does not verify two distinct sperm whales. The [depth calculation](../experiments/adeon/vertical.py) uses surface echoes and range smoothed over the whole track. Sensor tilt, echoes assigned to the wrong source, fading clicks and selection on later data remain possible. No independent pressure, reception or propagation check is available. To test following, use fresh paired pressure tags, verified sources, bounded sound arrival and a forecast based solely on measurements already made. Look for a change beyond the target's trajectory and the shared prey layer.

## Replay

From the repository root with Python 3.12 and NumPy 2.3.5, no downloads or manual labels. Both calculations check [input hashes](../experiments/depth-order/inputs.sha256).

```sh
python3 -I experiments/depth-order/score.py
python3 -I experiments/depth-order/check.py
python3 -I experiments/depth-order/test_order.py
```

Expect 3,439 rows, 21.2767 observed, 21.1291 independent, 20.4076 worst, margin 9.7692. Add `--errors PATH` to the first command with a new local file outside the repository to write every observed miss in metres. The [second implementation](../experiments/depth-order/check.py) independently rebuilt the rows, expanded weights into equal copies and sorted them. It agreed on all four main and stricter scores, including the history models. A separate calculation also checked the memory contrasts. Codex wrote both implementations in separate runs. The tests enumerate small assignments and check direction wrap and midnight grouping.

The initial run stopped while formatting root errors after computing the main bound. Repairing the missing weight total left the scores unchanged. The independent-pairing difference column and the memory diagnostic were added after scoring. No planned rule or cutoff changed.
