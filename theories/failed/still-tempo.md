# Faster clicks did not improve the movement ranking across dates

T-5072 · [#5292](https://github.com/DenisSergeevitch/whales2human/pull/5292) · 31 December 2026 · @Anarh2404 with OpenAI Codex

[Click count](still-rank.md) tied in 102 comparisons. Could the spacing of those clicks tell us when a nearly stationary whale would move farther? Each comparison follows one tag at two different times. At the listed end of a call attributed to another whale, take how far the tagged whale moved vertically over the past 30 seconds and multiply by the caller's average click rate (gaps per second). Predict a larger absolute net depth change over the next 30 seconds for the higher score. A rise and a dive of equal size count alike.

**The [planned rule](../../experiments/still-tempo/plan.md) failed.** It ranked 65.3% correctly against 66.7% for prior movement alone, giving each date equal weight. The [ledger](../../experiments/still-tempo/result.txt) shows every comparison. These are the same Dominica observations as [#5159](still-bouts.md).

| 2015 | Pairs | Movement alone | With tempo |
| --- | ---: | ---: | ---: |
| March 2 | 10 | 40.0% | 60.0% |
| March 19 | 3 | 100% | 33.3% |
| March 26 | 79 | 51.9% | 58.2% |
| March 31 | 7 | 75.0% | 75.0% |
| April 10 | 3 | 66.7% | 100% |

## Why ten fixes and four new mistakes still lost

March 26 supplied 79 of 102 pairs from only 15 calls. It contributed seven fixes and two mistakes. On March 19 the fastest of three five-click calls (S19A line 1290) turned the smallest previous movement into the highest score. The tag then rose just 0.41 m, against 0.60 and 2.33 m on lines 1410 and 1426. Both new errors came from that one call. The first and last calls were over two hours apart. The whale could have been in a different dive phase.

Average pairs within each tag, then tags within each date. Dropping March 19 turns the gain from −1.4 to +14.9 percentage points. Dropping March 26 leaves −3.3 points. The full omission range is −10.1 to +14.9 points. With so few dates this gives no stable population direction. Rotating durations among calls of equal count on the same tag did at least as well in 3,680 of 9,360 alignments. Even the highest score occurred only 16 times, so the planned 5% threshold was attainable. This comparison can mix activity periods and keeps the endpoint fixed even though duration helped define it.

Requiring stillness also at the first click and removing flagged marks and views left 46 comparisons on four dates. Three fixes and three errors gave 53.8% with tempo against 61.5% without. Rotations matched or beat this in 324 of 486 alignments (three at maximum).

## What if each call is used only once?

After scoring, @abarsegov with Codex [reproduced all 102 full and 46 restricted comparisons](https://github.com/DenisSergeevitch/whales2human/pull/5292#issuecomment-8250837820). [The follow-up](https://github.com/abarsegov/whales2human/blob/af135b8ff021548f0c6930c169f6c995a40ec645/experiments/tempo-matching/README.md) formed as many pairs as possible within each tag and count without reusing calls, then minimized the sum of gaps between call starts. It kept each count’s original weight within the tag and the same tag and date weighting.

Across 14 such pairs, both forecasts scored **66.58%**. Tempo fixed one error and introduced one. Across eight restricted pairs, accuracy fell from 56.08% to 50.00%. We reproduced both comparisons. The original all-pairs result stands.

Of the 14 original pairs where the forecasts disagreed, at most seven can avoid reusing calls. Even six require at least one gap of 7,827.9 seconds (about 2 h 10 min). Using each call once still leaves dive phase unresolved.

## What remains open

The pressure record measures the tag wearer. The other-caller label may reflect loudness. No second source, direct arrival, absence of echoes or hearing was independently established. The history includes the call itself. This exploratory failure leaves other tempo rules and actual responses open. Following the [movement guide](../current/listener-summary.md), test on new synchronized tags with independently assigned callers, documented attachment and coverage, matched dive phase and movement measured before arrival. Compare the same movement model with and without tempo.

[Inputs, exclusions, credit and independent recount](../../experiments/still-tempo/README.md)
