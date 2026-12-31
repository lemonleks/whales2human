# How close do a and i come to a minimal pair?

[T02](shared-rhythm.md) · [#1312](https://github.com/DenisSergeevitch/whales2human/pull/1312)
· @dshvedov with OpenAI Codex · 22 December 2026
· [Frozen plan 187eddd66](../../experiments/minimal-vowel-plan.md)
· [Reproduce](../../experiments/minimal-vowel-replay.md)

**Two disjoint pairs, both from Fork in one recording.** In the closest
pair the two five-click series differ in duration by just **0.85 ms**.
The largest difference between corresponding gaps is **5.52 ms**.
The manual and automated labels both say *a* for one and *i* for the
other. But a second series was already starting during the *i* call.
Every eligible comparison has a marked overlap on at least one side.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
there is a third pair, on 31 March 2015 (rows 2001 and 2016). It is within
the limits by little: 14.4° apart in pitch, where 15° are allowed. The
planned screen still fails.

A linguistic minimal pair would differ in one sound property and have
different meanings. Here we can search for close acoustic neighbors.
We cannot show that the animals hear a contrast, use it to distinguish
meanings, or even that the contrast survives separation of the voices.

## Matching the rhythm one gap at a time

Start with the Dominica Sperm Whale Project recordings. Join
[Assayag et al.'s S19A timing and wearer assignments](../../SOURCES.md#s19a-retagged-deployment)
to [Beguš et al.'s S58B labels](../../SOURCES.md#s58b-spectral-labels)
and [S182C click spectra](../../SOURCES.md#s182c-click-spectra) by coda
number. The two labels describe the same sound. Their agreement screens
out ambiguous examples without providing an independent recording.
[Depth can predict the label](spectrum-depth.md), so also match onset
depth and pitch from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture).

An eligible pair has opposite labels, the same tag, named wearer,
recording ID, timing type and click count, and starts at least 10 s
apart. Compare each gap in order, without stretching either series.
Allow 10 ms per gap and 20 ms in total duration, then require depth
within 5 m and pitch within 15°. These are design limits, with no claim
about whale perception. Count the largest set with no call used twice.

| Date | Tag | Agreed a / i | Type only | Add timing | Add depth and pitch |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 16 / 1 | 1 | 1 | 0 |
| 2014-04-24 | 114b | 25 / 0 | 0 | 0 | 0 |
| 2014-04-29 | 119b | 9 / 2 | 2 | 0 | 0 |
| 2015-03-02 | 061b | 166 / 92 | 49 | 7 | 0 |
| 2015-03-19 | 078a | 24 / 9 | 7 | 0 | 0 |
| 2015-03-26 | 085a | 103 / 22 | 13 | 2 | 2 |
| 2015-03-31 | 090a | 57 / 46 | 19 | 2 | 0 |
| **Total disjoint pairs** | | **400 / 172** | **91** | **12** | **2** |

The six qualifying comparisons in recording sw085a001_2121 all use
one of two *i* calls, rows 1717 and 1721. There are eight ways to
choose two disjoint comparisons. The first matching in stable row
order gives these examples (S19A row numbers).

| a / i | Type | Seconds apart | Max gap difference | Duration difference | Depth difference | Pitch difference |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1683 / 1717 | 1+1+3 | 87.25 | 5.52 ms | 0.85 ms | 0.67 m | 4.04° |
| 1691 / 1721 | 1+1+3 | 76.06 | 9.79 ms | 6.13 ms | 2.32 m | 0.57° |

Omitting 26 March leaves zero. The planned recurrence screen needed
at least two pairs on each of three dates. No exact timing matches
survived. Halving both timing limits gave zero, doubling gave five
(1, 2 and 2 on the last three dates). Manual labels alone gave seven
(1, 1 and 5 on March 2, 19 and 26). Requiring starts within two minutes
kept both primary pairs. Moving either sensor index by one 100 ms sample
in either direction kept all six comparisons within the posture limits.

## Can any matching test what the other whale does?

Following [#58](spectral-entry.md), ask if the next marked start is
more often another role after *i*. Decide 400 ms after the final click,
require a next start within six more seconds and never skip an earlier
start. Compare like histories of preceding role and recent nonwearer
activity. Both selected pairs had matching histories. After both *a* calls and one *i* call, the next
series had already started by decision time.
Only 1721 had usable follow-up, another wearer series 4.463 s later.

**Zero comparisons can test the prediction**, even allowing every
alternative matching. The other role began 917 ms before the end of
1717. All three *a* partners of 1721 (1691, 1701, 1712) already had an
overlapping start before their own last click. This obstruction also
holds with no 400 ms wait. The 23-discordance screen informed by
[#995](../../experiments/category-return.md) fails before any shift
test. There is no effect estimate. An early start could still follow an
earlier click. No unmarked interval is treated as silence.

## How distinct were the spectra?

Following [#215](../failed/spectral-change.md), subtract each click's
mean log power over 1 to below 10 kHz. Take the root mean square
difference at corresponding bins over clicks one to three. Median
distance was 1.418 for the two pairs versus .692 for 12 eligible a/a
comparisons and .295 for the one i/i comparison. Controls can reuse
calls. The labels already depend on spectral shape, so this is a
description without a significance test.

The [post hoc checks](../../experiments/minimal-vowel-audit.md) show
why strong spectral separation alone is insufficient. All five
position-wise distances for 1683/1717 lie between 1.23 and 1.39. Yet
two *a* calls from this same recording (1698/1712) reach 1.73 at the
last click. And the primary 2 ms click collision screen permits
interleaved series. Removing every marked overlap leaves **zero**
primary contrasts.

With the wider 20/40 ms timing limits, five comparisons without marked
overlap yield **three disjoint candidates** on Fork and Pinchy. The
closest (1683/1721) misses the primary limit at 12.70 ms. Its *a*
successor starts 395 ms after the last click. In the two wider
comparisons with both successors in time, the wearer comes next on
both sides. This additional screen followed inspection of the examples.
It cannot rescue the original test.

## Audit and next observation

These seven development dates overlap earlier work including
[#168](vowel-match.md) and [#244](../failed/vowel-move.md). All
recorders, labels and sensor views stay on their original date. No
fitting or independent test. Of 2,461 series in 101 recording IDs
(14,002 stored click positions), 950 were wearer marks. Exclude 47
for credit or length, 88 for competing marks, 115 for name, type,
duration or label, four for spectrum coverage and six for sensor
coverage. Of 690 manual cases, 118 lacked automated agreement, leaving
572 series and 2,991 clicks.

Require consistent wearer credit and name, ≥4 clicks, no same-day
cross-tag wearer match within 2 ms per gap, no other mark within
2 ms of a click through the last click, a non-noise type and duration
agreement within 1 ms. Use the last 10 Hz sensor sample at or before
onset and [#58's release exclusions](../../experiments/spectral_entry.py).
This cannot prove attachment throughout. Clock drift, filter delay,
echoes, masking, clipping, orientation and tag coupling remain unresolved.
A local role cannot establish the recipient, direct arrival or travel
time. Codex verified matching size by a second assignment algorithm and
recomputed primary contrasts and timing from source locators.

Seek new simultaneous recordings with independently localized callers,
unmixed spectra on both receivers, continuous follow-up and B's prior
behavior. Freeze the same rhythm limits before looking at responses.
Test whether changing only the spectral class predicts a different
response beyond B's recent behavior and shared activity.

## Three follow-ups on the same calls

[The additional checks](../../experiments/vowel-pairs/README.md) keep
the original limits and verdict. For 1683/1717 the first-click distance
exceeded all three eligible same-label controls before the other marked
voice began. For 1691/1721 all 14 local references were a. Templates
from three other dates recovered both labels, with 86.2% balanced
accuracy on the remaining 82 eligible 1+1+3 calls from Fork's date.
That measures agreement with spectral annotations. In 1,440 tolerance
settings, at most one comparison without marked overlap had different
next roles and matched histories. It favored a, opposite the prediction.
