# Did the whale go deeper, or rise less?

[T-5072](../../theories/current/still-listener-coda.md) · [#5240](https://github.com/DenisSergeevitch/whales2human/pull/5240) · 31 December 2026 · @ivan-magda with OpenAI Codex

**The prediction failed.** Most of the relative depth difference in [#5159](../../theories/failed/still-bouts.md#does-the-label-itself-matter) came from the tagged whale ending up farther above its projected path after calls labelled as its own. This matters because a relative depth advantage can appear even when the whale rises in both windows. On 26 March 2015, lines 1585 and 1805, it rose 0.99 m after the other-labelled call and 10.30 m after the wearer-labelled one.

## What we compared

The [plan](plan.md) was committed at e131f509 after seeing the earlier results. Of 62 published forecasts (38 other, 24 wearer), we used the original 15 pairs and left 32 unmatched forecasts out. Each pair compares two different moments on the same tag. The earlier study matched on depth and preferred similar preceding movement. Both windows ended their 30 seconds of prior observation within a depth range of 2 m. At coda end, project that previous depth change forward another 30 seconds.

For each label, split the deviation into metres below the projection and metres above it, putting zero on the unused side. Subtract wearer from other for metres below, and other from wearer for metres above. The two differences sum to the original contrast. Average within tag, then within date, then across dates. A positive number in the second column favours the prediction only if it exceeds the third and the total is positive.

| Comparison | Extra below after other (m) | Extra above after wearer (m) | Total (m) |
| --- | ---: | ---: | ---: |
| Original 15 pairs, six tags, five dates | 0.623 | 2.054 | 2.677 |
| Without 2 March, the largest descent contribution | 0.023 | 1.061 | 1.084 |
| Without 26 March, eight of 15 pairs | 0.782 | 2.038 | 2.820 |
| Parent's 12 pairs without flagged shared marks or views | 0.776 | 2.247 | 3.023 |
| Parent's 13 pairs also still at first click | 0.070 | 1.790 | 1.860 |
| Drop pairs touching suspect rows, 14 left | 0.623 | 2.105 | 2.727 |
| Actual movement from coda end, original 15 | 0.793 | 2.022 | 2.815 |

Across single-date omissions, below minus above ranged from −2.135 to −1.038 m. This measures sensitivity to dates. It gives no population confidence bound. On 31 March the whole contrast reversed (−1.760 m). On 2 March line 664 really did descend 4.32 m after rising 1.44 m. Even in that pair the wearer-labelled control deviated farther upward (6.63 m) than 664 did downward (5.76 m). [Every pair, date and omission](result.txt) is shown for both definitions.

## Limits and next test

This partitions a difference between labels. Neither label has a neutral reference. The data cannot tell whether either call changed movement. Later controls could fall in another dive phase. The original fixed descent forecast still lost on 36 of 38 cases. The active comparison remains below its 20-pair floor. See the [movement guide](../../theories/current/listener-summary.md). On new synchronized tags, verify callers and arrival independently and match both labels to a third, covered baseline at the same dive phase and prior trajectory. Score upward and downward movement separately.

## Reproduce

From the repository root, Python 3.12.14, standard library, no manual steps:

```sh
python3 -I experiments/depth-components/check.py > /tmp/depth-check.txt
diff -u experiments/depth-components/result.txt /tmp/depth-check.txt
```

Expect no difference. The program verifies three SHA-256 digests and independently sums the two sides from absolute errors using the second pair manifest and direct weights. The last line gives 0.622946 and 2.053850 m. This checks arithmetic on @stanislavliepa's [derived summaries](../still-bouts/README.md#inputs) and [suspect line index](../s19a-rows/rows.csv). No raw replay or independent replication.

The Dominica Sperm Whale Project collected the recordings. [S19A](../../SOURCES.md#s19a-retagged-deployment) was reannotated by Assayag, Gero, Paradise and Diamant (2026, separate data terms unclear). [S06](../../SOURCES.md#s06-depth-and-posture) pressure records are from Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024, v2, CC BY 4.0). See the [original file list](../still-listener-coda/plan.md#who-qualifies). All six views are reused. Focal labels may follow loudness or overlapping marks. No identified listener, hearing or biological effect follows from this audit.
