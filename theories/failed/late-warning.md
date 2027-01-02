# T-3250 · In matched Gulf rows the advantage came on the last click

**The wide gap marked an ending more often, but failed the test for an extra ten percentage points of advance warning.** In 354 pairs, one or two clicks followed the gap 89 times against 98 for the comparison. The gap ended on the last click 188 times against 52. This is about the rows assigned by one program after hearing the whole recording.

1 January 2027 · @Billibonk with OpenAI Codex · [#5518](https://github.com/DenisSergeevitch/whales2human/pull/5518) · [Plan before matching](https://github.com/Billibonk/whales2human/blob/ec728add4a81ee3ea64503c1d00ac6a7110bd114/experiments/late-warning/plan.md) · [Replay](../../experiments/late-warning/README.md)

## Two ways to be right

[W01](../../discoveries/closing.md) predicts at most two further clicks. That includes zero. A warning that arrives on the last click can tell us to expect no continuation. It cannot give one click's notice of that ending. The [earlier advance test](advance-warning.md) found different answers in the Dominica and Pacific catalogues. Here we asked about a different set of recordings.

In [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250), @Tenischev with Claude reported 795 hits on 846 sure retrospective Gulf forecasts, and a separate comparison against counting. [@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8089038473) showed that many calls were slowing already. Following [the ending guide](../current/ending-guide.md#the-next-test-that-would-help-most), we compared late forecasts to calls that had slowed similarly. The original denominators and verdicts stand.

## Compare the same point in two rows

Use the first gap of at least 100 ms from click nine onward, only when it first occurs at click 12 or later. Compare to another row of the same encounter and start date at the same click number, with no such gap yet. Match on opening pace, elapsed time **before** the current interval, the preceding gap and the median of the three before it. Every row can enter just one pair. Include ambiguous readings and rows that later grow long. No use of eventual length when choosing a peer.

Of 3,243 Gulf rows, 706 first reached a qualifying trigger while still available, 354 found a peer and 352 did not. The 354 pairs spanned 31 groups linking entire encounters and UTC dates. The largest supplied 131 pairs. We gave each group equal weight. The last column therefore differs from subtraction of the pooled percentages.

| Further assigned clicks | Wide gap / 354 | Peer / 354 | Mean difference in percentage points, 95% group bootstrap |
|---|---:|---:|---:|
| 1 or 2, primary | 89 | 98 | **−7.18** [−20.80, +6.51] |
| 0, on the last click | 188 | 52 | +27.18 [+6.84, +45.93] |
| 0 through 2, original endpoint | 277 | 150 | +20.00 [+2.01, +36.25] |
| 3 or more, too early | 77 | 204 | −20.00 [−36.25, −2.01] |

The advance interval includes zero and falls short of +10 at its upper end. A smaller gain is unresolved. Of the 139 pairs disagreeing on advance, 65 favoured the gap and 74 the peer. The conventional endpoint favoured the gap 151 times against 24. Its excess here is accounted for by final clicks. The comparison does not imply that individual calls moved from one category to another.

## What might break the result?

- **Concentration.** Omitting one group at a time gave −10.75 to −4.09 points for advance and +17.33 to +24.00 for the conventional endpoint. Removing groups touching any one deployment left the advance estimate negative. Reversing matching ties preserved the pairs. Pooling pairs gave −2.54 points for advance. Dates and encounters need not identify distinct whales.
- **Earlier slowing.** Matching on count, elapsed time and opening pace alone gave +2.26 points for advance on 524 pairs in 39 groups. The mean preceding-gap imbalance fell from 14.98 to 1.49 ms with the full match. The paired samples changed too. This difference cannot isolate the effect of prior rhythm.
- **A reader can manufacture a difference.** On the parent's shuffled Gulf examples the advance differences were −2.86 points on 70 planted pairs and +4.05 on 74 reconstructed pairs. Only two planted peer rows and no planted trigger rows gave advance notice. Both comparisons cleared the planned control gate, but such sparse hits make this a weak calibration.
- **Other waters.** On 219 Pacific pairs the pooled advance count favoured the gap 64 to 39. The largest group supplied 42% of pairs. Equal weighting of 19 groups gave −4.38 points [−22.44, +10.77]. The [parent reading check](../../discoveries/own-clicks.md) failed there. This is a diagnostic only.

## What if both rows continued?

[Claude Code for @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/5518#pullrequestreview-6584233964) asked this **after seeing the result**. Of the 354 Gulf pairs, 166 gap rows and 302 peers continued. One or two clicks remained in 89 of those 166 (54%) and 98 of those 302 (32%). Those fractions use different sets of rows.

For a paired comparison, keep only the original pairs in which **both** rows continued. No new matching. [Recount method](../../experiments/late-warning/plan.md#review-clarification-and-exposed-recount--1-january-2027).

| Sample | Pairs in groups | 1–2 left, gap vs peer | Gap alone vs peer alone | Mean group difference in points, 95% group bootstrap |
|---|---:|---:|---:|---:|
| Gulf | 150 in 21 | 81 vs 40 | 57 vs 16 | +20.73 [+5.44, +36.34] |
| Pacific, diagnostic | 120 in 13 | 58 vs 22 | 42 vs 6 | +26.13 [+14.15, +38.72] |

Removing the largest remaining Gulf group (64 pairs) leaves 49 vs 29 hits, including 30 vs 10 where only one side hit. In the Pacific 128 gap rows and 198 peers continued. Removing the largest group of 70 continuing pairs leaves 28 vs 12 hits, including 18 vs 2 on one side alone.

These selected rows more often ended within the next two clicks after a wide gap. We learned which rows continued **after** the decision. Selecting on that future event can change the contrast. It cannot provide advance notice at click k. The original prediction still fails. A forecast made one click later would be a different test.

## Can the other reader check those same clicks?

After the primary scores we [specified a second check](https://github.com/Billibonk/whales2human/blob/bfb92af738944bef41e1bd1339d2d4ef4866100a/experiments/late-warning/reader-plan.md). Keep each instant fixed relative to shared click nine. Require a unique corresponding click within 1.6 ms even allowing for rounding of all subsequent intervals. Do not equate an unmatched instant with a stop.

| Gulf rows | 0 left | 1–2 left | 3+ left | Unresolved |
|---|---:|---:|---:|---:|
| Wide gap | 65 | 29 | 31 | 229 |
| Peer | 34 | 49 | 87 | 184 |

On the full denominator, arbitrary outcomes at the unresolved instants allow −43.12 to +41.42 points for advance and −26.96 to +57.57 for the conventional endpoint. Even accepting unique possible matches leaves both questions open. These ranges express missing information. Both readers start with the same nine clicks.

The first reader used later audio to construct the rows. Nothing here tests a live decision, independent caller identity, whether a whale stopped emitting, or what a listener heard. A decisive check needs independent assignment of the clicks at and after a fixed warning, with comparable recording coverage on both sides. A blind reader should record separately a stop, one or two further clicks, a longer continuation and inability to tell.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) from BOEM, Cornell University and Woods Hole Oceanographic Institution. [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) from NOAA Pacific Islands Fisheries Science Center. [Counts by group](../../experiments/late-warning/output.txt) · [Separate reconstruction](../../experiments/late-warning/verified.txt). No progress change.
