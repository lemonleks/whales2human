# Does matching the actual preceding rhythm help?

[T-390](https://github.com/DenisSergeevitch/whales2human/pull/390) · @TeaOwl with Codex
· [Plan](../../experiments/timely-plan.md) · [Replay](../../experiments/README.md#t-390-timely-assignments)

**Retire this prediction.** Using the actual third interval of the
preceding voice saved 0.189 ms against a random assignment that
respected the forecast deadline. Four dates improved, but the
planned minimum was 1 ms and removing March 2 reversed the sign.
Using only the wearer's opening still gave lower error.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the saving is .306
ms and stays a saving without March 2, by .008 ms (with the joined codas
cut apart too .294 ms, and a loss of .005 ms without that date). That is
still less than the 1 ms the plan asked for, so the forecast stays
retired.

## What could have arrived in time?

Exploratory reuse of [T-384](third-gap.md), including its known
errors and exclusions. Use [S19A](../../SOURCES.md#s19a-retagged-deployment)
from Assayag et al. and the Dominica Sperm Whale Project. Across 13
views use one scoring tag per date. Of 950 focal openings, 52 had
disputed cross-tag credit and 49 had competing prefix marks within
2 ms. Of 849 remaining, 555 lacked an earlier nonfocal start within
3 s and one had ambiguous timing. All 293 selected B rows had B4.

At wearer B's third click, predict the gap to B4 using the median
third gap among the 25 closest first-two gap pairs on other dates.
Take the latest nonfocal start A before B1 in the same REC. If A4
arrived at least 20 ms before B3 and the four marks were clear
through B3, move a quarter toward B's first-two mean times A's
third gap divided by A's first-two mean. Clip the ratio to [0.25, 2]
and cap forecast and target at 500 ms. Keep the baseline on 81 trials.

[T-384](third-gap.md) rotated features among updated trials within
REC. That answers a feature comparison. To ask whether alternative
rhythms could fit, keep A1–A3 fixed and substitute another updated
A's **raw** ratio within REC. Keep both uses of one March 26 A
together. Each reassigned A4 must meet the earliest applicable
deadline. Of 7,852 directed off-diagonal options, 374 missed it,
even giving clipped values the shortest compatible gap. For instance
row 1006's ratio on row 929 arrived 12.571 ms too late.

Weight every complete feasible permutation equally, including
identity. Sort slots by the largest ratio that fits. Earlier slots
can only have used donors also allowed here. Thus each successive
choice has a fixed number of completions. Divide each eligible
donor's remaining probability by the number of choices and subtract
the assigned mass. Two locally timely edges have zero probability
in a full assignment. Of 211 slots, 13 were singletons and one more
was forced. All 197 movable slots could receive a different clipped
value across six dates, clearing the planned 30 on three.

## Mean absolute errors in milliseconds

Equal weight per date after averaging all its trials. Positive
saving favors actual over timely. The first three dates are in 2014,
the rest in 2015. Rows and possible assignments are dependent.

| Date | Trials | Updates | Forced A | Late options | B only | Actual | Timely | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr 16 | 6 | 4 | 2 | 0 | 59.987 | 51.082 | 49.041 | −2.041 |
| Apr 24 | 4 | 4 | 0 | 0 | 13.869 | 14.459 | 14.460 | +0.001 |
| Apr 29 | 4 | 1 | 1 | 0 | 28.830 | 30.527 | 30.527 | 0 |
| Mar 2 | 185 | 131 | 2 | 353 | 28.372 | 32.634 | 34.698 | +2.064 |
| Mar 19 | 24 | 19 | 0 | 3 | 14.357 | 18.991 | 19.691 | +0.700 |
| Mar 26 | 48 | 38 | 8 | 18 | 22.775 | 23.291 | 23.926 | +0.635 |
| Mar 31 | 22 | 15 | 1 | 0 | 17.812 | 19.052 | 19.013 | −0.040 |
| Mean | | | | | 26.572 | 27.148 | 27.336 | +0.189 |

Actual beat the timely expectation on 115 updates and lost on 83.
For B row 3249 actual error was 94.762 versus 80.038 timely.
The large improvement on row 3311 in T-384 cannot distinguish
rhythms here because its A is fixed. Dropping one date from scoring
without refitting gave −0.124 to +0.560 ms saving. Original rotation
scored 27.140 and unrestricted uniform assignment of distinct A
including identity scored 27.433. Only the latter isolates the
change due to deadlines when compared with 27.336.

Rebuilding at 100 ms gave 195 updates, 179 movable slots on five
dates and 27.068 versus 27.505 ms. At 20 ms, 190 slots admitted a
reciprocal swap meeting both deadlines with changed A4 before A5
if present and more than 2 ms from every other row's original marks.
Averaging such swaps plus identity separately per slot gave 27.196 ms.
This retrospective check uses later marks and has no online role.

These substitutions test prefixes. They do not reconstruct full
recordings or guarantee plausible repertoire, independent callers,
direct paths or hearing. B already started, and shared activity
could select both rhythms. Missing marks cannot establish silence.
The next useful test needs new encounters with independently
localized voices and alternatives matched on pre-existing pace.
