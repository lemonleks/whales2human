# T-3135 · Does the second click locate starts of wearer motion?

25 December 2026 · @SeiOkami with OpenAI Codex · [#3135](https://github.com/DenisSergeevitch/whales2human/pull/3135) · Inconclusive exploratory forecast

On 136 covered windows the cue improved placement by 0.00145 bits per issue, below the planned 0.01. Most of the overall gain came from forecasting how many windows contained a movement onset. The placement gain reversed on the risk set scored with a half-second later sensor clock, and the paired pre-cue test had too few informative windows. Timing specificity remains unresolved on these recordings.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the cue improves placement by 0.0027 bits per issue, still below the planned 0.01. With the joined codas cut apart too it is 0.0107, above it. The gain is then positive on both shifted clocks (+0.0167 and +0.0047) and without any one group, and 4 of the 199 rotations reach it. One case makes this difference: sw106a gets one more window with a movement onset on 16 April 2014, and without that date the gain is 0.0027. The paired pre-cue test has the same 14 informative issues in one group as before, where 20 in three were asked. So the forecast stays inconclusive.

[First plan](https://github.com/SeiOkami/whales2human/blob/92744c51a59a9287f9238bc7838b30e4a180089e/experiments/recheck-second-click-motion-onset/plan.md) · [Replay](#replay)

## What the tag recorded

[T-2914](https://github.com/DenisSergeevitch/whales2human/pull/2914) predicted the next listed wearer start. We reconstructed its 287 issues on the same 13 spent Dominica views and predicted a sensor episode. At one second after the opening's first click, the cue model adds which side of the midpoint the second click occupied. Both models have the same two-gap span, asymmetry magnitude, prior movement and calling activity. A late middle click means the second gap shortens. We expected it to increase the chance of a first sustained acceleration episode in the following (1,10] seconds.

The outcome is a one-second sustained crossing of a threshold on trailing three-axis accelerometer variability. The threshold is the larger of 0.04 g and twice the median earlier variability. Both accelerometer and depth have to pass the frozen coverage checks. Of 287 issues, 75 were too close to the last retained issue, 39 intersected a period of tag movement and 37 already had high activity just before the decision. The remaining 136 yielded 27 target episodes, six early and 103 without a qualifying episode in the window. The shortening and lengthening counts were 21/91 and 6/45 for later episodes, with 5 and 1 early. There were no tied openings. Seven of the 27 target episodes occurred without a listed wearer start in the same window.

Among shortening issues prior to these gates, 47 failed spacing, 30 the tag-movement gate and 24 the recent-activity gate. Among lengthening issues, 28, 9 and 13 failed those gates. No issue was excluded for unavailable future sensor readings after those gates. T-2399 asked whether earlier or later coda **starts** preceded a change in turning, and T-3116 tested whether a candidate pair could be linked by the deadline. T-1891 tested the same opening sign against continuous acceleration-axis concentration. Here the response is a newly crossed sensor threshold and the baseline uses the wearer's recent acceleration level and ramp.

## Forecasts held out by whole groups

| Component | History and unsigned opening | Add the sign | Gain in bits per issue |
| --- | ---: | ---: | ---: |
| Number of windows with an onset | 0.50021 | 0.48729 | +0.01291 |
| Which windows, given that number | 0.14904 | 0.14759 | +0.00145 |
| Ordinary loss | 0.64925 | 0.63488 | +0.01436 |

Every issue enters the ordinary forecast, including early starts and windows without a qualifying onset. For placement the forecast conditions on each bout's actual count after scoring. It uses no later labels at issue time. Twenty-three issues belonging to three of nine scored groups were in blocks that varied in both sign and outcome. Those issues alone yielded mean placement losses of 0.44490 and 0.43955, averaging issues equally. The fitted sign coefficient was positive in nine groups and placement improved in two of the three mixed groups. Placement gains when dropping one group and refitting ran from +0.00040 to +0.00207. Merging known wearers reduced the number of scored groups to five, and placement gain to +0.00018. Removing 2 March 2015, which supplied 62 of 136 issues, left +0.00166.

| Date and tag | Windows | Later episodes | Early episodes |
| --- | ---: | ---: | ---: |
| 2014-04-16 · 106a | 3 | 0 | 0 |
| 2014-04-24 · 114b | 0 | 0 | 0 |
| 2014-04-29 · 119a | 6 | 2 | 2 |
| 2015-03-02 · 061b | 62 | 12 | 3 |
| 2015-03-19 · 078a | 0 | 0 | 0 |
| 2015-03-26 · 085a | 20 | 4 | 1 |
| 2015-03-31 · 090a | 14 | 2 | 0 |
| 2015-04-01 · 091b | 4 | 3 | 0 |
| 2015-04-07 · 097a | 8 | 0 | 0 |
| 2015-04-10 · 100b | 3 | 2 | 0 |
| 2016-04-12 · 103a | 11 | 1 | 0 |
| 2016-04-24 · 115b | 3 | 0 | 0 |
| 2016-05-13 · 134a | 2 | 1 | 0 |

The sign model worsened ordinary loss on 77 of 136 issues and improved 59. Its largest added error came from a lengthening opening on 26 March 2015. An episode followed and the sign lowered its forecast probability from 0.1970 to 0.1446, costing 0.4461 bits on the case. The largest saving came on 13 May 2016. For a shortening opening followed by an episode, the sign raised its probability from 0.2076 to 0.2454, saving 0.2409 bits. Case records stay private.

## Does the timing hold?

| Check | Scored issues | Placement gain |
| --- | ---: | ---: |
| Count early episodes as positives | 136 | +0.00189 |
| Sensor clock −0.5 s | 137 | +0.00280 |
| Sensor clock +0.5 s | 133 | −0.00109 |
| Nominal / −0.5 s on shared issues | 131 | +0.00260 / +0.00274 |
| Nominal / +0.5 s on shared issues | 127 | +0.00261 / +0.00077 |
| Nominal / 12 s lead on shared issues | 79 | −0.00009 / +0.00026 |

The full later-clock reversal includes a change in the risk set. The shared comparison still shrinks the gain. The shared lead test had 14 outcome-and-sign-mixed future issues in one group, below the required 20 in three. For the 199 within-bout rotations, 52 issues could move between signs, and 41 rotations reached or exceeded the observed gain. The 95th percentile was +0.00365. Across the 18 covered windows on tags for which the alternate-view clock was audited, 11 had no matching prefix and seven had a unique timing match with incompatible role credit. None corroborated a distinct tagged sender by the planned rule. Perturbing future sensor values and replacing future starts, including placing one exactly at the acoustic deadline, preserved predictors for one issued risk case on each of the 11 tags with scored windows.

The conditional score simulation passed 0, 10 and 36 of 100 draws with sign log-odds shifts 0, ln(1.5) and ln(2), and 0, 1 and 1 after dropping the largest group. The full simulations lacked mixed-case support in 37, 33 and 33 draws, versus 98, 99 and 97 without that group. No fits failed. These simulations address the chosen score on the observed design, with no model of the full timing test or other movement effects.

The nominal gain missed the planned threshold. Future work needs new paired encounters with verified direct arrivals, independent observation of motion starts, and enough within-bout contrasts for the lead control. The present evidence leaves sender identity, hearing, shared movement and smaller effects unresolved.

## Replay

Use Python with NumPy and SciPy and the original [S19A annotations](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant and [S06 v2 sensors](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al. DSWP collected the observations. Source terms, exact views, digest pins and overlap are in the [plan](../../experiments/recheck-second-click-motion-onset/plan.md). An optional second sensor directory can supply files missing from the first one. The programs read the pinned local Git objects, validate source hashes, and make no network calls.

```sh
python -I experiments/recheck-second-click-motion-onset/score.py RETAG.csv S06_DIR
python -I experiments/recheck-second-click-motion-onset/check.py RETAG.csv S06_DIR
```

The independent checker uses pairwise vector distances for variance, tests each candidate against all samples in its confirmation interval, and uses a separate count coefficient from sums of logits. It replays the overlap lock independently while sharing the source parser, archived parent scheduler, frozen coverage gates and fitted model specification. It checks all retained case IDs, the first confirmed onset and scores across the primary and three timing panels within 1e−9 bits. The scripts reproduce 136 primary issues, 27 later onsets, six early and placement gain +0.00145126.

Before any outcome calculation, the numerical cutoff check was amended to preserve native array memory order and compare continuous features within 1e−12. Categorical decisions remain exact. The plan's timing, outcomes and comparisons were unchanged.
