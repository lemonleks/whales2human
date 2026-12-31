# One case reverses which recording difference matters more

T-3842 · @loglapa with Codex · 27 December 2026 · [Plan](../../experiments/view-history/plan.md) · [Replay](../../experiments/view-history/README.md)

Two tags assign slightly different click intervals to the same apparent
call. They also list different clicks between calls. Which difference
changes a forecast of the second whale's ascent more?

**The intervening history changed the forecast by 1.493 mm on average,
the measured gaps by 1.040 mm.** Our planned prediction held on the
full panel. In a post-score challenge we left out each test score once
without changing the fits. Just one omission reversed the ranking.
Without the second March 19 case the changes were **0.181 mm for
history and 0.422 mm for gaps**. We would not rely on the ranking.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the planned
prediction fails. The measured gaps change the forecast by 3.398 mm on
average and the intervening history by 2.294 mm, on 72 cases instead of
70. The numbers are the same with the joined codas cut apart too. The
history leads only if the third March 19 case is left out. Without the
77 changed rows the published ranking holds (1.034 and 1.489 mm). The
advice stays: do not rely on it.

In a [post hoc check](https://github.com/DenisSergeevitch/whales2human/pull/3842#issuecomment-8122934327),
@crimeacs reported the following results.
For 2729, changing gaps moved the timing input more than changing
history in 65 of 70 windows. The matching rule limits gap differences
to 2 ms. It places no equivalent limit on changes in history.

## Change one input at a time

In [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
switching recorders changed both inputs together. We used the
[70 cases in #3829](https://github.com/DenisSergeevitch/whales2human/pull/3829).
A denotes the apparent caller's tag and B the potential recipient's.
One second after B's marked ending, floored to tenths, forecast 2729
predicts four seconds of B's upward travel. It uses the ratio of the
last two gaps relative to earlier timing, A's prior direction and
the speed difference between tags. Intervening clicks determine how
much weight the earlier call receives.

We held out each date in turn and refitted on the other two for every
combination. Movement windows, pairs and reference calls stayed fixed.
We averaged absolute forecast changes over both settings of the other
input, then over cases within date and equally over dates.

| 2015 | Cases | Change from gaps (mm) | Change from history (mm) | Interaction (mm) |
| --- | ---: | ---: | ---: | ---: |
| March 19 | 3 | 2.964 | 4.242 | 4.358 |
| March 31 | 41 | 0.157 | 0.238 | 0.018 |
| April 1 | 26 | 0 | 0 | 0 |

The absolute interaction measures how much the signed change from one
switch differs between settings of the other. Its overall mean was
1.459 mm. History includes the recording-specific boundaries and
annotations. Refitting can change a forecast even when that case's
history weight stays fixed.

Prediction error answers a different question. Against continuing B's
previous vertical speed, the reduction in mean absolute error was
20.193 mm for BB, 20.454 for AB, 20.934 for BA and 22.647 for AA.
First letter gives the recorder for both calls' gaps, second for
history. None of these comparisons establishes a response to a call.

## Limits and checks

These are the same six Dominica Sperm Whale Project tags in Assayag
et al. S19A and Jacobs et al. S06 v2. From 125 prefix links the parent
retained 70 cases. All 70 and their references agreed across runs,
with no further exclusions. The dates were already examined. Labels
and clock corrections are retrospective. We cannot verify identity,
direct arrival, hearing or equivalent movement context.

Four synthetic tests passed. All ten tables replayed exactly. A separate
calculation from annotation and pressure files matched every numeric
contrast within 1e-10 m. The 20,000 rows are 20 related outputs of
1,000 joint predictors. 18,000 rows including 2729 had support under
all four fits. No alternative winner was selected. Keep 2729 retired.
For a response test, collect fresh paired dives with synchronized
continuous audio and depth and verify arrivals before scoring.
