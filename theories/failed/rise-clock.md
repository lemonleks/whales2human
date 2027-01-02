# A recent coda did not improve the forecast of a rise

T-5480 · [#5480](https://github.com/DenisSergeevitch/whales2human/pull/5480)
· 1 January 2027 · @khakhulin with OpenAI Codex
· [Frozen plan](../../experiments/rise-clock/plan.md)
· [Replay](../../experiments/rise-clock/) · [Listener guide](../current/listener-summary.md)

**On the 103 occasions when a coda was attributed to another whale
in the last ten seconds, both models caught 23 of 39 upcoming rises.**
Including that information saved one false alarm there. On the whole
clock, including times without such an entry, it made probabilities
worse and added six false alarms overall.

## Why change the clock?

[@TeaOwl #5417](../../experiments/rise-prefix/README.md) showed that
movement measured just before a coda could already flag a rise. We
reproduced the 37 start-selected cases, including 14 rises. Predicting
a rise after half a metre of recent upward movement scored 77.0%
against 62.0% for never predicting one, giving each date equal weight.
That comparison starts with a list of calls. It cannot tell us whether
knowing that a call occurred helps.

Here the clock ticks every ten seconds during recently annotated activity.
Choose a time using only earlier entries and the tag's history. Keep
times when the tag stayed within a two-metre band for 30 seconds, at
10–400 m. Will its **first sustained departure** in the next 30 seconds
be at least two metres upward? Require ten consecutive readings at 10 Hz.
Eight windows crossed downward first, 81 upward and 105 neither.

Compare predictions using the same pressure, acceleration, recent
calling of both kinds and current wearer marks. Give one model one
more fact, whether a coda labelled as another whale's ended in the
latest ten seconds. Give another the same flag one minute earlier.
Fit each model on other dates. Average errors within tag, then within
date, then across dates. These are **six reused dates**, with overlapping
forecast windows. A rise can appear more than once.

## What happened

Smaller Brier scores mean better probability forecasts. Each row
compares the same opportunities. The first two subgroups use the
original forecasts with weights recomputed. The challenges refit.

| Comparison | Ticks | History | + recent other | + minute-old other |
| --- | ---: | ---: | ---: | ---: |
| All | 194 | 0.304658 | 0.317519 | 0.305540 |
| Recent other mark | 103 | 0.290311 | 0.294543 | 0.304072 |
| No recent other mark | 91 | 0.302789 | 0.316561 | 0.286656 |
| Neither recent check shows half a metre gained | 109 | 0.286333 | 0.300492 | 0.267061 |
| Shift marks 1 s earlier | 194 | 0.304876 | 0.315497 | 0.307226 |
| Shift marks 1 s later | 193 | 0.306919 | 0.321691 | 0.307268 |
| Exclude shared marks and duplicate views | 125 | 0.264114 | 0.264777 | 0.253165 |

The richer history model itself travelled poorly. The fitted constant
scored 0.256744, pressure alone 0.262684 and pressure with acceleration
0.274336. Adding calling history and current wearer marks raised that
to 0.304658. Adding the other mark directly to pressure also lost
(0.274685 versus 0.262684). With so few dates extra coefficients can
hurt. This rejects the proposed forecast, leaving open whether a
different model could use the sound.

At a 50% threshold the history model caught 51 rises, missed 30 and
gave 48 false alarms. The recent-mark model caught 52, missed 29 and
gave 54 false alarms. The simple half-metre rule caught 36, missed
45 and gave 26 false alarms. Its 62.6% accuracy here and 77.0% at
listed starts use different cases and clocks.

**Where did the extra hit come from?** Breaking down the fixed decisions
after scoring, it was on 29 April 2014 at tick 299 of 119a. No other
coda was listed in that bin. The probability rose from 45.4% to 54.5%.
Refitting changes predictions even when the flag is zero. Seven extra
false alarms on that date were also in unmarked bins. With a mark,
both models missed 16 rises and false alarms fell from 28 to 27.

## How fragile is the comparison?

| Held-out date | Ticks | Marked | Rises | History | + recent other |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 49 | 6 | 19 | 0.214601 | 0.237426 |
| 2 Mar 2015 | 17 | 14 | 11 | 0.324393 | 0.341959 |
| 19 Mar | 17 | 12 | 6 | 0.455218 | 0.475641 |
| 26 Mar | 59 | 43 | 20 | 0.318243 | 0.317513 |
| 31 Mar | 39 | 15 | 20 | 0.260045 | 0.274336 |
| 10 Apr | 13 | 13 | 5 | 0.255446 | 0.258240 |

The recent mark improved just 26 March and lost there to the older
mark (0.317372). After deleting each date from **both** training and
testing and refitting, gain over history ranged from −0.028900 to
+0.003268. Only deleting 31 March reversed the loss. Deleting 2 March,
important in the [paired depth comparison](still-matches.md), still
gave a loss of 0.009032. These are sensitivity bounds over six deletions.

One tick on 078b carries half of 19 March's weight. At that tick (196)
the tag rose and the mark lowered the forecast from 11.9% to 9.9%.
On the same date, 078a tick 875 shows the largest weighted saving
(30.1% to 38.4% for a rise without a mark). Both still missed.
[All ticks](../../experiments/rise-clock/results.txt)
· [Independent calculation](../../experiments/rise-clock/audit.txt).

## Limits and next test

At 24 of 103 marked times, the tag had already gained half a metre
relative to its deepest reading in the ten seconds just before the
first listed onset in that bin. Pressure and acceleration through the
clock tick may absorb movement during the call. The test asks what
remains predictable. It cannot locate the start of a response.

[Dominica Sperm Whale Project codas via Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
supply labels. [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
supply movement on the same tag. A missing listing need not mean
silence. Overlapping views, loudness, echoes, feeding, dive stage,
attachment and sound-to-pressure timing remain uncertain. The analysis
cannot establish identity, hearing, cause or a meaning for the clicks.

On new encounters, independently locate the caller and verify arrival
on the recipient's tag. Freeze a movement forecast just before arrival,
then compare equally observed intervals with similar prior movement
and dive stage. That could separate a response during the coda from
movement that was already predictable.
