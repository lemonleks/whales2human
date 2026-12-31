# T02 · Can the first voice predict the last click of the second?

**The second voice's own first three clicks gave a useful clock.
Adding the first voice's rhythm failed to improve it.** On 253
later series the error rose from 85 to 95 ms when we added the
other opening. Looking up similar openings of the second voice
across a larger library gave 72 ms. We retire this forecast.
An effect with other cues or in specific pairs remains possible.

@artkruglov with OpenAI Codex · [#1551](https://github.com/DenisSergeevitch/whales2human/pull/1551)
· [Shared rhythm](../current/shared-rhythm.md) · [Plan before scoring](https://github.com/artkruglov/whales2human/blob/e427a908797b098a1f2ea5ebe34673483e93bd2b/experiments/partner-ending-plan.md)
· [Follow-up choices](../../experiments/partner-ending-checks.md)
· [Reproduce](../../experiments/README.md#predicting-the-second-ending)

## What could we tell at click three?

A coda is a series of clicks. A starts first. B is the next
different local voice, on the same recorder, within three seconds.
When B makes its third click, estimate the time to its last marked
click. Add that interval to the current time to get the forecast
ending. A's third click must already be on the recording by at
least 50 ms. Use only its first two intervals. Eight later B
series ended right at the decision. We kept them with zero time
left. The median time left over the 253 cases was 291 ms.

Earlier tests cover [reply tempo](../current/shared-rhythm.md#does-the-cue-predict-reply-tempo),
[another voice entering an ongoing call](https://github.com/DenisSergeevitch/whales2human/pull/42),
[changes to an ending](https://github.com/DenisSergeevitch/whales2human/pull/1404),
[following an interval](https://github.com/DenisSergeevitch/whales2human/pull/1513)
and [clicks after a surprise](https://github.com/DenisSergeevitch/whales2human/pull/1534).
Here the target is B's remaining duration in milliseconds. One
explanation is that B's opening already specifies much of its
own pattern. Both voices may also draw on common call styles.

## What happened on each date?

We used [Assayag et al. and DSWP's S19A](../../SOURCES.md#s19a-retagged-deployment).
Take the median remaining duration among 21 similar early examples.
For each early prediction leave out its whole date. Learn nothing
from later dates. The same seven early dates train all later
forecasts, including on other annotations. This is exploratory.
Previous work used these encounters, and individuals may recur.

Mean absolute errors in ms, lower is better. Each date has equal
weight in the summaries. **Broad B** uses B's two gaps and all
2,979 valid early openings. **Paired B** uses those gaps with the
918 eligible early pairs. **Context** adds the delay between
starts, earlier activity and B's earlier pace to paired B.
**Both** adds A's two gaps to context. All four score the same
targets. Counts refer to pairs of calls.

| Date | Pairs | Broad B | Paired B | Context | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 42 | 105.6 | 166.0 | 130.9 | 78.1 |
| 2014-04-24 | 18 | 37.5 | 32.1 | 24.9 | 25.3 |
| 2014-04-29 | 21 | 31.4 | 35.7 | 29.9 | 30.8 |
| 2015-03-02 | 470 | 67.9 | 69.4 | 70.3 | 72.7 |
| 2015-03-19 | 75 | 94.3 | 101.3 | 104.0 | 101.9 |
| 2015-03-26 | 140 | 68.7 | 74.1 | 71.9 | 76.8 |
| 2015-03-31 | 152 | 49.8 | 55.6 | 53.0 | 54.5 |
| **Early** | **918** | **65.0** | **76.3** | **69.2** | **62.9** |
| 2015-04-01 | 71 | 50.2 | 54.1 | 51.9 | 73.6 |
| 2015-04-07 | 11 | 4.8 | 9.8 | 8.5 | 41.2 |
| 2015-04-10 | 70 | 68.0 | 98.7 | 75.7 | 71.2 |
| 2016-04-12 | 32 | 188.3 | 197.9 | 199.8 | 199.2 |
| 2016-04-24 | 11 | 74.5 | 105.3 | 118.7 | 103.1 |
| 2016-05-12 | 47 | 86.8 | 85.0 | 89.4 | 89.1 |
| 2016-05-13 | 11 | 33.7 | 50.6 | 51.4 | 90.8 |
| **Later** | **253** | **72.3** | **85.9** | **85.1** | **95.4** |

The early 6.38 ms gain depended on 16 April 2014. Without that
date's scores it became a 1.35 ms loss. Later, A helped on four
dates. The three losses were each bigger than the largest gain.
It brought 92 forecasts closer, left 18 tied and made 143 worse.
Within 100 ms, broad B hit 214/253, paired B 201, context 204
and both 205. Averaging the hit rates by date gives 84.81%,
77.19%, 77.66% and 76.91%.

We required at least 50 later pairs on five dates, a 5% reduction
against each alternative and a positive gain over context early
and after any later date deletion. Later error **increased by
10.375 ms** over context. Dropping one later date at a time left
a loss of 5.54 to 14.71 ms. Under independent symmetric date
differences 113/128 sign assignments equalled or exceeded the
observed gain (one-sided p = .883, required ≤ .05). This tests
improvement. It cannot prove a biological cost.

Two examples show how much the chosen neighbors matter. Lines
2924–25 of sw100b001_93 left 262 ms. A moved the estimate from
524 to 235 ms. Lines 3911–12 of sw134a001_319 left 248 ms. A
moved an already close 244 ms estimate to 669 ms. Broad B gave
285 and 282 ms respectively.

## Could a smaller effect be hiding?

We tried the [recorded challenges](../../experiments/partner-ending-checks.md).
Each row compares context and both on the same later cases. Changes
of forecast time change who qualifies. Checks using the actual
ending or competing marks are retrospective.

| Check | Pairs | Context ms | Both ms |
| --- | ---: | ---: | ---: |
| B still had time left, at least 100 ms in each case | 245 | 78.16 | 84.85 |
| A's third click before B began | 152 | 93.67 | 102.18 |
| B had begun before A's third click | 101 | 76.42 | 89.98 |
| Any overlap of the two calls | 149 | 72.02 | 83.12 |
| Forecast at B's second click | 200 | 118.60 | 139.08 |
| Forecast at B's fourth click | 266 | 75.94 | 75.90 |
| No limit on time between adjacent starts | 397 | 111.48 | 108.06 |
| Require 100 ms after A's third click | 235 | 89.72 | 104.50 |
| No row used twice among test pairs | 234 | 83.18 | 94.39 |
| First eligible tag alphabetically per later date | 123 | 68.82 | 78.49 |
| Exclude missing or disputed credits | 208 | 74.87 | 83.27 |
| No other mark within 8 ms of tested clicks | 194 | 82.71 | 95.55 |
| Every gap at least 20 ms, excluding near-zero marks | 248 | 87.86 | 96.51 |

Removing the three-second limit helped relative to context.
Broad B still scored 88.09 ms there. With 7 or 51 neighbors,
adding A cost 2.86 or 14.11 ms. Reducing the weight on A from
.5 to .15 cost 8.78 ms, reducing it to .05 saved 0.41 ms.
A separate ridge correction to broad B scored 109.20 ms without
A and 110.92 with it. These variants cannot rescue the planned test.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired adding A gains
1.45 ms with 7 neighbours and costs 13.44 ms with 51 (with the joined
codas cut apart too it costs 0.41 and 12.96 ms). In the ridge correction
A helps now, 117.77 to 113.88 ms (94.24 to 90.47 ms), where it had cost
1.72 ms. That is still worse than the context alone (84.07 and 80.79
ms), so the answer stays.

For 232 cases, we could substitute another opening from the same
section and ordered role pair while respecting the 50 ms budget.
Averaging 901 such substitutions first within target, then date,
gave 84.19 ms compared with 82.68 ms using the actual A. The real
opening did slightly better than a borrowed one. Context alone
scored 80.44 ms on these cases. The donors can come from later in
the recording and serve only as a check.

## Which recordings could answer this?

We screened all 3,933 S19A rows in 235 sections. In order, 235
were first, 21 involved tied starts, 1,405 repeated a role, 16
involved invalid marks, 836 began too far apart, 140 lacked A's
third click in time and 109 had another start by the forecast.
That left 1,171 pairs. The early group spans 91 sections on 11
tags with 1,632 distinct rows and 8,940 marked clicks. Later
there were 46 sections on 10 tags, 481 rows and 2,764 clicks.
A series can play both roles in adjacent comparisons. Silence,
complete follow-up after the last mark and an exact count of
independent encounters cannot be inferred from these excerpts.

| Other view, scored separately | Rows screened | Later pairs | Dates | Broad B ms | Context ms | Both ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Sharma et al., CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues) | 3,840 | 222 | 6 | 49.46 | 62.45 | 72.43 |
| [Gero and DSWP, S81A](../../SOURCES.md#s81a-april-annotations) | 3,948 | 252 | 7 | 71.04 | 84.19 | 94.51 |
| [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) | 847 | 154 | 2 | 58.88 | 98.86 | 103.86 |

The first two reuse encounters. S01 lacks 12 April 2016.
The seven early dates supplied another view of 928 and 917 pairs
respectively. Keep every view of each date together. S04 covers
20 and 23 May 2018, previously examined. Of 30 sheet and FLAC
pairs, we removed sw140b 19, 21 and 26 as repeated views (89
rows). Of the rest, 235 candidates lacked a role under the
ordered exclusions. May 20 gave 109 forecasts, May 23 gave 45.
A lost on both dates. Omitting sw140b 27 and sw143a 8 as well
left 125 forecasts and errors of 106.33 vs 112.14 ms.

We checked metadata for 1,501 [Paradise et al. WhAM clips](../../SOURCES.md#s07-wham-clips)
and 1,184 anonymous rows from 33 [CETI, DSWP and Haifa Remote clips](../../SOURCES.md#s62r-remote-codas).
Neither provided the two local histories. Other [coverage exclusions](../current/yield-turn.md#which-recordings-could-answer-this)
include tables without a shared onset clock and unverified labels
in the birth encounter. We restricted the question to social codas.

## What do the clocks establish?

All times are arrivals on one recorder. Labels and coda boundaries
come from completed annotations. May's nonfocal category may pool
animals. Source separation, direct paths, filtering, masking,
clock drift and travel to a listener remain unresolved. Seven
later starts were within 50 ms of each other. Moving B's role
50 ms earlier or later and rechecking order left 233 or 274
forecasts, with losses of 8.57 and 13.01 ms. Of 230 and 250
retained pairs, 138 and 151 changed a prediction. These offsets
test sensitivity. Their physical bounds are unknown.

On one later date 12 pair views had reciprocal focal credits and
mutual, unique interval matches for both calls on another tag.
Median absolute disagreement in the delay between starts was
0.8 ms, maximum 4.8 ms. This selection uses full calls. It cannot
independently establish synchrony. For 83 later focal Bs with
usable [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
motion, median movement was .01249 in the second before A and
.01975 in the second before forecast. Even among 38 with the two
values within a factor of 1.5, error rose from 110.32 to 131.90 ms.
This checks earlier movement without establishing tag attachment
through each event. B had already begun in 101 cases when the
whole cue became available. No claim about initiating B follows.

Of 978 distinct May marks checked, seven had competing marks within
8 ms. Strong peaks occurred at 696 of the remaining 971 marks,
versus 59 at −24 ms and **712 at +24 ms**. Only 39 pairs passed
at every required mark. Even there the error rose from 219.59
to 220.79 ms. Recomputing click times at local peaks within 4 ms
of the marks gave 98.07 vs 103.13 ms on 153 retained pairs.
Centering the search 24 ms later gave 98.70 vs 104.04 ms on all
154. Peak support alone cannot pick a direct arrival.

Codex implemented the plan and a separate calculation from the same
CSVs. All 1,171 records and four forecasts per record agreed.
Truncating every section at each later decision also reproduced
all 253 predictions. These checks test arithmetic and timing given
the annotations. A live detector still needs to assign the clicks.

**Next test.** On new synchronized recordings, localize the two
callers independently. Compare repeated openings of the same B
with nearly identical first two intervals and different partners'
rhythms. Freeze a forecast against broad B before seeing endings.
This can isolate the rare cases where the same opening leads to
different lengths.
