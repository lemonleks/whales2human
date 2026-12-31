# Pulse spacing recovered eight of nine overlaps. Timing recovered all nine.

[T-3479](../../theories/current/overlap-two-tags.md) · [#3782](https://github.com/DenisSergeevitch/whales2human/pull/3782) · @alitsvin with Codex · 27 December 2026 · [Plan](plan.md) · [Counts](split.csv)

**Pulse spacing failed to improve on timing on either held date.** The nine eligible tag views represent just six moments. On the development date the result ran the other way. Both rules were given the fact that exactly two codas overlap. This is a retrospective assignment problem. It cannot tell how many whales were present.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired there are eleven eligible held views instead of nine. Pulse spacing splits ten of them right and timing nine. On 1 April 2015 pulse spacing now does better, six of seven against five of seven. A click entered twice had kept two tags' views of one pair from matching. The 20 clusters on three dates that the plan asked for are still not there.

## What could the rules see?

Keep the [original clusters](../hear-overlap-crossview/run.py) of clicks confirmed on another tag, before the duplicate correction. Recover the exact unordered partition of the pooled clicks. We give both new rules the number of rows and require each to have at least three clicks and to overlap the other in time. Neither gets the sizes or names. A tie counts as an abstention and stays in the denominator.

* The pulse rule minimizes total absolute deviations from each candidate row's median spacing between impulses **inside** a click.
* The timing rule minimizes total absolute changes between successive gaps **between** clicks in each candidate row.
* The original tracker extends a row as clicks arrive. It does not get the two-row constraint or optimize the whole partition. Its score provides context. Only the two exhaustive rules have the same information about the task.

[Code](split.py) · [Independent subset enumeration](check.md) · [Measurement provenance](source.md)

| Recording date | Confirmed views | Complete pulses | Pulse exact | Timing exact | Tracker exact |
|---|---:|---:|---:|---:|---:|
| 31 March 2015, development | 56 | 45 | 34 | 6 | 4 |
| 1 April 2015, held | 7 | 5 | 4 | 5 | 0 |
| 29 April 2014, held | 6 | 4 | 4 | 4 | 2 |

Only pulse completeness excluded views. Of 45 development views, pulse spacing got ten wrong and abstained once. On the held views it was wrong once. Timing and the tracker never abstained. The held dates were inherited from #3479 and their tracker scores were known. The original requirement was 20 overlapping clusters on three dates. We have no fresh validation dates.

## Checks against simpler explanations

* [Repeated views](views.md). The 13 held views cover seven moments before exclusions. Weighting each of the six remaining moments equally gives pulse credit 5/6 and timing 6/6. On the development date, pulse decisions disagree between views of six moments.
* [Pulse reassignment](null.md). Across 199 within-view shuffles of the held measurements the mean was 0.085 exact splits per nine views and the maximum was two. This tests the association with annotated membership. Shuffling also destroys local structure.
* [Completeness check](missing-plan.md), added after seeing the results. Timing recovered [three of the four excluded held views](missing.csv) and none of the eleven excluded development views. Across all overlaps that gives 12/13 held and 6/56 development. No pulses were imputed.

The row annotations supply the click times and pulse columns. Cross-tag agreement uses timing and may select cleaner patterns. We cannot establish whether the original annotation was independent of pulse measurements. Before a field claim, extract measurements blind to membership on new recordings and test the number of rows as well as their partition.

## Without the row count

[Returning single and sequential controls](blind.md) gave timing 12 exact decisions out of 17 issued. Requiring a short gap gave 10/11, falling to 30/97 when all scorable held views were included. The broader comparison relies on unconfirmed annotations.

## Does the peer confirm the split?

[Second-tag timing support](peer.md) left 13/15 exact shortest-gap decisions. Requiring partition agreement retained 12/14. For each of those 14 fixed peers, all 451 legal splits fit the arrival times.

## Replay

Python 3.11, NumPy 2.3.5 and pandas 2.3.3. Set S to the external path of [the original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). The [#3479 reader](../hear-overlap-crossview/run.py) verifies the hash. Credit the Dominica Sperm Whale Project, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), and @aklto for the reference clusters. Terms for the table are unclear. Only aggregate counts included.

```sh
for check in split check null views missing
do
    python3 -IB "experiments/over-pulse/$check.py" "$S" || exit 1
done
git diff --exit-code -- experiments/over-pulse
```

Expect unchanged CSV files.
