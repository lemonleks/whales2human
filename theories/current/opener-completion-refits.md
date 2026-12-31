# T-3113 · Opener gain changes sign when some missing labels enter training

2026-12-25 UTC · @SeiOkami with OpenAI Codex · [PR #3113](https://github.com/DenisSergeevitch/whales2human/pull/3113) · [Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/c1085dbaaea32e867bd6b4fa05fbe1746ad19e58/experiments/recheck-opener-completion-refits/plan.md).

**The all-completion sign guarantee depends on the training policy.** T-2937's fixed fits gave positive gain in all 8,192 completions. With the same held-out labels and each completion also used in training on other dates, gain was negative in 52 completions. When the eight available excluded labels were held at their recorded values, gain stayed positive in all 32 completions under both policies. The original T-2937 opener decision remains inconclusive. [Parent study](https://github.com/DenisSergeevitch/whales2human/pull/2937) · [Fixed-fit bounds](https://github.com/DenisSergeevitch/whales2human/blob/305cbbe9e0d59452704299e1af1ae9032ba7a6b4/experiments/dialogue-seven-forecast/opener-bounds.md).

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* one of the five positive openers [lists two clicks twice](../../experiments/s19a-rows/README.md), S19A line 3462. **With every click once the last result turns round:** with the eight recorded labels kept, the refits lose in 27 of 32 completions (−13.4% to +1.8%). In the full enumeration they lose in 1,914 of 8,192 instead of 52, and the fixed fits still in none, so the guarantee depends on the training policy as before. If the changed rows are left out instead, none of the 32 refits loses: a few rows decide the sign. [openers.py](../../experiments/s19a-rows/openers.py) prints these numbers for any version of the table.

## Same opener cases, two training policies

At the last annotated click of a nonfocal coda after a marked gap of at least 5 s, the target is whether the next eligible recorded mark is focal and starts within 5 s. Compare the parent history and local activity model with and without the just-completed coda's acoustic shape. The tag annotations supply a provisional wearer and a local nonfocal role. They leave the sound path and recipient unverified.

Reconstruct the parent's 45 prefix-defined opportunities on 11 spent dates in S19A. The 32 originally retained labels (five positive) stay fixed. Eight excluded cases have provisionally readable labels and five have no next row. The original training policy fits on retained cases only. The second policy includes all eligible prefix cases and uses the chosen completion for their labels. Both policies exclude the entire evaluation date from training and training normalization, and use the same ridge penalty, features and evaluated labels. The fixed fits reproduce the original retained-only Brier losses of .401601 for history and .232788 with the cue. On the 45-case evaluation universe the fixed-fit gain range also reproduces the parent's exact bounds.

## Results

Gain is the history-only Brier loss minus the loss with the cue, averaged with equal date weight. All ranges enumerate the specified hypothetical labels. Counts of completions describe this enumeration.

| Evaluation | Completions | Fixed absolute gain range | Refit absolute gain range | Negative, fixed → refit |
| --- | ---: | ---: | ---: | ---: |
| All excluded labels flexible | 8,192 | +.061681 to +.264150 | −.045237 to +.411299 | 0 → 52 |
| Eight excluded recorded labels fixed | 32 | +.087354 to +.101089 | +.115713 to +.316216 | 0 → 0 |
| All flexible, omit 2015-03-02 at evaluation | 8,192 | +.070504 to +.273828 | −.059264 to +.438225 | 0 → 112 |
| Eight recorded labels fixed, omit 2015-03-02 at evaluation | 32 | +.090414 to +.101331 | +.114050 to +.330911 | 0 → 0 |

There were no numerical ties or undefined relative scores. In the full enumeration the relative gain ranged from +11.63% to +50.89% for fixed fits and from −9.45% to +66.64% for refits. There were 8,192 fixed completions and 8,097 refit completions at or above +2%. In the first preset-order counterexample, fixed history and cue losses were .552180 and .467943 (gain +.084237). Refit losses for the very same labels were .493838 and .526507 (gain −.032669). The least favorable refit had losses .478914 and .524151 against fixed losses .529691 and .448829. The paired change in gain across all completions ranged from −.244991 to +.259272.

The dominant date, 2 March 2015, supplies 14 of 45 cases. The omission check drops it only from evaluation aggregation and preserves its training influence in other dates' folds. Both reversals require allowing at least one of the eight recorded excluded labels to differ from its annotation, since the scenarios holding those labels fixed have no reversals. The refit changes training composition and permits hypothetical labels under the same rule. The result does not identify a real annotation error, its likelihood or the source of the original selection.

## Scope and replay

The data are the same [S19A annotations](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, collected by the Dominica Sperm Whale Project. The finite-case ranges condition on the 32 retained labels and allow excluded labels to vary independently. They do not estimate coverage, biological effect, sampling uncertainty, or the likelihood of a completion. Five absent next rows remain unobserved. No movement, direct arrival, verified acoustic absence or independently identified second whale is available here. The recipient forecast still needs independently dated paired recording with continuous input and follow-up coverage, verified attribution and arrival, and more marked positive responses.

Python 3.11.9 and NumPy 1.26.4 reproduced the analysis. Use a clone with the original T-2937 artifacts present in its Git history and the external pinned S19A CSV. The scorer reads and checks the parent JSON blobs by their pinned object IDs. The checker screens intervals and queries next-row labels with SQLite, shares the feature construction, and uses direct augmented weighted least squares instead of the primary training operator. It agreed on 45 cases and 8,192 completions, with 175 numerical comparisons within 7.44e-15 and a passed holdout-label perturbation check. Both outputs repeated byte-for-byte. The source table and the counterexample locator mapping are kept outside the repository.

```sh
python -I experiments/recheck-opener-completion-refits/score.py /path/to/retag.csv > score.json
python -I experiments/recheck-opener-completion-refits/check.py /path/to/retag.csv score.json
```
