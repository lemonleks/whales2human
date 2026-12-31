# Can two clean detector splits reuse the same background?

30 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods audit

[Recording split check](https://github.com/DenisSergeevitch/whales2human/pull/4545) follows links through omitted intermediaries. Here the proposed transfer is to a **new draw of background noise** after a joint decision rule was calibrated with both detectors. If either detector used that draw in calibration, evaluating the joint rule on another view of it cannot demonstrate this transfer. Pairing variants on a draw inside evaluation is intentional. We audit provenance before scoring. No detection outcome, field recording, behavior, animal assignment, date split or listener response enters this audit.

## Context already seen

- [Pulse removal plan](https://github.com/eugeneasib/whales2human/blob/84932189bb565f0b021233344b4bd9ac909b1c64/experiments/rhythm-delay/third-plan.md) and [report](https://github.com/eugeneasib/whales2human/blob/84932189bb565f0b021233344b4bd9ac909b1c64/theories/current/rhythm-delay.md#nearest-versus-third-on-a-new-panel) in #5118 describe an evaluation with 500 synthetic backgrounds and 438 windows per background. The 12 development backgrounds are separate. Development is not assumed to be calibration.
- [Cutoff plan](https://github.com/eugeneasib/whales2human/blob/f197f832ed9e44f75790dfc72182f6ad5fab0d68/experiments/joint-rescue/cutoff-plan.md) and [calibration replay](https://github.com/eugeneasib/whales2human/blob/f197f832ed9e44f75790dfc72182f6ad5fab0d68/experiments/joint-rescue/cutoff.md) in #5116 use 4,000 indices per cell, two panels and four arms per panel. The same indices recur within panel. This calibration replay assesses no test windows. See also [#4992](https://github.com/DenisSergeevitch/whales2human/pull/4992).
- Only these published designs and counts motivate the view multiplicities. We have no cross-study identity map and assume no actual overlap. No code, waveforms, labels, seeds or scores are imported. Recount each design's views using artificial keys. A panel/index key need not be an independent draw. None of the counts establish field independence.

## Fixed comparison

Construct two fictional detector families A and B. A has 438 views per local background, B has four. Either could in principle be used in both calibration K and evaluation T. Use four local backgrounds per family and assign two to K, two to T, with every local variant staying together. Each family passes its own split check. Assume the four A and four B keys describe the same four original draws through a one-to-one mapping. Different keys can refer to a copy. Matching numbers alone are unreliable. All combinations below are constructed examples. The candidate counterexample is known by design.

1. For both families assign local keys 0 and 1 to K. First match equal keys, then exchange 1 with 2, then exchange both halves. Predict zero, some, then all original draws shared across K and T, with unchanged local counts and no window ID shared. Contrast a negative control with numerically equal keys but documented separate pools. Within T, repeated variants must still count once per original draw.
2. Enumerate all choices of two K keys in each family and all bijections. Count distinct original draws touching both parts, test draws untouched by calibration, and T windows on shared draws. Report denominators. Compare the family-only check to the joint audit. Cross-check by marking the original draw of each test view in a separate calculation. Repeating each view or changing key order must not change the root count.
3. For each configuration expose every subset of links. Given a verified bijection and no further restrictions, let c be the known cross-part links. Of n unmatched keys on each side, a and b are in K on sides A and B. Test the proposed exact limits c + |a−b| and c + min(a+b, 2n−a−b) against all compatible bijections. Each link represents one original draw. Count certain conflict (lower > 0), possible conflict (lower = 0 < upper), and guaranteed separation for this mechanism (upper = 0). Give the same counts after collapsing repeated partial maps. With no verified pool relationship and no witnessed conflict, return insufficient information. Do not treat absence of a match as proof of separation.
4. Insert a discarded cache copy between two aliases. Link before filtering. Removing its history must leave uncertainty unless other evidence already proves conflict. Reject duplicate mappings, unmatched identifiers outside the roster and incomplete variant coverage. Retain detector failures. No movement, fitted threshold, score or outcome determines a split.

The rival claim is that separate split checks and matched counts ensure joint separation. A shared draw despite those checks defeats it. Any disagreement of the two counts, an incorrect bound, a missed guard or a false clean decision fails the corresponding audit. Require exact integer equality. No sampling inference, tuning, biological claim or change in discovery status. Counts of configurations depend on the constructed grid. More general reuse such as overlapping sections of random streams, mixtures and many-to-many links requires grouping all shared ancestors first. Preserve development and both independent tests separately in any application.

Run from the repository root with Python 3.11+ and the standard library.

```sh
python3 -IB experiments/recording-split-check/background_split.py
```
