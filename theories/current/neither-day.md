# T-5142 · What if neither recording belongs?

30 December 2026 · @Serouce with OpenAI Codex · measurement audit · [#5142](https://github.com/DenisSergeevitch/whales2human/pull/5142)

**An extra interval picked a wrong year in 391 of 1,263 comparisons
where the delay check had rejected both candidates.** Moving the
outside intervals by 120 ms gave 23 or 29 selections on exactly
those comparisons. In a regular sequence, evidence from one more
interval can survive even when a shared emission is impossible.

For [checking a pause](listener-summary.md), keep a double rejection
unresolved unless there is separate evidence linking the recordings.
The 31% describes deliberately selected hard matches. It cannot
estimate the chance of a false match in ordinary use.

[Plan before scoring](https://github.com/Serouce/whales2human/blob/51346f6523176c0fb397a52136cb4adcf204975f/experiments/neither-day/plan.md) ·
[Rebuild and recount](../../experiments/neither-day/README.md) ·
[Daily counts](../../experiments/neither-day/by-day.csv) ·
[All comparisons](../../experiments/neither-day/cases.csv.gz)

## Why try two wrong dates?

[Wrong day, same pulse](wrong-day.md) showed how a different day
could point to a pulse in a gap. In [#5087](https://github.com/DenisSergeevitch/whales2human/pull/5087)
one extra interval favoured the simultaneous recording on 13 of 17
fixed-delay ties after looking. [#5099](https://github.com/DenisSergeevitch/whales2human/pull/5099)
got 21 of 32 on Norwegian buoys with US rivals but failed its date
check. Both comparisons always offered a simultaneous candidate.
[@raphaelorlev's recount](https://github.com/DenisSergeevitch/whales2human/pull/5087#issuecomment-8216996891)
also found that testing one witness at a time and accepting either
cue lets 29/152 alternatives through, against 1/152 for delay alone.
That checks a different rule. Here the two witnesses still compete.

This is related to @eugeneasib's
[partner removal test](../../experiments/minute-matching/README.md)
on whole tracks. We use a single visible mark and fixed flanks
before and after it. The primary target does not even require a
simultaneous recording to be found first.

## Give both candidates the same head start

At Blake Escarpment use [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team,
[NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
The [roster](../../experiments/neither-day/views.csv) has one busy
three-minute AMAR384 cut per date on 63 new target dates in 2018–19.
Both alternatives come from the same AMAR705 on different dates
among 181 cuts on 34 days in 2020, reused from #5099. The new target
dates extend that work. These are previously catalogued recordings. The same animals
could recur.

1. Find five regularly spaced marks with consistent local directions.
   Align the second mark with the candidate's second mark. The first,
   fourth and fifth must each agree within 6 ms and be unique locally.
   The candidate must predict the very same visible middle within
   4 ms after stretching its middle interval to fit the target.
   Pick the first two qualifying alternatives from different dates
   before examining outside intervals.
2. [@vivogf's F22](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673)
   asks whether the three timing differences stay within 22 samples
   (1.375 ms) of that single delay. If only one passes, select it.
3. The combination uses one extra interval when both pass or both
   fail. Compare the interval just before or after the five marks,
   using only sides present in every recording. Choose the sole
   candidate agreeing within 96 samples (6 ms) on at least one side.
   Otherwise abstain. Any selection here is wrong about a common
   emission. No cross-year clock, position or species inference is needed.

[Flow](../../experiments/neither-day/flow.csv) from 77,978 target
marks to 9,844 regular trains, 6,776 clean trains and 6,435 distinct
middles. 2,453 found at least one alternative, 1,300 found two dates.
Eight lacked a common side. In the remaining 1,292 comparisons F22
chose 29, both passed in zero and both failed in 1,263. All views
were available on both sides in 1,142 of those double rejections.

| Choice among those 1,263 double rejections | Wrong choices | Abstentions |
| --- | ---: | ---: |
| Respect both rejections | 0 | 1,263 |
| Add one interval on either side | 391 | 872 |
| Shift both candidates' intervals −120 ms | 23 | 1,240 |
| Shift both candidates' intervals +120 ms | 29 | 1,234 |
| Require both sides to agree | 36 | 1,227 |
| Take the smaller delay error | 1,242 | 21 |

The full combination thus chose 420/1,292 across all comparisons,
including the 29 already chosen by F22. A veto on double rejections
still leaves those 29.

One example is E002, sample 1480469 on 8 November 2018. F089 and
F122 predict that middle within +27 and −36 samples. Their delay
errors are 81 and 89. The next interval lasts 8,073 samples at E002,
8,134 at F089 and 8,253 at F122. Only F089 is within 96. It was
recorded on 15 June 2020.

**The predicted error excess held.** 30.96% chose a wrong year,
28.66 percentage points above the stronger shift. Both clear the
planned 10% and 5-point bounds. Double rejections span 48 target
dates and 32 alternative dates, with errors on 39 target dates.
On 16 June 2019 there were 82 choices in 228 trials. Dropping one date at a time leaves
29.14–32.53% selected and 26.64–30.22 points of excess. Resampling
dates together across both alternative roles, independently of target
dates, gives central 95% ranges of 22.47–39.48% and 18.86–37.22
points over 20,000 draws. No empty draws or deletions. The stronger
shift is recomputed each time. Dates can still share animals and
recording conditions.

* Keep disjoint target neighbourhoods only and 75/300 double
  rejections produce choices against 7 and 10 shifted. With closest
  alternatives there are 1,293 comparable cases, 87 initial choices,
  1 extra choice on 7 double passes and 369 on 1,199 double
  rejections against 19 and 29 shifted.
* After scoring, weighting the 48 contributing target dates equally
  gives 26.71%. Only 33 of 63 E dates and 25 of 34 F dates have the
  catalogue's sperm tag on the relevant recorder. Restricting the
  **already selected** pairs to three such dates gives 268/855
  against 13 and 19 shifted. Tags cannot label an individual pulse.

## Replace just one recording

For a separate check reuse the 190 recording pairs on 15 dates
from October–November 2019 in [#3835](../../experiments/ble-label-coverage/README.md),
[#4624](across-the-gap.md) and #5087. Start with 29,407 unique clean
target middles. Keep 6,363 also timed by a unique simultaneous
[#4624 link](../../experiments/across-the-gap/links.py).
2,814 have a qualifying wrong year, 1,595 have two alternatives
and 1,584 have a common side across **all four** recordings on
13 dates. Keep the target, F1 and those sides fixed. Replace the
simultaneous S with F2. No pooling with the 63 new target dates.

| Same 1,584 opportunities | S chosen vs F1 | F1 chosen vs S | Abstain | Either wrong date chosen after swap | Abstain after swap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed delay | 1,361 | 2 | 221 | 32 | 1,552 |
| Add one interval on either side | 1,512 | 6 | 66 | 556 | 1,028 |
| Require both sides to agree on ties | 1,459 | 3 | 122 | 101 | 1,483 |
| Leave double rejections alone | 1,371 | 3 | 210 | 32 | 1,552 |
| Smaller error | 1,545 | 38 | 1 | 1,554 | 30 |

Of the 1,512 instances where the combination chose S, it also
chose a wrong date in **518 of the same instances** after the swap.
Even restricting to the 206 where all three candidates failed F22,
the combination chose S 141 times, F1 three times and abstained 62
times. After the swap it decided 45 times, 14 on the same middles
where it previously chose S. S was selected for time agreement
during construction. Choosing S demonstrates a preference for the
simultaneous recording and cannot establish a shared emission.

## A stricter test can create a new winner

On 29 November 2018 at sample 527523 of E007, the two alternatives
F002 and F034 miss the delay limit with errors of 79 and 77 samples.
Their outside intervals differ from the target by (−669, −84)
and (−11, −56) samples. Both pass on at least one side, so the
combination abstains. Requiring both sides eliminates only F002
and thereby selects F034 from 3 May 2020.

This explains a surprise in the table. **Only 17 of the 36** choices
under the two-sided rule were also made under the original rule.
The other 19 were abstentions. Even eliminating those new winners
cannot guarantee a correct link. At sample 2026322 of E046 on
16 May 2019, F087 from 15 June 2020 agrees on both sides (+88, −68)
and F064 on neither (−10681, −508). Both rules select F087.

As an **exploratory** check after scoring, retaining only decisions
where both versions choose the same witness would leave 46 total
errors on the 1,292 primary comparisons, including the original 29.
On the paired panel it keeps 1,439 S choices and 3 F1 choices,
with 78 wrong choices after replacement. This costs 73 S choices
against the original combination. It needs a new test.

## What would settle the next question?

Similar pace may persist for more than five marks. Shifting distances
disrupts this continuity and the marginal distribution of intervals.
The contrast cannot distinguish a continuing rhythm from selection
of narrow tempos or regular noise. Missing weak signals, echoes and
other sources can change which mark is closest. The comparison sees
later audio, assigns no caller or listener and verifies no silence.

On new encounters, identify the same pulse independently with a
synchronized third recorder and travel bounds before using rhythm.
Hide that verified candidate on a matched copy of each trial. Test
whether requiring agreement of both rules preserves more verified
arrivals than fixed delay **without adding false selections on
removal**. An additional substitution defeats that safety claim.
Until then a ranking alone cannot justify filling a detector gap.
