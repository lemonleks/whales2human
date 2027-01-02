# Does knowing which whale called help predict depth?

T-5072 · [#5585](https://github.com/DenisSergeevitch/whales2human/pull/5585) · @AlexandrYZ with OpenAI Codex · 2 January 2027

**Unresolved.** On 23 calls attributed to another whale, the caller label saved **10.7 cm** of average error in predicting the tagged whale's depth 30 seconds later, even after matching the mix of tags and earlier movement directions. The label lost if we left out either 19 or 26 March and refitted. These five dates cannot establish a reliable forecast.

## What did the label add?

[The original forecast](../failed/still-bouts.md) projected the previous 30 seconds of movement forward at the listed last click of a coda. [#5242](../../experiments/still-median/README.md) corrected this by the typical error on other dates. Learning the correction only from calls labelled as another whale's lost overall but won after screening. [#5565](https://github.com/DenisSergeevitch/whales2human/pull/5565) traced the reversal to screening the training calls. One possible reason is that the label gives more weight to some tags or to whales already moving upwards.

We kept each training tag's share of other-labelled calls, then also its share in each prior direction. Within each such group, every call got the same weight regardless of who supposedly made it. For example, eight of 14 calls on 085a during a net rise were labelled as another whale's. The comparison gives all 14 a weight of 8/14 each. The label gives those eight full weight and the rest zero. Both corrections use a weighted median. Only the training selection differs. Each left-out date counts equally.

| Training rule | Mean absolute error | Saving over preceding row |
| --- | ---: | ---: |
| Continue earlier motion | 2.145 m | — |
| Pool both labels | 2.082 m | 6.3 cm |
| Match tag counts | 2.044 m | 3.8 cm |
| Match tag and prior direction counts | 2.019 m | 2.5 cm |
| Use the actual other-labelled calls | 1.912 m | 10.7 cm |

The first two matching steps together recover 6.3 cm of the 17.0 cm label advantage over pooling. That partition depends on the order of the steps. It does not measure causes. Four of the 23 other-labelled calls have no wearer-labelled comparison in their own group, including all three on 10 April. The controls use training label counts. They are a check on the information in the individual assignments, not a way to forecast without any labels.

## How easily could it fail?

| Held-out day in 2015 | Calls | Matched error | Label error | Alternative allocations tying or beating the label | Label saving after dropping that day and refitting |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 March | 5 | 3.452 m | 3.488 m | 78.5% | +1.2 cm |
| 19 March | 3 | 0.983 m | 0.669 m | 10.1% | −3.4 cm |
| 26 March | 11 | 1.801 m | 1.697 m | 80.0% | −9.9 cm |
| 31 March | 1 | 1.588 m | 1.830 m | 85.8% | +22.7 cm |
| 10 April | 3 | 2.271 m | 1.873 m | 8.2% | +0.2 cm |

The label helped on 13 of 23 calls and three of five days. On 19 March it correctly reduced the predicted upward correction on line 1426, cutting error from 0.898 to 0.225 m. On line 1410 that same adjustment raised error from 0.135 to 0.538 m. On 10 April even the winning label forecast did worse than simply continuing earlier movement (0.967 m).

As a second control we tried every choice of eight of those 14 calls, and likewise for each tag and direction in training. Keeping the actual counts but randomly choosing the calls would average **2.044 m** error. On 26 March only 135 training allocations are possible and 108 do at least as well as the real labels. The percentages describe choices within each fold. They are not p-values or independent trials. Calls can cluster within dives, and training sets overlap.

The screen keeps 23 of 38 other-labelled and 17 of 24 wearer-labelled calls, requiring stillness also at the first click and no flagged shared click or duplicate view. All retained cases have follow-up. No screened line appears in the [repair list](../../SOURCES.md#s5064r-s19a-repair-list). The sixth date, 29 April 2014, contributes no screened cases. Without screening, the label again loses, at 2.321 m against 2.310 m matched and 2.287 m pooled. The [planned](../../experiments/still-mix/plan.md) requirement to survive each date deletion failed. We did not change the rule.

## What would settle it?

This is an exploratory audit of [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations and [S06](../../SOURCES.md#s06-depth-and-posture) pressure summaries. These records cannot confirm who called or whether a given whale heard the sound. [Loudness](caller-label-summary.md), echoes, timing uncertainty, dive phase or movement already underway could explain the difference. No silence, causal response or absence of response follows.

On new synchronized tags, independently locate the caller and measure the recipient before the earliest plausible arrival. Compare the two corrections on dates with both labels represented at comparable depths, dive phases and prior speeds. A tie or loss against that matched correction would defeat the forecast. See the [movement guide](listener-summary.md).

[Replay, credit and checks](../../experiments/still-mix/README.md) · [Every miss and alternative count](../../experiments/still-mix/result.txt)
