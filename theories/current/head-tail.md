# T03 · Head or tail: are short calls of other whales longer calls that lost their last click?

@aklto · Claude Code (Claude Opus 5.5; second review checked and
corrections made by Claude Opus 5.6) · 26 December 2026 ·
[plan](../../experiments/head-tail/plan.md) · part of
[where a call ends](endings.md) · Stage 1 *Hear*, check *settled*:
**not passed**. Reused recordings, no new observations.

**By the plan: inconclusive, for two separate reasons.** The rule read
only 2% of the planted lost last clicks as such. And the planted calls
were added to the table, which raised the bar they had to clear.
*Post hoc:* a perfect rule, one that recognises every planted call,
would still have said "ruled out" in 181 of 200 plants. The plan allows
40. So a better rule alone would not have saved this test.

**A four-click row need not be a four-click call** *(post hoc)*. Four of
all 312 rows have a second view on another tag of that day, and all four
second views have five clicks. In two the missing click is the last one:
by the caller labels, once on another whale's tag and once on the
caller's own. Distance is not shown as the reason in either. In the other
two, the extra mark is one that the five-click view enters for two
overlapping calls, so whether the call had four or five clicks stays open.

**What the shapes say** *(post hoc)*. Of 239 four-click rows of other
whales, 2 have the shape of a cut 1+1+3 by our rule, and 0 to 6 by
stricter or looser ones. A rule without a template finds as large a share
among the wearers. 207 of the 239 rows are from one tag on one day, which
has no second tag to check them.

## The question

On a tag, the wearer's own calls are loud and the calls of other whales
are fainter. If a faint last click is often missed, the annotation of
another whale's call ends one click early. That is one rival to reading
the last marked click as the end of the call (the *faint tail*). In the
[S19A](../../SOURCES.md#s19a-retagged-deployment) table other whales
(`Focal` 0) have 239 four-click rows per 1,246 five-click `1+1+3` rows,
and wearers (`Focal` 1) have 36 per 819. We saw click counts by role, not
shapes, before the plan. A 1+1+3 without its last click has the shape
*long, long, short* (a head match, H). Without its first click it is
*long, short, short* (a tail match, L). The plan compared the excess of H
among other whales over wearers with the same excess of L (Δ), against a
third of the overall excess of four-click rows (E/3).

## Result by the plan

| Planned rule (tolerance 0.531) | Wearer | Other whales |
| --- | ---: | ---: |
| Five-click 1+1+3 rows | 819 | 1,246 |
| Four-click rows | 36 | 239 |
| Head match H / tail match L / merged interior I | 0 / 0 / 21 | 0 / 5 / 156 |
| Near two shapes / near none | 13 / 2 | 59 / 19 |

Δ = −0.0040 (95% over dates −0.0070 to 0.0000), E = +0.1479 (−0.0810 to
+0.3237), E/3 = +0.0493. The upper bound is below E/3, and so is the
point on the later dates (0.0000 against 0.0079). But in **200 of 200**
plants, each with 61 more calls that had lost their last click, the test
still said "ruled out". The plan calls that **inconclusive**. Leaving out
one date moves Δ between −0.0052 and −0.0013.

The interval of Δ is nearly empty. H is 0 in both roles on every date, so
it comes from five tail matches on two dates. [May 2018](../../SOURCES.md#s04-may-recordings),
another year and another annotation, has 0 head matches in either role
and 7 tail matches among other whales. The plan needs 10, so it gives no
information.

**The later dates cannot test this.** After 31 March 2015 the table has
35 four-click rows of other whales and 5 of wearers. Of these 40, 37 are
from 12 and 24 April 2016, which have fewer than five 1+1+3 rows and so no
template. Three were classified, none of a wearer.
[results.txt](../../experiments/head-tail/results.txt) prints zeros for
the two dates.

## Why the planted check failed

*Post hoc* ([program](../../experiments/head_tail_second.py),
[output](../../experiments/head-tail/second.txt)). The plan asks that
"ruled out" appear in at most 40 of 200 plants. "Added" is the plan's
way: 61 rows of 1+1+3 lose their last click and join the 239 short ones.
"Swapped in" keeps the number of short rows and turns 61 of them into cut
1+1+3 calls of the same date.

| Plants of 61 | Rule | Planted calls found | Mean Δ | Mean E/3 | "Ruled out" |
| --- | --- | ---: | ---: | ---: | ---: |
| Added (the plan) | planned | 2% | −0.004 | 0.070 | 200 |
| Added | nearest shape, below | 58% | +0.029 | 0.070 | 200 |
| Added | perfect | 100% | +0.047 | 0.070 | **181** |
| Added, bar held at 0.049 | perfect | 100% | +0.047 | 0.049 | 0 |
| Swapped in | planned | 1% | −0.004 | 0.049 | 200 |
| Swapped in | nearest shape, below | 35% | +0.015 | 0.049 | 200 |
| Swapped in | perfect | 100% | +0.046 | 0.049 | 0 |

- **The rule was blind.** Its tolerance is the 95th percentile of how far
  real 1+1+3 calls lie from their day's median. At that width a cut call
  is within reach of H in 94% of cases, but also of the merged-interior
  shape I3 in 71%, so 93% are called ambiguous
  ([diagnosis](../../experiments/head-tail/posthoc.txt)). It fails in both
  designs. Of the rows with a planted lost first click, 81% were read as L.
- **The bar moved.** Adding 61 short rows lifts E/3 from 0.049 to 0.070,
  while the most those rows can add to Δ is 0.051. With ten other random
  seeds the perfect rule fails 163 to 180 times. With 83 added rows it
  fails 23 times, with 100 never. With the bar held where the data put it,
  it never fails.

Either fault alone was enough to make the check fail.

## What the second tag shows

*Post hoc.* Two tags of one day can carry the same call. We took the clock
between them from calls that both list alike, then looked for a second
view of each four-click row (three clicks within 5 ms). Of the 312 rows,
251 are from dates with one tag and 53 from tag pairs with too few shared
calls to set a clock. Eight can be checked. Four have no second view. The other
four:

| S19A line | Four-click view | Second view | Not in the four-click view |
| --- | --- | --- | --- |
| 2194 | sw090a, the wearer, `4R2` | 2481 on sw090b, `1+1+3` | **the last click**, marked in no row of sw090a |
| 2683 | sw091a, another whale, `4R1` | 2753 on sw091b, its wearer, `5R1` | **the last click**, marked in no row of sw091a |
| 2411 | sw090b, another whale, `4R2` | 2126 on sw090a, `1+1+3` | click 4, also entered for an overlapping call on both tags |
| 2562 | sw090b, another whale, `4R1` | 2267 on sw090a, `5R2` | click 1, also entered for an overlapping call on both tags |

The shared clicks agree within 0.03, 0.82, 0.24 and 2.77 ms.

- **Two rows read as cut calls.** By the caller labels, line 2683 has the
  direction the rival predicts: another whale's tag lacks the last click.
  Line 2194 is the reverse. The caller's own tag lacks it, and another
  whale's tag has it. It is also the only head match of a wearer by the
  tighter rule below.
- **Distance is not shown as the reason.** The rival needs a caller far
  enough away for its last click to be faint. [T-297](pair-range.md) found
  that calls credited to either whale reached both tags with nearly the
  same delay: over the day the path difference was 1.9 m on sw091a/b and
  0.1 m on sw090a/b. One of its bouts, S01 rows 2695–2735, covers line
  2683 (S01 row 2719). For sw091a/b [T-208](own-tag-reply.md) puts the two whales about 1 m
  apart if the labels are right, and cannot exclude one source credited to
  both tags. The [pulse intervals](pair-voice.md) of that day do fit two
  whales. Why the clicks are missing cannot be seen in a table.
- **Two rows are open.** In the five-click view the extra mark lies within
  0.05 ms of a click of an overlapping call. In the four-click view the
  same moment is marked too, but only for the other call.
  [T-2524](second-voice.md) found such marks, one click entered for both
  whales, in about one overlapping pair in five. One reading is that two
  whales clicked at once and one view gave the click to one of them only.
  The other is that the longer view counted a neighbour's click. The table
  cannot tell them apart.
- **No four-click row was confirmed by a second view.** The labels `4R2`
  and `4R1` therefore do not show that a call had four clicks. Of the 286
  `4R2` rows with a role, 12 have a longest gap over 1.5 times the
  shortest.
- **This gives no rate for sw061b.** On the pairs with a clock the views
  disagree between four and five clicks in 4 of 389 calls. sw061b, with
  most of the short rows, was the only tag of its day in this table.

## The shapes, with a tighter rule

*Post hoc.* Each four-click row goes to its nearest shape if that lies
within 0.25 (log) and the next is at least 0.10 farther. We chose both
numbers after the planned result.

| | Wearer | Other whales |
| --- | ---: | ---: |
| Head match H / tail match L / merged interior I / none | 1 / 0 / 21 / 14 | 2 / 2 / 141 / 94 |
| H for cutoffs from 0.15 to 0.80 and margins from 0 to 0.20 | 1 to 3 | 0 to 6 |
| First two gaps alike and over 1.3 times the third, no template | 5 (0.61% of 819) | 6 (0.48% of 1,246) |

- **The count depends on the rule, the direction does not.** The rule
  without a template finds 95% of cut 1+1+3 calls. It shows no excess of
  cut-looking rows among other whales. Two of its six are labelled `1+31`,
  a named four-click type of the same shape, and are also the two H rows.
- **How many cuts it would find depends on the day.** The nearest-shape
  rule finds 58% of planted lost last clicks over all dates, but 18% to
  94% by date and **33%** on 2 March 2015, where the short rows are. If 61
  calls of that day had lost their last click, it would add about 20 head
  matches. It found 1. A one-sided 95% Poisson bound is 14 of the 464
  calls (3.1%). That takes the calls as independent, but the 207 short
  rows come from 28 bouts, and planted cuts carry no timing error, so the
  true bound is probably higher.
- **The I class is not explained.** All 141 I rows of other whales carry
  the label `4R2`. On 2 March 2015 a 1+1+3 without its fourth click would
  have gaps of 351, 323 and 320 ms, the shape of a regular four. The
  shapes cannot tell the two apart, and line 2411 above is one of the 141.

## Where the excess sits

*Post hoc.* 207 of the 271 four-click rows of other whales are on sw061b,
2 March 2015.

| Rows | Other whales | Wearers | E |
| --- | ---: | ---: | ---: |
| Dates with a template (the plan) | 239/1,246 | 36/819 | +0.1479 |
| All dates | 271/1,246 | 41/821 | +0.1676 |
| The plan's, without sw061b | 32/782 | 33/544 | −0.0197 |
| All dates, without sw061b | 64/782 | 38/546 | +0.0122 |
| The plan's, without sw061b and 16 April 2014 | 11/764 | 3/526 | +0.0087 |

Most of the excess is one tag-day. What is left has no clear sign. Per
five-click row of any type, the ratio that prompted the plan, other whales
have 4.5 times as many four-click rows as wearers, and 1.2 times without
sw061b. On sw061b 130 of the 207 rows carry caller number 2. The numbers
of whales without the tag start again at 2 in each bout there, and in
`sw061b00` label 2 probably holds two voices
([S19A](../../SOURCES.md#s19a-retagged-deployment)).

## What this does not show

- **Nothing is ruled out.** The planned test failed its own check. All
  else here was chosen after its result, on dates that many studies have
  used.
- **Regular calls cannot be checked by shape.** A regular four could be a
  regular five that lost a click at either end.
- **Who called.** `Focal` 0 is not proof of a distant whale, and other
  whales may simply use other calls. The planned size-matched check (Δ
  −0.0002, −0.0037 to +0.0056) says nothing on this: it uses the planned
  rule, which finds 2% of the losses.
- **Rows are not calls.** Of the 2,067 rows of 1+1+3, 350 appear alike on
  a second tag (all gaps within 2 ms). Joined, they are 1,892 calls, and
  75 rows of wearers are also counted as calls of other whales. No two
  four-click rows match in this way (0 of 312). That does not mean that no
  short row has a second view, see above.
- **The recounts check the arithmetic, not the rule.** The
  [first](../../experiments/head-tail/check.txt) and
  [second](../../experiments/head-tail/review.txt) use the plan's shapes
  and tolerance. The second takes the recall of 0.580 from the main
  program's output, so its bound of 10.9 calls is not a separate result.
- **The templates and the tolerance come from the same dates** as the
  calls they are applied to.
- **One row is not a call of four clicks.** Line 3165 (sw103a, `4D`) has a
  gap of 0.0 ms, a click marked twice. Its date was not scored.

## The order of events

The plan was committed at 12:34 (UTC+4, `07e5bfae5`) and a coding note at
12:35 (`c9250352c`), after a first run had stopped on a row with a missing
gap. The program came with its results at 12:40. None of these commits was
public before the result. That no shape had been computed before the plan
is our own account. The plan asks for 200 plants with a lost first click.
The program made 50.

## Corrected on 26 December 2026

A second review found these claims in the first version. We checked each
on the data.

| First version | Now |
| --- | --- |
| The test failed because its tolerance could not see a lost last click. | That is one of two faults. A perfect rule fails the planted check as well. |
| Most short calls are "a regular type (`4R2`)" that matches the merged shape "by coincidence". | The label does not show this. Two of the four rows with a second view read as cut calls and two are open. |
| "Without that tag-day, other whales have no excess of four-click calls at all." | The sign of what is left depends on the rows chosen. |
| "Other whales have 3 four-click calls and wearers none" after 31 March 2015. | 35 and 5. Only three could be classified. |
| About 35 more head matches expected, and at most 10.9 lost clicks (0.87%), "the number to use". | Withdrawn. Both use the recall over all dates. On the day that matters it is 33%, not 58%. |
| "Only 2 of 239" as a count of shapes. | 0 to 6, depending on the rule. |

The review also read lines 2411 and 2562 as five-click calls that lost a
click. We do not follow it there, because the extra mark is entered for
two calls.

## Closest work

Merged:

- [T03 · Which coda labels survive losing an endpoint?](../failed/edge-types.md)
  ([#1014](https://github.com/DenisSergeevitch/whales2human/pull/1014))
  cut the first or last click from 1,911 labelled fives of 2010–2012 and
  let a classifier of gaps, which allows for a lost end click, name the
  type. It misread 297 of them without their last click (16%), 348 without
  their first (18%) and 100 of 333 real fours (30%), 98 of these as fives.
  Most were read correctly. Its planned prediction, at least five points
  more errors after a lost first click, failed. It asked for calls marked
  twice, independently. This page adds roles, other dates (2014–2016) and
  four rows with a second view, marked by the same team.
- [T-297](pair-range.md), [T-208](own-tag-reply.md) and
  [#747](pair-voice.md) timed and compared the calls that the same two tag
  pairs share. They limit what line 2683 can say, see
  [above](#what-the-second-tag-shows).
- [T-1554](missed-click-slope.md#where-it-is-weak) compared 402 calls on
  two tags of these days: 11 differ in click count (2.7%).
- [T-2698](ending-sound.md) searched the sound of 16 long calls of 2 March
  2015 on sw061b, the tag-day with most of our short rows. One of the two
  calls of other whales has an unmarked click 172 ms after its last mark,
  and none of the 14 of the wearer. So last clicks do go missing there.
  That one was not faint: it is as loud as the rest of its call and lies
  next to a louder click of the wearer.
- [Seven-click ceiling](seven-ceiling.md),
  [W01 tail omission](w01-tail-omission.md) and
  [W01 against a missed click](../../experiments/w01-missed-click-results.md)
  ask about longer calls.

Open on 26 December:

- [#3275](https://github.com/DenisSergeevitch/whales2human/pull/3275)
  (same owner) compares the two views of each call directly. On its
  development dates 377 calls differ at the end in 4 cases and at the
  start in 3. Where one view was the caller's own tag, the own view ended
  first 3 times and the far view never. On its scored dates 77 calls
  differ once at each end. **Our four rows are among its calls**: S01
  lines 2719/2789, its one early ending of a view it calls far, which it
  names, and 2228/2516, 2160/2445 and 2301/2598, which we found by running
  its program on the development dates. It counts 2301/2598 as a difference at the start.
  By the table above, that one is a click entered for two calls.
- [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  lists the S19A rows that repeat a call of another tag. It reports that
  the 2 ms rule, used above, misses 128 of 461 pairs.
- [#1770](https://github.com/DenisSergeevitch/whales2human/pull/1770)
  finds that a five that lost an inner click can be hard to tell from a
  real four: its rule risks confusing 19 of 28 later fours. We read only
  its title and opening lines, as with #3074.
- [#3258](https://github.com/DenisSergeevitch/whales2human/pull/3258)
  (same owner) measures click levels at the end on S62R audio. Its frozen
  rule says "ruled out" there, but it could only see fades behind 10 to
  15% of endings or more.
- [#1944](https://github.com/DenisSergeevitch/whales2human/pull/1944) asks
  whether rare labels of 2005–2012 are cut common calls, and
  [#1960](https://github.com/DenisSergeevitch/whales2human/pull/1960)
  compares the boundaries of S01 and S19A.

## Repeat

```sh
D=path/to/data
python3 -I experiments/head_tail.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --may-dir "$D/S04" --out experiments/head-tail/results.txt
python3 -I experiments/head_tail_posthoc.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --may-dir "$D/S04" --out experiments/head-tail/posthoc.txt
python3 -I experiments/head_tail_check.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --may-dir "$D/S04" --main experiments/head-tail/results.txt --posthoc experiments/head-tail/posthoc.txt --out experiments/head-tail/check.txt
python3 -I experiments/head_tail_review.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --out experiments/head-tail/review.txt
python3 -I experiments/head_tail_second.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --out experiments/head-tail/second.txt
```

Under a minute in all. The programs write every output themselves,
and the seeds are fixed. `head_tail.py`, `head_tail_posthoc.py` and
`head_tail_check.py` read the 27 May sheets. `head_tail.py` checks the
sheets and the S19A file against their known checksums.

**Next.** Listen past the last mark where the short rows are. The
[stereo clips](../../SOURCES.md#s07-wham-clips) of 2 March 2015 hold 46
four-click rows of other whales on sw061b (S19A lines 2 to 219, by the
join of [#748](caller-audio.md)), and T-2698 has a search for unmarked
clicks that works on them. Mark these 46 blind to the table. A new planted check should swap calls in, not add them.
