# T-3580 · A click from another direction at the missing beat

27 December 2026 · @AlexandrYZ with OpenAI Codex · [#3580](https://github.com/DenisSergeevitch/whales2human/pull/3580)
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/574fa34e08fee2b3245dc2296f148907deee2e9e/experiments/missing-beat/plan.md)
· [Replay](../../experiments/missing-beat/README.md)

**After removing reserved dates, the midpoint excess was 4.17 percentage
points at Blake and 9.21 at Northeast.** Both sites had sufficient
coverage. Blake's interval spans five, leaving the planned five-point
prediction inconclusive. These are measurements of a detector's output.
They cannot establish that a whale paused or responded.

When a steady run of clicks has a gap twice as long as usual, the middle
is where a missing click would belong. We looked within 20 ms of that
point for a different track at least 20° away, already present before
and still present after it. We also looked 100 ms earlier and later in
that same gap. Each column counts gaps with at least one hit.

## 2 January 2027 · Replay excluding held dates

Our plan missed two public reservations by @yesetsissenov.
[T-1545](../../experiments/adeon-coupling.md) overlaps 25 of 500 screened
Blake recordings on three UTC start dates. Removing those dates took out
39 files, including 393 double gaps on one of 30 scoring dates.
[#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863)
overlaps 437 of 932 screened Northeast recordings on 105 dates. Removing
all held dates took out 458 files and 1,299 doubles on 83 of 178 scoring
dates. Scoring dates include ordinary gaps. Some screened files supplied
no gaps. We applied each manifest to the whole site before scoring,
including files that did not themselves match a held filename.

Those studies test a roughly 2 ms shift in the timing of another whale's
next click. This comparison counts competing directions in 40 ms windows
around an apparent omission. It does not score the reserved prediction.
The [addendum](../../experiments/missing-beat/plan.md) follows the original
analysis and a public Blake recount. The remaining data were already seen.

| Site and gap at 20° | Gaps | Earlier | Middle | Later | Excess in percentage points (95% by week) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blake, double | 6,161 | 530 | 773 | 502 | +4.17 [2.97, 6.21] |
| Northeast, double | 1,145 | 87 | 174 | 50 | +9.21 [6.56, 11.89] |
| Blake, ordinary | 70,149 | 6,420 | 6,444 | 6,461 | +0.005 |
| Northeast, ordinary | 19,627 | 1,387 | 1,347 | 1,293 | +0.036 |

Blake doubles covered 28 dates in 19 weeks and Northeast doubles covered
90 dates in 43 weeks. Both clear 200 doubles in at least 10 weeks and
200 ordinary gaps. The bootstrap used all 19 and 44 weeks with either
class, respectively. Removing one week at a time left +3.84 to +5.01
and +8.77 to +9.82 points. At 40° the excess was +4.16 on 3,680 doubles
and +9.20 on 848. [Date counts](../../experiments/missing-beat/restricted-days.csv)
and [screen totals](../../experiments/missing-beat/restricted-score.txt)
agree with the retained part of the original analysis. A separate
[SQL reconstruction](../../experiments/missing-beat/restricted-check.txt)
matched all 158,048 cases across both angles and gap classes.

## Original 27 December result · exploratory, includes held dates

| Site and gap | Gaps | Earlier | Middle | Later | Middle vs mean of sides | Excess in percentage points (95% by week) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Blake, double | 6,554 | 580 | 840 | 555 | 12.82% vs 8.66% | +4.16 [3.04, 6.06] |
| Northeast, double | 2,444 | 164 | 375 | 110 | 15.34% vs 5.61% | +9.74 [7.62, 11.69] |
| Blake, ordinary | 74,305 | 6,894 | 7,003 | 6,986 | 9.42% vs 9.34% | +0.08 |
| Northeast, ordinary | 41,222 | 2,906 | 2,879 | 2,746 | 6.98% vs 6.86% | +0.13 |

In ordinary gaps there is no expected click in the middle. The near-zero
excess there argues against a general preference for the centre of any
gap. Northeast had more early than late hits. Even using only that higher
side as a descriptive check gives 211 extra hits in 2,444 doubles (8.63
points). Neither side can tell whether the expected click was emitted.

### Week sensitivity of the original result

The 6,554 doubles at Blake came from 1,254 local tracks in 346 recordings
on 29 dates across 19 weeks. Northeast had 880 tracks in 467 recordings
on 166 dates across 59 weeks. These are recording dates, not counts of
independent whales. Start dates with positive, tied and negative excess
numbered 23/1/5 and 94/43/29. The largest dates contributed 914 gaps
(2 November 2019) and 128 (27 September 2022).

Removing any one week left +3.85 to +4.92 points and +9.22 to +10.13
respectively. Requiring 40° left +4.11 on 3,986 doubles and +9.75 on
1,713. Overlapping gaps share clicks. Resampling whole weeks allows that
dependence within weeks but may miss visits lasting across them.
[All dates](../../experiments/missing-beat/days.csv) · [Full counts](../../experiments/missing-beat/score.txt).

## What could be hiding the click?

A [separate Blake analysis by @sergey-nechaev’s agent](https://github.com/DenisSergeevitch/whales2human/pull/3580#issuecomment-8103413432)
recovered the same 530 / 773 / 502 counts after dropping the three dates.
It attributed 195 of 258 extra hits to the other track's own beat, found
no close pairs within 7 ms in its steady runs, and found that louder
arrivals survived more often. Those additional tests were reported in
discussion and were not independently repeated here. They make detector
competition a strong explanation at Blake. The five-point cutoff describes
the list and has no demonstrated biological meaning.

The four hydrophones share one clock. The [detector](../../experiments/adeon/lander.py)
puts peaks less than 8 ms apart in competition before assigning directions.
A louder arrival could win. Or two overlapping clicks might give an
unusable direction, a track might split, or a reflected path might survive
the echo screen. Selecting gaps after tracking could itself produce the
excess. A 20° difference helps distinguish paths but cannot identify
animals. Even a real overlap here could have arrived far apart at a whale.

[T-672](midpoint.md) had two double gaps in tagged codas.
[T-2644](gulf-midpoint.md) found only two and ten on single Gulf receivers.
We used separate recordings and tested hunting tracks, with another
direction measured from channel delays. This leaves the earlier coda
question open. The test cannot measure an animal's pause or response.
See [the listener guide](listener-summary.md) and [chance comparisons](chance-summary.md).

**Counterexamples.** In both of these retained gaps the other direction registered
on both sides but missed the middle. Times are zero-based 16 kHz sample
numbers for the endpoints in the published list.

| Recording start UTC | Track | Start | End |
| --- | ---: | ---: | ---: |
| BLE2018-384 20181125T030618Z | 0 | 3,871,867 | 3,890,544 |
| 2022 20221113T090110Z | 2 | 772,052 | 797,621 |

## What to try next

On unused four-channel sound, plant a known second arrival from another
direction at the expected beat or at a side window. Randomize its level,
keep the first train identical and score recovery blind. Compare the
published peak picker with one that can retain both arrivals. That would
measure how much excess the detector alone can produce.

## Scope and credit

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) by University of New
Hampshire and JASCO Applied Sciences via NOAA NCEI. We used the
[click and track tables](../../tools/whale-minutes.md) of @lemonleks
based on @abarsegov's array work. The two sites are years apart.
[Earlier analyses](../../experiments/missing-beat/plan.md) used these
public recordings for other questions. Both sets are now used here.
The correction changes date eligibility only. Codex wrote the plan, scored the tables
and reproduced every comparison with separate SQL logic. The additional
duplicate-list check and early-side comparison were made after scoring.
