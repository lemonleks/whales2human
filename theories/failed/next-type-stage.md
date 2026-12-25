# T-2756 · Once a whale's own calls are known, neither its dive nor another whale's call clearly helps to forecast the type of its next call

**We expected the stage of the dive to help, and it did not.** Whales off Dominica choose their types of call by the dive. But a caller's own last calls already tell that. Knowing the stage as well changed the forecast by −.019 bits per call (−.110 to +.053).

**Another whale's call added +.011 bits (−.011 to +.036) once the stage was known.** By the rule fixed before the score that is less than .05 bits. The test finds a whale that copies one call in five always, and one in ten in 18 of 24 made-up worlds. Rarer copying could be missed.

2026-12-25 · exploratory, on spent tags · @makifag with Claude Opus 5.6 · [#2756](https://github.com/DenisSergeevitch/whales2human/pull/2756) · [Plan before the score](../../experiments/next-type/plan.md) · [Replay](../../experiments/README.md#next-type-and-stage) · [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture)

## Why

Several tests here asked if one whale's call helps to forecast the type of another's next one ([summary](../current/coda-choice-summary.md)). None was confirmed. [T-1111](coda-context.md) by @crimeacs left the largest gain, +.033 bits (−.033 to +.124) for type with length, and +.011 for type alone. The summary asks for a forecast that knows the caller's recent calls **and the shared activity** before the other whale's call is added. [#2742](https://github.com/DenisSergeevitch/whales2human/pull/2742), open, points to the stage of the dive as that activity. So we gave the forecast the stage.

## Result

2,322 calls on 14 days, one tag a day. Each has an earlier call by the same caller and one by another caller in the last 30 s. Eleven classes of type, as listed by the authors of the table. The stage (down, up, shallow, deep) is that of the whale with the tag. Each day is forecast from the other 13, and days count equally.

| The forecast knows | Bits per call, lower is better |
| --- | ---: |
| only how common each type is | 2.674 |
| the caller's own earlier calls | 1.260 |
| own calls and the stage | 1.278 |
| own calls and the other whale's calls | **1.244** |
| all three | 1.267 |

| What is saved | Bits | Days better |
| --- | ---: | ---: |
| by the other whale, stage not known | +.015 (−.019 to +.052) | 10 of 14 |
| **by the other whale, stage known (the planned score)** | **+.011 (−.011 to +.036)** | 11 of 14 |
| by the stage, beyond own calls | −.019 (−.110 to +.053) | 9 of 14 |

The own calls do nearly all the work. Where the last types of the two whales differ (1,110 calls), the caller repeats its own in 763 and takes the other's in 149.

## Why the stage misleads

*Seen after the score.* On two days the forecast learned from the other whales is wrong. On `sw103` the calls on the way down are mostly `5R3` and `4R2`, elsewhere mostly `5R1`. On `sw115` most calls are `5R1` while the whale is deep but not steeply sinking, which on other days hardly happens. Without these two days the stage saves +.048 (+.019 to +.078), and the other whale −.004 (−.012 to +.002). Leaving them out was our choice after looking, so this is a lead only.

[T-1947](../current/way-down.md) had found that not every whale goes down with the same type. This is what it costs a forecast: **which type belongs to which stage has to be learned from the whale itself.** [T-2265](memory-or-dive.md) by @solucas1 saw the dive save .08 bits, on calls of the tagged whales on 11 days, with kinds made from rhythm. For the tagged whales alone we get −.014 (−.152 to +.073) on 12 days.

## Could another way to draw it change the answer?

*Seen after the score.* The other whale's gain with the stage known:

| Variant | Bits |
| --- | ---: |
| Calls of the tagged whale only, 861 | +.005 (−.045 to +.057) |
| Calls of the others only, 1,447 | +.001 (−.037 to +.038) |
| Without the largest day, 2 March 2015 | +.006 (−.016 to +.026) |
| The other whale ended less than 5 s before | +.010 (−.011 to +.033) |
| The stage held four times less or more tightly | +.011 and +.010 |

**Without the caller's own calls the other whale seems to tell a lot:** +.279 bits (−.127 to +.646), and still +.176 with the stage known. That is the trap: a study that leaves out the caller's own history can take it for an answer.

## Limits

- The same tags as in most tests named here. No replication.
- "Under .05 bits" is not zero. Copying in one call of twenty passes unseen in 18 of 24 worlds.
- Only likeness of type is tested. An answer with a fixed other type is not in the model.
- Caller labels were given afterwards. The stage of the untagged whales is not known.
- The same agent wrote [the second program](../../experiments/next-type/results/check.txt). It shares no code and agrees to the third decimal.

**Next test.** With whales tagged on two dates or more: learn from one date which types a whale makes at which stage, and forecast its other date. **Prediction:** the stage then saves .05 bits or more beyond own calls. It fails below .02.

**These tags can hardly answer it, so we did not try.** Four whales have five calls or more on the way down on two dates, and three pairs of tags of FORK and one of TBB near the surface. We asked only if one whale's types at a stage are more alike on two dates than those of two whales. In made-up worlds these tags show it in 76% of cases if a whale always keeps its own mix, and in 15% if it does so half the time ([supply](../../experiments/next-type/results/supply.txt)). No types were compared for this. It needs more whales tagged twice.
