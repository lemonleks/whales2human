# Which Pacific call endings should reviewers check first?

**Sixteen verified endings on 12 dates would suffice** to rule out one
specific explanation of the W01 advance-warning gap. If all checks from
any one year could prove unusable, the minimum rises to **28 checks on
16 dates**. Starting on the busiest dates would require 174 checks for
that guarantee. The [date schedule](schedule.csv) lists three separate
allocations. Do not add the columns together. If one further ending
outside the lost year could be unresolved, use the separate
[32-check allocation](extra.csv) below.

These are conditional minima. Nobody checked audio in this study.
Each credited check must establish that a terminal alarm really was the
last click of that call. Missing audio, ambiguous callers or an actual
omission cannot earn that credit. The table gives counts, not clip IDs.

## What the checks could rule out

[T03](../../theories/current/endings.md) asks whether slowdowns anticipate
how people mark endings. In [#223](../../theories/failed/advance-warning.md)
the alarm gave one or two clicks of notice on 49.455% of eligible Dominica
calls versus 19.577% in the Pacific, averaging dates equally and counting
abstentions in each denominator. The unrounded gap is 29.8774 percentage
points. [#1700](../../theories/current/w01-tail-omission.md) showed that
41 strategically placed Pacific additions could erase it.

We ask the reverse question. Keep Dominica, the eligible calls and alarms
fixed. Permit at most one extra final mark per Pacific call. Only alarms
on the last click can newly give advance notice. There are 195 such
alarms among 354 eligible calls. Allow **every** unverified terminal to
gain and leave every other outcome unchanged. This maximizes the Pacific
score under those assumptions. If even that score stays below Dominica,
this explanation fails. A tie is enough to keep it alive.

## Why 28 checks can outperform 174

On 2000-08-05 there were 34 eligible calls. Verifying one ending there
removes just 1/(56 × 34) from the possible Pacific score. On 2000-05-19
the single eligible call was terminal. Checking it removes 1/56, as
much as 34 checks at the former weight. This is a property of the score,
not evidence that short recording days have more errors.

| Checks that could become unusable | Minimum | Dates checked | Highest weight first | Busiest dates first | Best margin one check short | Scheduled margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 16 | 12 | 16 | 155 | −0.371 pp | +0.224 pp |
| Any one date | 19 | 13 | 19 | 160 | −0.371 pp | +0.224 pp |
| Any one calendar year | 28 | 16 | 30 | 174 | −0.222 pp | +0.224 pp |

Margins are Dominica minus the highest possible Pacific score after
the worst loss. Losing checks leaves the original date in the score.
In the year schedule, credit totals 40/3 in units of summed daily
fractions. Either 2000 or 2007 can cost three whole units. That leaves
31/3 across 56 dates, enough by only 0.224 percentage points. Simply
prioritizing small denominators costs two extra checks in this case.
Ties in both comparison orders use earlier dates first.

Removing dates from the **score** changes the question. Recomputing
both the weights and schedules gives the following sensitivity check.

| Largest eligible date removed | No loss | Lose one date of checks | Lose one year of checks |
| --- | ---: | ---: | ---: |
| Dominica 2015-03-02 | 22 | 26 | 36 |
| Pacific 2000-08-05 | 15 | 18 | 26 |
| Both | 20 | 24 | 34 |

## What if one more ending is ambiguous?

This [review extension](review.md) was specified after seeing the primary
results. The original 28 checks can fail if the year 2000 is lost and
the 2003-07-01 ending cannot be resolved. The worst margin then drops
to **−1.561 percentage points**. A confirmed missing mark has the same
effect on this upper bound as an unresolved ending.

The minimum under this stronger condition is **32 checks across 17
dates**, with a worst margin of +0.224 points. Highest weight first
takes 34 and busiest first takes 175. Use [extra.csv](extra.csv) in
place of the original schedule. It reallocates checks as well as adding
them. Starting on a high-weight date can still be useful, but concentrating
on one year makes more of the review depend on a single batch.

[stress.py](stress.py) tracks credit after neither loss, a single check,
a year or both. When a year is added, both losses may be in the earlier
years, just the single loss may be in the new year, or the new year
itself may be lost. It tests every year and extra check on the result.

For a separate lower bound, even allow the reviewer to assume that
**only 2000 or 2007** could be lost. Split 31 checks among those years
and all other years pooled. For each split take the highest weights
in each group. Increasing any selected weight cannot decrease the sum
left after deleting the largest remaining weight. Try losing each of
the two years and then the largest remaining check. Even the best split
guarantees only 121/12 units of summed daily credit. It takes strictly
more than the gap-closing threshold (about 10.208 units) to keep
the gap positive. Thus even
this easier problem fails at 31. The verifier uses exact fractions.

## How to verify the minimum

The [plan](plan.md) fixes the decision and competing orders.
For a fixed number of checks within a block, taking its highest weights
cannot hurt under any loss. If that block is lost its contribution is
zero either way. Otherwise its full credit counts. Hence each block
needs only its sorted prefixes. For a fixed cap on the largest block,
take the largest available weights among cap-respecting prefixes and
subtract the cap. This lower bound becomes exact at the optimal allocation's
largest block weight, which is among the caps tested by [audit.py](audit.py).

[verify.py](verify.py) instead tracks total and surviving credit at
each cost. Adding a block worth x changes surviving credit to the smaller
of the old total and the old surviving credit plus x. It discards states
dominated on both measures. It also recomputes the worst possible score
for every individual loss in the published schedules. All 12 minima
agreed. This is exact arithmetic on fixed summaries, with no sampling
claim or independent replication.

From the repository root with Python 3.10+ and the standard library,
after inspecting the two scripts and input files, run

```sh
cd experiments/w01-audit-budget
python3 -I -B audit.py
python3 -I -B stress.py
python3 -I -B verify.py
```

Expect the counts above, 12 primary comparisons and the 31-check
upper bound of 121/12. All scripts
read local CSVs and print to standard output. The first checks the
[pinned table](../runs/2026-12-20-w01-advance-warning/by-date.csv)
digest and prints the schedule on lines 5–61.

## Evidence needed next

The original observations are credited to [Sharma et al., Project CETI
and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
and [Hersh et al. and the Pacific field teams](../../SOURCES.md#s02-pacific-codas).
Only #223's published S01 and S02 summaries were used. No new recordings,
call identities or rights to redistribute audio are assumed.

First determine whether the scheduled calls can be linked to continuous
audio with enough follow-up. Blind reviewers to the alarm status using
comparison clips. Check recovery of known continuations, competing voices
and echoes before crediting an ending. A silent detector alone cannot
prove completeness. If several years share a failure, if Dominica also
changes or if an edit changes the original alarm, this guarantee no
longer applies.
