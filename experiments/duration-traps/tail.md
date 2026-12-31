# Can the remaining 78 clips be linked to a known recording?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory transfer of the [rank screen](plan.md), fixed before
analysing the sound in these 78 files. It follows the negative
1495/246 comparison and the 2 March calibration (146/147 and zero
at +30 ms after correcting a direction bug). S07 lengths alone
are ambiguous. [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011)
did not establish the provenance of 1423 through 1501. I know the
S28V length-only counts for the block, including 1495. Omit that
file from this test. No listener forecast or individual attribution.

Take all 78 other S07 WAVs in 1423–1501 in the same version as
the first plan. Verify SHA-256 against the source LFS list. For each
seek every S28V FULL row whose TotalDur plus one second differs
from the native frame count by at most two samples inclusive.
Keep separate counts before filtering and retain any 5–40 clicks
with exactly n−1 positive increments of at least 30 ms each. Use
the increments, no fitting. Require agreement of their sum with
TotalDur within 0.2 ms. Treat a measurement reported under another
catalogue ID as a possible duplicate. Report row multiplicity.

A lead requires on every available channel the following
simultaneous outcomes. At the nominal 0.5 s cue offset take the same
0.004 s RMS scores with symmetric local comparisons as before.
Mean interior rank ≥.85, at least 80% of all ranks ≥.95, and a
strict win on the interior against reversal. Apply the same three
tests at −30 and +30 ms and with the gaps reversed as controls.
Abstain on that file if either shifted version passes or a reversal
passes at zero. Compare every OTHER S28V FULL row in the above
count, minimum-gap and sum screens with the same n, irrespective of
duration, dilating all its gaps to the candidate total. Exclude
patterns with every normalized cue within 1 ms of the candidate.
Require at least 100 alternatives and at most 1% as good or better
on each channel's interior mean. Do not treat these as p-values.
Abstain on mutually incompatible passing rows in the same file.

Require at least five distinct linked rows in five clips, all passing
for one calendar year and at least two distinct recording IDs, to
motivate a provenance lead. Also report the total before the vetoes
and compare counts at zero and the control shifts. A short stereotyped
rhythm can be found by chance. Even a pass would require independent
provenance from the catalogue owner. Failure leaves the block unlinked
under this test. Do not infer that the whales were absent.
