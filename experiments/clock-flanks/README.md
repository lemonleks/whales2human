# Two marks to check on either side of a disputed click

T-5223 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/5223)
· 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**If two specific pairs are verified as common direct arrivals, only
the second A mark passes the direct-path timing test for the first
B mark.** This allows one arbitrary change in the clock correction.
It holds even at 100 m, 200 ppm and 1 ms error together. B could
also have no marked counterpart. We have timestamps for the checks,
**no independent verification of the arrivals**.

One encounter on 31 March 2015. [T-5049](../click-transport/README.md)
found that splitting a row admitted a first-to-first pair.
[T-5051](../pair-stress/jump.md) could keep that pair by changing
the correction between the first two B clicks, even with 15 ordered
matches and a possible match in every other row. Here we set aside
the other 14 target clicks and ask what **outside** observations
could rule that out. No inferred caller, listener, hearing or response.

## Locating the three events

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) on sw15_090a
and sw15_090b. Line 1 is the header. The table gives **one-based**
click positions. The code and the earlier names A0, A1 and B0 count
from zero. File order matters.

| Event | Original or default repaired A / B lines | Reordered A / B lines | Which clicks? |
| --- | --- | --- | --- |
| Earlier check | 2163 / 2451 | 2185 / 2473 | 13th on each |
| Disputed | 2164 / 2452 | 2186 / 2474 | First or second A, first B |
| Later check | 2166 / 2453 | 2188 / 2476 | First on each |

The reordered lines apply to both [T-4592](../s19a-rows/README.md)'s
`mend.py --by-time` and its [links.py](../s19a-rows/links.py) sort.
Both choices of split times give these same locations. Check the
mapping from printed times to continuous samples on each recorder
first. On B the checks are 7.710 s before and 5.107 s after B0.
Include intervening samples, adjacent clicks and competing paths.
An independent check would need evidence for the same emission on
both devices and its direct arrival on each, such as fine waveform
structure together with separately calibrated clocks, channel delays,
geometry and explicit alternatives for echoes and overlapping clicks.
Selecting the peak closest to the fitted offset would be circular.
[The earlier archive check](../pair-stress/offset_check.md#can-the-metadata-identify-the-arrival)
did not locate those waveforms.

## Why one change is insufficient if both checks hold

Let x, y be printed A and B times in ms. The offset U(y) converts B
time to A time. On each continuous segment U may vary at any rate
within ±r. Allow one discontinuity, either sign, unlimited size,
between distinct printed B times. Assume measurement errors preserve
segment membership. If order itself is lost, this model need not
apply. Use the [T-5051 direct-path bound](../pair-stress/offset.md)
for simultaneous receiver spacing at most D metres, receiver speed
at most 5 m/s, propagation at 1,500 m/s, error e ms per reading.

    |x − y − U(y)| ≤ h,    h = 1000 D / 1495 + (2+r)e.

The later receiver can move at most 5 m/s during the arrival gap.
The time errors contribute e on A and at most (1+r)e on B.
At D = 20, r = 50/1,000,000 and e = 0.5, h is 14.378 ms rounded.

One check must share a continuous segment with B0. Write y0 for
B0's time and x0 for A0's. For either check to share that segment
with A0/B0, the following is necessary.

    |(x − y) − (x0 − y0)| ≤ 2h + r |y − y0|.

| Check | Left side, ms | Drift term, ms | Excess, ms | Excess at 100 m, 200 ppm, 1 ms |
| --- | ---: | ---: | ---: | ---: |
| Earlier | 227.037 | 0.385 | 197.895 | 87.715 |
| Later | 220.200 | 0.255 | 191.189 | 81.399 |

Both fail. With one check alone the step could separate it from B0.
With two steps, using the A0/B0 center on B0 alone and the fitted
constant elsewhere preserves positive adjacent gaps of 7,379.64 and
365.77 ms in the tested times. Timing cannot rule that out.

**Post hoc reverse search.** Replace x0 by every A mark and allow
the inequality to pass for *either* check. This union leaves A1 alone
among 1,837 A marks on each repair, also among 1,840 on the original.
The first rival, A2, enters the union at 108.909 m under primary
drift and error, 106.549 m at 200 ppm and 1 ms. These are limits
of a necessary test. A common constant actually fits the two checks
and A1/B0 at 20 m. [Exact output and rival scan](locator.txt).

## How we chose the checks

The [second plan](locator-plan.md) followed the count below.
For each other B mark in this bout require no A mark to be
compatible with it on A0/B0's segment. Under A1/B0 require just one A
candidate and no other B candidate for that A, using the inequality
above with A1 in place of A0. Check both directions against the
entire deployment, including the disputed rows. Keep only edges
outside the three target parents that also pass the 1 ms veto below
and keep identical times, lines and positions on the original and
both repairs. Of 14 before and 273 after on each repair, 5 and 144
are individually impossible on A0/B0's segment. Applying all rules
leaves 5 before and 116 after across versions. Take the nearest to
B0 on each side. No role or pulse label enters the choice.

As a comparison, the [earlier line](../pair-stress/offset_early.md)
fitted only on groups 001 and 002 misses the earlier and later
checks in 004 by 4.78 and 1.98 ms. Across ten fits leaving out one
early B excerpt, the worst errors are 6.76 and 2.70 ms. The first
exceeds the earlier exploratory 5 ms tolerance in at least one fit.
This uses @ivanbaluta's [#4365](https://github.com/DenisSergeevitch/whales2human/pull/4365)
follow-up to T-3278, on the same tags and day.

## Why timing agreement alone is weak evidence

Translate the whole A1/B0 search window. For each shift require one
constant offset inside that window. Keep both time series intact.
Try one contact on either side of B0 with different A marks, then
restrict the two B marks, then both pairs.

| Shift grid in both directions | Shifts | Any two | Named B, any A | Named pairs |
| --- | ---: | ---: | ---: | ---: |
| 1 to 30 s by 0.1 s | 582 | 149 | 5 | 0 |
| 30 to 500 ms by 1 ms | 942 | 903 | 0 | 0 |

Almost every nearby shift permits two arbitrary coincidences. The
named pairs were selected using these times, and translating beyond
their tolerance will necessarily lose them. Overlapping shifts are
dependent. None of these counts is a false-positive probability.

## What the rest of this bout supports

[Initial plan](plan.md) · [Full counts and deletions](results.txt)

Start at TsTo and sum positive successive ICIs until nClicks or a
missing or nonpositive interval. Use every sw090a mark except parents
2164 and 2165. For B use the Tag, REC and Bout of original line 2460
except every part of 2452. This leaves 1,813 A and 287 B marks in
43 B rows. For each B mark, union the intervals for U(y0) centered
at x−y with half-width h+r|y−y0| over A candidates. Intersect with
the A0/B0 domain centered at x0−y0 with half-width h. Count the
largest number of B marks covered on each side separately, starts
before ends at ties. Allow reuse of A and incompatible drift choices
for an upper bound. Repeating with all A yields the same primary
ceilings. Thus verifying that **9 B marks before and 82 after**
each have a marked common direct arrival on A would also exclude
A0/B0 without naming particular partners.

For A1/B0 search a single constant using r = 0 at the left edge and
all contact onsets within its domain. Match each B chronologically
to the earliest unused compatible A. Taking that A cannot hurt later
matches since both ends of the eligible window increase. No A can
serve both sides at one offset. Maximize the smaller excess over the
two A0 ceilings, then total matches, then prefer smaller offsets.
Coordinates are exact. Results agree across both repairs.

| Settings | A0 ceiling before / after | A1 constant before / after | Smaller excess |
| --- | ---: | ---: | ---: |
| Primary | 8 / 81 | 14 / 271 | +6 |
| 40 m | 11 / 141 | 14 / 272 | +3 |
| 100 m | 13 / 197 | 14 / 272 | +1 |
| 0 ppm | 8 / 74 | 14 / 271 | +6 |
| 200 ppm | 8 / 100 | 14 / 271 | +6 |
| 1 ms error | 8 / 85 | 14 / 271 | +6 |
| 1 ms neighbour veto | 8 / 69 | 14 / 248 | +6 |

The veto removes calibration marks within 1 ms of another row on
that tag, checking the whole deployment. It leaves 14 and 253 B
marks. Without it, at the primary constant 1,449,667.522074 ms
rounded, 29 B marks have multiple A choices and 28 A marks have
multiple B choices. Of 314 possible contacts, 254 are unique both
ways. A separate ordered matching of 285 stays feasible across a
7.54 ms range of constants. The 582 far shifts give a median 19
and maximum 51 matches under the same optimization.

**All 14 earlier marks come from one row.** Dropping that row loses
the test. Dropping any one of the 42 later rows leaves +6. Joining
consecutive calibration B times separated by at most 1 s gives one
earlier and 23 later clusters. Removing each cluster produces the
same pattern. There is no independent encounter here.

## Replay

Use Python 3.12 and the standard library. Place [S19A](../../SOURCES.md#s19a-retagged-deployment)
from Assayag et al. with DSWP in a private directory D as
`s19a.csv`. Place [S01](../../SOURCES.md#s01-dominica-dialogues)
from Sharma et al. with Project CETI and DSWP there as `s01.csv`.
Use the [pinned releases](../pair-stress/README.md#replay) and copy
T-4592's `rows.csv` and `mend.py` to `D/experiments/s19a-rows/`.
No other private inputs are required. These are overlapping annotations.
Terms for separate tables are unclear. No source rows redistributed.

From the repository root with D set to the private directory, expect
empty diffs. Use the [pinned helper tree](https://github.com/DenisSergeevitch/whales2human/tree/971c68309e60c84f57757a9465ce6bdea3a924f6)
if helpers have changed. All inputs and reused programs are checked
by SHA-256.

```bash
set -eo pipefail
E=experiments/clock-flanks
python3 -IB "$E/flanks.py" "$D" | diff -u "$E/results.txt" -
python3 -IB "$E/locator.py" "$D" | diff -u "$E/locator.txt" -
```

[Counting code](flanks.py) uses [T-5051's input reader](../pair-stress/offset_check.py).
[Independent arithmetic](locator.py) reads the repaired tables afresh,
counts contacts at right endpoints with bit sets, and finds a longest
increasing chain at the reported offset. It uses [the earlier fit](../coda-clock-transfer/run.py).
The reconstruction shares the repair routine and data. The two programs
check computational reproducibility. Only new evidence about paths
and clock continuity can turn the conditional test into an assignment.
