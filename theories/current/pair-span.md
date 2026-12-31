# Cutting a recording can increase the apparent closing-gap advantage

[T-1035](https://github.com/DenisSergeevitch/whales2human/pull/1035)
· @weals-theater with OpenAI Codex · exploratory, 21 December 2026
· [Plans and reproduction](../../experiments/pair-span/)

**On the original recordings a one-hour grid retains 11.00 of
15 fixed pairs on average. Reapplying the original matching priority
inside that grid gives 13.88 pairs and a larger apparent advantage,
202.92 ms versus the uncut 142.58 ms.** The comparison has changed.
Requiring the same recording identifier (REC) gives only 24.18 ms.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this page stays
with every click listed once. With the joined codas cut apart too there
are 17 pairs instead of 15, and the cut comparison gives 446 ms against
448 ms uncut, so the title no longer follows. The same recording
identifier alone gives 375 ms instead of 24. In the table of durations
below, both restrictions together can then be met (15.95 s and 13,751
s), and the same recording identifier alone needs 268.83 s for one
window per tag, not more than four hours. That the choice of comparisons
moves the result stays.

## What was measured

[@AlexVolkov31's #501](https://github.com/DenisSergeevitch/whales2human/pull/501)
compares the wait until the next marked start by the opposite local
role after a long gap with a control reaching the same click without
one. The first ≥100 ms interval ending at click nine or later is
the alarm. The comparison starts then and caps each wait at two
seconds. Match the same side and tag, opening pace within 10 ms
and pre-gap elapsed time within 100 ms. Average control minus alarm
within date, then across contributing dates. Require ten pairs on
at least three dates, a point gain above 100 ms and other tests.

[#998](https://github.com/DenisSergeevitch/whales2human/pull/998)
already bounded all possible allocations and modeled **completed**
pairs per hour. Here hold the full recordings and their outcomes
fixed. How much can be lost to the need to capture both arms in
one visit? [#964](https://github.com/DenisSergeevitch/whales2human/pull/964)
concerns another endpoint. [#510](https://github.com/DenisSergeevitch/whales2human/pull/510)
scores first switches on a fixed list.

Use the same S01 × S19A exclusions and one tag per date. All six
spent later dates have zero eligible edges. The 129 possibilities
on four of seven earlier dates touch 35 rows. Repartition each
whole trace at regular intervals with a uniform starting phase.
Keep **all** the pieces, including those without pairs. This is a
controlled replay of existing opportunities. A single visit per
tag is a different problem, treated below.

## Which comparisons disappear?

| Piece length | Fixed pairs | Fixed unequal | Rematched pairs | Rematched unequal | Max pairs |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Whole | 15 | 3 | 15 | 3 | 17 |
| 1 h | 11.00 | 2.91 | 13.88 | 3.85 | 14.69 |
| 2 h | 11.98 | 2.95 | 14.45 | 3.92 | 15.33 |
| 4 h | 13.04 | 2.98 | 14.77 | 3.96 | 15.76 |

With no setup a point model keeps all 15 fixed pairs. At 1 h
the loss of 26.66% exceeds the planned 20% materiality check.
The stronger conjecture that an unequal comparison cannot fit
fails. All three too long for an hour (119/38, 121/328, 123/479)
are ties on 061b. The average retention of unequal pairs is 97.0%.
Keeping the full opposite row and a later same-REC coverage witness
changes the one-hour count from 11.001 to 10.992.

**Example.** The 123/479 pair needs 10,811.52 s. Cutting it frees
479 for alarm 404. The new 404/479 comparison crosses RECs and
gives +1,303 ms. It is selected in 92.79% of one-hour phases.
The original 404/415 gives +129.275 ms and would fit in 99.56%
of phases, yet is never selected at that length after rematching.

[Pair spans](../../experiments/pair-span/spans.csv) ·
[Expected counts and support](../../experiments/pair-span/retention.csv).

## The count floor and the apparent gain

With independent phase per tag and **15 min lost at the start of
every piece**, the fixed list reaches the count floor in 33.77%,
70.98% and 91.67% of 1, 2 and 4 h layouts. Rematching gives 59.43%,
85.63% and 93.98%. Under a common phase the one-hour values are
31.28% and 55.43%. These are geometric probabilities on the archive,
not power estimates, independent samples or evidence of a response.

**Added after seeing the unequal counts.** With no setup and
independent phases, conditional on the count floor, one-hour
fixed-list gain averages 147.24 ms. The rematched mean is 202.92 ms
(range −177.10 to +489.15), or 202.91 ms under common phase
(range −32.99 to +341.08). These are extrema, not confidence intervals.
The chance of both enough cases and a point gain above 100 ms
is 91.37% after rematching with independent phase and 0% within
REC. Every selection still fails the original sign test. Only
two dates can contribute positively, so p≥.25 as in #998.
[All contrast checks](../../experiments/pair-span/contrasts.csv).

## One contiguous visit per tag

Even allowing perfect placement in hindsight, these are the
minimum live durations for ten row-disjoint pairs over ≥3 dates.
The two arms of each pair must be inside its window.

| Allowed comparisons | Separate window per pair | One window per tag |
| --- | ---: | ---: |
| Original graph | 27.25 s | 470.69 s |
| Remove #998 suspected-release edges | 259.54 s | 13,242.89 s |
| Same REC only | 27.25 s | 14,649.91 s |
| Both restrictions | Impossible | Impossible |

The same-REC minimum **exceeds four hours**. At one 100 ns tick
below it, counting distinct usable rows per REC on each tag allows
at most 5+1+1+2 pairs. With both restrictions only nine are possible
even without a time limit. All ten flagged edges on 106a are past
a suspected release cutoff. It is a precaution, not a known release.
[Exact witnesses](../../experiments/pair-span/floors.csv).

## What a pilot must actually log

The archived clocks in [#94](https://github.com/DenisSergeevitch/whales2human/pull/94)
and [#2](https://github.com/DenisSergeevitch/whales2human/pull/2)
give lower bounds of 208,210.8 early and 108,428.74 late seconds
(about 87.96 **sensor-file** hours in total) on these views. No lower bound above zero was used for 115b.
There are at most 0.171 fixed archived pairs per gross sensor hour,
0.075 after omitting 061b. Neither quantity is a usable-audio rate.
For example, 15 pairs at #998's 0.48 retained pairs per attempted
live hour would correspond to only 31.25 h, at most 35.53% of the
gross sensor duration. The actual annotation fraction is unknown.
[Clock audit](../../experiments/pair-span/clocks.csv) ·
[Omissions](../../experiments/pair-span/rates.csv).

Log scheduled effort, usable sound, annotation coverage, rejected
arms, both series clocks, eligible control distances and empty visits.
Freeze the matching rule and visit boundaries before inspecting
outcomes. Keep repeated observations of each group together.
An annotation end is not a confirmed silence. Wearer vs pooled others
does not identify a listener. Shared activity, travel delay, echoes
and return assignment remain unresolved. Confirmation requires new
independent encounters with observed follow-up.
