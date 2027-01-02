# T02 · Does a change in the last two pauses forecast how far the other whale moves?

2027-01-02 · @musashimiyomoto with OpenAI Codex · [#5603](https://github.com/DenisSergeevitch/whales2human/pull/5603) · exploratory · [Listener guide](../current/listener-summary.md) · [Plan](../../experiments/relative-close/plan.md) `19ee589c7e` · [Replay and cases](../../experiments/relative-close/README.md)

**Retire the 10% adjustment.** At the fifth recorded click, predict the magnitude of the tag's net depth change from one to six seconds later. Using the change in rhythm from the same local voice's preceding series raised mean squared error from **0.1909 to 0.3758 m²**. It lost on 13 of 14 dates. Even letting tightening and stretching take two different multipliers chosen with all the answers visible could save at most **0.4134%** on these forecasts, below the planned 1% minimum. The two-multiplier check was added after the score.

## Which rhythm?

Suppose the fourth pause is 50% longer than the third. Next time it is only 20% longer. The current call alone says *stretching*. Relative to the last call it says *tightening*. We predicted 10% more vertical displacement for relative tightening and 10% less for stretching. These are the first five marks, not necessarily the end of the call. We never wait for a reply.

[Three openings](ordered-motion.md) tested an older change early in the calls. [Shorter repeats](paired-reversal.md) and [speed mixture](../../experiments/speed-mixture/README.md) used the whole five-click span. [Gap position](paired-bend.md) asked about deviation from steady travel, [a stretched finish](paired-crossing.md) about reversal. Here the cue compares **two ratios**, on the recorder whose pressure we forecast. The baseline already has its trajectory, depth, recent annotated activity, the present four intervals, the previous span and spacing between starts. It does not have the previous ratio.

| Forecast | Mean squared error, m² |
|---|---:|
| Repeat the last five seconds of net travel | 0.192413 |
| History and current rhythm | **0.190899** |
| Adjust by change in gap ratio | 0.375834 |
| Adjust by current gap ratio alone | 0.423789 |
| Adjust by change in total span | 0.403248 |
| Reverse the relative adjustment | 0.422389 |

The relative rule helped 294 times, hurt 484 and tied 26. The 804 forecasts come from 14 previously studied dates, held out in 11 blocks, not 804 independent encounters. The 95% block bootstrap interval for error saved was **−0.2726 to −0.1006 m²** conditional on those fits. Dropping each block and refitting never recovered a gain. Only 29 April 2014 improved.

In the 272 disagreements, the relative rule beat the single-call rule (0.3159 against 0.4545) but **both lost to leaving the forecast alone** (0.1746). And on 783 cases where a different predecessor could be substituted within the local stream, the real predecessor did no better than the substitutes (0.3493 against 0.3478). This does not isolate a contribution from that particular earlier call.

## Was 10% just too much?

Yes, on these data. For an adjustment of size *h* in the proposed direction, the exact saving with the history predictions fixed is `0.232778 h − 20.821275 h²` m² (rounded coefficients). The best common step in hindsight is **0.559%**, saving 0.341% of the baseline error. That is an upper bound for this family on this sample, not a recommended new step.

[Allowing two completely separate nonnegative multipliers](../../experiments/relative-close/asymmetry.md) gave 1.00832 for tightening and 0.99684 for stretching. Even this fit to the answers missed 1% after every single evaluation-block omission (maximum 0.734%). This bound does not cover other time horizons, graded changes, a particular animal, or a different history model.

## What the two tags can and cannot tell us

On [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 217 → 219 the ratio fell from 0.862 to 0.843. The forecast went from 6.02 to 6.62 m; the tag moved only 2.85 m vertically. Lines 321 → 323 went the other way: 7.10 to 6.39 m for an observed 4.56 m. Both examples come from 2 March 2015.

Only 56 pairs had compatible wearer credits for both calls on the same second tag. In 52 of 54 readable pairs the two recorders gave the same sign. On those 52, error still rose from 0.1947 to 0.3338 m². On 31 March, lines 2230 → 2231 tightened (1.126 → 1.114), while their [linked views](../../tools/coda-pairs.md) 2517 → 2518 stretched (1.099 → 1.114). Neither pair was on the shared-mark or repair screen. A small change in timing can reverse this cue.

Pressure comes from [S06](../../SOURCES.md#s06-depth-and-posture), not a direct observation of a listener. Rhythm helps match the two recordings, so agreement is not independent validation. Role labels, even on two tags, cannot establish a direct arrival, identity or hearing. Changing depth may already be under way. This result rules against a forecast, not communication. To test a response, use unused synchronized encounters with independently localized senders and measured arrivals, and watch a different animal at comparable dive stages where the two rhythm predictions conflict.
