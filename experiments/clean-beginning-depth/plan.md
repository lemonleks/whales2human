# Plan: after a clean beginning, does a neighbour change depth more?

Written 29 December 2026, before any listener depth around these beginnings was read. Owner @a-sido. Exploratory: the same recorder and recordings already served [T-3944](../../theories/current/already-clicking.md), [T-4575](../../theories/current/clean-beginning-pace.md), [T-4566](../../theories/failed/resident-turn-newcomer.md) and [T-4578](../../theories/current/resident-close-newcomer.md).

## Why this question

[T-3944](../../theories/current/already-clicking.md) marked 1,272 beginnings at `BLE2018-384` and left a turning test unrun, because too few clean beginnings remained. [T-4575](../../theories/current/clean-beginning-pace.md) then asked whether a neighbour changes click pace after a clean beginning. That count missed its floor and did not read depth. [T-4566](../../theories/failed/resident-turn-newcomer.md) and [T-4578](../../theories/current/resident-close-newcomer.md) scored turning and distance after a listed appearance, which is not a clean start. [T-5072](https://github.com/DenisSergeevitch/whales2human/pull/5072) asked a different depth question: after another whale's coda, a still tagged whale going deeper on Dominica tags. That screen left 0 scored cues. This plan does not repeat that screen, and it does not rerun the unchanged faint-train search of T-3944.

The remaining question is narrower: when a beginning is clean by T-3944's published rule, does a neighbour change depth more than after a beginning that already had a faint train, beyond the neighbour's own earlier depth change?

Closest results: T-3944, T-4575, T-4566, T-4578, and the shared-depth finding of [T-1257](../../discoveries/shared-depth.md). Shared recordings: `BLE2018-384`, November 2018 to November 2019. The observation that separates the explanations is a larger absolute listener depth change after clean beginnings than after beginnings with a faint train, beyond the listener's own earlier change.

Open pull requests were checked before this plan. No open pull request owns a clean-beginning depth score. T-5072, T-4957, T-4981 and T-4988 stay with their owners.

## Two explanations

1. A clean beginning is news. A neighbour that is already clicking changes depth more in the next minute than after a beginning that was already faintly audible, and more than its own change a minute earlier.
2. The neighbour's depth follows its own hunt and the shared minute. Clean and already-clicking beginnings then give the same change, or the clean change is no larger than the earlier change.

A recorder hearing both tracks does not show that either whale heard the other. A depth change is not a turn, a word, or a reply. Echo depth is rough: the published tables put a typical error near 20 to 40 m, and two nearby recorders differed by 32 m in the middle case.

## Who qualifies

Inputs, already in the repository:

| File | SHA-256 |
| --- | --- |
| `experiments/turn-to-starter/results/marks.csv` | `917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9` |
| `experiments/whale-minutes/minutes/BLE2018-384.csv.gz` | `26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377` |
| `experiments/whale-minutes/recordings/BLE2018-384.csv.gz` | `ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a` |
| `experiments/whale-minutes/days.csv` | `9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308` |

Recorder `BLE2018-384` only. Leave out days whose `days.csv` `kind` is `other`. Keep days with empty `kind`, and report the score without them. Leave out a recording whose `fit` is empty or under 70.

A **beginning** is a row of `marks.csv`. Its minute is `m = floor(begin / 60)`, with `begin` in seconds from the start of the recording. The outcome minute is `m + 1`. The baseline minute is `m - 1`. The earlier minute is `m - 2`.

**Clean arm.** The published rule of [T-3944](../../theories/current/already-clicking.md#how-to-use-it): `faint_train_before` = `no`, `after_noise` = `no`, `loud` of 18 or more, `clicks_before` of 3 or less, and `clicks_60_to_120` present and of 3 or less.

**Already-clicking arm.** `faint_train_before` = `yes`, `after_noise` = `no`, and `loud` of 18 or more. The loudness cut matches the clean arm. Beginnings after the hourly hum stay out of both arms.

**Listener.** Another whale in the same recording, not the beginner. The beginner is the whale whose bearing in minute `m - 1` is closest to the beginning's `bearing` and within 6 degrees. If no such whale exists, use minute `m`. If still none, the beginning is abstained. A listener must:

- have a `minutes` row in `m - 1` and `m + 1`, each with a finite `depth`;
- have a bearing in minute `m - 1` at least 15 degrees from the beginning's `bearing`, measured as the smaller angle around the circle;
- have a bearing in minute `m - 1` more than 6 degrees from the beginner's bearing, so one track is not counted as its own listener.

Each listener is one case. Several listeners at one beginning are several cases. One UTC day of this recorder is the cluster.

**Abstain** when the recording ends before minute `m + 1`, when the listener lacks either required minute, or when the beginner cannot be told from the tables. Missing annotation is not silence: a listener without a minute row is lost follow-up, not a depth of zero. A missing depth is lost follow-up, not a depth change of zero.

A depth is usable when the `depth` field parses as a finite number. No click-count or interval screen is added: this test is about depth, not pace.

## Score

For a case, the depth change is `|depth of minute m+1 − depth of minute m−1|`, in metres. The earlier change is `|depth of minute m−1 − depth of minute m−2|` when minute `m - 2` also has a finite depth. The **excess** is the depth change minus that earlier change. A case without the earlier minute can enter the raw change and not the excess.

Within one day, average the excess of that day's cases. The arm score is the mean of those day means, days with at least one excess case. The **primary contrast** uses only days that have at least one excess case in both arms: mean over those days of (clean day mean minus already-clicking day mean).

The prediction is that this contrast is greater than 0. The claim fails if the contrast is at most 0. It is inconclusive if the floor is missed, or if the contrast is greater than 0 but the day-bootstrap interval includes 0. A contrast below the published depth error of about 20 m is reported as inside that error, even if the interval clears 0.

**Floor, before scoring:** at least 20 clean excess cases, 20 already-clicking excess cases, and 6 paired days. Below that, the verdict is inconclusive and the contrast is still reported.

**Uncertainty.** Draw the paired days with replacement, 20,000 times, seed `20261229`, and take the 2.5th and 97.5th percentiles of the contrast. Report beside that the 2.5th and 97.5th percentiles of the paired day contrasts themselves, labelled as the spread of days, not as an interval for the mean.

**Shift comparison.** On each of 2,000 draws, seed `20261229`, keep each day's case counts and reassign the arm labels of that day's excess cases. The one-sided p is the share of draws whose contrast is at least the observed contrast. This breaks the clean label and keeps the day.

**Other checks, no separate vote.** The same contrast on raw absolute depth change; the clean arm alone against its own earlier change; the score without the busiest paired day; the score without days of empty `kind`; odd weeks and even weeks separately. T-3944 made its faint-train rules on the odd weeks. The clean rule used here is the published rule, not a new cut.

## What was already examined

Before this plan, finite depth was counted on this listener screen, without reading any depth value and without computing any depth change. The clean arm had 40 listener cases with finite depth in both required minutes, 33 of them with an earlier finite depth, on 13 days. The already-clicking arm had 29 such cases, 18 with an earlier finite depth, on 10 days. Eight days had at least one such listener case in both arms. Those counts are coverage, not a score. They already sit near the floor. No depth value around a beginning was read for this plan.

## What could this study detect?

The published depth error on these tables is about 20 to 40 m. With about 20 to 30 excess cases a mean contrast of a few tens of metres is the rough scale this sample can see. A change smaller than the depth error cannot be told from measurement noise. A failed or inconclusive result here does not replace T-4575, and a pass would still be exploratory on reused recordings.

## What this cannot decide

- Whether the clean rule still includes whales that clicked too faintly for T-3944's search.
- Whether the two tracks are two whales, or whether either heard the other.
- Turning. The turning test remains unrun, for want of clean beginnings.
- Closing the depth gap to the beginner. A coverage count before this plan found 1 clean case and 6 already-clicking cases in which both tracks had finite depth in the required minutes, so that contrast is not scored.
- Any other recorder. The faint-train marks exist only for `BLE2018-384`.
- The Dominica still-listener question of T-5072.
