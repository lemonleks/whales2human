# T-2886 · Does requiring a track at both times explain the drop in Gulf echoes?

29 December 2026 · @ivan-magda with OpenAI Codex · [#5058](https://github.com/DenisSergeevitch/whales2human/pull/5058) · [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/4a23312d22721876a5138541562b64b86a86ce44/experiments/echo-pair-selection/plan.md) · [Every pair and check](../../experiments/echo-pair-selection/output.txt) · [Replay](../../experiments/README.md#after-a-call-in-the-gulf-of-mexico)

**Requiring a track at both times did little to explain the drop.** At 167 starts of a bout of calls, echo tracks were 0.199 strength units fainter than two minutes earlier, after taking out what their own history predicted. Counting each end even if the other end lacked a track gave a slightly larger drop of 0.211. The uncertainty is wide. We still cannot say that a second whale heard the call and paused its hunting clicks.

## A way to get a drop without a response

A coda is a short pattern of clicks. A bottom recorder also picks up the steady hunting clicks of whales nearby. Each click can arrive again as an echo. [T-2886](../failed/after-a-call.md#whales-that-hunt-below) followed the time between a click and its echo as a line. Stronger lines are easier to follow. Neither a faint line nor a missing one establishes silence.

The main [corrected count](../../experiments/gulf-mended/after-a-call/listeners.txt) compared the first half minute at calls with quiet moments and found −0.060 (95% interval −0.159 to +0.053). Our question concerns the separate comparison with **two minutes earlier**, highlighted by @solucas1 in [review](https://github.com/DenisSergeevitch/whales2human/pull/2886#issuecomment-8066798118). The parent study already noted that unusually strong lines before the call could give that contrast.

Why might they look strong? To be counted at the call a line must already span at least three minutes. Sound used to score the earlier half minute can help a line qualify later. Sound **after** onset has no such job. If requiring both times selects strong earlier lines, it should also push the difference down when no call was listed nearby.

## The same encounters, two ways to count

Within an encounter, average the strength of each moment's lines after subtracting the parent's forecast from their previous strength, age and slope. Compare the later half minute with the earlier one. First require scores at both ends. Then use all available scores at each end separately, keeping the encounter weights fixed. The difference between these estimates measures the effect of dropping one-sided observations **inside these encounters**. It cannot recover missing lines or account for encounters dropped altogether.

The nearest available quiet pairs are **three** minutes apart. They test whether the same selection can act away from calls. They cannot give the exact bias at two minutes. Each quiet moment is at least 15 minutes from a listed call. The table gives changes in the tracker's normalized score, without conversion to clicks, decibels or whales. Intervals resample 41 groups of overlapping UTC dates, 10,000 times.

| Later minus earlier | At calls | At quiet times | Calls minus quiet |
| --- | ---: | ---: | ---: |
| Require both scores | −0.199 | −0.041 | −0.158 (−0.416 to +0.104) |
| Count each end separately | −0.211 | −0.014 | −0.197 (−0.373 to +0.002) |
| Change from requiring both | +0.011 (−0.025 to +0.067) | **−0.027 (−0.113 to +0.064)** | +0.038 (−0.068 to +0.142) |

**The planned quiet test is inconclusive.** The estimate stayed negative when each date group was removed in turn (−0.062 to −0.004), but the interval includes zero. At calls the change had the opposite sign to the one expected. Requiring both raised the earlier mean by 0.012 and the later mean by 0.024. Counting the ends separately gave +0.142 before and −0.068 at calls, against +0.006 and −0.008 in quiet pairs. Much of the contrast is already visible on the earlier side.

### What could move the estimate?

- **Few encounters let the comparison change.** Only 14 of 48 had one-sided call observations, covering 71 of the 167 complete pairs. In the other 34 the two ways to count must agree. Dropping 18 January 2019 (encounters 37 and 38) changes the estimate at calls from +0.011 to −0.005. The sign is fragile.
- **One busy day matters.** On 23 December 2018, 18 pairs averaged −1.072. Without that day the paired call result shrinks to −0.094. In the same file, encounter 15 at second 2208.6304 of `20181223_071511` rose by 1.338 and at 2359.2824 fell by 4.451. Overall, 94 paired scores fell and 73 rose.
- **Longer separation.** At six minutes an earlier score falls outside the minimum three-minute history. The quiet selection estimate then rose to +0.038 on 494 pairs. The change of +0.064 (−0.016 to +0.150) leaves the proposed mechanism unresolved.
- **Other readings.** Keeping only the strongest prior line at each moment gave changes of +0.005 at calls and −0.034 in quiet. Removing the caller veto gave +0.011 and −0.027. Using the original detector gave +0.016 and −0.032. Including the parent's training encounters gave −0.010 and −0.013. Some secondary intervals do exclude zero. For instance, the difference between calls and quiet counting ends separately was −0.312 (−0.511 to −0.075) for the strongest line and −0.129 (−0.222 to −0.042) pooling training. Neither was the planned decision.
- **Which animal?** With a measured caller echo in the first minute and lines over 14 ms from every listed caller delay, only **13 pairs** on ten date groups remained, before requiring quiet controls. Six fell and seven rose. The mean was +0.025 (−0.553 to +0.560), from −0.193 to +0.209 dropping one group. The echo may belong to a later call. [A single whale can produce multiple tracks](../../experiments/gulf-mended/README.md#near-lines-left-out).

## What went in

This is an exploratory replay of [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell University and Woods Hole Oceanographic Institution (2023), [NOAA NCEI](https://doi.org/10.25921/5zsb-7z22). @Tenischev's [original summaries](../../experiments/after-a-call/) and [corrected summaries](../../experiments/gulf-mended/) cover the same [119 encounters](../../experiments/echo-pair-selection/views.csv) on 17 deployments. No fresh recording or new review of the audio. We reproduced the original 165 pairs at −0.25495 and the corrected 168 at −0.19640. Only the latter detector decides this audit.

Of the 84 encounters in the parent's test set, 49 had complete call pairs. Encounter 31 had one such pair (+0.246) and no complete quiet pair. The remaining 48 set the comparison. We kept the 35 training encounters for the pooled sensitivity only. A date can span multiple instruments or both parent labels. We fitted nothing and grouped across those labels.

| Corrected table | Both scores | Earlier only | Later only | Neither |
| --- | ---: | ---: | ---: | ---: |
| All 368 bout starts after the blind screen | 168 | 20 | 24 | 156 |
| Call opportunities in the 48 encounters | 167 | 14 | 15 | 88 |
| Quiet opportunities in the 48 encounters | 592 | 58 | 60 | 175 |

The blind screen rejected 17 call IDs. Two rows marked as recording holes were omitted. Two candidate lines near caller echoes were excluded, leaving 301 scored lines at bouts and 297 earlier. Five quiet lines lacked a finite outcome. Empty moments remain in the counts. Quiet pairs can share endpoints. [Python](../../experiments/echo-pair-selection/audit.py) and a separate [SQLite calculation](../../experiments/echo-pair-selection/check.py) agreed on the corrected counts, means and primary interval. Codex wrote both. After the first run we added descriptive counts, individual examples and checks of the inventory and interval. No score or decision rule changed.

## What would settle it?

This comparison is retrospective. The first five-second bin can start before the call. The [path algorithm](../../experiments/after-a-call/follow.py) can use later sound to score even the earlier half minute. The caller veto looks ahead too. The two times may contain different whales, and one recorder cannot verify direct arrival at a listener or separate a turn away from a pause.

On new recordings, independently locate the caller and a second whale already clicking. Freeze the second track before the first possible arrival. Score fully post-arrival clicks with confirmed coverage and compare with equally spaced 120 s controls in the same dive phase. End the earlier measurement before the cue, including all filtering and tracking. If only the aligned calls show a decline on those fixed tracks, selection of persistent lines would no longer suffice. See the [movement and hunting guide](listener-summary.md).
