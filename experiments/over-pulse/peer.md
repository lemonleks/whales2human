# A second tag narrowed the list. Agreement on the split lost one correct decision.

[T-3479](../../theories/current/overlap-two-tags.md) · [#3782](https://github.com/DenisSergeevitch/whales2human/pull/3782) · 27 December 2026 · @alitsvin with Codex · [Frozen plan](peer-plan.md) · [Code](peer.py) · [Counts](peer.csv)

**Finding a second view with compatible times left 13 exact splits out of 15 for the shortest-gap rule. Requiring both tags to choose the same split left 12 out of 14. Both disagreements with the reference survived.** That misses all three targets of 90% exact, at least 15 original exact decisions retained and fewer errors with no loss of exact decisions.

## What the second tag supplied

Use the [previously scored](blind.md) 670 held views, including those without independent row confirmation. Each tag takes a turn as the query. For each local proposal find a unique peer with the same number of marks. Compare marks by time rank. After the original daily clock correction, each proposed series may move by up to 300 ms, provided every paired click in it then agrees within 3 ms. No peer row labels enter that search. Next ask whether the same rule issues a split on the peer, then whether it chooses the same partition of click indices.

| Rule | Local exact / issued | Unique timing support | Both issue | Same partition |
|---|---:|---:|---:|---:|
| Shortest gap | 30/97 | 13/15 | 13/15 | 12/14 |
| Timing improvement | 32/125 | 15/21 | 15/21 | 14/20 |
| Pulse improvement | 31/69 | 8/24 | 4/12 | 4/4 |

The shortest-gap rule withheld 656 of 670 after all checks. Of its 14 decisions, nine came from the previously confirmed subset and all nine agreed with the local reference. Only three of the other five agreed. Omitting 29 April 2014 leaves 9/10. Omitting 1 April 2015 leaves 3/4. Neither remaining date supplied any final decision. Both five-second clock shifts removed every timing match for all three rules.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the shortest-gap rule keeps 13 exact splits of 17 with a second view, and 12 of 16 when both tags must choose the same split. Eleven of these 16 come from the confirmed subset, and nine of the eleven agree with the local reference. The two new errors are two tags' views of one overlapping pair of 1 April 2015. A click that stands twice had kept them from matching. All three targets are missed as before.

## What agreement cannot establish

* [Counting each paired view once](ppair.md) leaves seven reciprocal shortest-gap pairs. Five matched both reference partitions. In two pairs the same prediction was right on one side and wrong on the other. The pulse result is only two pairs, both correct on both sides.
* [One common lag](plag.md) gave exactly the same final decisions. One additional correct shortest-gap match had passed the looser timing check on 29 April but failed agreement.
* [Trying every legal alternative](pflip.md) after fixing the selected peer showed why timing alone is insufficient. In each of the 14 final shortest-gap decisions one common lag fit all clicks. The same lag therefore worked for all 451 possible splits, including all 125 retaining the proposed group sizes. This diagnostic did not repeat the search for a different peer.
* [Independent enumeration](pind.md) reproduced the decisions using the extremes of the differences.

This checks consistency with existing annotations on reused dates. Timing helped construct the annotations and the clock correction uses catalogue intervals. Missing or reordered marks can defeat the equal-count and same-rank requirements. Neither agreement nor disagreement establishes the physical caller. A useful next test needs independently extracted marks and blind partitions on another pair of recordings.

## Replay

Follow the [original input, credit and environment instructions](README.md#replay) for the Dominica Sperm Whale Project and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) table. S is its external path. The reader and clock procedure come from @aklto's [#3479](../hear-overlap-crossview/run.py). No additional input.

```sh
for check in peer pind ppair plag pflip
do
    python3 -IB "experiments/over-pulse/$check.py" "$S" || exit 1
done
git diff --exit-code -- experiments/over-pulse
```

Expect unchanged CSV files. The independent enumeration prints exact and false counts separately.
