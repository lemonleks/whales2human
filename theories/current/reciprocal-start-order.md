# T02 · Could both tagged callers start before the other call reaches them?

**Inconclusive.** Holding all four rows out of the clock fit recovered five close pairs on 1 April 2015, compared with zero under the original row-parity split. One pair shared a mark with another annotation. The four remaining pairs lacked enough prior calls to check the sources independently under the planned rule. No pair qualified for the two local arrival-order tests.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired there are six such pairs instead of five. The sixth lacks enough prior calls, too, so still no pair qualifies.

@SeiOkami with OpenAI Codex · 2026-12-25 · [#3002](https://github.com/DenisSergeevitch/whales2human/pull/3002) · [first plan](https://github.com/SeiOkami/whales2human/blob/12f31c56c929e7b5695d859ea5ecbaa92bfd916e/experiments/recheck-reciprocal-start-order/plan.md) · [pre-score amendment](https://github.com/SeiOkami/whales2human/blob/35b86b5b4112d6a9d35f0d967f92d127f348e8ec/experiments/recheck-reciprocal-start-order/plan.md#calibration-amendment-before-scoring-2026-12-25)

[W03](../../discoveries/paired-starts.md) used a same-recorder margin to ask whether the later voice could wait for click two. [#81](two-tag-order.md) looked for an order reversal across two tags using a timing-based source screen. Here the question is whether **either start could be a direct response to the other's first click**. Each tag provides its own elapsed interval between the wearer's annotated onset and the other's annotated arrival. With secure source labels and first paths, if both own starts come first by more than the error budget, neither could be such a reply. The audit links the click tails and checks caller credit with prior pulse-spacing references, leaving the first mark out of both checks. It would then challenge a veto by looking for plausible earlier marks on the receiving tag.

## Where the sample ran out

| Tag pair | Original matched links | Matched links without parity restriction on unused rows | Joint-holdout nominations | Bracketed and uniquely linked pairs | Within 150 ms on both tags | Source-qualified pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 119a/b | 32 | 35 | 0 | 0 | 0 | 0 |
| 078a/c | 0 | 0 | 0 | 0 | 0 | 0 |
| 090a/b | 14 | 15 | 0 | 0 | 0 | 0 |
| 091a/b | 33 | 35 | 5 | 5 | 2 | 0 |
| Total | 79 | 85 | 5 | 5 | 2 | 0 |

The two comparator link counts sum over calibration folds. Neither comparator produced a pair of nearby starts with opposite wearer credits. The amended roster contained ten distinct linked calls. All five quartets had mixed row parity, so the original rule would have removed all five even if the other gates passed. None of the 30 s shifts yielded a quartet under the joint holdout, and none yielded a matched link in either original diagnostic. That shift checks link specificity. It cannot validate a caller label.

One of five candidate pairs failed the shared-mark check. In the other four at least one wearer had fewer than five eligible prior calls after excluding possible cross-tag copies and requiring enough measured pulses. All four therefore abstained before testing the signature separation or timing margins. Dropping the 31 March–1 April encounter group leaves zero pairs. Dropping either other group leaves all five, with the same abstentions. With zero source-qualified pairs, local margins, earlier-path outcomes and uncertainty about reply timing are unscored. The annotations provide no estimate of how often rapid replies occur.

## Input and replay

[S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, and the Dominica Sperm Whale Project, supplies the annotations. The study uses only the project attachment intervals derived from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2. Both programs check the retag CSV hash and attachment metadata Git blob. No audio or source rows are included. All recordings were used before. The scripts independently enumerate tail correspondences and calibration rosters, using decimal arithmetic in the scorer and exact fractions in the checker. The checker confirms all five abstentions and both comparator link counts directly from the pinned inputs.

```text
python -I experiments/recheck-reciprocal-start-order/score.py /path/to/retag.csv
python -I experiments/recheck-reciprocal-start-order/check.py /path/to/retag.csv
```

Recover continuous audio from both attached tags with separately validated caller signatures and an annotation of the earliest wavefront in each view. A tag's local clock can then test the two causal orders. A missed direct arrival, a similar second source and earlier cues remain plausible with these annotations.
