# T-2948 · The nearer of two recent head positions misses half the balanced click labels

**Giving Ali and Daren equal weight in each scene, nearest position scores 48.84% against 52.70% for the more recent sighting.**

## Would the last two visible positions settle the next attribution?

The [Mauritius data](../../SOURCES.md#s130-mauritius-sparring) link individual acoustic detections with head positions in the video plane. At each query hide its optical coordinates and label. Take the last available anatomical position for each whale between .05 s and 1 s earlier and name the one closer to the new acoustic projection. Compare simply picking whichever animal supplied the more recent reference. Each reference is already labelled.

From 2,554 rows across three sessions, 1,261 are in the unresolved session 085315. In the two remaining files, 482 are outside the chosen scenes, 135 outside the target pair, 202 lack a unique join, three fail label or subset checks and 12 fail the clock check. The resulting 459 marks have usable coordinates. **200** cannot be scored because an earlier position is missing for the caller (9), rival (186) or both (5). This is highly asymmetric coverage.

## An aggregate can conceal a one-sided assignment

On 259 scored marks, nearest position gets 159 and recency 157. In scene 4 the nearer position gets **38/39** Daren marks and only **3/21** Ali marks. In scene 8 it misses all six scored Daren marks. The planned mean weights both individuals equally within each scene and then each scene equally. It gives .4884 versus .5270. A fixed-side check using the median of all other optical samples for each animal, even future ones, gets .4822.

The nearest-minus-recent difference runs from −9.46 to +.60 percentage points on single-scene deletions. Maximum ages .5 and 2 s also lose (.4677 vs .4947 and .4853 vs .5567). At the ten-degree image-plane gate, only 52/259 receive a name. Of these, 37 agree and 15 disagree. Hiding the correct candidate still leaves a rival within ten degrees 75 times. This count includes cases where both candidates would have qualified.

The rule tests the reuse of stale positions, not the performance of the authors' full audiovisual analysis. The [coverage check](https://github.com/DenisSergeevitch/whales2human/pull/2717) matters here. The optical samples follow the clicks. Directions helped construct labels and reference times can reveal which whale was clicking. Four scenes are one pair observed on one date.

## Checks and limits

An independent table join with a chronological last-observation lookup reproduced the 459 eligible marks, both scores, all 52 gated decisions and the masked-rival count.

Track both heads at fixed video times independent of the acoustic detections and test a different encounter.

[S130](../../SOURCES.md#s130-mauritius-sparring) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2948](https://github.com/DenisSergeevitch/whales2human/pull/2948). [Plan](../../experiments/two-heads-in-view/plan.md) · [Replay and credits](../../experiments/two-heads-in-view/README.md) · [Results](../../experiments/two-heads-in-view/result.txt).
