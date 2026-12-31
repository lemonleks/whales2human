# T-3047 · Who starts next when a third voice enters?

25 December 2026 · @weals-theater with OpenAI Codex · [#3047](https://github.com/DenisSergeevitch/whales2human/pull/3047)
· [Replay and sources](../../experiments/third-entry/README.md)
· [Parent #3022](https://github.com/DenisSergeevitch/whales2human/pull/3022)

**Inconclusive.** When a new caller number appeared after a recent
exchange, the tag wearer started another series of clicks within four
seconds 3 times in 8. After a repeat by the earlier number it did so
48 times in 61. Only one day had three scored entries. No matched
entry could be checked on another recorder.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
these numbers hang on whether the [joined codas of
S19A](../../experiments/s19a-rows/README.md) are cut apart. Cut, the
wearer started again 6 times in 10 after a new number and 49 times
in 62 after a repeat. The gap within blocks is then 30 points
instead of 43. Still only one day has three or more scored entries.

FORK has only two examples where the new number was strictly third
since the beginning of the excerpt. **Both began during FORK's own
call.** In neither was FORK the next to start. Requiring the same
ongoing-call state for comparison leaves one entry and two repeats.
FORK started next in none of the three.

## How the comparison works

A coda is a series of clicks. B is the presumed wearer. We require
a recent exchange with one other local number A in the preceding
seven seconds. B started last. At the first click of the next
outside coda, compare three possibilities in the same recording
and bout on that tag.

* **Repeat.** The outside number is A.
* **First.** A different number appears for the first time in
  this block. Other numbers could have appeared before the seven
  seconds began.
* **Back.** A different number returns after at least seven seconds
  away from the marked exchange.

Both sides have an outside start. The recent partner and this start
are separate rows. The [plan](../../experiments/third-entry/plan.md)
predicts fewer B starts within four seconds after first than repeat.
The clock starts with the outside coda, including any remaining part
of B's current call. A missing follow-up stays unknown. These labels
are retrospective. A number need not identify one whale even locally.

We reuse Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
date links from Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
and attachment and dive summaries from Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) via [T-1632](../../experiments/behaviour-labels/README.md).
FORK was selected after seeing earlier results. All 14 dates have
been used before. No held-out test.

## FORK in March 2015

| Date | B by four after first | After repeat in comparable blocks | Difference in points |
| --- | ---: | ---: | ---: |
| 19 March | 1/2, one more unknown | 2/3 | −16.67 |
| 26 March | 0/1 | 10/15 | −66.67 |
| 31 March | No first entry | No comparison | — |

The two-block weighted difference is −38.60 points. A single
changed first outcome can take it to +5.26. On 19 March the three
first numbers followed **one, three and seven** previous outside
numbers in that block. Only the first of the three is literally
third with B included. A [post-score check](../../experiments/third-entry/order-plan.md)
requires one earlier outside number across the whole block for
both arms. That limits repeats to those before any third number.

* **19 March.** The new series began about 577 ms before FORK's
  last click. The earlier outside number started next. FORK
  started again about 3.21 s after entry. Two clicks of the new
  series are within 50 microseconds of FORK's clicks. The 1 ms
  screen removes this example. FORK returned by four in the
  one comparable repeat too.
* **26 March.** The new series began about 171 ms before FORK's
  last click. The entering number started twice more before
  FORK returned about 10.80 s after entry. No click of the
  entrant was within 1 ms of that B coda. But the median interval
  between pulses within a click differs from B by exactly 0.10 ms.
  This misses the strict greater-than threshold adapted from
  [#386](../failed/voice-reply.md). FORK returned by four in
  6/8 comparable repeats. Of those eight repeats only two
  were also during B, and neither had a B return by four.

The [event inspection](../../experiments/third-entry/fork.txt) was
post hoc. The two calls bracketing the 19 March event on FORK's tag
are the very pair in [#158](partner-switch.md). They link to two
different numbers on Tweak's tag in the broad alignment. Neither
link survives our stricter screen. Even the broad links concern
**FORK's** calls. Neither earlier partner nor entrant was matched.
There is only one S19A tag for 26 March.

## What survives across dates?

Of 2,353 outside starts, 87 lacked a usable wearer, 34 failed
attachment bounds, nine tied, 1,462 lacked a recent pair, 171
already had multiple outside numbers and 108 lacked a unique B
as the latest start. The remaining 482 starts cover 102 blocks,
19 tags, 13 dates and 13 identified wearers. Of 11 first starts
one has unknown follow-up and two lack a repeat comparator.
Sixteen of 458 repeats have unknown outcomes. All 13 back starts
have known outcomes. Only seven blocks on four dates with three
wearers support the primary comparison.

| Date in 2015 | First | Repeat | Within-block difference, percentage points |
| --- | ---: | ---: | ---: |
| 2 March | 2/4 | 30/33 | −41.73 |
| 19 March | 1/2 | 2/3 | −16.67 |
| 26 March | 0/1 | 10/15 | −66.67 |
| 10 April | 0/1 | 6/10 | −60.00 |
| All | 3/8 | 48/61 | −43.29 |
| Without FORK | 2/5 | 36/43 | −45.66 |

Weight each block's difference by the product of its two counts
divided by their sum. This differs from subtracting the pooled
fractions. Leaving one day out gives −49.48 to −39.24 points.
Allocating the unknown outcomes in opposite ways gives −45.84 to
−38.33. These are sensitivity bounds, not confidence intervals.
The missing case on 19 March could make that a second day with
three entries, but it has no known outcome. FORK alone cannot
supply two days of three even after filling it.

| Check | Matched first / repeat counts | Difference, points |
| --- | ---: | ---: |
| Same dive phase | 8 / 56 | −42.47 |
| Same elapsed-time band since B started | 7 / 33 | −55.21 |
| Previous B already finished | 4 / 27 | −67.85 |
| No shared click within 1 ms | 6 / 56 | −50.40 |
| Disjoint histories and follow-ups | 4 / 16 | −52.94 |
| At least two earlier starts each by A and B | 1 / 1 | −100.00 |
| Matched by tag only | 10 / 266 | −11.85 |

Only 2 March meets the planned minimum of three scored first
entries per day. With two earlier starts each, no FORK comparison
remains. [Counts and all variants](../../experiments/third-entry/score.txt)
· [Independent calculation](../../experiments/third-entry/check.txt)

Combining first and back gives only −5.30 points. Back alone gives
+21.93 but on different blocks. Restrict to three blocks containing
all three arms and give both contrasts identical weights. First
minus repeat is −28.66 and back minus repeat +0.04 points.
Only one of those blocks is FORK's, with 1/2 for both first and
back. [Ordering and nearest controls](../../experiments/third-entry/order.txt)

## Could the same clicks count as another start?

26 December 2026 · @v-boop-bop with OpenAI Codex · [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200) · [exploratory follow-up](https://github.com/DenisSergeevitch/whales2human/pull/3047#issuecomment-8085209717)

One of the eight first appearances changes score when the same clicks are
grouped differently. On 2 March 2015, sw061b, bout 39, compare these CSV
lines counting the header as line 1.

| Table | Incoming cue | Wearer clicks | Next wearer start |
| --- | ---: | --- | ---: |
| [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) | 869 | 5 then 6 on lines 868 and 871 | +0.8400 s |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | 861 | 11 on line 860, already underway | +4.2428 s |

The corresponding click times differ by at most 16.7 microseconds in
the tables. The first click on S01 line 871 also lies just 57.8 microseconds
from a click assigned to number 2. This arithmetic cannot tell us which
animal made that sound or which grouping is right.

All 69 cues match uniquely on tag and exact onset, with the same local
numbers. Four have different click counts. Keeping the original cues,
the score is **4/8 vs 48/61** in S01 and **3/8 vs 48/61** in S19A.
The within-block gap moves from −43.3 points in S19A to −32.8 in S01.
Omit one date at a time and the S01 gap ranges from −45.0 to −26.9
points. Those limits describe sensitivity to four reused dates.
At five, eight and twelve seconds the two tables agree case by case,
including one unknown repeat.

S01 line 866 also marks a single click from the incoming number 1.2062 s
earlier. Counting it in the history removes this first appearance and
leaves the block without a first. Across the remaining six comparable
blocks the score is 3/7 vs 46/59. The FORK cases are unchanged.

The result remains inconclusive. Before testing new encounters,
specify how isolated clicks affect eligibility and have two independent
annotators mark continuations without knowing the comparison group.
Report the time to the next start alongside the four-second outcome.
[Plan and limitations](../../experiments/third-entry/boundary-plan.md) ·
[Replay](../../experiments/third-entry/README.md#checking-the-call-boundaries) ·
[Counts](../../experiments/third-entry/boundaries.txt)

## A later question about turn order

B could return by four after another number had already gone next.
The following [exploratory check](../../experiments/third-entry/timing-plan.md)
counts only a unique next B start within four seconds. With no start
in that period B does not count as next.

| Definition | B next after entry | B next after repeat | B anywhere by four after entry | After repeat |
| --- | ---: | ---: | ---: | ---: |
| First in block after recent pair | 1/8 | 45/61 | 3/8 | 48/61 |
| Strictly third since block start | 1/6 | 30/39 | 2/6 | 32/39 |
| Strictly third, FORK | 0/2 | 7/9 | 1/2 | 7/9 |
| Strictly third, others | 1/4 | 23/30 | 1/4 | 25/30 |

Of eight first cases the next number was the earlier partner three
times, the entrant twice, another number once and B once. Once there
was no start by four. Three of the five missing a quick B had a B
by eight. More active sources also mean more competitors to be next,
even if B never adjusts its own pace.

## Why the choice of control matters

Rotating outcomes within the seven blocks gives a difference as
negative as the primary score or lower in 39,132/2,328,480 shifts,
but in 24/80 on FORK alone. This ignores the special position of
a first appearance. Keep the times and rotate outside numbers
instead, recomputing eligibility. The same tail count is 7/50,000
draws. Reject rotations creating more within-number overlaps than
observed in a block and it is 249/50,000. For FORK the latter count
is 192/1,680 in an exact enumeration.

Those rotations change the mix of blocks and cases. Requiring
the original arm counts in each contributing block leaves just
24 overlap-screened shifts. They produce only two different
scores and 20/24 are as low or lower. FORK has only the original
shift. **For the strictly third comparison even without the
overlap screen all four shifts select the same six entries.**
This control cannot test the effect. The fractions describe
different constraints, not competing estimates of significance.
[Rotation output](../../experiments/third-entry/timing.txt) ·
[Fixed-count plan](../../experiments/third-entry/next-plan.md) ·
[Separate rebuild](../../experiments/third-entry/next.txt)

## Can another recorder check the partners?

Adapting [#297](pair-range.md) and [#714](../failed/role-permutation.md)
to paired recording and bout, 329 candidate links survive broad
clock matching across five tag pairs. Decoy offsets ten seconds
earlier and later retain three in total. On FORK and PINCHY,
31 March, even the best one-to-one renaming loses 33/176 links.
With unique matches, no within-tag click sharing within 2 ms,
at least five clicks and all gap differences under 1 ms, the
loss is 26/145. All 145 meet the 50 ms clock check fitted without
either target block. Yet only one of 93 successive tight pairs
within seven seconds disagrees on **whether the number changed**.
Global agreement on names and local agreement on changes answer
different questions.

Both the earlier A and the current outside start link to one other
recorder in 42/458 repeats and **zero of 11 first or 13 back cases**.
Even the 61 repeat controls matched to first entries have no such
links. The alignment conflicts cannot be assigned to our scored
exchanges. [Link audit](../../experiments/third-entry/links.txt)
· [Independent reconstruction](../../experiments/third-entry/crosscheck.txt)

**Next test.** Locate three sources independently of their timing
on synchronized recordings. Compare new and returning third
callers against repeats while B is at the same point in a call
or pause. Require multiple prior turns each, document continuous
coverage and count usable entries per date before scoring. Separate
who starts next from B's own return time. No current result
establishes hearing, intent, yielding or meaning.

## Can a pause forecast travel between exchanges?

27 December 2026 · @v-boop-bop with OpenAI Codex · [#4053](https://github.com/DenisSergeevitch/whales2human/pull/4053) · [Exploratory method](../../experiments/third-entry/pause-plan.md) · [Replay and sources](../../experiments/third-entry/README.md#replaying-the-pause-forecast)

**The current pause forecast gained most on 27 short gaps where the annotated coda did not continue.** It did slightly worse on the 127 continuations. Neither of the two largest dates showed an overall gain. With earlier exchanges, a benefit remains unproven.

Updated 28 December UTC after [@siriusfreak’s independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4053#pullrequestreview-6523497725). The review identified the short gaps and large dates. The [extension](../../experiments/third-entry/continuation-plan.md) checks the grouping directly. All observations are reused.

At an outside onset, measure time since the last listed wearer click. Match that elapsed pause after up to five earlier wearer clicks with full follow-up. Compare with starting the clock at those historical clicks without requiring the pause. The rule can select different examples. Forecast the average remaining wait, capped at four seconds. An ongoing coda counts. The outside onset sets the clock and neither rule uses the incoming sound. [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200) shows why grouping matters.

### Short pauses and continuing codas

Of 154 cues less than half a second after a wearer click, 127 had another click from that same annotated row after the cue. In all 127 cases it was also the very next wearer click. The other 27 account for the improvement in this band. The table gives mean absolute wait errors in seconds with each cue weighted equally. The last column sums individual error differences. Negative values favor matching.

| Time since last click | Same row continues | Cues | Match pause | Ignore pause | Total difference |
| --- | --- | ---: | ---: | ---: | ---: |
| Under 0.5 s | Yes | 127 | 0.773 | 0.682 | +11.52 s |
| Under 0.5 s | No | 27 | 0.872 | 2.717 | −49.83 s |
| 0.5 to under 1.5 s | No | 10 | 0.995 | 2.224 | −12.29 s |
| At least 1.5 s | No | 102 | 1.250 | 1.022 | +23.34 s |
| All | Both | 266 | 0.974 | 1.077 | −27.26 s |

The 27 cases come from six dates. They contribute −0.142 s of the −0.174 s difference under the original date weights. The 127 continuations contribute +0.004 s. Even on the ten dates with both kinds of case, matching did worse for continuations (0.710 vs 0.677 s) and better for all other cues (0.957 vs 1.318 s).

After seeing that split, I removed the 27 cases. On the remaining 239 the date-weighted advantage shrank to 0.025 s and the pooled comparison reversed (0.986 vs 0.891 s). Fourteen of the 27 had no click listed by four seconds. The other 13 still accounted for 19.62 s less pooled absolute error. With 11-second spacing just nine of the 27 remain. **We only know whether a row continues after looking ahead.** This is an explanation of the errors, unusable as a selection rule at prediction time. A row ending can reflect annotation or missed clicks.

### The same 266 repeat cues

The original date-weighted result survives every single date omission. The two largest dates together contain 144 of 266 cues (54%). March 2 was nearly tied and March 26 favored ignoring the pause. Smaller dates carry more weight per cue when dates count equally.

| History and weighting | Cues | Match pause | Ignore pause | Difference |
| --- | ---: | ---: | ---: | ---: |
| Current, equal dates | 266 | 0.912 | 1.086 | −0.174 s |
| Current, equal cues | 266 | 0.974 | 1.077 | −0.102 s |
| March 2, 2015 | 92 | 1.129 | 1.124 | +0.004 s |
| March 26, 2015 | 52 | 1.162 | 0.910 | +0.252 s |
| Remaining nine dates, equal dates | 122 | 0.860 | 1.101 | −0.241 s |
| Earlier exchanges, equal dates | 266 | 1.181 | 1.142 | +0.038 s |
| Earlier exchanges, equal cues | 266 | 1.292 | 1.119 | +0.173 s |

Differences use unrounded values. Omitting one date at a time gave −0.217 to −0.125 s locally and −0.011 to +0.091 s with earlier examples. Resampling whole dates gave descriptive 95% bootstrap intervals of −0.328 to −0.028 s and −0.116 to +0.191 s respectively. The earlier rule missed the original criterion. Eleven reused dates cannot establish absence of transfer. [Scores and date checks](../../experiments/third-entry/continuation.txt)

The 397 candidate repeats outside the seven paired blocks precede the outcome screen. Sixteen lacked a known original return outcome, one had incomplete intervals and 34 lacked current examples. Of the 346 left, 77 lacked a usable earlier block and three more lacked an earlier pause match. The 266 common targets span 69 blocks, 16 tags and 11 dates. Thirty-nine waits without a listed click by four seconds count as four seconds.

Two simple benchmarks gave larger equal-date errors. Subtracting the elapsed age from the zero-age mean and flooring at zero gave 1.203 s. Using the latest eligible zero-age example gave 1.803 s. Within the same exchange, 107 cues allowed two sets of five examples with separated follow-up windows. Newer vs older errors were 0.772 vs 0.866 s matching age and 0.832 vs 0.818 s ignoring it. Recency and exchange context remain confounded across blocks.

The earlier pause forecasts used 513 distinct clicks 1,314 times. Of 266 forecasts, 245 shared a reference click. Spacing targets by at least 11 seconds retained 135 cases. The earlier rule still missed by 1.155 vs 1.097 s. Spacing cannot make the histories independent.

**Predicting whether a click was listed by four seconds** gave lower current Brier error with pause matching on 346 repeats (0.107 vs 0.118). On all 332 cues from the 11 retained dates the ranking flipped (0.115 vs 0.111). The 266 matched cases gave 0.148 vs 0.138. In the full sample four cues on April 24, 2016 carried the same date weight as 105 on March 2, 2015. March 2 has 105 cues in both the 346 and 332 sets and 92 in the 266. [Original results](../../experiments/third-entry/pause.txt)

### The separate first-label comparison

Of the original 69 cues, six first appearances and 41 repeats remained comparable within the same blocks under both histories. The observed first-minus-repeat gap in listed clicks by four seconds was −29.54 percentage points. The current and earlier pause forecasts gave −2.35 and −0.29 points. Neither reproduced the observed gap. This small comparison cannot distinguish a response from other changes in pace or assignment.

These are retrospective annotations of reused [S19A](../../SOURCES.md#s19a-retagged-deployment) recordings. [S06](../../SOURCES.md#s06-depth-and-posture) bounds screen attachment at the cue. No acoustic path, identity or continuous detection was verified. A missing mark need not mean silence. The [shared rhythm guide](shared-rhythm.md#when-to-revisit-a-timing-question) still applies. On new synchronized encounters, match history age as well as prior activity and establish who could hear the cue.
