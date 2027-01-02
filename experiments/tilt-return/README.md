# Replay T-5386

[Report](../../theories/failed/tilt-return.md) and [plan](plan.md).
Use Python 3.11+, NumPy and SciPy from the repository root. Put the
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged table dswp-2014-2016-retagged-maor-2025.csv in DIR/S19A.
Field collection by DSWP. Dataset terms unclear, link only. Put the
[Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
sw15_TAGprh10.mat files for 078a/c, 090a/b and 091a/b in DIR/S06
(CC BY 4.0). The [reader](../paired_swing.py) checks SHA-256 against
[inputs](../inputs.sha256) and [recipient pace](../recipient-pace.sha256)
using the legacy S14 key for the identical CSV. No manual steps.

~~~sh
python -I experiments/tilt-return/score.py DIR
python -I experiments/tilt-return/check.py DIR
~~~

Use [#2027 links](../paired_posture.py) with the same [clock offsets,
role and interval rules](../paired-posture-plan.md). Screen the
[77 flagged rows](../s19a-rows/rows.csv) after pairing. In B issue order
keep the first case at least 50 ticks after the last retained one.
Before scoring require the entire window from
issue minus 209 through issue plus 50 (inclusive, 260 samples) inside
one [stay](../nose-axis/stays.csv), before known B breaks and stops.
Use the tag-frame A matrix, with trailing ten-sample means ending at
issue minus 50, issue and issue plus 50. Repeat 150 ticks earlier.
Clock and pairing screens use retrospective annotation. No outcome
enters the prediction. The rotation control wraps within each B tag
after exclusions and includes a singleton unchanged.

Compare with [output](output.txt). Case rows give B tag, A and B lines,
slow flag and eight degree columns in summary order, starting at history.
Hold uses the current direction, always uses 40%, gain subtracts
cue error from history, earlier is the pre-call gain and ceiling is the
maximum saving for this input. Summaries give count and slow count for
tags and dates, then equal-date averages and single-date deletions.
The checker shares input parsing and stop constants, independently
enumerates partners and windows and checks all 57 rows by rotation
around the arc normal and chord distance. Expect counts 4, 40, 13
and the same equal-date line to six decimals.
