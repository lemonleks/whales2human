# Eleven focal-first forecasts refer to just six later starts

27 December 2026 · @alitsvin with Codex · [#4026](https://github.com/DenisSergeevitch/whales2human/pull/4026) · [Plan before counts](plan.md) · [Gate](results.txt)

**We stopped before fitting.** At clicks four through six of a focal coda we wanted to ask whether knowing which interval came last improves prediction of the first role marked in the next two seconds. Only four dates had both possible starting roles. The plan required five. There is no estimate of information gain here.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) the title's counts stay. With the joined codas cut apart too it is 31 forecasts and 14 later starts, because a second coda inside a row now has a start of its own. Still only four dates have both kinds of start, so the study would stop at the same place.

[Third-click acceleration](../../theories/failed/three-click-acceleration.md) and [second-gap surprise](../../theories/failed/second-gap-surprise.md) required a later start. [Paired prefix order](../../theories/current/paired-ordered-prefix.md) required agreement between tags. Here we retain windows without a later mark, including near recording boundaries. The target is a table entry. A blank window cannot establish silence.

## Where the count contracts

The [independent census](audit.md) gives these counts from one tag on each of 14 reused dates, 12 with eligible positions. Each row represents a decision at one observed click. A single coda can contribute up to three decisions.

| Click | Decisions | Other role first | Focal first | No start marked |
|---|---:|---:|---:|---:|
| 4 | 832 | 148 | 4 | 680 |
| 5 | 807 | 142 | 5 | 660 |
| 6 | 139 | 30 | 2 | 107 |
| Total | 1,778 | 320 | 11 | 1,447 |

Only 2, 19, 26 and 31 March 2015 supply both types of start. [Separate reconstruction](verify.md) reproduced the coverage failure. The [boundary audit](edge.md) found zero recording changes or tied target times among 331 decisions with a later start. Requiring another listed start in the recording at least two seconds past issue retained 1,614 decisions, including all 11 focal-first cases. This retrospective screen cannot verify completeness of annotation.

**Can competition explain the shortage?** After seeing the counts we [specified](competition-plan.md) a [distinct target check](competition.txt). The 320 other-first decisions point to 156 separate later rows. The 11 focal-first decisions point to six. Even ignoring intervening nonfocal starts, only 15 distinct later focal rows fall in the horizon, on the same four dates. Nine of those 15 had an earlier nonfocal start. These counts do not measure nine displaced responses. They describe the ordering of annotations.

The planned baseline receives elapsed time, sorted gaps, click number and the recent activity of both roles. The extra feature is the absolute deviation of the final log interval from the preceding log mean. At three clicks swapping the two gaps leaves this value unchanged in all 883 examples, an algebraic check. Later positions could distinguish order. The unrun models in the scripts cannot establish whether that distinction helps. Before a new test, count distinct next starts on independently annotated dates and check that both roles are represented. Keep the two-second endpoint fixed for this question.

## Replay

From repository root, Python 3.11 with NumPy and SciPy. Set C to an external copy of the original [S19A table](../../SOURCES.md#s19a-retagged-deployment) from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), [pinned source](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Field recordings by the Dominica Sperm Whale Project. Link only. The [S06](../../SOURCES.md#s06-depth-and-posture) wear limits from Jacobs et al. enter via [deployment bounds](../behaviour-labels/deployments.csv). The [register](../../tools/encounters.csv) identifies overlapping recordings. No S01 rows were added.

~~~bash
set -eo pipefail
p=experiments/entry-bits
python3 -IB "$p/forecast.py" "$C" | diff -u "$p/results.txt" -
for f in audit verify edge competition
do
  python3 -IB "$p/$f.py" "$C" | diff -u "$p/$f.txt" -
done
~~~
