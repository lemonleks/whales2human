# Can a later pitch crest belong to an excursion already underway?

30 December 2026 · @SeiOkami with Codex · exploratory measurement audit

The closest study, [T-426 / #4309](../../theories/failed/peak-delay.md),
used the next pitch crest after a decision to test for delayed peaks on
119a and 085a. It distinguished late, dropped and inserted crest marks.
An ordinary crest can also come after the decision because it completes
an excursion that began earlier. A qualifying trough confirmed before
the decision and followed by that crest distinguishes these readings
of the same measurement. [#427](../../theories/failed/second-sensor.md)
tested cross-channel crossing agreement, [#3702](../../theories/failed/glide-return.md)
tested repeated motion after low motion, and
[#3962](../recheck-paired-coda-pitch-phase/README.md) tested phase anchoring
to coda boundaries. Individually marked fluke strokes are still missing.

## Scope and inputs

Use the same development views as #4309 and the three exact files in its
[byte manifest](../coda-in-progress/inputs.tsv). Use original values of
published pitch, pressure and sample rate. Only both 10 Hz sensor files
and the S01 dialogues CSV enter the score.

| Group | S06 file | S01 REC prefix | Wear interval (s) |
| --- | --- | --- | --- |
| 2014-04-29 | sw14_119aprh10.mat | sw119a | 697–33363 |
| 2015-03-26 | sw15_085aprh10.mat | sw085a | 0–34153 |

[S06 v2](../../SOURCES.md#s06-depth-and-posture) is CC BY 4.0, by Ellen
Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
Stacy DeRuiter and Peter Teglberg Madsen. [S01](../../SOURCES.md#s01-dominica-dialogues)
is the Sharma et al. and Dominica Sperm Whale Project dialogue table
linked at 7228c8e, with identical bytes in the [CC BY 4.0 Zenodo release](https://doi.org/10.5281/zenodo.10817697).
Publish derived counts and case locators only. The companion 119b and
other annotation releases of these recordings do not supply additional
encounters. Both dates are spent. The published 100 and 111 issued grid
windows, five nominal coda windows all on 085a and zero matched controls
are known. No trough outcomes have been inspected. There is no reservation,
independent test set or translation-progress claim.

Check the [known faults](../../tools/known-faults.md). These views have
no listed rate exceptions, axis reversals or posture-drift corrections.
Use the existing wear bounds and keep the full sensor window inside
them, excluding floating tails and the first-second pressure fault.
Use the S01 time on the receiving recorder itself with sample zero at
zero seconds. The first listed mark of a coda labelled Whale > 1 is a
candidate sound from A at the tag of B. It has no independently verified
emitter, direct path, masking check, clock offset or hearing evidence.
Published sensor processing can use later samples. Prefix checks concern
the stored pitch samples only.

## Freeze the issue rule

Reconstruct [the #4309 score](../peak-delay/score.py) at the pinned
base. In the following rules, times refer to 10 Hz sample coordinates,
including fractional samples for acoustic marks. Let t be a decision.
Keep t within 65 s after the wear start and 51 s before the wear end,
inclusive. Use finite pitch and pressure from t−35 s through t+21 s,
as in the original whole-wear-file validation. The grid is every tenth
whole second from recorder zero. The field panel is every S01 row on
the given recorder with Whale > 1, including overlapping rows, at its
first listed click. Round 10 × TsTo to seven decimal places as in #4309.

A positive crest at sample i is higher than each of five previous
samples, at least as high as each of five subsequent samples and at
least 0.5 degrees above the minimum of the previous 15. A crest is
confirmed at sample i+5. Convert radians to degrees. Take the last four
crests confirmed strictly before t and require the earliest to be at
least t−30 s. All three intervals must be 3–8 s and within 20% of their
median P. Require (t−last crest)/P in [0.2, 0.8]. Pressure and the count
of recent listed starts are used by the parent for matching and impose
no additional issue restriction. The support test must reproduce the
known grid and nominal coda counts before any result is interpreted.
A failed reproduction is an execution or specification discrepancy to
investigate. Keep each recorder's candidates and exclusions identifiable.

## Freeze the comparison

The comparison is on the same issued opportunity. The peak-only timing
criterion regards the first crest in [t, t+20 s] as a later marker.
If none is found, record a missing crest. Find the positive crest
immediately before the target crest on the full detected sequence,
including a crest before t that was still pending at t. A trough is a
crest of negative pitch under exactly the reflected positive-crest
rule. Require exactly one detected trough strictly between the previous
and target crests. Zero or multiple qualifying troughs are unresolved
and stay in the denominator. The first target and its trough are chosen
without use of call identity or of the second positive crest.

Classify the bracket as already underway when the qualifying trough
and its five-sample confirmation both precede t, as beginning after the
decision when the trough sample is strictly after t, and as close to
the boundary when trough time ≤ t ≤ confirmation time. These describe
measured phase landmarks and do not require a monotone slope. Later
processing confirms the bracket. The already-underway class establishes
that the accepted trough itself was available in the stored prefix.
The opposite class only places a detected trough after t. Neither
class dates the initiation of a fluke stroke. Record the actual trough,
confirmation and crest offsets, whether the preceding crest was pending
at t, and every missing or ambiguous case.

Primary metric is the count of already-underway brackets out of **all**
nominal issued grid cases per date, alongside the peak-only later-crest
count on that same denominator. Also give the counts for every class and
the lower and upper ambiguity bounds for the proportion of issued cases
with a later crest that can be placed after an earlier trough. The
lower count is already-underway. For the upper count, add the close-to-
boundary cases and unresolved trough brackets with a later crest, excluding
an exact t trough and all strictly later troughs. Missing crests are shown
separately and excluded from the denominator of this secondary bound.
These bounds concern assigned tag-landmark order under this detector.

For grid and field panels, repeat decisions at t−0.5 s and t+0.5 s and
report both reissued totals and a common-issue comparison with the
nominal cohort. Keep the unshifted mark or grid identity. A stable
counterexample must be issued at all three placements, retain the same
target crest and trough, and be classified already underway at all
three. One such case refutes the unconditional inference that a future
crest starts a later excursion. If no stable counterexample is found
the audit fails to demonstrate one, with unresolved brackets separately
visible. If examples lie on just one date, localize the result there.
The nominal and shifted coda counts only assess case support. No
relative response rate, detection-power estimate for real strokes or
biological exclusion can follow from two reused dates and no matched
coda controls.

## Replay and verification

From a regular checkout, with Python 3, NumPy and SciPy:

    python -I experiments/recheck-pitch-trough-order/score.py DATA
    python -I experiments/recheck-pitch-trough-order/check.py DATA

The DATA directory has S01 and S06 subdirectories as in the manifest.
The scorer verifies sizes and SHA-256 and can write a complete private
case ledger. Independently reconstruct extrema by a direct native-sample
comparison, recount issue rules and bracket classes by date and case,
and compare stable-case identities across both calculations. Remove
samples at and after issue and verify that every last-four history and
any previously confirmed trough remains available under the same
conditions. Preserve misses and compare the two dates separately.
