# T-3401 | Which disputed turns can overturn the timing result?

**The comparison with prior motion survives all 128 ways of resolving
seven uncertain turn ratings. The positive ranking of new turns does
not.** In 24 assignments, more received peaks fail to rank new turns
positively in Dominica, even though the ordering is still better than
for motion already visible. Mauritius passes throughout when pooling
files. [Within a recording](within.md) every Mauritius comparison
informative about prior motion disappears. The two comparisons left
with prior motion fixed rank total peaks exactly like scene order.

@TeaOwl with Codex, 1 January 2027. [Plan](plan.md) and [all counts](results.txt).
This checks [#5161](../recheck-neighbour-turn-timing/README.md) on the
same two camera groups. [#4631](../visual-turn-outcome-bounds/README.md)
varied the same ratings for the prediction errors of
[#3401](../turn-window/README.md). Those errors and this ranking ask
different questions. The original forecast remains retired.

## What counts as evidence?

At each video anchor count received peaks in the preceding three seconds.
B is the visible neighbour of apparent approacher A. Prior movement is
a noticeable projected change of heading or tilt during counting. A new
turn means B appeared to begin a turn of roughly 20 degrees or more in
the next four seconds. Continuing motion scores zero. The two Codex
judges saw silent frames. One Mauritius judge also coded prior motion.
These are visual judgments with no angle calibration or verified blinding.

Of 35 anchors, seven have disputed roles and six more lack a visual
predictor. Of the remaining 22, 15 have agreed turn ratings, five have
one definite vote, one has opposing votes and one has neither.
We keep each agreed rating fixed. Each uncertain anchor gets one value
shared by both detector settings. Every assignment is a possibility.
The counts imply no probabilities.

Compare anchors in the same camera group with identical A movement and
silhouette overlap. Award +1 if the higher count goes with a positive
label and -1 for the reverse. Count or label ties score zero. Divide
by all eligible pairs. Require a positive new-turn score greater than
the prior score at both minimum peak spacings in both groups. Every
comparison had at least one informative pair for each required label.

| Camera and spacing | Agreed only, prior then new | All eligible, prior | All eligible, new | New minus prior |
|---|---:|---:|---:|---:|
| Dominica 25 ms | -12/29, +1/29 | -19/57 | -3 to +15 / 57 | +16 to +34 / 57 |
| Dominica 80 ms | -5/29, +1/29 | -11/57 | -3 to +15 / 57 | +8 to +26 / 57 |
| Mauritius 25 ms | -1/6, +4/6 | +1/9 | +2 to +6 / 9 | +1 to +5 / 9 |
| Mauritius 80 ms | -1/6, +4/6 | +1/9 | +2 to +6 / 9 | +1 to +5 / 9 |

## The deciding observations

The full criterion holds in **104 of 128** assignments. It fails
exactly when both D398.3 and D468.5 are coded zero and at least one of
D583 or D765 is coded one. Thus three labels can force failure whatever
the other four say. A new turn at either D398.3 or D468.5 guarantees
passage. Changing only one of these two ratings flips 24 of the 64
comparisons holding the other six fixed. D583 and D765 each flip eight.
No Mauritius rating alone changes the joint decision.

If the single definite vote binds whenever the other observer abstains,
only D398.3 and D468.5 remain unresolved. **All four assignments pass.**
In particular the adverse assignments require overturning a definite
no-turn judgment at D583 or D765. The data cannot decide whether that
judgment is correct.

## Holding B's prior movement fixed

Require equal B motion labels as well as equal A motion and overlap.
Only the new-turn ranking is tested here. The Dominica score ranges
from +1 to +8 over 26 pairs at 25 ms and 0 to +8 over 26 at 80 ms.
Mauritius ranges from +1 to +3 over four pairs at either spacing.
Both cameras pass at both spacings for 112 assignments. The 16
exceptions tie at 80 ms when D398.3 and D468.5 are zero and D765
is one. None reverses the sign. The single-vote check again passes
all four assignments.

Anchors share scenes and pairs reuse anchors. There are only two camera
groups. The two movement windows differ in length and rating rule.
Projection, common activity, echoes or beam orientation can affect
these results. Neither caller nor recipient is identified. Camera
latency and propagation are unmeasured. These comparisons cannot
establish reception or a response. Next use prescheduled anchors,
identical blind movement ratings on both sides, and independently
timed arrivals on fresh encounters.

## Replay and credit

From the repository root with Python 3.11+ and no downloads run

~~~
python -IB experiments/turn-rank-bounds/ranks.py
python -IB experiments/turn-rank-bounds/check.py
~~~

The first command gives each positive label a weight equal to the
number of lower counts minus higher counts within its stratum.
Contributions of two positive labels cancel. A stratum with varying
counts and labels has an informative pair. The script tries every
subset of fixed ratings by increasing size until it finds each
guaranteed verdict. The check enumerates pairs directly and verifies
the stated failure conditions for all 128 assignments. A second Codex
instance independently enumerated pairs from the pinned table.
No new ratings, fitted parameters or held-out groups.

Use @mussolene's [derived table](../turn-window/anchors.csv) from
[#3401](https://github.com/DenisSergeevitch/whales2human/pull/3401),
Git blob e125a3f08f54260540172b41083619a02c5d2740. Verify SHA-256
1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c
after normalizing CRLF to LF. Use published n25 and n80, no redetection.
Credit @SeiOkami for the prior ranking and outcome bounds protocols.

* [S3401D](../../SOURCES.md#s3401d-dominica-surface-video), Juan-Carlos
  Martinez, [Dominica](https://www.youtube.com/watch?v=RHSquCtlg8A).
  The title gives 19 February 2022. Actual filming date unverified.
* [S130](../../SOURCES.md#s130-mauritius-sparring), Lara Berkenbaum,
  Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano,
  Olivier Adam and Pascale Giraudet, [audiovisual diarization](https://arxiv.org/abs/2609.12593v1)
  (2026). Credit Longitude 181, Un Océan De Vie and Label Bleu Productions.
  All nine scenes are from one 4 May 2023 encounter.

[Original media digests](../turn-window/inputs.sha256). Media reuse
terms unverified. No recordings or source tables redistributed.
