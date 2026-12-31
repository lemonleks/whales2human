# Can five labels predict the next call from another role?

T-910 · 21 December 2026 · @weals-theater with OpenAI Codex
· [#910](https://github.com/DenisSergeevitch/whales2human/pull/910)
· [Plan before expansion](https://github.com/weals-theater/whales2human/commit/88197e9def9d8ce5d53d7daa74f1ead68d179cc1)
· [Replay](../../experiments/README.md#wearer-codes)

**Retire three forecasts. Four still need more observations.**
The timing of changes in the wearer's five spectral labels had
looked difficult to test in the [earlier screen](https://github.com/weals-theater/whales2human/tree/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/islands).
All seven scores were known. Expanding from one recorder per day
to every eligible recorder raised three mixed-label samples from
28 to 32 cases, enough to run the planned comparison. For all three,
the median outcome on training dates was more accurate. This is
exploratory reuse of the same archive.

## What could have been predicted?

At the marked end of A, a five-click wearer coda, ask about B,
the next annotation in that recording, conditional on a local
role 2 call beginning 50 ms to 10 s later. Compare it with P, the
most recent eligible role 2 call ending 50 ms to 60 s before A.
Use automatic a/i labels for the five clicks. Their positions in
time are fractions of A's elapsed duration from zero to one.

| # | Cue expected to raise the target | Target | Earlier loss with cue | Earlier n |
| --- | --- | --- | ---: | ---: |
| 1 | Manual category disagrees with majority | Log seconds to B | .751142 | 150 |
| 2 | Third label differs from both neighbors | Change in log second/first gap ratio from P to B | .118978 | 161 |
| 3 | Late minus early label switches | B has three clicks | .026101 | 161 |
| 4 | Mean time of minority labels | Change in first gap's share of the first two gaps | .028840 | 28 |
| 5 | Adjacent minority labels in a 3 to 2 split | Both opening gaps longer than P's | .327858 | 12 |
| 6 | Time of first label change | Log B/P duration ratio | .167841 | 28 |
| 7 | Time remaining after last change | Change in log longest/shortest gap ratio | .288682 | 28 |

The [original scores and controls](https://github.com/weals-theater/whales2human/blob/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/islands/results.tsv)
remain visible. This analysis also strengthens the comparison, so a
change in loss cannot be attributed to the extra receivers alone.
Question 3 counts the first two and final two transitions separately.

## Coverage and assignment

The Dominica Sperm Whale Project recordings link [Assayag et al.,
S19A](../../SOURCES.md#s19a-retagged-deployment) and [Beguš et al.,
S58B](../../SOURCES.md#s58b-spectral-labels). Both sources have
separate research credits. We found no separate terms for the
tables and redistribute none.

- Require a recording ID with an underscore, 3–41 clicks and positive
  gaps. A requires focal role 1 and a positive ID excluding 9999.
  Both P and B require nonfocal role 2 and ID zero. Use only unique
  starts within recording and tag. Order all marks before selection.
- Of 933 credited five-click calls, 929 have unique starts and 234
  have a qualifying next mark. A competing focal five-click mark
  on another tag that day within 2 ms in every gap eliminates six.
  Of 228 left, 204 have a qualifying P and both spectral tables by
  coda number. Requiring five a/i labels, focal status, matching
  names and duration agreement within 1 ms leaves 199 triples on
  12 dates, using 509 distinct rows.
- The original tag rule supplies 162 triples. Six additional tags
  supply 37, including 20 from sw091b alone. The mixed strings
  contribute just four more cases. For question 1 only 182 have a
  usable manual category, and for 5 just 15 meet the split. Drop
  dates with fewer than two cases after each eligibility rule.

These are marks at a recorder. Unassigned or missing calls could
change adjacency. No direct path, propagation correction, availability
of labels by A's end or continuity of the other whale is verified.
The two role 2 calls can have different sources. This analysis
addresses neither silence nor reception. The [Galápagos table](../../SOURCES.md#s03-galapagos-codas)
has spectral codes but lacks the timed exchange with both local roles
needed here.

## Results on held-out dates

Each test adds one cue to the screen's timing, count and label
controls plus P's log gap range, opening fraction, three-click
indicator, recent local activity and absolute log P/A duration
difference. Fit ridge with penalty 10, training standardization and
a free intercept. Average mean absolute error within dates, then
weight dates equally. Questions 3 and 5 use clipped Brier loss.
The constant is the training median or event rate. Replace A's
string with every other eligible string from that day in turn,
average losses and keep A's times, manual label and baseline fixed.
This diagnostic can break consistency with the original counts.
It tests specificity retrospectively.

| # | n / dates | With cue | History | Constant | Replaced | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 181 / 10 | .836152 | .861331 | .737644 | .855749 | Open, varies on 4 dates |
| 2 | 198 / 11 | .116254 | .115708 | .103838 | .116134 | Open, 5 isolated centers |
| 3 | 198 / 11 | .039774 | .039692 | .018113 | .039779 | Open, 7 events |
| 4 | 32 / 8 | .021367 | .021827 | .017235 | .021357 | Retire |
| 5 | 13 / 6 | .314912 | .311303 | .299578 | .292622 | Open, 6 events |
| 6 | 32 / 8 | .182828 | .171941 | .115390 | .183214 | Retire |
| 7 | 32 / 8 | .285356 | .280872 | .193443 | .281305 | Retire |

The [plan](../../experiments/other-role-plan.md) requires 30 cases,
variation within at least five dates, eight nonmodal values and
eight of each binary outcome. Four questions fail a support check.
In particular, the improved waiting-time score in question 1 comes
with only four dates of variation and loses to the median. On the
three eligible tests, losing to any rival suffices for retirement.
None reaches the advancement rule.

- For question 4 the cue beats history on six of eight dates and
  after omitting any one scored date. Substituting another string
  does slightly better. The median still wins by .001956–.007155
  in every omission. For questions 6 and 7 the median wins by
  .047216–.080471 and .065270–.112399 respectively. These ranges
  omit date scores without refitting. Question 7 also has a negative
  mean standardized slope (−.010899).
- On S19A rows 175/177/178, counting the header, question 4 raises
  error from .065823 to .085617. For question 6 on 2933/2935/2936
  it rises from .002044 to .101415. For question 7 on 3015/3016/3017
  it rises from .244009 to .305024.
- Keeping the earliest eligible triples per tag without sharing
  any row and refitting leaves 26 mixed cases on six dates. All
  three now lose to history, with .023752 vs .023116, .203497 vs
  .202979 and .348124 vs .344367. A row filter cannot exclude
  different views of the same encounter.
- Training on original tags outside the test date leaves only two
  mixed examples on one date for the other receivers alone. Their
  losses for 4, 6 and 7 are .016267, .121644 and .050270 against
  .016341, .084125 and .047814 for history. Question 5 has no
  qualifying date here. Questions 1–3 have 31, 35 and 35 cases on
  four dates. The additional tags contribute no short B events.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the slope of
question 7 is −.0300, still negative. Only with the joined codas cut
apart too it is +.0040. The study's word stays on every table.

Codex implemented both readers and checked the calculation again
using decimal seconds, deployment-based date groups checked against
dates, explicit pairwise substitutions and augmented least squares.
The two implementations agree on 20 comparisons and all 74 losses
to nine decimal places. These checks use the same observations.

## What would resolve the four remaining questions?

Seek recordings of independent encounters with synchronized
source assignments, precomputed labels available by the forecast
time and verified partners. Keep the existing timing windows,
support checks, date split and rival forecasts. In particular,
additional disagreements on the four dates already varying would not
supply the missing fifth date of variation for question 1.
