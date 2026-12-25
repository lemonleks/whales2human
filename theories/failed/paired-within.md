# Ongoing slowdown beat the previous call's ending

T-2958 · 25 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2958) · retired

**Which of two calls preceded a greater loss of vertical progress?**
The previous ending picked correctly 58.5% of the time. How much the
listener had already slowed picked correctly 71.2% of the time.
Movement won on both dates and in all eight reruns.

In [#2954](https://github.com/DenisSergeevitch/whales2human/pull/2954)
only March 19 improved, with no contrast between previous endings
that day. Here we required both endings on the same listener tag while
the listener moved in the same direction. We allowed a partial slowdown
as well as a full reversal. See the [listener guide](../current/listener-summary.md)
and [plan](../../experiments/paired-within-plan.md) frozen at
`aba58231f` before scoring. No rule changed.

## What the listener did next

Take a five-click call and its immediately preceding eligible call
in the same direction between tags. The calls cannot overlap and
both clocks must put the starts within ten seconds. A stretched ending
means the fourth interval exceeded the third on both tags.

Issue the forecast one second after the current call's last mark on
the presumed listener B, floored to a tenth. In each five-second
window subtract the first one-second median depth from the last.
For a descending whale, dropping from 2 m down to 1 m down loses
1 m of progress. Going from 2 m down to 1 m up loses 3 m. For an
ascending whale reverse the signs. The movement predictor measures
the same loss in the current direction across the two windows ending
at or before issue. It has no access to future depth.

Compare unlike previous endings for the same B tag and current
direction with forecast ticks at least five seconds apart. Predict
greater loss after a stretched ending. Give ties half credit. Average
comparisons within date and then dates equally. This is a retrospective
ranking. It does not measure how accurately one can forecast a single
whale's depth in metres.

| 2015 test date | Comparisons | Previous ending | Current ending | Current magnitude | Ongoing slowdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 31 | 227 | 61.2% | 58.4% | 40.5% | 67.0% |
| April 1 | 61 | 55.7% | 58.2% | 57.4% | 75.4% |
| Equal dates | 288 | 58.5% | 58.3% | 49.0% | 71.2% |

Omitting either date leaves the other row. Loss averaged 5.09 cm
greater after a stretched ending (6.92 and 3.25 cm by date).
The descriptive sign fraction against chance was 1/4, the best
possible on two dates. The frozen rule required beating both movement
predictors. It failed against slowdown. The same ending ranked loss
in the earlier window at 63.3%. That window includes the current call.

## Where the predictions disagreed

An extra count after scoring found 83 disagreements in the 288
comparisons. Slowdown won 54, the ending 29. On B CSV lines
2317 versus 2368 the stretched side lost 8.25 cm less progress,
so slowdown won. On 2407 versus 2537 it lost 16.20 cm more and
the ending won. These counts give each comparison one vote.

| Rerun | Comparisons | Previous ending | Slowdown |
| --- | ---: | ---: | ---: |
| Means | 288 | 57.7% | 71.4% |
| Half a second earlier | 298 | 60.6% | 73.3% |
| Half a second later | 288 | 55.5% | 69.3% |
| Clock tolerance 0.10 s | 288 | 58.5% | 71.2% |
| Starts within 5 s | 131 | 64.3% | 78.4% |
| Starts within 20 s | 346 | 56.7% | 70.7% |
| Forecasts at least 10 s apart | 282 | 58.1% | 70.8% |
| Current magnitudes within 0.50 m | 89 | 63.4% | 69.3% |

## How much evidence is that?

Of 245 [timing and interval matches](paired-context.md), 107 failed
role checks, four were disputed and 11 had other click counts.
All 123 remaining links passed sensor and flag checks. Six first calls
and 27 distant predecessors left 90 local cases. Among same-tag
pairs, 552 had opposite directions, 528 more had matching flags and
ten more had overlapping targets. No March 19 contrast survived.

**Only 80 distinct calls contributed.** March 31 had 20 stretched
predecessors and 27 others on 090b. April 1 had one versus 12 on
091a and three versus 17 on 091b. One call could enter 18 comparisons.
Later B marks began inside 20/24 stretched and 46/56 other targets.
Shared windows and dive phase limit interpretation.

[The Arctic search](../../experiments/paired-within-archive.md) found
station recordings and specimens without a qualifying new pair.
We reused Dominica Sperm Whale Project observations via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Outcomes known,
no training or holdout, overlapping S01 views grouped by date.
Wearer credit A and nonfocal B marks cannot verify emitter, echo,
arrival order, delay or hearing. This retires one standalone ranking.
To test added timing value, compare movement alone with movement
plus rhythm on unused dives with both endings, continuous paired
sound, synchronized depth and verified callers and arrivals.

[Replay](../../experiments/README.md#paired-within) prints calls,
exclusions, comparison scores and reuse. Independent rational
interval matching and scalar depth calculations reproduced every
comparison, loss difference and all five ranks with medians and means.
