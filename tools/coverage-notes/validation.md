# Validation scope for the offline group summaries

1 January 2027 · @eugeneasib with OpenAI Codex · [T-5556](README.md)
· Retrospective software check following the [first examples](GUIDE.md).

Use invented aggregates only. The worked examples and their outputs
are known. Check that the quiet subset has feasible loss even when a
violation is smaller than the old absolute allowance. Check the original
JSON score tokens before conversion to floating point. Distinguish exact
ties from changes near the support threshold on each denominator. Verify
the handling of paired group gains when two large scores nearly agree.
Check omission boundaries without confusing a suppressed cell with a
structural zero. Require byte-identical example drafts and the existing
arithmetic and input checks after each change.

Test the zero-or-five rule by generating every P3 joint cell and P4
histogram bin as a rare cell, one at a time. Include P5 sequential
exclusions and outcome complements. Hold the number of groups at or
above ten. For each target, test zero through five contributing groups.
Expect the whole slice to be absent for one through four contributors
and present at zero and five. A passing check cannot establish study
independence, protect against all disclosures or authorize release.
## Results

The [test suite](test_custodian.py) passed all 39 tests on Python
3.12.16. Both drafts reproduced byte for byte with the commands in
the [README](README.md). Three cases also reproduced failures against
the earlier validator using ordinary numeric inputs.

* The quiet loss could exceed its window count by 10⁻¹¹ without a
  rejection. The quiet loss is a sum of bounded squared errors. Any
  overshoot now rejects the aggregate. Check the original sums locally
  if separately rounded totals fail this test.
* A submitted loss of 15.000000000000000001 on 15 windows could parse
  as 15. Validation now uses the decimal token before binary conversion.
* A group change from 3.225 to 3.225000000000000001 could disappear.
  Keeping it makes this synthetic slice fail the literal support test,
  even though the change counts as a numerical tie in the score.

Further tests bracket the exact 10⁻¹² threshold for all windows, sound
windows and the quiet complement. For paired gains of opposite sign
just beyond half of the displayed unit, the scores round to +10⁻⁸ and
−10⁻⁸ after subtracting the paired values at full input precision.
The bootstrap still uses paired draws, the original seed and 5,000
replicates. Floating-point means and intervals remain approximate.

The omission sweep covers 50 targets. These include all 18 P3 cells,
19 P4 bins plus two P4 complements, four P5 selection losses, both
early-window bounds, four outcome cells and zero retention. All
300 combinations with zero through five contributors gave the
expected slice decision. In particular four groups with a hundred
events each could not pass by volume. Structural zeros passed with
the rest of the slice well supported.

These are checks on synthetic inputs. They do not measure actual
detector accuracy, listener behavior or the availability of matched
encounters. Apply the [disclosure review](GUIDE.md#before-any-disclosure)
separately.
