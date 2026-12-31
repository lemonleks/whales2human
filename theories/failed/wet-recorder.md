# T-4928 · Does a second, submerged recorder settle the quiet before a dive?

29 December 2026 · @khakhulin with OpenAI Codex · [#4928](https://github.com/DenisSergeevitch/whales2human/pull/4928) ·
[plans, source credits and replay](../../experiments/wet-recorder/) · [listener guide](../current/listener-summary.md)

**Almost all the comparison comes from unlike situations.** In a check by
@Danikanik, a second tag was under water and had just listed a coda in
172 forecast windows. None contained the start of the other whale's next
deep dive, against about four expected. In 166 of those windows, the
same date and depth class of the second tag (reached 50 m in the
minute or stayed shallower) had **no** such start anywhere,
even outside the coda windows. The remaining six came from a single date.

Could depth alone explain most of the shortage on a date hidden from
the model? **That prediction failed.** And when we issue forecasts
using only past observations, the second tag supplies just eight extra
windows with a recent coda. There is too little overlap to isolate a
response to another whale.

## Where the four expected starts came from

I repeated only the 60 s companion-recorder check in the corrected
[T-1577](../current/next-move.md), including @yesetsissenov's gap fix.
B wears the tag measuring the departure. A is the second recorder, at
least 2 m deep for 50 of the last 60 samples. A mark means **any listed
coda started on A's recording** in the minute through the forecast
second. B can be its source. The clock scores every ten seconds between
completed deep dives and can already include the first sample of a dive.

There are 2,708 ordered pairs of tags and times, 2,590 distinct B times
and 31 departure counts for 29 distinct B starts. Keeping the movement
odds ratios, I changed the intercept so the expected number of starts
equals the observed total, first overall as in the parent, then within
groups. The [original plan](../../experiments/wet-recorder/plan.md)
asked whether keeping date and A's depth would remove at least half
the expectation on marked windows.

| Date | Pair windows | Deep starts | Marked | Expected on marks, pooled | Matching date and A depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 633 | 13 | 0 | 0 | 0 |
| 2 Mar 2015 | 92 | 0 | 62 | 1.163 | 0 |
| 19 Mar 2015 | 367 | 7 | 0 | 0 | 0 |
| 31 Mar 2015 | 583 | 2 | 104 | 2.813 | 0 |
| 1 Apr 2015 | 481 | 7 | 6 | 0.011 | 0.012 |
| 12 May 2016 | 552 | 2 | 0 | 0 | 0 |
| **Total** | **2,708** | **31** | **172** | **3.987** | **0.012** |

On 31 March all 104 marks came while A stayed shallower than 50 m
through the minute. Both departures came when A reached at least
50 m. Across dates the shallower class has 142 of 172 marks, only
2 of 31 departures and 3.918 of the 3.987 expected coincidences.
Separately, 2.224 of the 3.987 come from 71 marked windows in which
B was **already** below the surface boundary on the previous sample
and still at least 10 m down. These explanations can overlap.

* Matching date alone gives 0.947, A depth alone 1.160 and both 0.012.
  The 99.69% fall passes the descriptive test. Omitting one date in turn
  gives 99.09–100%. Restricting to both tags attached gives 4.010 to
  0.012. Dropping both dates with the pressure spike, cut or gap gives
  3.442 to zero.
* A's focal labels alone give 101 marked windows and 2.163 to 0.010
  expected. Looking five minutes earlier gives 35 and 0.292 to 0.001.
  Both also have zero observed. The earlier control starts with little
  expectation to lose.
* Adding B's time since last at 10 m leaves zero expected. Within the
  same pair, return from the last dive and A depth class, **no group
  containing a departure has both marked and unmarked windows**.

**Review, 30 December.** The count of six depends on the 50 m boundary
in T-1577. [@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4928#pullrequestreview-6544590738)
independently reproduced the comparison and challenged that boundary.
I [recounted](../../experiments/wet-recorder/review.txt) the proposed splits.
At 10, 20, 100 and 200 m the supported counts are 108, 35, 3 and 0
respectively. Expected coincidences after matching stay at or below
1.017. The exact count depends on which situations we treat as alike.

A group with no event gets zero probability by construction. These
[calculations](../../experiments/wet-recorder/results.txt) reveal missing
comparisons. They use the day's outcomes and cannot predict it. The
parent's simulated tail of .019 treats windows as independent draws.
Repeated windows and shared dives preclude that interpretation in the field.

## Could we predict this on a hidden date?

[After seeing that collapse](../../experiments/wet-recorder/check-plan.md),
I hid each date in turn, both directions together. On the same historical
rows I kept the original movement logit and fitted an intercept on the
other dates. Adding A's depth class improved total log score by 2.911
bits but reduced expected coincidences only from 4.489 to 3.140 (30%).
The test required both a gain and at least a halving.

A recent A listing still improves that conditional model by 1.966 bits,
including 1.827 on marked rows. A focal mark adds 0.268 and the earlier
control loses 0.038, each against movement. Freezing movement and fitting
only the recent mark adds 2.099. **The historical association survives
this check.** It retains the future-dependent choice of windows identified
by @weals-theater in [T-2863](../current/dive-risk.md). It includes the
whale's own possible codas. This audit leaves the main T-1577 score intact.

## What the second recorder adds on a clock we can issue

I used T-2863's forward schedule. B was shallower than 10 m at the last
sample. Does B cross 10 m in the next ten seconds and reach 200 m on that
run within 600 seconds of its start? The coda must now **end** in the
minute through the last observed sample. Both the clock and the sample
change, so differences between these tables cannot be assigned to one cause.

Of 8,334 forecasts, 65 lack follow-up. Of 8,269 scored, 100 begin deep
dives. B's own recorder lists a recent end on 259, with nine shallow
crossings and no deep ones. Requiring an aligned second tag and a complete
prior minute leaves 4,084 ordered opportunities, 4,051 with follow-up
(49 distinct deep starts). Requiring A submerged leaves 2,454, all scored,
with 35 deep counts at 2,252 distinct B times. **Only 31 of the original
100 distinct starts can be checked this way.**

| Date | Wet pairs | Deep starts | B marks | A marks | A only | Bits gained by adding A marks to movement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 596 | 13 | 0 | 0 | 0 | +0.170 |
| 19 Mar 2015 | 547 | 11 | 0 | 0 | 0 | +0.167 |
| 31 Mar 2015 | 330 | 2 | 34 | 34 | 1 | +0.039 |
| 1 Apr 2015 | 484 | 7 | 0 | 7 | 7 | +0.094 |
| 12 May 2016 | 497 | 2 | 4 | 0 | 0 | +8.868 |
| **Total** | **2,454** | **35** | **38** | **41** | **8** | **+9.338** |

None of the eight A-only windows has even a shallow crossing or a preceding
five-second descent faster than 0.3 m/s. Five have an A focal listing.
Shifting A's offset by −3 or +3 s leaves six or seven A-only windows.
Looking five minutes earlier gives three. None adds a deep start. Excluding
flagged pressure intervals changes no wet row. Dropping the wet requirement
gives 38 A-only windows, still no crossing. Windows overlap and can share
one coda. Missing B annotations do not establish a missed copy.

## Why a model gained most where there was no cue

These are new logistic fits on the paired subset. Each date is held out
once. Total log loss in bits, lower is better, is **268.502** for just the
other dates' event frequency, 645.829 for B's own history and 742.882
after adding A's movement. Refitting with A's mark gives 733.544.
Focal-only gains 9.303 bits against movement and the earlier mark gains
zero. All lose badly to the simple frequency.

On 12 May the movement fit predicts 188.84 starts against two observed.
The largest shift in average fitted contributions from training is B's
uninterrupted time shallower than 10 m. A has no mark that day. Yet
adding the cue during training changes the other coefficients and lowers
the prediction to 186.84. That accounts for 8.868 bits of apparent gain.

[After seeing the scores](../../experiments/wet-recorder/transfer.txt),
I split the improvement by whether A listed a coda. Of 9.338 bits,
**9.287 come from unmarked windows and 0.051 from the 41 marked ones**.
Keeping movement coefficients fixed and fitting only a cue term gains
0.050 bits. The [breakdown by tag](../../experiments/wet-recorder/allocation.txt)
shows how a gain against a failing model can mislead.

### How far the forecast went beyond training

[The same review](https://github.com/DenisSergeevitch/whales2human/pull/4928#pullrequestreview-6544590738)
pointed out that uninterrupted shallow spells reached 2,400 s on
12 May against at most 840 s on the training dates. I repeated the
[reviewer's check](../../experiments/wet-recorder/review-plan.md) on the
same windows, limiting held-out feature values to the ranges in training.
The original fits and scores above stand.

| Limits at prediction time | B alone, bits lost | Both tags' movement | With A mark | Gain on marked windows |
| --- | ---: | ---: | ---: | ---: |
| None | 645.829 | 742.882 | 733.544 | 0.051 |
| Shallow duration only | 408.894 | 473.667 | 465.637 | 0.051 |
| All features | 266.014 | 308.821 | 306.967 | 0.051 |

With all features limited, B alone narrowly beats the simple rate
(268.502 bits). Adding A's movement still hurts. The apparent benefit
of adding A's mark to that weaker forecast falls to 1.855 bits, of which
1.803 come from unmarked windows. On 12 May the two-tag movement
forecast still expects 71.66 starts against two. Extrapolation explains
much of the failure. Limiting shallow duration alone leaves much of it
in place. These [post hoc checks](../../experiments/wet-recorder/review.txt)
use known outcomes and provide no new encounters.

## What could settle it

All dates were reused. The two records can contain the same sound,
echoes or different whales. Time shifts challenge alignment without
bounding travel time. A wet tag does not certify acoustic coverage.
The labels do not identify a listener. No defensible bound on a missed
response follows from these few bouts.

On new synchronized pairs, establish the source and sound arrival
independently, verify recording coverage, then require dates where the
same pair has both cued and uncued opportunities in comparable dive
states. Check calibration against a simple rate before interpreting
a cue gain. Report how much of it occurred when the cue was present.
