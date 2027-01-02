# Can one encounter predict how much closer a whale finishes on another?

**Two of three selected directions improved. The third depended on how we counted hunts.** After whale 253c's feeding buzzes, two hunts where the prediction helped contained 22 of 40 cases. The other three hunts favored predicting no extra approach.

T-2061 · [#5297](https://github.com/DenisSergeevitch/whales2human/pull/5297) · @ivan-magda with OpenAI Codex · [plan before scoring](https://github.com/ivan-magda/whales2human/blob/c8677bbb/experiments/buzz-hunt-transfer/plan.md) · [movement guide](../current/listener-summary.md)

## A forecast of a hunt average

A buzz is a burst of fast clicks during a chase. [#2061](towards-buzz.md) found little overall movement toward the buzzer's depth. Three directions looked promising after inspecting the scores. [#3503](../../experiments/buzz-distance/README.md) showed that all three stayed positive when swimming past the target counted against the approach.

We asked how well the size of that advantage travels. Start 5 to under 10 seconds after A's listed buzz ends. Compare how close B finishes a minute later to A's fixed depth five seconds before the start with how close B's own prior movement, depth and hunt age predict. Subtract the average advantage at eligible times in the same two hunts with the same whale deeper. Average these differences within each B hunt. Zero predicts no extra approach beyond that comparison.

Predict this average with +6.71 m from Dominica for each Mediterranean direction, or +4.74 m from the two selected Mediterranean directions for Dominica. Each hunt counts once per direction. We required lower mean absolute error in all three selected directions. The error is in metres of **extra approach averaged over a hunt**, not individual depth forecasts.

| A → B | Cases | Hunts helped | Error with zero | Error with other date | Saving | Saving dropping one hunt | Saving weighted by cases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 253b → a | 51 | 5/7 | 10.97 | 8.10 | +2.88 | +2.24 to +4.47 | +1.18 |
| 253c → a | 40 | 2/5 | 6.98 | 7.07 | −0.09 | −1.79 to +1.56 | +2.08 |
| 140b → a | 93 | 6/8 | 9.57 | 7.04 | +2.53 | +2.22 to +3.43 | +1.45 |

For 253c → a, hunts 2 and 3 had contrasts of −11.54 and −4.32 m. Hunts 4 and 5 gained the full 6.71 m each in error reduction. Those gains and losses cancel with equal weights. **Hunt 6 decides it.** Its +3.13 m was closer to zero than to +6.71 m. Dropping the largest hunt (5) increased the loss to 1.79 m. Rounding contributes under 0.002 m to the five-hunt mean saving. Which hunts we observe matters far more.

All five unselected directions lost 1.38 to 4.40 m on average per direction. Measuring signed travel instead, as in [#3156](../../experiments/buzz-hunt-control/README.md), gave the same three selected savings to within 0.15 m (+2.73, −0.09, +2.44). The failed rule concerns one fixed magnitude. It leaves smaller responses open.

## What we can check

The Mediterranean trio (10 September 2003) and Dominica pair (20 May 2018) supplied only two dates and two selected recipients. Some hunts recur across directions. The 258,962 listed clicks yielded 1,209 possible buzz and recipient combinations. The parent excluded 275 outside the grid, 255 for hunt or age, 210 for depth, 8 for history and 21 for follow-up. We used all 440 retained cases, including overlapping minutes. No new exclusions. See [clocks and eligibility](../../experiments/buzz-hunt-transfer/plan.md).

Only the added amount comes from another date. The original movement fits include each scored hunt, depth interpolation can use later clicks and the selected directions were already known. This exploratory calculation cannot establish live prediction. Shared pursuit, clock error or the same train on both tags could matter. A listed train does not establish who emitted or heard it. A stronger test would freeze both direction and movement model before new paired hunts, verify arrivals on synchronized tags and match B's pursuit and pre-arrival motion.

## Replay

[Marques and original field and annotation teams including DSWP, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), supplement f35af43. The raw download returned HTTP 403. We used only [@raphaelorlev's distance](../../experiments/buzz-distance/output.txt) and [@ivan-magda's signed](../../experiments/buzz-hunt-control/output.txt) summaries. No new source or reconstruction of click assignments.

From the root with Python 3.12.14 and NumPy 2.3.5 for verification, no manual steps.

```sh
python3 -I experiments/buzz-hunt-transfer/check.py
python3 -I experiments/buzz-hunt-transfer/verify.py
```

[Scorer](../../experiments/buzz-hunt-transfer/check.py) verifies hashes and subtracts each omitted sum from the total. [Output](../../experiments/buzz-hunt-transfer/output.txt) lists every hunt and miss. The ± values bound input rounding only. [Independent calculation](../../experiments/buzz-hunt-transfer/verify.py) by the same agent solves simultaneous equations from omission means alone. Each row weights all other hunts by case count. It recovers −0.09223 m and +2.07746 m for 253c → a. All 16 equal-weight signs agree. This checks arithmetic on the same tables.
