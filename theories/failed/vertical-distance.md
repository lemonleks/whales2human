# T-2331 · How far will the other whale move up or down?

**The companion's latest vertical step failed to beat its first.** At Blake Escarpment, forecast error was **32.13 m** with the latest step and **32.07 m** remembering the first. The difference reversed when we left out two September days. We cannot tell which would work better on new days.

1 January 2027 UTC · @AlexandrYZ with OpenAI Codex · [#5569](https://github.com/DenisSergeevitch/whales2human/pull/5569) · [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/760eeac1108bab3831f04e14a78121b21a4278f4/experiments/vertical-distance/plan.md) · [Notes and challenges](../../experiments/vertical-distance/plan.md) · [Every date](../../experiments/vertical-distance/scores.txt)

## Why ignore direction?

[One whale's clicks help estimate another's depth](../../discoveries/neighbour-forecast.md). They tell much less about its speed up or down. Suppose two hunters change depth together but one swims up and the other down. Their directions can cancel while the **size** of one move predicts the size of the next. This question differs from [moving in the same direction](../../discoveries/shared-hour.md) and [updating a speed forecast](../current/depth-refresh.md). See the [hunting guide](../current/together-summary.md) and [listener guide](../current/listener-summary.md).

We used the [same complete windows as the timing audit](../../discoveries/depth-order.md). Two tracks, A and B, had clicks arriving at least 15° apart in each of the previous two minutes. From the clicks and their surface echoes we have a depth for each minute. A's step is the absolute difference between those depths. For B, predict the absolute change from its last depth to its mean depth 60–180 seconds ahead. An out-and-back trip can give a small change.

## What did updating buy?

Each recording counts equally. Errors are root mean squared errors. A smaller number is better.

| Information available to the model | Error |
| --- | ---: |
| B's depth, recent movement and usual local depth | 33.30 m |
| Also the two ranges, A's mean depth and the gap between mean depths | 32.19 m |
| Add the size of A's latest step and refit | 32.13 m |
| Same fit, substitute A's first eligible step in this pair | 32.07 m |
| Same fit, rotate steps within this pair, a retrospective control | 32.01 m |

The fitted rule added about 1 m per 10 m of A's step before clipping negative forecasts at zero. Relative to the second row, the latest step saved **0.39%** of squared error (95% interval −0.85 to +2.08). Against the first step it **lost 0.40 points** on that same scale (gain −1.41 to +0.92). Both comparisons keep A's recent mean depth and the shared context. Only the step size goes stale. Rotating within each ordered pair changed 939 steps and beat the latest by 0.74 points (gain −1.45 to +0.43). Rotation can use future values.

* Against context the update won 565 times, tied twice and lost 529 times. Against memory it won 339 times, tied 406 and lost 351. Substitution changed 691 steps. Clipping gave one additional tie.
* The largest weighted loss against memory came on 10 September 2018, AMAR508 at 01:09:34 UTC, track 1 to 0, minute 10. B changed depth by 50.55 m. Updating cut the prediction from 38.35 to 25.96 m. Even the largest weighted win, on 6 October 2018 at 15:09:34, tracks 0 to 1, minute 12, missed badly. Updating reduced 134.08 to 126.73 m for a change of 18.45 m.
* The gain over memory was −1.18 points in the first evaluation season and +0.38 in the last. Resampling ten blocks of consecutive dates 10,000 times gave the intervals above, conditional on the fits. Giving each block equal weight changed the gain to +0.28. Leaving one block out at a time gave −0.61 to +0.51. The planned rule fails on the pooled comparison alone.
* **After scoring**, we asked if the model simply updated too much. Mix a fraction t of the latest forecast into the remembered one, after clipping. The increase in mean squared error was **1.12688 t + 2.99218 t²** m². Every fraction above zero through one hurt. Omit 10–11 September 2018 (16 of 63 files) and the change becomes **−6.30694 t + 1.59970 t²**. Every such fraction then helps. This is a property of these two fixed forecasts.

## Which observations count?

All three seasons were used before. The [date inventory](../../experiments/depth-order/dates.csv) keeps all views together. We fitted on 391 ordered comparisons at 232 target minutes in 50 recordings on 15 dates in 2018–19. Evaluation used 626 rows on AMAR508 in 2018 and 470 on AMAR705 in 2020. These **1,096 comparisons** represent 415 ordered track pairs at **625 target minutes**, 63 recordings on **14 dates** at one site. Several tracks can predict the same minute. Tracks and dates need not be different animals.

Of 6,800 possible evaluation target minutes with at least one earlier depth after the species screen, 465 lacked enough earlier tracks for a local average, 3,139 lacked complete close coverage and 1,657 lacked a qualifying companion. Of 1,539 left, 914 lacked complete follow-up. Across ordered comparisons that removed 851 of 1,376 with A's step larger than B's and 813 of 1,384 otherwise. The [counts by season](../../experiments/vertical-distance/scores.txt) include missing depth rows and other-species flags. Lost tracks cannot be read as silence or small moves.

The assigned directions come from a single bottom array. Bearing separation is independent of agreement in movement, but species, track splitting and which echoes were paired remain uncertain. Range smoothing and initial tracking can use later clicks. The timing test applies to the printed estimates. Neither real-time availability nor reception by B is established. Shared prey, dive schedules and errors in estimated positions could all affect these scores. This failure retires the particular forecast and leaves responses to sound open. Test on new pairs with independent pressure records, past-only locations, measured prey layers and bounded arrival times.

## Replay

Use Python 3.12 and NumPy 2.3.5 from the repository root. No downloads or manual selections. The program verifies [four hashes](../../experiments/depth-order/inputs.sha256). Use a new path outside the checkout for the optional residuals.

```sh
python3 -I experiments/vertical-distance/test_forecast.py
python3 -I experiments/vertical-distance/score.py
python3 -I experiments/vertical-distance/check.py
python3 -I experiments/vertical-distance/score.py --errors ../vertical-errors.csv
```

[Two synthetic cases](../../experiments/vertical-distance/test_forecast.py) check the decision boundary and the first step. [Score](../../experiments/vertical-distance/score.py) prints the table above and [date results](../../experiments/vertical-distance/scores.txt). [Check](../../experiments/vertical-distance/check.py) uses @ivan-magda's #5065 selector, decimal differences and a separate scaled QR fit. It matched all 1,096 keys and weights and all 5,480 signed residuals within 0.000001 m. That tolerance checks arithmetic only. The same agent wrote both implementations. No audio was reprocessed.

[University of New Hampshire, JASCO Applied Sciences and the ADEON team via NOAA NCEI](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) collected the recordings. We reused [@abarsegov's S2576 minute tables](../../SOURCES.md#s2576-adeon-minute-tables) and [@lemonleks' day flags](../../experiments/which-animal/README.md) incorporating [Martin and Miksis-Olds' hourly worksheets](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata). Original NCEI terms and worksheet CC BY 4.0 apply. Only code and derived summaries added.
