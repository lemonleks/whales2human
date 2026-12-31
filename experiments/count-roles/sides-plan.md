# Which side of the other call matches?

T-3092 follow-up · @ivan-magda with OpenAI Codex · 31 December 2026 · exploratory audit

Closest is [T-3092](../../theories/failed/count-roles.md) on the very same seven Dominica dates as [T-896](../../theories/failed/heard-count.md), where a directional match should favour the following focal count over the preceding one even **inside** sequences, while steady local preferences can give matches on either side or a lead confined to sequence ends.

Read the [guide](../../theories/current/coda-choice-summary.md), published outcomes including the 101/21/34 split, [T-3378](../../theories/failed/count-at-entry.md), #3463 and the open role-swap and switch checks #5236, #5237 and #5239. Checked #1062, input hashes and parent code. No scores for this contrast yet. Instead of switching roles or following a match to another return, keep every focal call fixed and compare the same cue against both neighbours. Conditioning on a disagreement with the earlier neighbour would guarantee zero earlier hits.

## Rebuild

Use the [three files, SHA-256 checks and date/tag/flag table](../count-roles/plan.md#inputs-and-split) verbatim. All marked sections on 2014-04-16, 24, 29 and 2015-03-02, 19, 26, 31 are spent. Keep all views including S06 by date even with incomplete dates. No training, reservation or independent split. Repeated animals possible. Credit and terms there apply. No raw rows to publish.

Use [T-3092's restored reconstruction and strict exclusions](../count-roles/plan.md#reconstruct-the-disagreement-table) including **agreements**. In S19A group by tag and REC, replacing sw061b00 by the unique S01 sw061b REC at equal decimal TsTo. Sort Focal 1.0 by TsTo then file line. P and Q are consecutive such marks. End is start plus sum of the first nClicks−1 positive ICIs (up to 40), else start plus Duration, Python float seconds. Require 0 < start(Q) − end(P) ≤ 30. Pick Focal 0.0 A with latest end strictly inside that gap, highest line on ties. Skip absent cues. Check 991 gaps, 406 cues and 156 disagreements.

Keep the single tag per date in the linked table, then reject in order any P,A,Q ending at or after flag minus 30 s, incomplete intervals, either side of any S19A pairs.csv link, P or Q with equal count and prefix length on another same-date focal tag and all corresponding intervals differing by <2 ms, then A starting at or before P's end. No replacements. Primary additionally excludes any other A row in the section intersecting the open gap (start < Q start and end > P end), to avoid choosing the cue nearer Q by construction. Also show strict without this last guard.

## Decision

At Q onset compare A's count class (≤3, 4, 5, 6, 7, ≥8) to Q's final class, and as controls to P's class and repeating P to predict Q. Score only annotated returns through their last mark. This is a retrospective test of match direction. As T-3378 shows, even selecting a completed cue can require later marks. No live forecast, verified attachment, separate animals, hearing, silence or propagation claim. No clock offsets within tag. Pooled A, competing clicks, echoes, uncertain boundaries, missing marks and unmeasured common activity remain.

Sum D = matches to Q minus matches to P. Link consecutive retained triples only where Q is literally the next P. In each maximal chain sum the last Q hit minus first P hit as boundary (including singleton chains). Interior I sums, at each shared focal row, hits for the preceding A minus hits for the following A. Thus D = boundary + I. Unchanged A classes there must cancel. Count opportunities and both directions separately.

Rotate A classes by every cyclic shift including zero in Q time order (then line) within tag and restored section, preserving focal history, local frequencies and cyclic cue order. Compare D and I with sums of section means and give attainable ranges separately. Prediction requires D and I both positive and above their respective means, also after dropping each represented date. Any nonpositive contrast fails the corresponding directional prediction, lack of variable interior support throughout leaves that comparison unidentified. Report changes under the relaxed guard. No significance or absence claim. This audit resolves whether the observed directional margin needs interior matches, passes no progress check and cannot measure sensitivity to actual copying.

Run `python3 -I experiments/count-roles/sides.py DATA` with the parent inputs. Recount from focal vertices and calculate expectations independently from frequencies. Next seek continuous localized pairs with changing cues on both sides and independently observed recipient history.

## After scoring · 31 December 2026

The upstream [fault list](../../tools/known-faults.md) and synthetic contrast instruction arrived with the updated checkout. No eligibility or scoring changes. The date map unifies alternate spellings, S01 provides section names only, and no movement, Whale number, IPI or notebook prediction enters. The release and overlap screens reduce contamination. Focal may track loudness, and shallow gaps remain unknown. The [two missing clicks](../../theories/current/ending-sound.md) concern S01 lines 52 and 129, matching S19A lines 52 and 129 by onset. Neither appears in the retained triples of either screen.

As a post-score check, take five nonoverlapping complete marks B,A,B,A,B on sw061b in one section starting at 0, 2, 4, 6, 8 seconds with 0.1 s intervals and no links or disputes. Counts 4,5,5,6,6 gave D = 2 and I = 1 against rotation means 0.5 and 0. Five clicks throughout gave two zeros. The interior contrast can distinguish the first example. Two such changing chains in separate sections on separate dates would also survive either date deletion.
