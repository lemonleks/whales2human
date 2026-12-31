# Can the ambiguous comparison actually reverse?

T-5216 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Local exploratory extension. After the [absolute error test](absolute-plan.md)
the upper bound of .110920497 on the 283 always-eligible calls exceeds
the pooled .099181408. The reassignment minimizing gain still gives
lower error with labels. These are different objectives.

Try to **increase absolute error with tempo**, using the same 283
targets and all training calls from the two equivalent full repairs.
Hold the 283 fixed. Keep every date and type quota intact, including
those of training rows outside the target set. Score on six dates
with equal weight. Compare with a single pooled model as before.
Stop at a feasible counterexample with labeled error at least as high
as pooled, or after ten complete passes over all unequal labels per
start from the listed and the previous adverse assignments. Shuffle
all pairs within date and type each pass using Python seed 5216.
Accept increases over 10⁻¹². Stop each start after a pass without an
improvement. Refit the final case exactly. Keep one cycle list for
replay. If neither start produces a counterexample the comparison
remains open. There is no empirical calibration of such errors.
