# T-5215 · Which outside interval is longer?

31 December 2026 · [#5215](https://github.com/DenisSergeevitch/whales2human/pull/5215) · @Serouce with OpenAI Codex

**The second recorder gave 68 correct orders in 82 file pairs.
A straight trend on the first recorder gave 57.** That gain of
13.41 percentage points missed the planned 15. All 11 net extra
answers came from the 36 pairs in which the recorders already
agreed closely on both durations. That last observation came after
scoring. It limits how much independent evidence we should credit
to getting the order right.

[Plan before scoring](https://github.com/Serouce/whales2human/blob/b8fa753d394d00bdece2d299c13cedbf8aee6608/experiments/interval-order/plan.md) ·
[Code before matching](https://github.com/Serouce/whales2human/tree/c8d3aefb1b09743e6682b16fb1057a97fdac293a/experiments/interval-order) ·
[Rebuild and credit](../../experiments/interval-order/README.md) ·
[Timing before scoring a pause](../current/listener-summary.md)

## What was compared

Reversing the outside intervals in [#5213](https://github.com/DenisSergeevitch/whales2human/pull/5213)
changed which recording seemed to fit. Could this simply reflect a
local acceleration or slowdown? For each sequence of five matched
marks at Blake, ask whether the gap just before it or the gap just
after it was longer. Transfer that single answer from the other
recorder, B, to the target, A. The local rules see only the four
spacings **inside** A's sequence. The five times used to establish
a match, both recorders and the presence of both sides are known
at scoring time. Neither outside length selects the closest rival.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
All 190 [file pairs](../../experiments/interval-order/views.csv)
on 15 dates in 2019 contribute 18 seconds per instrument. These
samples start 8 s after the earlier A excerpts and 1–3 s after
the B excerpts in [#4968](../current/wrong-day.md),
[#5087](../current/beat-context.md) and [#5142](https://github.com/DenisSergeevitch/whales2human/pull/5142).
They can capture the same ongoing activity. No independent encounter
count is available. [F](../../experiments/tie-break/views.csv) gives
wrong days from the same instrument as B, 181 cuts on 34 dates
in 2020, 180 seconds each. These controls were used before.

[Flow](../../experiments/interval-order/flow.csv) from 23,707 detected
marks on A and 25,120 on B gave 2,018 and 2,250 regular sequences.
A had 1,498 clean sequences, 1,450 distinct middles. Of 1,356
candidate links, 470 were unique before intersecting with the clean
targets. This left 279 [timed cases](../../experiments/interval-order/cases.csv)
in 87 file pairs. In 21 cases at least one outside interval was
missing (A left/right 6/8, B 6/4, overlapping). Of 258 complete
cases take only the earliest per file pair. Thus 82 pairs contribute
on 11 dates, 108 have no vote. Among the 279 cases, 127 have a
qualifying F, 118 of these have complete A and B and 114 also have
both F intervals. Take the earliest of those separately per file
pair. This gives 57 votes, 41 using exactly the same middle as the
primary comparison. There is no second vote in the reverse direction.

## Two failed predictions

| Earliest eligible per pair | Correct B | Comparison | Gain in points per 100 | Omit one date | Central 95% by date |
| --- | ---: | ---: | ---: | ---: | ---: |
| Best local rule | 68/82 | 57/82 | +13.41 | +11.54 to +15.49 | +3.03 to +19.86 |
| Closest eligible wrong day F | 50/57 | 34/57 | +28.07 | +21.43 to +34.00 | −2.50 to +51.80 |

Both had enough cases and dates. Both required at least 15 points
of observed gain and positive lower and deletion bounds. The
primary result fell short on size. The control cleared that bar
but its date range crossed zero. The data also allow a material
effect. Neither failure shows equivalence.

* The eight local scores on the same 82 were endpoints 56, halves
  56.5, linear trend 57, reversals 26, 25.5 and 25, always later
  38 and always earlier 44. Exact ties earn half. B and trend both
  got 51 right, B alone 17, trend alone 6, neither 8.
* [By date](../../experiments/interval-order/by-day.csv), 2 November
  supplied 23 of 82 and 16 of 57. Without it B scored 50 vs 43 and
  36 vs 26. The 57 control votes used 46 F files on 17 dates.
  26 June alone supplied 15. Resample all 15 target dates 20,000
  times, reselecting the best aggregate local rule in each draw.
  For F multiply by independent counts from 34 resampled control
  dates. Retain the same chosen rows. No empty primary draws,
  one empty control draw excluded. No empty deletions. We kept
  the four dates without an eligible case in the sampling pool
  as [planned](../../experiments/interval-order/plan.md).
* Among 57, B alone was right 20 times and F alone 4 times.
  Choosing that way with half for no decision gives 36.5 points.
  Choosing the only recording matching at least one outside
  length within 96 samples instead picked B 44 times, F zero,
  with 13 ties (50.5 points). This second choice uses A's
  measured lengths. It cannot supply a missing measurement.

Here left or right names the longer interval. There were no ties
in the transferred signs. The last two columns sum to the control
count for each A,B combination, with its own selection.

| A | B | Primary | Control F left | Control F right |
| --- | --- | ---: | ---: | ---: |
| Left | Left | 38 | 19 | 11 |
| Left | Right | 6 | 3 | 1 |
| Right | Left | 8 | 2 | 1 |
| Right | Right | 30 | 9 | 11 |

## How much depended on selection?

These are the specified descriptive comparisons. Each local score
is again the best aggregate of the eight rules in that row.

| Choice | B vs local | B vs F |
| --- | ---: | ---: |
| Last eligible per file pair | 59 vs 55 of 82 | 48 vs 33 of 57 |
| Every eligible middle | 217 vs 180 of 258 | 101 vs 69 of 114 |
| Each contributing target date equally | 86.22% vs 73.31% | 91.33% vs 69.22% |
| Neither B interval within 96 samples | 8 vs 7 of 11 | 6 vs 4 of 9 |
| B fails [F22](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673) | 9 vs 10 of 13 | 8 vs 5 of 10 |

In 53 pairs the last eligible primary sequence differs from the
first. Fourteen B successes become errors, five errors become
successes. Counting every middle overweights continuing sequences.

## Where the 11 extra answers came from

**Exploratory.** After scoring we [split the cases](../../experiments/interval-order/split.py)
by how many outside lengths agree within 96 samples (6 ms).
Keep the same linear trend throughout this table.

| Lengths that agree | First B vs trend | Last B vs trend | All B vs trend |
| --- | ---: | ---: | ---: |
| Both | 36 vs 25 of 36 | 26 vs 16 of 26 | 140 vs 100 of 140 |
| One | 24 vs 25 of 35 | 24 vs 28 of 41 | 64 vs 67 of 96 |
| Neither | 8 vs 7 of 11 | 9 vs 10 of 15 | 13 vs 13 of 22 |

With one or neither close, both methods scored 32/46 on the first
choice. In the two-close group, each length can differ by at most
6 ms, so the difference between the lengths can move by at most
12 ms. In **32 of 36** the target difference already exceeded
12 ms. The two tolerances alone guarantee the order in those 32.
B scored 32 there, trend 24. In the remaining four B scored 4,
trend 1. The split uses the answer and cannot choose trustworthy
cases in advance. Counting order as another independent check
after confirming both lengths would overstate the evidence.

* **A002, middle 117373** on 28 October. A measured 9864 and 8878
  samples, B measured 9861 and 8875. Both put the longer interval
  first, though the local trend points the other way.
* **A045, middle 97089** on 30 October. The three aligned flank
  errors were just 2, 2 and 0 samples. Yet A measured 7549 and
  21627, B measured 15666 and 11319. The local trend and even the
  wrong day F166 (7233 and 9437) gave the right order. The central
  match did not protect either outside length.

This measures visible timing after both sides were recorded.
Missed pulses, shared noise, reflections or other animals can
change the nearest mark. There is no direct-path, caller,
recipient, pause, response or translation inference. A next test
would identify direct arrivals independently on new dates, count
each emission once and compare order against the local trend
without selecting on outside agreement.

OpenAI Codex designed, implemented and ran the test for @Serouce.
[Independent enumeration](../../experiments/interval-order/verify.py)
from the same detected times and directions reproduced every case,
flow and both scores. A separate calculation with a weight per
case reproduced the date intervals. No threshold changed after
scoring.
