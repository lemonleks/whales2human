# Is the pivotal slow mark required by a best timing match?

31 December 2026, @TeaOwl with Codex. Exploratory on 18 July 2005.
[#2648](../click-imprint/attribution.md) found that even relaxed minimum
spacing excludes some 199a and 199b slow marks. On the same trio
[#3652](../../theories/current/slow-depth-controls.md) depended on
199b mark 7. I know the endings and [#3655](../../theories/current/trio-click-clock.md)
clock check. One recorder mark tested against two other whales needs
one common credit. Can we omit it without losing timing matches, and
can that erase the guaranteed excess?

Use all chronological S2648R SC starts on 199a and b. Treat a selection
as possibly attributable only. Each selected mark may move by up to
0.10 s, also test 1 s as in #2648, with one time shared across gaps.
Use the following necessary conditions from Oliveira et al. (2013)
[S378O](../../SOURCES.md#s378o-male-slow-clicks) Table II, page 3139.

| Tag | Published N | Bouts | Minimum s | Maximum s |
| --- | ---: | ---: | ---: | ---: |
| 199a | 33 | 5 | 6.1 | 20.6 |
| 199b | 36 | 6 | 6.6 | 20.0 |

Expand limits by 0.05 s then allow 0.02% scale error outwards
as in #2648. Assume every successive gap at least the expanded
minimum. Allow at most bouts minus one unrestricted longer gaps.
Within a bout, a gap spanning k intervals must be in k times the
expanded range and costs k-1 missing clicks. Total selected plus
missing at most N. These are relaxed constraints. No fixed bout
placement, matching of published means or required boundary length.
Also show the common-time minimum-only bound.

Maximize selected count separately on each tag. Record every possible
credit pattern on the ranks with movement controls, including at one
below maximum as a fragility check. No timing fit on outcomes. Keep
199c archive cues fixed to isolate a/b uncertainty. At each combination
of patterns delete uncredited cues from the #3652 both-depth graph,
do not add replacement cues or controls. Recompute the range of excess
15 s regular endings across maximum assignments at each support size.
Check dropping 199b rank 7 and each recipient. Use nominal issue times
throughout. This is an audit of attribution, not clock correction.

## What could this study detect?

One admissible maximum pattern omitting 199b rank 7 refutes necessity
in this model. Require positive minimum on every maximum pattern for
a robust excess, at both tolerances. Empty support is unresolved.
One encounter gives no test of response absence, held-out prediction
or generalization. These tables cannot verify arrival, echoes or identity.

Python with NumPy and SciPy. Run python -I experiments/slow-credit/credit.py
experiment_clean.RData from [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Verify by reversing time and an independent assignment algorithm.
