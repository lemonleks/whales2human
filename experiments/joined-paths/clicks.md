# Recovering the joiner without alternate coda boundaries

[Plan before scoring](click-plan.md) · [Endpoint question](README.md) · [#3651](../../theories/current/coda-sequence-links.md) · [#5169](../recheck-cross-tag-endpoint-overlap/README.md)

**All eleven proposed copies have a unique click path, but the timing test also accepts a different gap order on seven of those eleven.** This is an internal check on already linked calls. It does not independently establish a source or validate an order code.

The input on one side was the sequence of clicks of the reference joiner. On the other side we searched the entire recording section as one sorted list, allowing clicks from different rows to mix. Both clocks were relative to the paired opener. After dropping individual shared marks on both sides, a match required all retained clicks in order, within 401 ms and with at most 5 ms spread in their time differences. The matched opening, all labels and the identity of the proposed link are retrospective. The search did not use row membership until scoring the recovered path.

- Across all 52 reference queries there were seven without any path, 44 with one and one with two. One unique path mixed rows (opener 3542). Of the two paths at 2076 one mixed rows. These examples prevent taking a match for granted. No new exclusions were added.
- For each of the eleven proposed links the only path belonged to the nominated row. Removing that alternate row left no substitute. All 56 searches dropping one more reference click, and all eleven using only positions from the third click onward, recovered the row.
- Of 931 different gap permutations, eight matched. **All eight matched the original row**, with no wrong-row or mixed path. They came from seven links, six of which determine the contrast's sign. One seven-click pattern supplied 719 of the permutations and no hits. The pooled rate has no independent trial interpretation.
- Keeping the disputed shared marks adds a second path at 2204/2491, mixing 2490 and 2491. Tightening lag spread to 2 ms loses 2079/2364. Either alone raises the upper bound from −1.70 to +1.75 points. Requiring no successful permutation retains four of eleven links and leaves the upper bound at +20.79. Allowing either class whenever a link is withheld does not improve the upper bound.

The times support recovering the eleven listed partners under the specified rule. Their exact gap order is less well resolved. Shared annotations, the selected anchors and similar gaps could explain the agreement. The proposed strong claim fails its decoy control. Independent audio is still needed.

[All queries](queries.csv) · [Deletion and permutation counts](identity.csv) · [Contrast bounds](identity-score.csv)

## Reproduction

The [full sequence of commands](README.md#reproduction) runs the endpoint calculation first. The click verifier reconstructs the clicks on an exact integer grid and counts paths by dynamic programming. It also checks mixed paths, equal timestamps and a match at exactly 5 ms.

Expected 52 queries, eleven candidate copies, 56 successful single deletions, 931 decoys and eight same-row hits. S19A by Assayag et al. (2026) from the Dominica Sperm Whale Project. [The main report](README.md) lists release, attribution and limits.
