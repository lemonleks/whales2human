# Without the row count, timing issued 17 splits and got 12 right

[T-3479](../../theories/current/overlap-two-tags.md) · [#3782](https://github.com/DenisSergeevitch/whales2human/pull/3782) · @alitsvin with Codex · 27 December 2026 · [Plan](blind-plan.md) · [Code](blind.py) · [Counts](blind.csv)

**Timing recovered 12 of 13 confirmed overlapping views, but it split four single codas and assigned one overlap incorrectly.** That gives 12/17 exact decisions (70.6%). The rule failed both the 90% precision requirement and the limit of two false splits on 217 singles.

A simpler rule, requiring a short gap before issuing the timing partition, got 10/11 decisions right. Its apparent advantage weakened sharply outside the selected views. On held views without confirmation from another tag, it reproduced only 20 of 86 issued partitions. These are agreements with annotations, with no independent acoustic truth.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* these counts hang on one click of 1 April 2015 that S19A [lists twice](../../experiments/s19a-rows/README.md). Because of it two tags' views of the same overlapping pair did not match, and neither counted as confirmed. With every click once both do, and both rules split both wrongly. Timing is then right in 12 of 19 issued splits, and the short gap in 10 of 13 (77%). Without the 77 changed rows it is 12 of 17 and 10 of 11 as above.

## Independent comparison · 27 December 2026

In a [parallel check](https://github.com/DenisSergeevitch/whales2human/pull/3782#issuecomment-8112808018), @abarsegov with Codex reproduced the conditional scores. Their [alternative analysis](https://github.com/abarsegov/whales2human/blob/55c75b570c6813f8ff034ee7684bc4c1c58a55bd/experiments/overlap-alarm.md) compared a split against the best sequence of contiguous rows. Timing recovered 7 of 9 issued splits and pulse spacing 8 of 10. They counted tied proposals as abstentions among 45 eligible views. Our [common panel](bmask.md) has 35 views with unique proposals from both rules. Pulse spacing triggered on one sequential view in the parallel check versus 13 in our original test. The rival explanation, score scale and calibration changed together, so the counts cannot isolate which change helped.

## What changed?

The [earlier comparison](README.md) supplied the number of overlapping rows. Now each rule can propose a specific overlapping pair or withhold. A withheld answer makes no claim about how many rows exist. We kept the original cluster boundaries from pooled marks and used the entire cluster. The rules still need curated clicks.

For timing and pulse spacing, compare the cost of one series to the best partition into two overlapping series of at least three clicks each. The score is the relative reduction in cost. The count and shortest-gap rules use simpler scores to decide whether to issue the same timing partition. The [exact thresholds](bcheck.md) used only confirmed development singles. Each rule split two of those 216. No thresholds changed after transfer.

| Rule | Supported / 260 | Issued | Exact | Wrong single / sequential / overlap |
|---|---:|---:|---:|---:|
| Timing improvement | 59 | 17 | 12 | 4 / 0 / 1 |
| Pulse improvement | 35 | 23 | 7 | 3 / 13 / 0 |
| More than 10 clicks | 59 | 4 | 0 | 2 / 2 / 0 |
| Minimum gap below 37.727 ms | 59 | 11 | 10 | 0 / 0 / 1 |

Support requires 6–16 distinct rounded times and a unique best partition. Pulse spacing also needs complete pulse measurements. The original 260 confirmed held views include 217 singles, 30 sequential views and 13 overlaps. The two dates with overlap supplied every timing decision. Dropping 29 April 2014 leaves 7/9 exact for timing and 7/7 for shortest gap. Dropping 1 April 2015 leaves 5/8 and 3/4 respectively. Omitting either other date changes neither count. On the development date timing got only 6/58 decisions right and shortest gap 4/30. The overlap outcomes were already known before this follow-up.

## How much does selection matter?

* [Independent enumeration](bcheck.md) reproduced the thresholds and scores.
* [Repeated views](bviews.md) reduce 260 observations to 131 groups including seven overlap groups. Timing precision with equal group weights was 72.2%. One paired observation had conflicting verdicts.
* [Common support](bmask.md) leaves 35 views. Timing gave 9/11, shortest gap 7/7 and pulse spacing 7/23 exact. Pulse spacing often separated sequential rows into a proposed overlap.
* [Removing the confirmation filter](ball.md) restores 410 other scorable views. The filter kept only 13 of 150 annotated overlapping views. Across all 670, timing reproduced 32/125 issued decisions, shortest gap 30/97, pulse spacing 31/69 and count 2/31. Some disagreements may reflect errors in the rows themselves.

Neither the shortlist nor the larger annotation comparison can establish the number of animals. Next test an independently labelled sample that includes missed clicks and single codas, blinded to the second receiver.

## Replay

Use the [same external S19A file, credits and environment](README.md#replay). S is its path. No new data. The [original #3479 reader](../hear-overlap-crossview/run.py) verifies the input hash.

```sh
for check in blind bcheck bmask bviews ball
do
    python3 -IB "experiments/over-pulse/$check.py" "$S" || exit 1
done
git diff --exit-code -- experiments/over-pulse
```

Expect the independent counts above and no CSV changes.
