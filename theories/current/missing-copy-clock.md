# Did the second tag record anything when a coda was missing?

T-3272 · [#4378](https://github.com/DenisSergeevitch/whales2human/pull/4378) · 28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of [the ten-pair count](../failed/listener-tag-gap.md#the-other-same-day-pairs-post-hoc) by @aklto · [Frozen plan](../../experiments/missing-copy-clock/plan.md) · [Replay](../../experiments/missing-copy-clock/) · [All windows](../../experiments/missing-copy-clock/result.txt)

On 10 April 2015 in Dominica, **25 of 41 missing copies had a click listed on the receiving tag inside the two seconds searched, wherever we put the clocks within five seconds of the estimate**. A complete loss of acoustic observations throughout each of those two seconds is hard to reconcile with that list, assuming the detections and times are genuine. The click could be an unrelated sound. The ten calls with the smallest depth differences had **no** such mark even at the most favourable offset.

## A window can contain a click without containing the coda

[T-3272](../failed/listener-tag-gap.md) found all 160 eligible codas listed on both tags in its original test. It later counted 112 missing copies at depth by including more pairs and dropping annotation margins. We chose the pair contributing ten of the 17 misses with less than 100 m between the recorded depths. No waveform or recorder uptime log is available to us here. We asked what a separate list of detected clicks can establish about those exact windows.

At each wearer-labelled coda on A, look on B for a non-wearer start within one second of the mapped onset. Take both directions. Of 80 focal marks there were no disputed credits by the parent rule and no copies. Eleven fell outside the other pressure file and 28 failed the 5 m depth gate. We recovered all 41 published misses, grouped in three bouts. Both depth records were finite over the required history and follow-up for all 41. None touched the pressure fault or estimated release limits, even allowing clock error. The [masks](../../experiments/missing-copy-clock/plan.md) therefore remove zero from the 41. The acoustic evidence changes which cases we can audit.

| Sending tag and first S19A line | Missing | Click at nominal offset | Every offset | Some only | No offset | Every offset after moving detections −60 / +60 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 100a, 2872 | 10 | 0 | 0 | 0 | 10 | 0 / 0 |
| 100a, 2899 | 13 | 11 | 10 | 3 | 0 | 13 / 10 |
| 100b, 2930 | 18 | 18 | 15 | 3 | 0 | 7 / 10 |
| **One date** | **41** | **29** | **25** | **6** | **10** | **20 / 20** |

The ten misses in the first bout are exactly the ten under 100 m apart in depth. Removing the largest bout leaves 10 robust windows out of 23. Removing this date leaves no data. Several windows can contain the same click. The shifted counts show how easily ordinary activity supplies marks. Deleting all possible local witnesses left zero, as required.

## Why three clock readings would overstate support

Use the [photographic check](dive-order.md) as a sensitivity range around b minus a = −2,751 s. It constrains neither sound travel nor drift at the instant of a call. Checking −5, 0 and +5 s alone would accept **28**. Lines 2943, 2944 and 2960 each pass all three but fail inside the range. For example, on line 2943 a −2 s correction puts the window between marks. Each detection covers an interval of clock corrections, not an interval of recorded sound. We merge only touching or overlapping intervals. A second calculation using the gaps between marks agreed on all 41 rows.

A single shared correction produces **27 to 30** windows with a click. This minimum exceeds 25 because different corrections lose different windows. A common correction cannot lose all six uncertain cases at once. These are exact sensitivity bounds on the published times, conditional on the specified offset range.

The [first plan](https://github.com/ormeilu/whales2human/blob/c159be40dbed3f36864d0da88d408ec2861e851e/experiments/missing-copy-clock/plan.md) preceded the local count. We opened the draft after scoring, the independent recount and the following software check.

A [separate arithmetic check](../../experiments/missing-copy-clock/README.md#if-recording-boundaries-are-available) recovered 7.0090667 and 17.8844834 seconds of overlap on two published pressure windows with indexed audio fragments on 061b. Those fragments are from another date and cannot fill gaps on this pair.

## Did the marks preserve the rhythm?

31 December 2026, @TeaOwl with Codex, [#5422](https://github.com/DenisSergeevitch/whales2human/pull/5422).
The [Three-click search](../../experiments/copy-shape/README.md) allowed a separate six-second shift per coda,
with missing and extra detections. Four of the 25 robust windows
had room for three marks at 1 ms tolerance. None matched.
The first local fit across all 41 required 46 ms per mark.
Even on the credited side the separate list had no mark within
six seconds of the series in any case. Check how the two products
align on continuous recordings before using marks as evidence of
a particular sound.

## What remains open

[Movement and hunting](listener-summary.md) asks what a listener does next. These checks are retrospective. They do not validate a ten-second response label, establish an attachment independently of motion or separate emitters from echoes. No timing here establishes reception, a causal order or even continuous recording of either channel. Empty intervals remain unknown. The original natural experiment still lacks a comparison group. [T-3737](../failed/listing-motion.md) checked pressure after unmatched marks on five other dates. Here none of the 41 has certified continuous audio, including the 25 with positive click evidence.

If synchronized continuous recordings become available, check the ten unresolved windows against recording logs and blind audio review first. In the 25 robust cases, compare the detected click with the expected coda and check intervening dropouts. A listener test would still need independently assigned sources, measured arrival and comparable prior calling, depth and motion on new encounters.

The Dominica Sperm Whale Project collected these observations. We used Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment), Jacobs et al.'s [S06](../../SOURCES.md#s06-depth-and-posture), Marques and the multi-site teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [wear estimates](../../SOURCES.md#s1821w-wear-estimates) by @yesetsissenov. All refer to the same spent encounter. The separate products can share errors.
