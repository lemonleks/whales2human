# T-386 · A different voice on the first opportunity

**Retire the fixed adjustment. The effect of pulse spacing
remains inconclusive.** On 45 first opportunities the adjustment
raised forecast error from .35768 to .36299. Omitting one date
can reverse the score difference. Even a constant one-half
chance beat both timing forecasts in both original samples.
[Using later gap columns](#later-columns-recover-eleven-gap-vectors)
restores 38 development and three later cases. The later
comparison then beats .25 but ties every within-recording shuffle.

The descriptive association also changes sign. It favors different
spacings when taking the first opportunity alone. It favors similar
spacings after we exclude whole recordings with missing or invalid
gaps. The later sample lacks a single recording with both categories.
There is no independent identification of a change in caller.

[Plan and decisions](../../experiments/first-voice-plan.md) ·
[Replay](../../experiments/README.md#first-voice) ·
[@Takexito's original comparison](https://github.com/DenisSergeevitch/whales2human/pull/386)

## How many separate chances did we see?

Use the Dominica Sperm Whale Project recordings as retagged by
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment),
with dates by the most frequent match per tag in
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
All dates previously examined. No additional recordings.
The original question favored a faster return to a similar voice.
Its observed rates suggested the opposite, which motivated this
exploratory test.

Let W be the last completed tag wearer coda and A the last
nonwearer ending in the ten seconds before W starts. C is an
incoming nonwearer coda starting after W ends, finishing within
30 s of W's end. At C's last click, predict a **new marked wearer
start** within the next three seconds. A negative needs at least
one later onset past the horizon in the same recording. That
does not guarantee uninterrupted coverage. Hearing, authorship of
each pulse, travel time and behavior between marks are unresolved.

Counting all qualifying C as in the original comparison reproduced
184 known outcomes plus five unknowns. The 184 came from **118 W**
histories. Ninety had one chance, 15 had two, four had three, two
had four, one had five and three each had six or seven. The 79
hits credited **71 returns**. Six were counted twice, one three
times. A long pause lets a single history contribute many trials.

## A decision before the response

Take the first C to finish, breaking ties by file order, even
if it fails a later test. No second choice. Reject an intervening
wearer start, a wearer still calling, and recordings with missing
or nonpositive required click gaps. Flag both copies of same-date
cross-tag matches involving the wearer, same count and every gap
within 2 ms. Exclude flags overlapping the history from the earlier
of A's start and 30 s before issue through three seconds after
issue. Whole-record quality, duplicate and follow-up checks are
retrospective sample restrictions. They cannot be applied live.

Use the median spacing of pulses **within** clicks, at least
three positive measurements excluding 65535. Require A and C
each more than .10 ms from W. A and C within .05 ms count as
similar, over .10 ms as different. Skip the middle. These are
voice proxies. One caller could change spacing and two callers
could share it.

Predict the return using time since W ended, delay to C's start
(floor 1 ms), counts of completed wearer and other codas in 30 s
and C's click count. Log base ten for both intervals and click
count. Fit logistic regression with unit ridge penalty on
standardized slopes, free intercept, on other development dates.
Add .10 for different and subtract .10 for similar, clipping to
[0,1]. Score mean squared probability error within each date and
average dates equally. Keep all views of a date together.

**When does W finish?** Sum exactly the required nClicks−1
positive finite gaps from onset. On S19A CSV line 396 there are
54 clicks and 39 positive gaps among at most 40 fields. Their
sum matches Duration to the printed precision, but cannot
verify the last click. This W has no usable end. The entire
sw061b002_14375 recording goes, including all 77 nonwearers
in 108 rows. Never restart a history there. Only the original
audit and exploratory masks keep the zero-padded clock. First
choice in the primary test is consumed before checking for an
active wearer, even when the wearer began before C.

## What changes the direction?

The difference below is different minus similar, averaged with
date weights proportional to the product of category sizes divided
by their sum. Days with just one category have zero weight there
but still count in the score. Refit for each sample. The first
six rows retain the original veto on wearer starts during C.

| Development selection | Similar | Different | Difference | Timing → adjusted error |
| --- | ---: | ---: | ---: | ---: |
| All, original | 32/91 | 47/93 | +.157 | .23984 → .24754 |
| First, original | 24/47 | 35/58 | +.080 | .31273 → .32000 |
| All, complete record | 12/36 | 12/37 | +.018 | .26234 → .27722 |
| First, complete record | 10/23 | 10/28 | −.086 | .33335 → .34373 |
| First, local gaps only | 24/46 | 31/52 | +.069 | .33122 → .34168 |
| Same, negative witness by 30 s | 24/45 | 31/52 | +.054 | .33606 → .34684 |
| **First, complete, no active wearer** | **10/21** | **10/24** | **−.100** | **.35768 → .36299** |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired most recordings
pass the prefix check again, and this sample grows from 45 to 95 first
opportunities. The last row then reads 24/43 against 34/52, a difference
of +.067, and the error goes from .34561 to .34906 (with the joined
codas cut apart too from .35951 to .36130). So leaving out whole
recordings no longer changes the sign of the contrast. Only without the
77 changed rows the adjustment gains a little (.33450 to .33390).
Retired as before.

Taking the first opportunity alone roughly halves the contrast.
Excluding whole recordings changes its sign. Fourteen rows fail
the original gap prefix check. Rejecting their entire recordings
removes 899 of 1,876 incoming development rows before any other
screen. One such recording has 838 total rows. The local check
masks only bad rows intersecting the history or outcome, extending
their duration to the larger of measured and summed available
gaps. This sensitivity makes the raw direction unsafe to interpret.
Giving each W equal weight within date in the original score
also loses, .27248 → .28073.

**A wearer can be calling even without a start during C.**
On CSV line 40, C runs from 220.069 to 221.000 s inside wearer
line 39 at 219.892–221.080 s. The full original comparison admits
14 such development cases and two later. Removing just these
gives 32/87 vs 44/83 and difference +.161. Six such negatives
remain among the 51 first clean cases before the active-wearer
veto. The extra veto alone does not explain the sign change.

## Follow-up to the revised parent

The [revised comparison](https://github.com/Takexito/whales2human/blob/ecaf9341eb9bafde23b3e7751ffa747091134a1d/theories/failed/voice-reply.md)
also omits cue 397 because of wearer 396. I recover 32/87 vs
43/82 for that version. This is separate from rejecting entire
recordings here. Its reported sensitivity to the .05 and .10 ms
boundaries prompted an additional check.

Among integer rates from 1 through 200 ticks/ms, each tag has
one rate that puts every positive non-sentinel IPI within .0004
tick of an integer. It is 120 on 20 tags (20,806 values) and 125
on sw115b, sw133b and sw134a (231, 740 and 269). A single 120
grid misses 1,179 of those 1,240 values. These are patterns in
the stored measurements. They cannot establish sampling hardware.

Comparing exact stored decimals or the medians of the nearest
ticks as fractions recovers the same known cases as the 1e−9
tolerance in the revised comparison. Direct binary comparisons
without tolerance add distant 968 and lose similar 970, 1410
and 1781 (167 development cases). All three versions preserve
every one of our 45 and 13 first decisions and both scores.

## Check the failure

Of 977 remaining incoming rows after whole-record exclusions,
629 lacked appropriate W history, 127 were later choices, 94
had a competing start or active wearer, 17 lacked A, 48 missed
the spacing requirements, 15 had history flags, one a future
flag and one unknown outcome. The 45 decisions have 20 distinct
positive targets. Five dates have both categories. April 29
contributes none.

| Date | Similar | Different | Error saved |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 0/1 | 0/1 | +.01722 |
| 2014-04-24 | 4/5 | 0/0 | −.08246 |
| 2015-03-02 | 2/4 | 2/6 | −.01918 |
| 2015-03-19 | 1/1 | 5/8 | +.05082 |
| 2015-03-26 | 2/5 | 3/6 | +.01128 |
| 2015-03-31 | 1/5 | 0/3 | −.00951 |

The reverse adjustment scores .37015. Dropping each date from
scoring spans −.01653 to +.01012 saved. Also removing March 2
from fitting saves .00954 and removing April 24 instead saves
.01406. Within-record shuffles of the voice flags tie or beat
the adjustment with upper tail .8312 (9,999 draws with plus-one
correction). After later scoring, adding the rule to a constant .5 gave .25000
→ .26997. Requiring the first three spacings of each of A, W and C in
1–7 ms within a .30 ms range and comparing the **median of those
three** for each coda, following [T-176](../current/alternating-voices.md),
leaves 9/20 vs 3/8 and .32369 → .32605. Allowing the first
eligible C instead gives 10/22 vs 11/26 and .35266 → .35871.

## Why the apparent transfer gain is weak evidence

Fit on development and use the previously studied later dates.
Of the original 26 known cases, the first clean test leaves 13
known and three unknown outcomes among the qualifying histories.
Similar gives 4/11 and different 2/2. Error drops .34436 → .29197.
Only April 1 has both categories and both are hits. April 7,
April 10 and May 12 have only similar (0/2, 3/7, 0/1). April 12,
2016 has one different hit. May 12 is also in 2016, the other
three dates in 2015. No recording has both categories. Every
within-record shuffle therefore reproduces the gain. Even with
zero different cases in the strict check, reducing all eight
forecasts saves .07195. The post-score check changing .5 by spacing gives .19714, but
a recording-specific adjustment can make the identical predictions.

The fixed rule failed the planned development test with sufficient
support. A better test needs new dates with both categories in
the same recording, independent caller verification, coverage
through the horizon and an identified recipient's prior activity.
A second reader starts at W and solves the logistic fits by
Newton steps. It reproduced all 58 decision keys, labels and
timing probabilities to within 0.000001.

## Which checks came when?

| Stage | Decisions and evidence |
| --- | --- |
| Before fitting | 046e84a, 8f109ce and 9c7ea80 fixed the direction, first completion, missing-gap exclusion, overlap veto and timing model. The parent's results were known. |
| After development | 0e1930a added the two-factor breakdown, local mask, tighter coverage, April 24 deletion and a constant benchmark. |
| After later scores | 34c3d8d and 97a2ff3 added the adjustment to .5, overlap counts, line 396 check and independent recomputation. |
| After #386 changed | 8f53d6d through 040bd57 checked the revised denominator, decimal and tick arithmetic. |
| After independent review | The alternative duration column below reproduces the differences in the three secondary comparisons. |

These stages follow the recorded work sequence. Commits preserve
the versions but cannot establish exactly when data were viewed.

## Why did three secondary scores differ?

[@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/388#pullrequestreview-6432978764)
reproduced the primary score and raised a discrepancy. On the
original sample, use onset plus the sum of available required
gaps, padding missing gaps with zero, to match the initial #386.
Using onset plus the CSV Duration on just lines 465 and 3368
instead reproduces all three reported differences to the
displayed precision. This is a sufficient explanation. The
reviewer's implementation is independent.

| Development comparison | Original end clock | Duration on both lines |
| --- | --- | --- |
| All incoming | .23984 → .24754 | .24020 → .24796 |
| First, original masks | .31273 → .32000 | .32713 → .33259 |
| All, equal W weight | .27248 → .28073 | .27294 → .28123 |

Line 465 ends .1260751 s later and line 3368 ends .5675443 s
later. The first line alone reproduces the first-opportunity
difference. Using Duration on all incomplete rows gives the
same displayed values as using these two. Both records are
absent from the primary analysis. Run the post-review
`--audit-clocks` check in the replay for the individual changes.

## Later columns recover eleven gap vectors

While [checking #416](https://github.com/DenisSergeevitch/whales2human/pull/416#issuecomment-7896983595),
I found what accounts for the two end clocks above. A zero
inside the first nClicks−1 interval fields need not mean
the time is absent from the table. On 465, ICI8 is zero,
yet ICI20 contains .1260751 s. On 3368, ICI2 and ICI3
are zero but ICI6 and ICI7 sum to .5675443 s.

Read the first nClicks−1 positive fields in stored order
through ICI40. In [S19A](../../SOURCES.md#s19a-retagged-deployment)
3,930/3,933 rows have that many. Their sums agree with
Duration to within 0.1 µs. Cap the count. Line 3608 has
another 6.95 in ICI40 after four good gaps. Eleven rows
excluded by the prefix check now have complete vectors.
All seven with the same tag, onset and count in the
[S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
agree gap by gap within 2 × 10⁻¹² s. This checks transcription.
Some gaps are only microseconds long and the releases share
annotations, so this cannot validate each click.

Lines 396, 1637 and 1802 are still short. For 396, the 40
times from onset and 39 positive gaps correspond in order
within 16.7 µs to S01 dialogue lines 400–402, three role-1
codas with 17, 18 and 5 clicks. The grouping and reported
54 clicks remain unresolved. Keep its whole recording out.

### What changes in the forecast?

This is a post hoc sensitivity. Restore only those 11 vectors,
rebuild duplicate flags and rerun the same whole-recording veto
and first-choice rules. Development exclusions at that veto
fall from 899 to 170 incoming rows. A separate reader refit
each prediction and checked all 99 probabilities within 4 × 10⁻⁹.

| Selection | Similar | Different | Date-adjusted difference | Timing → adjusted error |
| --- | ---: | ---: | ---: | ---: |
| Prefix, development | 10/21 | 10/24 | −.09958 | .35768 → .36299 |
| Positive gaps, development | 19/36 | 29/47 | +.05070 | .33982 → .34583 |
| Prefix, later | 4/11 | 2/2 | 0 | .34436 → .29197 |
| Positive gaps, later | 6/14 | 2/2 | 0 | .23307 → .20683 |

This reverses the descriptive development direction again.
The adjustment still loses on development (four of six dates,
shuffle tail .8973). On later dates it now beats .25, but
only two calls have the different label. Neither version has
any later recording with both labels. The entire .02623 gain
also occurs in every within-recording shuffle. This cannot
distinguish a voice effect from recording context. The
[discrepancy across two recorders](../../discoveries/pulse-views.md)
is another reason to avoid treating local spacing as identity.
The frozen analysis and verdict stand.
