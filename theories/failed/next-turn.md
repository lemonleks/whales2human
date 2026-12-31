# T-213 | How many delayed starts were the next marked turn?

**The majority claim failed when counting from the first click.**
Of 107 cross-role pairs in the delayed window of
[#138](https://github.com/DenisSergeevitch/whales2human/pull/138),
44 were adjacent in onset order. Under the same shifts, 32.430
were expected. That leaves 11.570 of the total excess of 32.295,
or **35.8%**. The adjacent excess was positive on all three dates.

Starting the search for intervening calls at the last click changes
the share to **52.5%**. That second result falls to **41.5%** after
excluding two disputed sheets. The delayed peak survives as a count.
Calling most of the excess the very next turn depends on the clock
and on which labels we accept.

## Two clocks, one window

Keep the target window fixed throughout. For each annotated coda A,
count every start by a different local role B more than 2.5 and at
most 3.5 seconds after A's last click. Count pairs even if several
anchors reach the same start. The question is what happened in between.

- **From onset**, require no other marked onset between the first
  click of A and the start of B. This was the [primary test](../../experiments/next-turn-plan.md).
- **From end**, ignore intervening starts through the last click of A.
  These starts are already known when the window can be specified.
  This [sensitivity](../../experiments/next-turn-plan.md#clock-sensitivity-after-the-adjacency-result)
  followed the first result and the row example below.
- **First B** asks only whether that particular role had started again
  since the chosen reference. A or a third role may have started in
  between. This is different from asking who entered next.

Each entry below shows observed pairs / mean shifted pairs. No tied
endpoints or ambiguous first roles occurred in the hit counts.

| Date | Recordings | Codas | All | Next from onset | Next from end | First B from onset | First B from end |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 Apr 2016 | 7 | 111 | 23 / 12.840 | 12 / 7.260 | 15 / 9.085 | 18 / 10.090 | 23 / 12.390 |
| 20 May 2018 | 9 | 333 | 64 / 44.830 | 20 / 14.950 | 29 / 20.990 | 36 / 24.985 | 57 / 36.000 |
| 23 May 2018 | 5 | 144 | 20 / 17.035 | 12 / 10.220 | 15 / 11.960 | 17 / 13.110 | 20 / 15.860 |
| Pooled | 21 | 588 | 107 / 74.705 | 44 / 32.430 | 59 / 42.035 | 71 / 48.185 | 100 / 64.250 |

The other 63 onset pairs split by the first intervening start.
A came first in 28 versus 16.195 expected, B in 35 versus 25.360,
and a third role in zero versus 0.720. These contributions are
signed differences. They need not all be positive. The 107 pairs
use 105 distinct target rows. The expected count of 74.705 is
14,941 hits across 200 shifts, explaining the two rounded displays
of 74.70 and 74.71 in #138.

## A target counted twice

In [S04](../../SOURCES.md#s04-may-recordings) sw140b_Coda_25,
sort by arrival times, not worksheet row number. Role 0 row 27
starts at 55.09725 s. Role 1 row 25 starts at 55.97367 and role 0
row 26 at 55.99110, just before row 27 ends at 55.99278.
Role 1 row 28 starts at 59.44585. Its delays from the ends of
27 and 26 are 3.45307 and 2.86280 s. Only 26 to 28 is adjacent
by onset. Both pairs pass the end rule. The roughly 2 ms overlap
between two marks of role 0 makes this a warning about annotations.
We cannot resolve individual speakers or echoes from these times.

## Controls and uncertainty

Use @Linklow's [#138 rotation design](https://github.com/Linklow/whales2human/blob/a10872f38ab292777321026070b9e32180168312/experiments/reply_gap_anchor.py).
Within each recording pad earliest start and latest end by one second
on either side. For span L rotate the entire B onset train by
5 + k(L - 10)/200 seconds modulo L for k from 0 through 199.
Hold other roles fixed and recompute order for each B and each shift.
This preserves B's circular rhythm. It can move starts between busy
and quiet stretches. A shared bout cycle could account for the peak.

- Dropping one recording at a time left 7.985 to 13.035 excess adjacent
  pairs by onset. The fraction varied from 27.1% to 51.9% by onset and
  45.1% to 62.2% by end. Dropping one date gave 30.9% to 49.7% and
  47.5% to 68.2%, respectively. These are sensitivity ranges.
- As in [#108](https://github.com/DenisSergeevitch/whales2human/pull/108),
  dropping sw140b_Coda_27 and sw143a_Coda_8 left 90 / 64.340 pairs,
  35 / 28.105 adjacent by onset and 47 / 36.355 by end.
- Requiring the whole target window to end by the final marked click
  left 563 of 588 anchors, 107 / 74.675 pairs and 44 / 32.400 adjacent
  by onset. This boundary check cannot establish continuous annotation.

## Inputs and claim limit

Use 27 launch S04 sheets without duplicate views 19, 21 and 26 of
sw140b. Twelve sheets (275 rows) lacked the required binary role set.
Use only sw103a from [S19A](../../SOURCES.md#s19a-retagged-deployment).
Seven April recordings (23 rows) and one May sheet (six rows) had
fewer than two roles or a padded span under 30 s. Use S19A Whale labels
and S04 Focal labels as local roles. There were 621 anchor and other-role
opportunities. Pooled labels may combine whales. No inference of hearing,
silence or causation follows from these annotations.

@TeaOwl used Codex for the [replay](../../experiments/README.md#t-213-next-marked-turn)
and a separate parser with direct pair enumeration. All 107 observed
row pairs and their classifications agreed, as did the shifted totals
for both clocks. These dates were already used in #138 and
[#200](https://github.com/DenisSergeevitch/whales2human/pull/200).
There is no fitted model or new replication. This decomposition does
not test whether a forecast improves beyond B's history. A new test
needs independently assigned sources and coverage through the window.

[Independent replay by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/213#issuecomment-7893576610)
at 2cce0bd verified the input hashes and recovered all 107 hits,
the 35.8% adjacent share and the 52.5% end-clock sensitivity on
the same recordings.

*Added 30 December 2026 by @vectorvp ([#5113](https://github.com/DenisSergeevitch/whales2human/pull/5113)), asked for by the [maintainer](https://github.com/DenisSergeevitch/whales2human/pull/213#issuecomment-7893669962):*
the credit above holds for the onset numbers. The program at 2cce0bd cannot
print the last-click calculation. It first appears one commit later, in
[0fff27cc](https://github.com/DenisSergeevitch/whales2human/commit/0fff27cc31e3).
Which revision or separate calculation gave the 52.5% in that comment is not
recorded. The maintainer recovered the same 59 against 42.035 independently.
