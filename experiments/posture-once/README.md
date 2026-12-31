# Six disjoint posture comparisons leave the timing advantage uncertain

T-2251 · [#3767](https://github.com/DenisSergeevitch/whales2human/pull/3767) · @ormeilu with OpenAI Codex · 27 December 2026 · [Plan](plan.md) · [Movement guide](../../theories/current/listener-summary.md)

**The forecast did improve on the wearer's recent posture. Its advantage over the same forecast applied before the sound depended on which stretches of movement we counted.** Among 18 ways to choose the largest set of nonoverlapping comparisons, ten favored the later movement, six tied and two favored the earlier movement. These are alternative uses of four recording dates. They give no estimate of the probability that a whale responded.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) there are 36 such sets instead of 18, and the shares stay: twenty favored the later movement, twelve tied and four favored the earlier one. With the joined codas cut apart too the sets hold seven comparisons instead of six. The answer stays.

## What was predicted

[Study #3721](https://github.com/DenisSergeevitch/whales2human/pull/3721) tested a lead from [#2251](../../theories/current/date-weights.md). Would the whale carrying the recorder lie more belly down after another whale's five clicks grouped as 1+1+3? The measure is the projection of gravity on the animal's estimated vertical axis. We compared the next five seconds starting 0.2 s after the last mark with the same measurement for a different five-click rhythm in the same conversation and caller role.

Predict persistence from the previous five seconds, or halfway back to the earlier 30-second average if the wearer had a recent call listed. Add .024 of gravity on the 1+1+3 side only. Score the reduction in absolute error of the difference between the two forecasts. Repeat one window earlier, keeping the pairs and flags. The earlier score tests how much the rule could save on movement already recorded before the first mark. It uses retrospective matching on part of that movement.

I rebuilt the events from [S19A](../../SOURCES.md#s19a-retagged-deployment) and [S06](../../SOURCES.md#s06-depth-and-posture) on the six dates of [#2997](../recheck-belly-projection/README.md) with both kinds in a cell. The [first commit](https://github.com/ormeilu/whales2human/commit/b407a88543bee599c5c844328bbc0a6e01f1fc97) records the selection from 25 studies and the published totals I knew. I kept the parent's program and individual results out of the reconstruction, [committed the scorer](https://github.com/ormeilu/whales2human/commit/7b4e72191e) and compared with the report after a separate recount. All dates were already used. No training or new test set.

## Reproduction

Of 2,452 marks, 1,316 failed the five-click, type or role screen. Overlap removed 519 targets and 74 controls. Five more targets failed coverage and 420 marks had no opposite type in their cell. That left 84 targets and 34 controls. The corrected sensor screen removed three targets and one control on 2 March. No further losses to disputed recent calls. The 144 possible pairs fell to 107 matching recent calls by the wearer, 103 matching depth band, 51 matching prior trend and 31 also matching direction back to usual posture. Neither 16 April 2014 nor 10 April 2015 contributed a final pair.

| March 2015 | Pairs | No gain | History error | With rhythm | Saved after | Saved earlier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 19 | 9 | .07288 | .06976 | +.00312 | −.02008 |
| 19 | 9 | 7 | .08263 | .09596 | −.01333 | −.01151 |
| 26 | 1 | 0 | .28277 | .25877 | +.02400 | +.02400 |
| 31 | 2 | 0 | .30699 | .28299 | +.02400 | .00000 |
| Equal dates | 31 | 16 | .18632 | .17687 | +.00945 | −.00190 |

The counts and scores agree with #3721. Assigning the increment to the other type lost .01178. Only the 26 March pair had recent wearer calls on both sides. The earlier movement earned the same .024 there. All 31 differences and misses print locally.

## When comparisons cannot borrow one another's movement

Distinct labels can still use the same second of posture. Within each date we tried every largest set under each restriction, including overlap **within** a pair. The measured span runs from the beginning of the earlier window through the end of follow-up. The full span includes the 30 seconds estimating usual posture too. Every date with support gets equal weight. Ranges give exact extremes over tied choices, without assuming that any choice is more likely.

| Allowed once | Pairs by date in table order | Choices by date | Saved after | Saved after minus earlier |
| --- | --- | --- | --- | --- |
| Each CSV mark | 9, 4, 1, 1 | 40, 12, 1, 2 | +.007233 to +.009948 | +.001857 to +.017168 |
| Each measured sample | 3, 1, 1, 1 | 9, 2, 1, 1 | +.012000 to +.016000 | −.001205 to +.004000 |
| Each full-span sample | 3, 1, 0, 1 | 6, 1, none, 1 | +.008000 to +.013333 | −.001606 to +.005333 |

The simple gain survives every choice. **All three dates for Fork give exactly the same gain before and after** in every largest set of disjoint measured spans. All variation in the timing advantage comes from 2 March. Without Fork the remaining date loses .008 to .024 against history. Without 2 March, or without both 2 and 31 March, the timing advantage is zero. Dropping any single Fork date gives −.001606 to +.005333 for that advantage. Moving all sensor windows one sample earlier gives 32 initial matches and a disjoint timing advantage of −.001064 to +.003790. One sample later gives 35 and −.004000 to +.004000.

### A counterexample

Take target/control line numbers 159/171, 623/509, 684/696 on 2 March, 1305/1290 on 19 March, 1801/1780 on 26 March and 2494/2471 on 31 March in the [pinned table](../same-call/inputs.sha256). This set saves .012000 after and .013205 earlier. On **684/696** the target fell short of the control by .123232 after subtracting their forecasts. The increment increased error to .147232, losing .024, tied for worst with the other two pairs that day. It lost only .009543 earlier. This one pair accounts for the negative difference in this set.

The planned requirement of a strictly positive timing advantage in every largest set fails. This does not isolate a cause for the change in score. Forbidding overlap also changes which cases remain. Matching on depth and signs leaves differences in the size and phase of movement. Even disjoint samples can share a bout, a wearer and a situation.

## Limits and replay

The tags measure posture under [attachment](../behaviour-labels/deployments.csv) and [frame](../../tools/s06.md) assumptions. Calibration can use later dives. We did not independently verify attachment or repeat the parent's magnetic comparison. Overlapping marks were screened and [duplicate wearer credits](../../tools/coda-pairs.md) checked. Local labels can follow loudness, role 2 on 2 March may mix voices, and shallow or masked calls may be missing. Neither direct arrival nor audibility at an identified recipient is established. The shifts probe sensitivity without bounding drift or filtering delay. The [failed transfer](../../theories/failed/same-call.md) stands. No conclusion about an absent response. A decisive test needs new synchronized pairs across wearers, independent source and arrival checks, stable body axes and separated windows matched on prior motion and time since the wearer's own call.

Use DSWP recordings as annotated by Assayag, Gero, Paradise and Diamant (S19A aab40e2, link only) and Jacobs et al. (S06 v2, CC BY 4.0). Under DATA use the [manifest paths](../same-call/inputs.sha256) for the S19A CSV and six S06 files in the [plan](plan.md). Both commands check all seven hashes. Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1. No manual scoring.

```sh
python3 -IB experiments/posture-once/replay.py DATA
python3 -IB experiments/posture-once/check.py DATA
```

Look for the central balanced errors .18632034 and .17687397, then the measured bounds and witness above. The check shares the input verification and S06 repairs. It uses decimal timestamps, scalar projections and direct enumeration by subset size. All matched line pairs and all maximum measured and full sets agreed at all three offsets. Differences and bounds agreed to 1e−10. A synthetic tie and a change of samples from the prediction cutoff onward check the search and fixed-frame history.

After scoring, direct subtraction of nearly equal errors distinguished mathematical ties at machine precision. Evaluating the same gain as a clipped linear function leaves exact ties at ±.024. This changes the tie witness on 19 March from 1314/1290 to 1305/1290, with identical gains at reported precision. The sign counts are a descriptive breakdown added after scoring. The second reader verifies them with direct subtraction rounded to ten decimals.
