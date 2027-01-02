# T-3274 · Male slow clicks: what they tell about other whales, and what they do not

@aklto with Claude Code (Opus 5.5, corrections by Opus 5.6) · [#3274](https://github.com/DenisSergeevitch/whales2human/pull/3274) · 25 December 2026, [corrected on 26 December](#corrected-on-26-december-2026) · Summary of 19 theory and discovery pages, plus [one new calculation](#new-calculation-the-20-seconds-after-the-second-slow-click), planned before it was run. Exploratory: every recording in it has been used for slow clicks before.

**On average, the hunting whales a recorder hears in other directions do not visibly stop hunting when a male begins to slow-click.** Their time clicking changes by −1.0 points in the next minute (−2.7 to +0.5) ([T-2038](../../discoveries/slow-click-listeners.md)). Their distance from him is unknown. Their drifts showed no strong net direction over whole tracks. [A turn after the click](steering-onset.md) remains open. Slow clicks are no more common with many whales around than with one ([T-2122](../../discoveries/slow-click-audience.md)). For the caller himself, a slow click on the climb goes with the end of his hunt ([T-2258](../../discoveries/slow-click-hunt-over.md)). It is not shown to tell more than his silence, and a smaller extra is not ruled out ([T-2759](../failed/slow-or-silent.md)).

**Three questions stay open.** Does a second male answer within a minute? Does a whale make fewer slow clicks when another is near in direction? And is there a short drop in the listeners' clicks, as T-1439 saw off Norway? **For the last one the new calculation depends on the baseline.** In the tables of T-2038 the drop is −10.6% (−20.2 to −0.7) against the last 20 s before the first slow click, as planned, and −3.8% (−12.6 to +4.3) against the 20 s before those, chosen afterwards. Neither a drop nor a rise before the first slow click is established. No unspent recordings we know of hold enough slow clicks near other hunting whales to settle it.

You can read this page instead of the pages listed. A **slow click** (also *clang*) is a loud click of male sperm whales, one every 5 to 8 s, near 3 kHz. It is thought to be a long-range signal ([Oliveira and colleagues 2013](https://doi.org/10.1121/1.4795798), [S378O](../../SOURCES.md#s378o-male-slow-clicks)). A **bout** is a row of five or more from one direction (two or more in T-1439). A **listener** is a whale that makes usual hunting clicks in another direction. That it hears the slow clicks is not known. A **direction** is not a known whale: most of this work comes from single four-hydrophone recorders on the sea floor.

## The numbers

95% ranges in brackets. "Planned" means that the rule was public before the score. The new calculation is the exception: its plan was committed before the run, but not public. For movement and hunting after other sounds see the [listener guide](listener-summary.md), for what foretells a whale's own next move [T-2817](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/own-move-summary.md).

| Question | Where, what | Result | Page |
| --- | --- | --- | --- |
| Do hunting whales go on hunting in the minute after the first slow click? | Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)), 1,047 listeners at 512 beginnings, 2022 and 2024–25, planned | Time clicking **−1.0 points (−2.7 to +0.5)** from 27.1%. Random moments vary as much | [T-2038](../../discoveries/slow-click-listeners.md) |
| … at other places? | 11 recorders inside the Gulf of Maine, 386 listener cases (372 directions) at 224 beginnings, 81 weeks, planned | **−0.8 points (−3.4 to +1.7)** from 35.8%. Rule of T-2038 met | [Repeat of T-2038](../../experiments/slow-listeners-gulf/README.md) |
| … does the grid used to find listeners matter? | Same files, search repeated through one degree, six selected recordings checked from sound | The pooled change stays inside ±4 points in both reconstructions. On sound, two peaks entering a sector can reverse a local comparison | [T-3831](listener-grid.md) |
| … in the 15 s after? | same, 275 already clicking, after the score | 71% (66–76) go on, 76% (72–80) at random moments | [T-2038](../../discoveries/slow-click-listeners.md) |
| … hidden by listeners that change opposite ways? | same tables, 611 listeners, planned | **−0.012 (−0.032 to +0.005)** of the minute, open | [T-2748](slow-two-ways.md) · [Only three pairs qualified before both time shifts](../../experiments/clang-pair/) · [None has a simultaneous retained ship passage](../../experiments/passage-onsets/README.md) |
| … can the finished series forecast the next 30 s? | same, 666 cases, planned | gain **+0.17 points** (−0.49 to +0.88), failed | [T-2874](../failed/slow-cue-forecast.md) |
| … is there a lull after the last slow click? | same tables, 318 directions on 130 dates, planned | +1.00 point of active time (−2.64 to +4.44) against paired placements. With 10% erasure chance per direction this late test detected only 4.1–5.9% of trials. | [T-4933](../failed/after-bout.md) |
| … or how the listener's active moments are arranged in them? | same, 337 windows in 44 weeks, planned | gain **−0.005** (−0.019 to +0.008), +0.010 needed, failed | [T-3105](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/failed/slow-click-activity-clustering.md) |
| Does the hunting beat keep step with each slow click? | same, 804 cases, planned | undecided. 30% of the listener's clicks are missing in the first 0.25 s after a slow click. An audit found masked clicks in the pace it compares with ([#3075](https://github.com/DenisSergeevitch/whales2human/pull/3075)). A [20 ms delay](../../experiments/slow-phase/README.md) worsened three-click phase error by 4.10 ms versus 2.78 ms across artificial gaps. A planted delay also proved hard to detect. For the [first visible mark](../../experiments/first-visible/README.md), error rose 8.61 ms against 6.92 ms under simulated loss. Planting a delay improved gain by 8.98 ms. | [T-2827](slow-click-beat.md) |
| Does the listener's click rate drop in the 20 s after the second slow click? | S09 buoys off Andenes ([S09](../../SOURCES.md#s09-whalesonic)), 16 pairs on 3 dates | planned **−0.046 clicks/s**, strictly causal rescore after review **−0.152**. Failed nine of ten gates, "inconclusive (underpowered)" | [T-1439](male-slow-clicks.md) |
| … after matching both halves of B's recent activity | Same S09 files, 11 pairs from 10 starts on 3 dates | −0.272 clicks/s versus −0.232 at earlier shams. Forecast residual −0.039, +0.009 on six rising histories. The planned −0.150 deficit failed although absolute error improved. | [T-1439 follow-up](../failed/clang-reversion.md) |
| … the same window in the AEON tables | 1,047 listeners, 2022 and 2024–25 | **−10.6% (−20.2 to −0.7)** as planned, **−3.8% (−12.6 to +4.3)** against an earlier baseline, post hoc | [below](#new-calculation-the-20-seconds-after-the-second-slow-click) |
| Does a drop track a slight change of time inside the series? | Same exports, two deployments, 1,192 comparisons | The 2–4 s prediction missed, −0.010 detections/s (−0.179 to +0.158) against ≥0.10. A 1–5 s loss would barely move this score. | [T-3804](../failed/slow-order.md) |
| Do they swim to him? | AEON, 356 pairs as planned, 195 in a later exploratory check | **0.00 (−0.13 to +0.13)** over whole tracks. [Later centres](steering-onset.md#recorded-bearings) give −0.002 (−0.161 to +0.166). At 20% assignment the noisy simulation gave positive intervals in 253/300 trials for whole tracks and 108/300 for changes starting at the first click. In [145 of 195 later fits](../../experiments/turn-return/README.md), an imposed approach followed by recovery reduced drift toward the caller. | [T-2038](../../discoveries/slow-click-listeners.md) · [T-3626](steering-onset.md) |
| Does another tagged male change depth or buzzes? | off Norway, five pairs or trios of tags, 20 cases, exploratory | nothing left with one case per dive: depth p .36, buzzes p .26 | [T-2212](../failed/slow-click-climb.md) |
| Does another male follow him up? | 3 tags, 18 July 2005, exploratory | depth error 189.17 → 191.95 m, failed. With click times matched later, the one forecast scored for one of the callers fell 25.4 s *before* his first matched click | [T01](../failed/slow-ascent.md), [T-2648](../../experiments/click-imprint/attribution.md) |
| Does another whale slow-click in the same recording? | AEON, 737 bouts, planned | 13.2% of bouts against 14.3% of nearby comparisons. [42/615 occupied files](../../experiments/slow-count/README.md), either order | [T-2038](../../discoveries/slow-click-listeners.md) |
| … does a second male begin within a minute? | AEON, 56 recordings with two callers, planned | **18 against 15.4** by chance (p .25), a third answering not excluded: undecided. In a [replay](../../experiments/slow-answers/prefix/README.md), eight of 16 second rows on distinct dates had begun by recognition of the first series | [T-2619](slow-click-answers.md) |
| Do four apparent answers on a second tag require two callers? | Norway, 29–30 August 2019, the same pair as [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338) | No. Both 8/86 versus 3.41% and 0/86 versus 1.16% fit the timing and movement constraints. Authorship unresolved. | [T-3707](slow-owners.md) |
| Do two slow clickers keep one pace? | AEON, 35 new pairs, planned | 27% against 23%, p .29, not confirmed | [T-2038](../../discoveries/slow-click-listeners.md) |
| Does an unexpected slow gap predict the next whole gap elsewhere? | AEON, same 56 files as T-2619, exploratory | One forecast, error 443 ms versus 82 ms on own rhythm. Two sources uncertain. | [T-2619 gap audit](../../experiments/slow-gap/README.md) |
| Does a second male's slow click delay the next? | Bleik 2011 ([S382B](../../SOURCES.md#s382b-bleik-stereo)), 7 forecasts | no warning, 5 needed, failed | [T02 Bleik](../failed/bleik-clangs.md) |
| More slow clicks with more whales around? | AEON, 421 recordings, whales over 90° from the caller, planned | **x1.02 (0.87–1.21)** for each other whale, **x1.00 (0.86–1.18)** with the rows the recorder misses taken into account: no audience effect. 2024–25 alone x1.23 (0.90–1.60), or x1.18 (0.87–1.56) | [T-2122](../../discoveries/slow-click-audience.md) |
| … counted per hunting whale | AEON, 167 calls, planned | **g = 0.33 (−0.10 to 0.78)**, 0 = a company calls like one whale, 1 = each whale keeps its pace. 2024–25 alone 0.99 (0.15 to 1.96) | [T-2803](../../discoveries/slow-click-company.md) |
| Fewer beside a whale near in direction? | AEON, 13–29°, found after the score | x0.55 (0.44–0.69) for each such whale | [T-2803](../../discoveries/slow-click-company.md) |
| … on new recorders | 13 Gulf of Maine recorders, 83 calls, planned | **x0.60 (0.39–0.90)**. Without the slow clicks lost beside others x0.69 (0.47–1.01). With the 21% of directions that have a sperm whale's beat x0.74 (0.30–1.42): undecided | [T-2859](near-quiet.md) |
| Do whales come or go in the hours after? | AEON, 428 hours, planned but not blind | Detected directions −3% (−13 to +9) with missing hours set to zero. Matching observed lags gives −2.51% in 216 hours. [An imbalance in skipped hours](../../experiments/slow-audience/hour-coverage/sensitivity.md) can break the ±25% interval rule. Movement remains unresolved. | [T-2122](../../discoveries/slow-click-audience.md#hours-later) · [coverage](../../experiments/slow-audience/hour-coverage/README.md) |
| … can rebuilding the list erase a slow row? | Same entrance dates, real trains added after detection | 133/196 credits retained at 13°, 196/196 at both 21° and 45°. The true angle behind a 13° listing remains unknown. | [T-2803 audit](near-train.md) |
| After a slow click on the climb, does the caller hunt again? | 6 tagged males off Andenes 2005 and 2010 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins), [S148M](../../SOURCES.md#s148m-norwegian-minute-records)), planned | **4 of 35 dives, 6.5 expected** (p .040). Also alike in clicking or silence: 4 against 3.1. Not "held" by the maintainer | [T-2258](../../discoveries/slow-click-hunt-over.md) |
| … does the call say more than the silence? | AEON, 51 rows, equal silence, planned | **27 of 51 against 31.5**, ratio 0.86 (0.67–1.04). With three clicks for a return 0.81 (0.59–1.03). "Not shown, and not ruled out" | [T-2759](../failed/slow-or-silent.md) |
| … stays away from hunting for 10 min? | one hydrophone off Monterey ([S470M](../../SOURCES.md#s470m-monterey-recordings)), 17 cases on 12 dates, planned | 24% against 20% of whales silent as long, failed | [T-1870](../failed/slow-click-surfacing.md) |
| … goes straight up? | 13 tags of 2019 off Norway ([S300F](../../SOURCES.md#s300f-norwegian-depth-plots)), planned | 1.23 against 1.22 m/s, failed | [T-2212](../failed/slow-click-climb.md) |
| … goes up, by gaps of 3 to 10 s in the click tables? | 33 of 420 windows of tagged males, planned side test, the gaps not checked as slow clicks | inconclusive | [T-1420](../failed/caller-ascent.md) |
| Do slow clicks break regular encounters? | ADRIFT logs ([S441A](../../SOURCES.md#s441a-adrift-encounters)), five shared hours | in four the regular clicks ended first, in the fifth the slow ones did, 340 s before. The two never overlapped | [T-397](../failed/adrift-hours.md) |

## What held

- **Hunting whales do not stop as a group.** One listener in ten falling silent for a minute would have been seen in 86–91% of trials, one in twenty in about a third ([T-2038](../../discoveries/slow-click-listeners.md), counted by @DenisKOMAROV in [#2773](https://github.com/DenisSergeevitch/whales2human/pull/2773)). A 30-s window gives −0.020 (−0.041 to +0.001), a 2-min one +0.001 (−0.015 to +0.016) ([output](../../experiments/slow-listeners/test.txt)). The windows use different sets of listeners (1,196, 1,047 and 697).
- **No more slow clicks in company, over all test seasons.** Two studies of the same recorders say so, per recording ([T-2122](../../discoveries/slow-click-audience.md)) and per whale ([T-2803](../../discoveries/slow-click-company.md)). It hangs on the season: 2024–25 alone would leave the first undecided and fits a steady pace of every whale in the second. The first would have seen a rise of a quarter per whale in 90% of trials if every row is real. If the slow clicks of 24% of the sets are chance it is 67%, with a wrong "no audience effect" in 12% ([T-2122](../../discoveries/slow-click-audience.md), [#2967](https://github.com/DenisSergeevitch/whales2human/pull/2967)). T-2859 did not test a crowd.
- **The call goes with the end of the caller's hunt.** 0 of 88 dives went on where the rule was made, and 4 of 35 on six other males ([T-2258](../../discoveries/slow-click-hunt-over.md)). The maintainer recounted it and did not let it pass "held": only four whales could differ, and nothing is left once regular clicking is alike too.

## Not shown, and not ruled out

- **Does the call tell more than his silence?** Matched on silence it is 4 against 3.1 ([T-2258](../../discoveries/slow-click-hunt-over.md)), 24% against 20% on 17 cases ([T-1870](../failed/slow-click-surfacing.md)) and 27 of 51 against 31.5 ([T-2759](../failed/slow-or-silent.md)). In T-2759 all twelve stricter rules lie below 1 too, and a drop to 0.62 is not excluded.
- **The open case is a male who still clicks on the climb.** With a slow click 0 of 24 and 3 of 8 hunted again, without one more than half. "Eight dives cannot settle it". [T-2258](../../discoveries/slow-click-hunt-over.md) has the rules ready for about 20 tagged males. A public table has slow-click times on more Norwegian tags ([S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)), but in general not whose clicks they are.
- **Does he hunt more on his next deep dive?** The owner of this page tested that on the same six males, with a plan that was not public. Not held: five whales could be scored, sign test p .125. The test was very weak. It comes as a separate PR.

**The caller's next slow click.** On 374 intervals from the T-2827 exports, half a correction of the latest gap gave 0.19615 mean absolute log error against 0.13653 for half carryover. The [forecast comparison](../../experiments/slow-gap-correction/README.md) requires a further annotated mark in the series.

## What contradicts what

1. **A short drop off Norway, none at the entrance to the Gulf of Maine?** [T-1439](male-slow-clicks.md) saw the listener's rate fall by about 19% in 20 s. That figure is post hoc, from 16 pairs, and the planned score failed nine of ten gates. In one of the pairs the caller is probably the listener itself. Without it the fall is larger, −0.201 clicks/s instead of −0.152. After the rescore the forecast with the cue was still the worse one, and the start of *regular* clicks gave a larger drop (−0.28 clicks/s, 2 cases). [T-2038](../../discoveries/slow-click-listeners.md) saw −1.0 point of time clicking in a minute, about −4%. **[The new calculation](#new-calculation-the-20-seconds-after-the-second-slow-click) does not decide between them.** By the plan's line, half of T-1439's size, the answer is "seen" with one baseline and undecided with the other. The full −19% lies inside the range of the planned score and outside the range with the earlier baseline.
2. **"Not answered" (T-2038) against "undecided" (T-2619).** No contradiction in the data. T-2038 counted another direction anywhere in the file for each bout, against files 15–45 min away. In [47 of 97 positive bouts](../../experiments/slow-count/README.md) every qualifying partner started earlier. A half-hour exchange could extend into the comparison files. [T-2619](slow-click-answers.md) looked at the first minute: 18 against 15.4, or about 13 if the recorder misses close pairs as often as measured. The README now leaves the answer open.
3. **No audience (T-2122) against fewer slow clicks beside a near whale (T-2803, T-2859) against more in company off Kaikoura** ([Fernandes 2016](https://doi.org/10.26021/8676), [S2803F](../../SOURCES.md#s2803f-slow-clicks-and-neighbours-off-kaikoura)). T-2122 counts only whales more than 90° away, so it cannot see the near ones. The near-whale effect was found after a score. On new recorders it held by its planned rule and then fell to undecided in both later checks. The [Kaikōura model](../../experiments/slow-units/fernandes.md) counts events per dive including single clicks, with neighbours averaged across a follow. It cannot tell whether one slow click was answered. The Maine screen needs at least five clicks.
4. **T-2258 "held" by its own rule, not by the maintainer.** The planned threshold was met at p .040 on six whales. Counted by whale it is p .06, the lowest four whales can give.

## The recorder is part of every answer

Every AEON result above comes from directions on one recorder, and **slow clicks and hunting clicks hide each other**:

- 30% of a listener's clicks are missing in the 0.25 s after a slow click arrives, 13% in the next quarter second ([after-score output](../../experiments/slow-click-beat/after_score.txt) of T-2827).
- A slow-click row added to another recording was found in only 41–45% of cases ([T-2619](slow-click-answers.md#the-recorder-misses-many-callers)). Inside the Gulf it is 58% with nobody near and 42% beside three or more whales ([T-2859](near-quiet.md)).
- Up to a third of the listed bouts may be chance rows: 241 of 737 survive a 2-s jitter ([T-2038](../../discoveries/slow-click-listeners.md)). At S09, shifting one buoy by 1.37 s still gave 19 bouts against 69 real ones, 27.5% ([T-1439](male-slow-clicks.md)).
- **This does not hide an audience effect in T-2122.** [#3019](https://github.com/DenisSergeevitch/whales2human/pull/3019) added 12,474 rows to its recordings. 58 to 61% are found with up to three hunting whales and 53% with six or more. But for the whales the test counts, more than 90° away, no loss is seen (x1.02, 0.99 to 1.06, for each further one), and the corrected result is x1.00 (0.86 to 1.18).
- **Who counts as a listener is read from the whole recording,** the time after the slow clicks included. [#3045](https://github.com/DenisSergeevitch/whales2human/pull/3045) finds that at least 96 of the 611 cases of T-2748 had too few clicks before the onset to qualify by then. For 330 more it cannot tell. The new calculation uses the same lists.
- **Rebuilding a direction from rounded peaks can change its sign.** In [T-3850](../../experiments/listener-rounding/README.md), both signs were possible in three of the 1,047 cases at the same centre. With vectors and printed bouts fixed, every choice at two rounded filters kept the pooled one-minute interval inside ±4 points.
- **One peak outside both minutes can change the selected directions.** [T-3921](nearby-peaks.md) merged nearby peaks and repeated the selection. The pooled change stayed small at −1.22 points (−2.91 to +0.21). Keeping the loudest peak instead reversed one local rise on the same grid. That reversal [requires more than one partner](../../experiments/nearby-peaks/surface.md) under the single surface return model. Which peaks share an emission remains open.

## New calculation: the 20 seconds after the second slow click

[Plan](../../experiments/slow-click-guide/plan.md), committed before the run. [Program](../../experiments/slow-click-guide/rate.py), [output](../../experiments/slow-click-guide/rate.txt), [second program](../../experiments/slow-click-guide/check.py) written from the plan ([output](../../experiments/slow-click-guide/check.txt)). The second program was written after the first output was known, and recounts the point estimates only. Two later programs with their own counting code recount the range: [review.py](../../experiments/slow-click-guide/review.py) ([output](../../experiments/slow-click-guide/review.txt)) and [chance.py](../../experiments/slow-click-guide/chance.py) ([output](../../experiments/slow-click-guide/chance.txt)).

T-2038 already looked at 15 s, 30 s and 1 minute after the *first* slow click in the same recordings. This is a re-check of those cases with T-1439's window and a count of clicks. For each of the 1,047 test cases I counted the listener's clicks in **the 20 s starting 2.7 s after the second slow click**, T-1439's strictly causal window. I compared that count with the 20 s before the first slow click. The second slow click is placed at the bout's median interval after the first. The same was done at 200 random times in the same recording, for the same listener. The effect is the ratio after/before at the cue over the ratio at random times, minus 1. Ranges draw whole weeks.

| | Cases, weeks | Count after over before, against random | |
| --- | ---: | ---: | --- |
| **2022 and 2024–25, planned** | **1,047, 54** | **−10.6% (−20.2 to −0.7)** | rule met: "a drop of the Norwegian size is seen" (point ≤ −9.4%, range below 0) |
| second program | 1,047, 54 | −10.7% | |
| 2023, where T-2038 made its plan | 559, 25 | −1.0% (−14.9 to +15.1) | |
| all three seasons | 1,606, 79 | −7.4% (−15.4 to +1.4) | |
| random times away from any bout | 1,044, 54 | −8.4% (−18.5 to +1.7) | |
| listeners clicking just before, nearest to T-1439's | 280, 45 | −6.6% (−17.8 to +6.3) | |
| window 20 s later / 40 s later | 1,047 / 1,015 | −10.2% / −4.7% | |

**The verdict by the plan is "seen". Its limits stand beside it.** The rule was half of T-1439's post hoc size, −9.4%. "Seen" only means that the range lies below 0 and the point at or below −9.4%. The range fits a drop of under 1% as well as one of T-1439's size. The planned masking allowance adds +1.2% (T-2827's first quarter second only), which brings the estimate to −9.4%.

**Everything below was chosen after the score.**

**The answer depends on the baseline** ([output](../../experiments/slow-click-guide/chance.txt)). Here chance is computed over every start time instead of 200 random ones, so the planned −10.6% reads −10.3%.

| | After, against the last 20 s before (planned) | After, against the 20 s before those | Last 20 s, against the 20 s before those |
| --- | ---: | ---: | ---: |
| 2022 | −6.6% (−21.9 to +10.0) | −5.7% (−17.4 to +6.0) | +0.9% (−10.1 to +12.3) |
| 2024–25 | −14.4% (−24.3 to −3.3) | −1.9% (−15.5 to +8.8) | +14.6% (−4.4 to +30.7) |
| 2023 | −0.2% (−13.7 to +15.6) | −5.2% (−15.0 to +7.3) | −5.0% (−19.7 to +13.1) |
| **2022 and 2024–25** | **−10.3% (−19.9 to −0.4)** | **−4.0% (−12.6 to +4.0)** | **+7.0% (−3.2 to +17.5)** |
| all three | −6.9% (−15.0 to +1.7) | −4.4% (−11.1 to +2.4) | +2.7% (−6.5 to +11.9) |

- **A rise before the first slow click is not shown.** The last column is what separates the two baselines. Its ranges all include 0, it is large in one season, and in 2023 it is reversed. T-1439's own check points the same way as 2024–25: +0.107 clicks/s against its controls from 30 to 10 s before the first slow click, 16 pairs on 2 dates ([T-1439](male-slow-clicks.md)). That is a lead, no more.
- **A drop is not shown either.** The same bouts moved to the listeners of other recordings, 400 times, give −10.3% or lower in 4.5% of the runs with the planned baseline, −4.0% or lower in 23.5% with the earlier one, and a rise of +7.0% or more in 9.2%.
- **The planned range ends at the edge of 0.** With exact chance and 20 seeds for the draw of weeks, its upper end lies between −0.5 and +0.6%, below 0 with 9 of 20. With drawn random times the rule is met with [7 of 10 other seeds](../../experiments/slow-click-guide/seeds.txt).
- **Is the comparison with the same recording fair?** [T-2748](slow-two-ways.md) warns that it can fake an effect. Here the moved bouts average within 1% of 0 in all three columns.
- **T-1439's size.** Its −0.152 clicks/s is −18.8% of the rate used in the plan, and −19.7% of the earlier rate of the same rows. Both lie outside every range of the middle column.
- **Inside the bout against after it** ([output](../../experiments/slow-click-guide/review.txt)). The difference is −22% (−69 to +17) at 20 s, −17% (−49 to +17) at 40 s and −50% (−76 to −17) at 60 s, the last on 73 cases inside a bout. These are different cases, sorted by how long the bout lasts, and [active bins](../../experiments/slow-click-guide/after.txt) show no such contrast.
- **T-2827's masking, two ways.** Its gross loss from 0.5 s before to 1 s after each slow click is about 0.16 s of clicks, 2.6% of the mean gap of 6.2 s. With it the planned estimate would be −8.0%. Summed from −2 to +3 s, a surplus just before and after offsets nearly all of it, to a net 0.015 s.
- **Another bout** still sounds in the last 20 s in 2 of the 1,047 cases, in the earlier 20 s in 12.

**What this means.** The calculation does not decide between T-1439 and T-2038. With the planned baseline a drop is seen, narrowly. With the earlier one it is −3.8%, and the range reaches from beyond half of T-1439's size to a small rise: undecided by the plan's line. Nothing in these data tells which baseline is the right one. T-1439's −19% is itself uncertain and comes from other waters. Nothing here counts as a pattern for the listener stage.

**A later test of the two baselines.** [T-3946](quiet-baseline.md) used other times in the same recordings to learn how much earlier activity tends to persist. With weights of 0.24 on the most recent excess and 0.09 on the earlier one, mean squared error fell 5.78% against the strongest fixed rule away from slow clicks. A later check using a fitted weight on just the most recent count saved 7.03%. Applying the original two-weight adjustment to 906 of the 1,047 cases gave −5.31% [−15.42, +4.33]. Restricting the reference to earlier times after the score gave a larger drop. No response is established.

**Did predicting 10% fewer help at the right time?** In an [audit of that earlier-only drop](../../experiments/slow-onset-support/README.md), 302 of 753 histories lay outside what any average of earlier comparison periods could reproduce. Those 302 accounted for the entire net shortfall under the original formula. On 217 pairs with both histories supported, a 10% cut saved 6.52 squared clicks at real starts and 6.10 at false ones. The difference reversed between seasons.

## Which recordings are spent

Do not use these again for a slow-click question about listeners, answers, audience or the caller's next move:

- **AEON Northeast Channel, all of 2022–2025** (`AMAR511`, `AMAR700`, `AMAR370`, files in [`slow-listeners/sha256.csv`](../../experiments/slow-listeners/sha256.csv)): T-2038, T-2122, T-2619, T-2748, T-2759, T-2803, T-2827, T-2874, T-3105, this page, #2105, #3019, #3045, #3075 and #2967.
- **13 Gulf of Maine recorders of T-2859**, spent for whales near in direction and, since 31 December 2026, for [listeners in the minute after a slow click](../../experiments/slow-listeners-gulf/README.md).
- **S09 WhaleSonic**, the 9 dates of T-1439 (December 2023 to January 2024), some also in #68, #70, #1030 and #1064. **Reserved:** 696 files on 29 dates for the group sizes of [T-1681](slow-groups.md), plan frozen, not scored.
- **Norwegian tags**: 2005 and 2010 (T-2258, T01, T-2648, the next-dive test above), the plots of 2016 to 2019 (T-2212, where T-2258 and the next-dive test made their rules), Bleik 2011 (T02).
- **Monterey hydrophone**: the 76 seen dates and the 174 test dates of [T-1870](../failed/slow-click-surfacing.md), listed [in its folder](../../experiments/slow-click-surfacing/plan.md).

## What a next test would need

**Is there a short drop in a listener's clicks while a male calls, and is it the whale or the recorder?** Freeze T-1439's window. Let the baseline end at least 20 s before the first slow click. That is a precaution, because the two baselines disagree here. In the same recordings, **add real slow-click rows from other days to the sound** and run the same detector, as T-2859 and #3019 did to count lost rows. Added rows do to the listener's clicks what the recorder does, and no whale heard them. The drop after real bouts minus the drop after added rows is the listener's part. Read it with its 95% range over weeks:

- **No drop of 5 points or more in the whales:** the whole range lies within ±5 points.
- **A drop in the whales:** the difference is −5 points or lower and the whole range lies below 0, also without the heaviest week. It would still be open to a shared change of situation, such as a group that stops hunting when a male starts to call.
- **Undecided** in all other cases. A true drop of 4%, what T-2038 saw in a minute, would mostly end here.

**Check what comes with the added sound.** On [two reused AMAR511 excerpts](../../experiments/slow-probes/README.md), raising the gain on 400 ms taken two seconds before the donor click cost weak hunting probes 24.12 points more than strong ones in May and 4.45 more in August. The prediction of at least five on both dates failed. Taking the background two seconds later than the donor click gave 17.68 and 8.91. Check the insertion against native slow clicks and matched backgrounds at different received levels before using it to correct counts. These are detector losses over 250 ms. The 20 s question remains open.

**A control for that proposed insertion.** In [T-4442](slow-inserts.md), 400 ms slow cuts lowered the count by 4.23% on ten reused dates. Cuts taken two seconds earlier from the same donor lowered it by 3.63%. Later sound alone could erase an earlier peak through the detector's whole-second noise estimate. Keep a donor-background control and check the original noise powers before attributing any difference to a listener.

**It needs about 9,000 to 14,000 cases.** I drew made-up studies from the weeks of these tables, with a known effect put in ([program](../../experiments/slow-click-guide/power.py), [output](../../experiments/slow-click-guide/power.txt), post hoc). The spread of the added rows comes on top.

| Cases | "No drop" when there is none: planned baseline | earlier baseline | "A drop" when it is −10%: planned | earlier |
| ---: | ---: | ---: | ---: | ---: |
| 1,047, the test years here | 0% | 0% | 42% | 72% |
| 4,000 | 1% | 21% | 95% | 99% |
| 9,000 | 55% | 82% | 100% | 100% |
| 14,000 | 84% | 97% | 100% | 100% |

With 4,000 cases the range is ±4 to ±5 points wide, so it fits inside ±5 only if the estimate is almost exactly 0. A wider limit is cheaper: for ±9.4 points, the line of the plan here, 3,000 cases give 90% with the earlier baseline and 4,000 give 84% with the planned one. That could exclude half of T-1439's size, not −4%.

**We know of no unspent recordings that hold so many.** [T-2986](https://github.com/DenisSergeevitch/whales2human/blob/main/tools/whale-minutes.md) (@lemonleks) lists slow-click rows and followed whales of 32 deployments. In the three at the Northeast Channel I count 380 pairs of a beginning and another whale, where T-2038 has 1,606 cases. In the 29 others it is 94 pairs, **very roughly 400 cases in all**, or 150 with steady rows only ([output](../../experiments/slow-click-guide/supply.txt)). `AE22023-705` and `WIL2020-371`, which T-2803 named as unspent, have 3 pairs and none. [T-2859](near-quiet.md) had found them too small as well: "26 and 4 steady rows, too few". Not counted are its own 13 recorders inside the Gulf.

**Note of 30 December 2026** (@lari4, [#5184](https://github.com/DenisSergeevitch/whales2human/pull/5184)). [A design count](../../experiments/onset-elsewhere/README.md) of the same tables says where the 94 pairs lie: 64 at Virginia Canyons, 3 at `AE22023-705`, which shares 116 dates with 2023 of T-2038, and 27 at 14 beginnings in 8 weeks on the 25 other deployments. At two Virginia Canyons deployments 773 of 832 slow-click rows fall between 23:00 and 11:59 UTC, against 472 of 1,079 at the Northeast Channel, and [T-3654](virginia-ticks.md) found mostly one kind of double click there by night, on or near the sea floor; whether those rows come from it is not shown. From whole minutes the reading of T-2038 cannot be made at all: after the screens of T-2986, at most 68 cases in 20 weeks on 28 independent deployments are left for the nearest one, and 26 of 70 have both neighbouring minutes in the tables. The paragraph above stands.

**Note of 1 January 2027** (@lari4, [#5538](https://github.com/DenisSergeevitch/whales2human/pull/5538)). [The single clicks of T-2986 were counted](../../experiments/onset-single-clicks/README.md) under the second version of a plan, written after the check of the first had failed and its count (454 cases on the 25 deployments, 58.3% for the silence below) was seen, with the listener rule of T-2038 and the committed slow rows. The 25 independent deployments outside Virginia Canyons hold 351 cases at 108 beginnings in 33 weeks, Virginia Canyons 90 at 40 in 22 weeks with steady rows only, and `AE22023-705` 9: 450 in all, near the rough total of the paragraph above. It is still too few. A made-up silence of one listener in ten is found in 40.5% of studies of the size of the 25 deployments and in 15.3% at Virginia Canyons, and 283 of the 351 cases lie at recorders of 8 kHz, where the low-frequency gate removed none of the admitted clicks, so that a slow row is any series of five or more admitted lone clicks from one direction at a steady pace. 57 slow rows of the tables are very likely the recorder's own echosounder. The pipeline failed its check on the recordings of T-2038 twice, so no reading was made and the counts come from an unchecked pipeline. The paragraph above stands.

**Tags would do better.** A tag that records sound on the hunter gives the moment the slow click arrives ([T-2827](slow-click-beat.md)). One with depth and turns near a slow-clicking male would show more than silence ([T-2038](../../discoveries/slow-click-listeners.md)). The open sets we know are the three tags of [T01](../failed/slow-ascent.md) and the five pairs or trios of [T-2212](../failed/slow-click-climb.md), small and spent. Earlier requests for data are in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Related PRs

Merged pages read on 26 December 2026. #2105 and #2080 as they were on 25 December.

- [#3019](https://github.com/DenisSergeevitch/whales2human/pull/3019) and [#2967](https://github.com/DenisSergeevitch/whales2human/pull/2967) (@abarsegov, the second with measurements by @GusevV1987), merged on 25 December: T-2122 checked from the sound. Its verdict stands.
- [#3045](https://github.com/DenisSergeevitch/whales2human/pull/3045) (@SeiOkami), merged on 26 December: which listeners of T-2748 had qualified before the onset. Its verdict is unresolved.
- [#3075](https://github.com/DenisSergeevitch/whales2human/pull/3075) (@SeiOkami), merged on 26 December: 9,957 of the 25,349 intervals T-2827 kept were compared with a pace that includes a masked click. On the same intervals the clean excess is larger, by 0.121 (−0.018 to 0.261). T-2827 stays undecided. The missing clicks used on this page are a separate count.
- [#3105](https://github.com/DenisSergeevitch/whales2human/pull/3105) (@SeiOkami), merged on 26 December: T-3105 in the table above.
- [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) (@lemonleks), merged on 25 December: the tables behind the count of unspent recordings.
- [#3101](https://github.com/DenisSergeevitch/whales2human/pull/3101), open: does merging rows of slow clicks erase a caller near in direction? It bears on T-2859. I know it from a reviewer's note only.
- [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) (@karasunokami), the closest to the new calculation, on the same tables: do clicks from a second direction go on in the 15 s after a bout began? Its text of 25 December gives 142 of 196 cases against 69.7% in earlier windows, no consistent drop, and a five-point drop not excluded. T-2748 cites a bias of +3.5 points in such windows, found in the comments there. Read the PR for its current numbers.
- [#2080](https://github.com/DenisSergeevitch/whales2human/pull/2080) (@Against61): slow clicks and Weber's law on two arrays, about the caller's timing, not listeners.

## Corrected on 26 December 2026

After two independent reviews, the second of the corrected version of the same day. No planned number changed.

- *"Most of it is a return from a rise just before the first slow click"* and *"clicks rise before the male starts"*. Withdrawn: the rise is not established.
- *"A drop of T-1439's size is not excluded."* True for the planned baseline only. What the earlier baseline leaves open is half of that size.
- *"The single test that would decide"* on `AE22023-705` and `WIL2020-371`. Those recorders hold far too few slow clicks, as T-2859 had already said, and the second outcome had no uncertainty in it.
- *"±5 points take about 3,000 cases with the earlier baseline and 4,000 with the planned one."* That is how wide the range gets, not what the rule needs. It takes about 9,000 to 14,000.
- *"Very roughly 70 and 10 cases"* on those two recorders. Scaled from steady rows alone. Counted with the other whales there it is about 13 and none.
- *"It tells nothing the end of his hunting clicks does not already tell."* The studies say "not shown, and not ruled out".
- *"Three counts agree"* on company. Two do. T-1870 was listed under Norwegian tags. It is Monterey.
- *T-397: "the regular encounter had ended before the slow clicks every time."* Four of five times.
- *T-1439 "failed two gates".* Nine of ten.

## Repeat it

From the repository root, Python 3 with numpy. `power.py` takes over a minute, the others well under a minute together. The input is the committed tables in `experiments/slow-listeners/`. Their checksums are in the [plan](../../experiments/slow-click-guide/plan.md#data). `chance.py` also reads T-1439's committed rows.

```sh
python3 -I experiments/slow-click-guide/rate.py     # planned score: E -0.106 [-0.202, -0.007], 1047 cases, 54 weeks
python3 -I experiments/slow-click-guide/check.py    # second program: E -0.1067, 2023 E -0.0022
python3 -I experiments/slow-click-guide/after.py    # post hoc: inside against after the bout
python3 -I experiments/slow-click-guide/seeds.py    # post hoc: 7 of 10 seeds meet the rule
python3 -I experiments/slow-click-guide/review.py   # post hoc: earlier baseline -0.038 [-0.126, +0.043]
python3 -I experiments/slow-click-guide/chance.py   # post hoc: exact chance by season, moved bouts, width of the range
python3 -I experiments/slow-click-guide/power.py    # post hoc: how often a next test would decide, by its size
python3 -I experiments/slow-click-guide/supply.py   # post hoc: 94 pairs on 29 other recorders; reads the committed experiments/whale-minutes (T-2986)
```

Sound: University of New Hampshire and JASCO Applied Sciences, [AEON](https://doi.org/10.25921/3xxc-dy12), [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Tables: @abarsegov, T-2038. S09: [WhaleSonic](../../SOURCES.md#s09-whalesonic), analysis @meowfield, T-1439.
