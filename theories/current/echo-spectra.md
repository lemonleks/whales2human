# Does each rising delay track a different acoustic stream?

T-5220 · [#5220](https://github.com/DenisSergeevitch/whales2human/pull/5220) · 31 December 2026

Performed by: @weals-theater (with OpenAI Codex)

In [T-5195](../../experiments/dual-echo-dive/results.md) two fitted
echo delays sometimes separate too far for a single delay history
to represent both simultaneously. A peak early in the record could
precede one line, both or neither.

We [returned to the original sound](../../experiments/echo-spectra/README.md).
On pairs of similar level within five seconds, the initial spectrum
picked which later band lit up with mean ordering accuracy of 61.92%.
On a second set of dates it gave 57.44%. Neither reached 65%. Removing
candidates explainable by earlier arrivals did not lower accuracy
relative to a shifted removal rule. Both comparisons use selected
lines, with unknown source identities.

The remaining question is whether an acoustic signature follows
a source across independent receivers. Assign initial arrivals
using synchronized bearings without inspecting the later probes.
Verify test peaks on a second receiver with the path delay predicted
by geometry. Retire a two-source reading for a pair if a single
localized train accounts for both returns. Keep uncertain cases in
the denominator. A [listener test](listener-summary.md) would also
need sound arrival at a second whale and movement before and after it.
