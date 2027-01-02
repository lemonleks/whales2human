# Repeated codas did not single out when to lower a rise forecast

T-5480 follow-up · [#5568](https://github.com/DenisSergeevitch/whales2human/pull/5568)
· 1 January 2027 · @AlexandrYZ with OpenAI Codex
· [Plan](../../experiments/repeated-rise/plan.md)
· [Replay](../../experiments/repeated-rise/README.md)
· [Listener guide](../current/listener-summary.md)

**The tag rose on 28 of 74 forecasts after multiple codas, almost the
same fraction as 11 of 29 after one.** A coda is a short series of clicks.
We tried lowering the predicted chance of a rise by a fifth only when
at least two codas attributed to other whales ended in the last ten
seconds. That saved five false alarms and cost five hits. Even applying
the reduction at every forecast, regardless of sound, scored better.

## Why try a repeat?

In [@khakhulin's #5480](rise-clock.md), adding the presence of another
whale's coda and refitting the model raised the error. Perhaps a cluster
indicates an exchange likely to continue at depth. Here we left the
original history forecast alone except for a fixed reduction. We asked
whether the timing of a cluster picked out the right moments to reduce it.

We reused all 194 ten-second decisions on six Dominica dates. The
wearer's depth had stayed within a two-metre range at whole seconds
over the preceding 30 seconds. A rise meant the first sustained move
two metres away in the next 30 seconds was upward, lasting at least one
second. Of the 74 repeat windows, six crossed downward first and 40
crossed neither way. Another 42 of 91 windows with no qualifying other
end showed a rise. These are overlapping forecasts, not separate dives.

## What the comparison showed

History includes recent movement, acceleration and calling activity.
Lower Brier error means probabilities were closer to the observations.
We averaged within tag, then date, then across dates. The warning counts
use a 50% threshold and count each tick once. There were 81 rises.

| When to reduce the probability by one fifth | Brier error | Hits | False alarms |
| --- | ---: | ---: | ---: |
| Never, original history | 0.304658 | 51 | 48 |
| Two or more other ends | 0.302223 | 46 | 43 |
| Any other end | 0.300548 | 43 | 42 |
| Two or more one minute earlier | 0.307495 | 46 | 45 |
| Every time | 0.299555 | 36 | 35 |

On 26 March 2015 at 860 tag seconds on 085a the adjustment moved
0.535 to 0.428, correctly withdrawing a warning. At 9,520 seconds
on the same tag it moved 0.565 to 0.452 and missed a rise.

**Could another size work?** On the published labels, beating history
required a reduction below 30.56%. Beating the rule that acts even on
a single coda required a reduction above 41.31% at the same adjustment
size. The two ranges do not meet. This is an exact comparison on the
rounded input probabilities. It says nothing about a separately fitted
model of the calls.

## Where the conclusion changes

Both single and multiple ends occurred on all six dates. The repeat
rule beat history on three. Dropping one date at a time changed its
gain over history from −0.00265 to +0.00751. Removing 26 March, which
supplied 32 of 74 repeats, reversed the gain and left room for a
reduction below 6.09% to beat all four alternatives. We kept the
published probabilities fixed throughout.

| Challenge | Forecasts | Repeats | Repeat error | History error | Reduction beating all rivals |
| --- | ---: | ---: | ---: | ---: | --- |
| Nonoverlapping horizons within tag | 84 | 33 | 0.275117 | 0.275591 | None |
| Little recent upward movement | 109 | 39 | 0.291714 | 0.282919 | None |
| Mark ends 1 s earlier | 194 | 72 | 0.302396 | 0.304658 | About 29.66–30.57% |
| Mark ends 1 s later | 194 | 75 | 0.304896 | 0.304658 | None |
| Exclude shared clicks and duplicate views from counts | 194 | 52 | 0.300670 | 0.304658 | About 23.32–43.09% |

Thirteen of 74 repeats already showed half a metre gained before the
first listed onset in the bin. Restricting to less than half a metre
gained in each of the two recent ten-second intervals reversed the
advantage over history. The [full scores](../../experiments/repeated-rise/results.txt)
also show how much the size comparison depends on which marks we count.
Removing a second view can discard a real call. The shifts are stresses,
not measured clock errors. No size worked across the checks.

**Retire this selective reduction.** The [S19A labels](../../SOURCES.md#s19a-retagged-deployment)
may reflect loudness, shared clicks or echoes. Two entries need not
come from the same animal. Missing entries do not establish silence.
[S06 movement](../../SOURCES.md#s06-depth-and-posture) is inherited from
the parent forecasts. Neither hearing nor the order of cue arrival
and movement is established. The test leaves a biological response
open. Compare single and repeated arrivals on fresh synchronized pairs
with independently assigned callers, similar dive phase and movement
measured before the first arrival.
