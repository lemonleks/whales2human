# T-2096 How much of the other whale's speed change should enter the forecast?

**Zero on each of the three recording dates.** For a shorter
five-click repeat, moving even a little of the forecast correction
from the presumed recipient's own change in speed to the caller's
raised mean error. Removing one two-call burst reverses the pooled
result. This limits what we can conclude from three dates.

31 December 2026, @TeaOwl with Codex,
[#5423](https://github.com/DenisSergeevitch/whales2human/pull/5423).
[Exploratory plan](plan.md), [scores](result.txt),
[post-score checks](extension.md), [recount](check.txt).

## What changes when the coda gets shorter?

[The earlier forecast](../../theories/failed/paired-speed-change.md)
added a quarter of caller A's change in downward speed to B's
speed after a shorter repeat. Error was 0.060584 m/s against
0.058320 holding B's speed. [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2096#pullrequestreview-6479344708)
found a stronger alternative. Always extend B's own change by
a quarter. We reproduced all three errors, including 0.052031
for the last rule.

Keep that last rule but after a shorter repeat average the two
changes before taking a quarter. This improves 16 forecasts,
worsens 23 and leaves 63 unchanged by design. Dates have equal
weight after averaging calls within bursts and bursts within dates.
A burst joins successive issues under five seconds apart for B.

| 2015 | Calls | Bursts | Shorter | B alone | Half A | All A | Initial slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 | 4 | 3 | 3 | .022867 | .026617 | .030366 | .007500 |
| Mar 31 | 59 | 33 | 21 | .070203 | .071809 | .074759 | .003211 |
| Apr 1 | 39 | 13 | 15 | .063022 | .064476 | .066118 | .002908 |
| Equal dates | 102 | 49 | 39 | .052031 | .054300 | .057081 | .004540 |

Errors in m/s. Half A on every call gave .055151, on other
calls only .052881 and on cyclically shifted flags .054572.
The half rule missed its planned comparisons. Using B's copy
to decide shortening changes one flag (2123 to 2408) and gives
.054316. First per burst gives .058451 vs .056493 for B alone.
On the 12 shortened calls with opposite changes half A gives
.078739 vs .070411. On the full panel, the loss survives deleting
any date. For a counterexample, 1369 to 1484 improves from
.030059 to .022891.

## Every fixed share, including very small ones

Let r be the observed speed minus B's own forecast. Let d be a
quarter of A's speed change minus a quarter of B's on shortened
calls and zero otherwise. At share w the error is |r - wd|.
Its right slope at zero is -sign(r)d, or |d| for a zero residual.
Absolute error is convex, so its weighted mean cannot turn down
after starting uphill. Each date starts uphill. Even choosing
a different positive share for each date cannot help here.
If hindsight could choose separately **for each call**, the
lowest possible error would be .049325 m/s. The choice would
require information about outcomes.

## Two challenges after seeing the scores

* **Remove each burst.** In 48 of 49 omissions the best share
  remains zero. Removing B lines 1334 and 1335 on March 19 leaves
  just two calls representing a third of the weight. Then the
  optimum is .508, with error .052174 vs .052351 for zero.
  Those two omitted forecasts both worsened under the half rule.
* **Free the total correction.** Let h range from zero to one.
  Normally extend B's own change by h. On shorter repeats transfer
  an amount k between zero and h to A. Minimizing absolute errors
  gave h=.412, k=0 on the full sample, error .051345. Training
  on each pair of dates also returned k=0. On omitted dates both
  fits averaged .064933, worse than the fixed quarter. These are
  solver choices on reused data. No unique fitted solution assumed.

## Replay

Use Python 3.11+, NumPy and SciPy with the external S19A CSV
in DATA/S19A and six S06 prh10 files in DATA/S06. See the
[parent file list and rules](../paired-speed-change-plan.md),
[hashes](../inputs.sha256) and [additional pins](../recipient-pace.sha256).
From repository root with no manual steps run

~~~
python -IB experiments/speed-mixture/score.py DATA
python -IB experiments/speed-mixture/check.py DATA
~~~

Compare to result.txt and check.txt. The first script scans all
error breakpoints and endpoints. The second shares the links
and bursts, rereads pressure, sorts five-sample medians, checks
both span flags and individual errors, and solves linear programs.
Case columns give CSV lines A and B (header 1), first B line of
burst, flags from both copies, screen and errors. Group names use
day of year. In check.txt 0 denotes the pooled sample.

Reuse [@loglapa's link and speed code](../paired_speed_change.py).
From 245 clock-compatible links, 107 failed roles, four had
competing credits, 11 had different counts from the required five,
and 21 of 123 remaining calls lacked a predecessor. No missing
histories or follow-up. The 102 survive the extra flag, wear,
pressure fault and clock break checks. Shortening requires over
4 ms less than the previous linked call in that direction within
60 s. At B's listed last click plus one second, predict the next
five seconds of downward speed. Use adjacent five-second speeds
ending there on B and at A's last click, floored to tenths.
Roles and clock screens use retrospective annotations.
Shared dive phase, repeated individuals, echoes and uncertain
sources, attachment and arrival preclude inference about hearing
or intent. Compare opposite speed changes at matched dive stages
on new synchronized pairs with verified direct arrivals.

Dominica Sperm Whale Project recordings, [S19A](../../SOURCES.md#s19a-retagged-deployment)
Assayag, Gero, Paradise and Diamant retagged CSV (2026, separate
terms unclear, local use), [S06](../../SOURCES.md#s06-depth-and-posture)
Jacobs et al. v2 (2024, CC BY 4.0), [S1821W](../../SOURCES.md#s1821w-wear-estimates)
wear estimates by @yesetsissenov and [S5064R](../../SOURCES.md#s5064r-s19a-repair-list)
flags by @sergey-nechaev.
