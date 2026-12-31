# Can independently plausible caller changes still undo an advantage?

T-5216 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[Keeping 466 calls eligible](../../experiments/caller-quota/README.md)
on fully repaired [S19A](../../SOURCES.md#s19a-retagged-deployment)
fixes almost all the training means. Under [T-4910's quotas](caller-repairs.md)
at least 93.73% of the gain from opening tempo then survives.
Error with labels is at most .073446 against .080676 after pooling
names within type.

Taking the 283 calls that always qualify lets more training labels
vary. Changing 138 other labels [reverses the ranking](../../experiments/caller-quota/adverse.txt)
on these six dates, .099513 against .099181. No target or target
label changes. The reversal fails with equal call weights. It depends
on outcome-chosen swaps with no acoustic validation.

**Next test.** On new dates use independently measured arrivals and
explicit echo and attachment alternatives to delimit possible callers
in training and test. Before viewing final gaps, select targets that
have two training examples under every assignment. Keep their dates
and weights fixed. Compare absolute error with opening tempo against
the same fit pooling names within type. A feasible assignment making
the labeled error at least as high would refute a universal advantage.
A positive lower bound on the difference would establish robustness
to that declared uncertainty. Neither outcome establishes an online
forecast, since length and type may depend on the ending.
See the [ending guide](ending-guide.md).
