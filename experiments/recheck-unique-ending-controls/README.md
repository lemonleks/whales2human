# One use per control in T-42

2026-12-31 · @SeiOkami with OpenAI Codex · [#5268](https://github.com/DenisSergeevitch/whales2human/pull/5268) · [Frozen plan](plan.md) · [Parent result](../../theories/failed/overlap-ending.md)

**One-use matching kept all 132 published Dominica cases.** Across all maximum assignments in the published graph, the difference in early-ending rates ranged from −2.27 to +1.52 percentage points. The largest difference was 114 early endings after an entry versus 112 at distinct controls, below T-42's +10-point effect gate.

An early ending meant at most two more annotated focal clicks after another marked role entered. The original analysis gave each target the mean result of up to three matched controls, with 114/132 early endings against 114.83/132 expected (−0.63 points). The graph lists 337 edges to 297 distinct reference codas. Of these, 35 appeared on more than one candidate list and six were also focal codas. The assignment that follows the published control order without reading outcomes gives 114/132 versus 116/132 (−1.52 points).

**The −1.52 points come from one assignment.** Following a suggestion from @sergey-nechaev on [#5268](https://github.com/DenisSergeevitch/whales2human/pull/5268), we also gave each full one-use assignment equal weight after seeing the result. The exact mean was −125/198 percentage points (−0.6313), the same as the original average over each target's controls. The choice of order can therefore move the single estimate even though the mean here stayed fixed. This weighting describes the graph and need not describe how controls would be sampled in the field.

To reproduce that mean from the pinned manifest, connect two focal rows whenever they share a candidate control row. The 109 connected components contain at most three targets each, counting singletons. Within each component take the Cartesian product of the candidate lists and discard tuples that repeat a control. Average the sum of target minus selected control outcomes over the remaining tuples, using the outcome at each target's own click position. Sum the 109 averages and multiply by 100/132. The component choices are independent under equal weighting of full assignments, since they share no controls. This gives the mean without a random seed. The prespecified bounds remain the decision criterion.

| Check | Distinct controls assigned | Smallest and largest contrast |
| --- | ---: | ---: |
| One use per control | 132/132 | −2.27 to +1.52 pp |
| Remove controls also listed as focal codas | 131/132 | −2.29 to +1.53 pp |
| Omit 2 March 2015, the largest date | 57/57 | −5.26 to −1.75 pp |

The minimum witness paired 114 early endings with 117 controls that ended early. The maximum paired 114 with 112. These witnesses select controls using the observed outcomes. The outcome-blind choice was used for the ordinary comparison. The dated omission checks put the upper bound between −1.75 and +2.36 points. The known missing-click rows 52 and 129 in [#2698](../../theories/current/ending-sound.md) had no edges or target/cue entries in the published graph.

## Reproduce

From the repository root, with Python 3.10 or newer and Git:

```sh
python -I -B experiments/recheck-unique-ending-controls/score.py
python -I -B experiments/recheck-unique-ending-controls/check.py
```

Expect `primary bounds: -3 to 2 over 132 pairs` and `Independent primary: 132 assigned, sums -3 to 2`. The scorer uses shortest augmenting paths in a residual network. The independent verifier uses integer rectangular assignment, followed by a direct edge and outcome check if the same private JSON path is given to both programs with `--witnesses`. The primary graph and both sensitivity graphs have feasible witnesses for each displayed extremum.

The only input is [T-42's published Dominica manifest](../overlap-ending-dominica.csv), Git blob `e325cfd019d4cf9d34087abb77ee57c7d9791593`, from [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma and colleagues, Project CETI and the Dominica Sperm Whale Project. Git provides the same blob in a sparse or ordinary checkout. Earlier T-42 findings, sources and credit stay in [#42](https://github.com/DenisSergeevitch/whales2human/pull/42).

This exact range covers choices among the published controls on six reused dates. The full eligible pool, missed or mislabeled clicks, disputed role assignments and unverified sound paths could change the comparison. A new study would need independent annotations of the cue, reference opportunities and focal ending.
