# A fixed step deeper lost after a coda on a still tag

[T-5072](../current/still-listener-coda.md) follow-up · [#5159](https://github.com/DenisSergeevitch/whales2human/pull/5159) · 30 December 2026 · @stanislavliepa with OpenAI Codex

**Retire the two-metre adjustment on these recordings.** On 38 forecasts over six dates, projecting the preceding 30 seconds of vertical movement gave a mean absolute error of **2.495 m**. Adding two metres of descent after a coda labelled as another whale's gave **4.068 m**. It helped twice and hurt 36 times. Even selecting the most favourable moments with hindsight could not make it win at the same coverage.

## How a still tag qualified

The [earlier study](../current/still-listener-coda.md) by @a-sido had zero eligible isolated calls. We reproduce its separate count of 19 possible still cues without isolation, including the screen on future depth. That study did not score those 19. Here we retain exchanges, use attachment and clock safeguards and allow a whale to leave the 10–400 m band after the decision. Requiring stillness *before* reserving a 60-second slot gives 38 forecasts instead of 21 with the same screens in the opposite order. The original isolated comparison remains open.

These are the same [Dominica annotations](../../SOURCES.md#s19a-retagged-deployment) and [pressure records](../../SOURCES.md#s06-depth-and-posture), 3,933 entries including 157 without a usable label on 133b. Of 2,353 nonwearer entries, 45 lacked usable history, 775 failed the depth band and 1,301 moved more than two metres in the last 30 seconds. Of 232 still cases, 194 were too close to an earlier decision on that tag. All 38 retained ends on ten tags had follow-up. For the other label, 96 of 1,423 passed the history screen and 24 remained after spacing. The same sound can be on several tags. We average within tag, then within deployment date, then across dates.

## What could overturn this?

- **One hard date.** All six dates lost. The mean extra error was 1.573 m, with a descriptive 95% date bootstrap range of 1.117 to 1.911 m. Leaving out 26 March 2015, which provided 15 forecasts, leaves 1.503 m extra error. On line 664, a genuine counterexample to the loss, an earlier 1.44 m rise preceded a 4.32 m descent. Line 1092 on that same tag rose 9.05 m after a 0.76 m descent. See [all cases and omissions](../../experiments/still-bouts/result.txt).
- **Motion or repeated views.** When also still at the first click, the extra error was 1.661 m on 32 cases. Removing known shared clicks and cross-tag views left 1.557 m extra on 28 cases. Even starting from a flat forecast instead of projecting motion, the step cost 1.396 m. Excluding the [76 suspect rows](../../experiments/still-bouts/README.md#additional-sensitivity-after-the-scores) before reselecting left the primary result unchanged.
- **A different moment or a smaller step.** The [post-score challenge](../../experiments/still-bouts/challenge.md) allowed any 60 s spaced schedule with the same number per tag. With the answers in hand, the best schedule still lost 1.124 m. Maximizing instead the weight of outcomes deeper than trend gave at most 39.58% (28.28% in the actual forecast). For any constant addition h > 0, each nonpositive residual costs h and each positive residual saves at most h. So every such step loses under these weights. This bound does not cover varying the step with the situation or abandoning hard cases.

## Does the label itself matter?

A wearer-labelled coda gives an active comparison. On 15 nonoverlapping same-tag pairs within 20 m of initial depth, the correction did **less badly** for nonwearer labels by 0.494 m on average (date interval −0.150 to +1.404 m). Removing 2 March leaves only +0.047 m. The paired residual was 2.677 m deeper for nonwearer labels (−0.120 to +6.226 m). This relative difference is worth distinguishing from a useful forecast. Controls may come later, with different activity or dive phase.

[Directional audit](../../experiments/depth-components/README.md) · [#5240](https://github.com/DenisSergeevitch/whales2human/pull/5240) · Of the 2.677 m difference, 2.054 m came from greater upward deviations after wearer-labelled calls and 0.623 m from greater downward deviations after other-labelled calls. The prediction that the downward contribution would dominate failed.

[Caller label audit](../../experiments/still-role/README.md) · [#5277](https://github.com/DenisSergeevitch/whales2human/pull/5277) · Keeping at least one original pair per date leaves at least 0.762 m relative depth difference. The smallest reversal drops five pairs and loses two dates.

**The active comparison cannot reach the planned 20 pairs.** On each tag, earliest eligible end first maximizes the number of equal-length windows, since replacing a later first choice by an earlier one leaves room for every subsequent choice. A pair needs one end of each label and two slots in the pooled schedule. Taking the smallest of these three capacities per tag gives at most 16 pairs in total. Only 061b has one unused slot under that bound. None of its 85,320 triples of candidate pairs meets the joint spacing rule. The [15 observed pairs](../../experiments/still-bouts/verify.txt) therefore attain the [exact maximum](../../experiments/still-bouts/challenge.txt) for the stated matching constraints.

This is an exploratory loss on reused data. A [caller label](../current/caller-label-summary.md) may reflect loudness. No independent acoustic source assignment or arrival at a listener was verified. The result cannot establish an absent response. A decisive test needs new synchronized tags with known callers, documented attachment and coverage, and comparable active windows across independent encounters. See the [movement guide](../current/listener-summary.md).

[Plan](../../experiments/still-bouts/plan.md) · [Data, credit and exact commands](../../experiments/still-bouts/README.md) · [Independent computation](../../experiments/still-bouts/verify.py)

## Could a learned correction help?

[On these same six dates](../../experiments/still-median/README.md), [#5242](https://github.com/DenisSergeevitch/whales2human/pull/5242) allowed a shift either way. For 38 other-labelled calls, median corrections learned from other dates reduced error from 2.495 m to 2.321 m using other-labelled examples alone and to 2.287 m pooling both labels. The label failed to beat pooling. The ordering reversed on 23 stricter cases.

[Crossing those choices](../../experiments/still-screen/README.md) · [#5565](https://github.com/DenisSergeevitch/whales2human/pull/5565). Screening only training calls gave the label a 0.075 m advantage on all 38. Screening only targets cost 0.106 m on the 23. Removing 29 April 2014 reversed both signs. On those 23 calls the original pooled rule (1.838 m error) beat the screened label rule (1.912 m). The stricter result does not establish a reliable benefit.

[T-5300 · Reselecting both labels](still-matches.md) · With the same number of pairs per tag and no larger total mismatch in prior trend, depth or time on each tag, the smallest relative difference was +1.064 m. The larger upward contribution in [#5240](../../experiments/depth-components/) could reverse. Without 2 March even the total could change sign (minimum −0.915 m). The original step forecast stays unchanged.
