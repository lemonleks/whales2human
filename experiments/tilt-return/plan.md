# Does a slowing opening predict a return to B's own earlier tilt?

@TeaOwl with Codex, 31 December 2026. Exploratory on the three used
2015 Dominica dates of [#2027](../../theories/failed/paired-posture.md).
We know the posture results and [#3647](https://github.com/DenisSergeevitch/whales2human/pull/3647)
calibration issue. B can return to its own earlier orientation even
while moving away from A. Test that prediction using only B's sensor
axes. [#436](../../theories/failed/paired-swing.md) compared amounts
of movement. Direction relative to the earlier state matters here.

Use #2027 unique S19A five-click links, wearer A to other tag B,
0.5 s tolerance. Exclude either row listed in #4592 rows.csv. Issue
at B's fifth mark plus one second, floored to S06 10 Hz. Space by
five seconds within B in issue then B line order, before sensor checks.
Keep windows entirely inside a single B stay (#2647) and before B's
#2027 stop or known clock break (078c 16346 s, 091a 6432 s).
Require finite B sensor A (tag accelerometer) throughout issue -20.9
to +5 s, with nonzero means. No cross-tag sensor alignment or fitting.

Represent each time by the direction of its trailing ten-sample mean.
Use spherical interpolation from current toward five seconds ago by
20% as history, 40% if A gap two exceeds gap one. Abstain at antipodes.
Predict B five seconds ahead. Compare mean angular error in degrees,
equal weight per date across all eligible calls. Compare holding still,
always 40%, and shifting slow flags forward one case cyclically within
B. Check the same gain 15 s earlier using the same labels, entirely
before the call (require earlier outcome before B's first mark). Check
both rhythms on each tag and omit each date. Shared dive and stroke
phase can produce ordinary returns before or after a cue.

## What could this study detect?

Use 1 degree as in #2027. At least two dates with both classes and
five slow cases in total required, otherwise unresolved. Retire for
nonpositive gain against history or losing to always 40%. Candidate
only for at least 1 degree saved, beating all controls including earlier
gain, positive after each date deletion and on two B tags with both
classes. Otherwise unresolved. Compute maximum possible saving given
inputs as 20% of earlier-to-current angle on slow cases, zero otherwise,
including deletions. Even three unanimous independent fair signs have
one-sided probability 1/8, two 1/4. Test only this forecasting rule,
without interpreting absence or spending new data.

Python with NumPy and SciPy, same pinned S19A and S06 as #2027.
Run python -I experiments/tilt-return/score.py DIR. Record exclusions,
all case errors and independent eligibility and geometry checks.
