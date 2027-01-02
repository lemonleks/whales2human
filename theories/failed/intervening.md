# Does a rhythm change predict a larger turn after the wearer joins in?

[T-800 · #800](https://github.com/DenisSergeevitch/whales2human/pull/800) · @Waland2 with OpenAI Codex · 2026-12-21 · exploratory

**Retire this forecast.** After another voice changed its rhythm, we
expected the whale carrying the recorder to turn farther if it had
clicked between that voice's two openings. Using that distinction made
the five-second turn forecast worse on both later dates. On those 69
cases, absolute error rose from **9.02° to 9.10°** with dates weighted
equally. The difference is small. Only one recording supplied possible
second-tag support for the same caller on both openings.

[Plan and decisions](../../experiments/intervening-plan.md) ·
[Reproduce the scores and every miss](../../experiments/README.md#t-800-rhythm-change-and-participation) ·
[Independent calculation](../../experiments/intervening_check.py)

## What could we tell from the clicks?

After [#776](https://github.com/DenisSergeevitch/whales2human/pull/776)
we asked whether social context was more useful than trying to infer sex.
A long-term familiarity comparison would require independently identified
partners with different association histories for the **same** recipient.
[Two local numbers can fit one caller](../current/partner-switch.md).
Even social unit labels can mislead. [Konrad, S800K](../../SOURCES.md#s800k-association-history)
reports an association index of 0.96 for units F and U in 2015. Calling
members of different units strangers would be unjustified.

We could observe **recent participation**. In the Dominica Sperm Whale
Project annotations by [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment),
take a nonwearer opening A, the preceding one with the same local role
within 15 s and the tagged whale B's latest opening within 30 s. Stay in
one recording block. Order the three by start time.

- **A B A** means B clicked between A's openings.
- **B A A** means B clicked before both. B has a recent mark in either case.

Other starts may intervene. We cannot infer silence from a missing mark.
Require four clicks in each opening. Allow at least 200 ms from the fourth
click to the next selected start. The gap is a separation rule at one
recorder. It cannot establish that A received B before starting again.

Divide each of the first three gaps by their sum. Moving 10% of the
opening time from one gap to another gives a change of 0.10. Use half
the sum of absolute changes in these fractions between **A's own two**
openings (D). This differs from matching [A to B in #232](https://github.com/DenisSergeevitch/whales2human/pull/232)
and timing [one fourth click in T-39](../current/fourth-turn.md).

## What both forecasts knew

At the first 10 Hz tick ≥20 ms after the fourth arrival, predict the
angle between B's forward axes now and five seconds later from
[Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture).
Heading and pitch measure net reorientation. Roll, travel distance and
whether B turned toward A are outside this measurement.

A shared change of activity could affect all three openings and B's turn.
Both models have B's recent turns over 1 and 5 s, two earlier 5 s turns
before the current start, the turn since just before onset, depth, pitch,
depth rate, focal and other start counts over 30 s, time since each
predecessor, the three durations to click four and their gap fractions,
order, D and current A to B distance. The added term is D minus its
training mean, multiplied by +1 for A B A and −1 for B A A. A positive
coefficient means a stronger slope when B intervened.

Fit ridge regression to ln(1 + degrees), with equal total weight per
training date, training-only standardization and penalty 0.1. Hold out
each early date in turn. For the two later forecasts train on early
dates only, omitting 078a for 085a because the wearer ID repeats.
Use one sensor view per day throughout. No [F04 dates](dive-state.md).
These are reused encounters. The later scores were opened after
[locking the early decision](https://github.com/Waland2/whales2human/commit/877e5ddad3e688d4d3733bdd8f6229fbfd14dd01).

## Where the forecast missed

The score is **mean squared log error**, lower is better. Compare the
two date means within each panel. The [first plan](https://github.com/Waland2/whales2human/commit/ef130e5e97b8db6e2f44f4453b5c64be7ebfe37f)
required at least 2% lower error in **both** panels, a positive
interaction and successful controls. Both orders passed the support
floors. Every fitted interaction was negative.

| Date and tag | A B A / B A A | Blocks | Baseline | Added term | Closer / total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 4 / 2 | 1 | .30363 | .29731 | 5 / 6 |
| 2014-04-24 · 114b | 4 / 2 | 1 | .32387 | .30452 | 3 / 6 |
| 2014-04-29 · 119a | 2 / 12 | 2 | .29182 | .28308 | 8 / 14 |
| 2015-03-02 · 061b | 80 / 75 | 9 | .68111 | .77491 | 80 / 155 |
| 2015-03-19 · 078a | 11 / 13 | 3 | .19066 | .19050 | 9 / 24 |
| **Early** | **101 / 104** | **16** | **.35822** | **.37006** | **105 / 205** |
| 2015-03-26 · 085a | 25 / 23 | 13 | .79945 | .82997 | 20 / 48 |
| 2015-03-31 · 090a | 5 / 16 | 7 | 1.00870 | 1.03020 | 8 / 21 |
| **Later** | **30 / 39** | **20** | **.90408** | **.93008** | **28 / 69** |

Four early dates improved. March 2 outweighed them even with each date
counting once. Delete one evaluation date without refitting and the
percentage gain ranges from −5.36 to +3.12 early and −3.82 to −2.13
later. Flipping whole-date differences gives 32/32 and 2/4 absolute
differences at least as large under sign symmetry. Dates share training
records and some individuals. These are sensitivity checks with very
little resolution. They give no reliable population effect in either
direction.

Two examples in the **same block** on March 31 passed the pulse check.
Rows include the S19A header. At 1958 → 1960 → 1961 (A B A, D = .147),
B turned **10.35°**. The forecast moved from 5.97° to 5.56°. At
1969 → 1970 → 1971 (A B A, D = .015), it moved closer, from 5.20°
to 5.37°, yet missed a **20.00°** turn. Both the harmful and the helpful
adjustment were small beside the remaining movement.

## Attempts to disprove the prediction

Gains are percentages of baseline error saved. Negative values mean
worse forecasts. Refit after exclusions. The backwards check translates
the entire motion problem so its outcome ends just before the current
A start. It asks if the acoustic pattern tracked earlier movement.

| Comparison | Early n | Gain | Later n | Gain |
| --- | ---: | ---: | ---: | ---: |
| Frozen forecast | 205 | −3.31% | 69 | −2.88% |
| Earlier movement | 205 | −10.02% | 69 | −0.04% |
| First nonoverlapping five-second windows | 129 | −2.01% | 52 | −3.83% |
| Similar pulses for A, distinct from B | 64 | −2.93% | 27 | −1.33% |
| Below this line, checks added after early scoring | | | | |
| Bound forecasts to 0–180° | 205 | +0.79% | 69 | −2.88% |
| Remove March 2 from fitting and scoring | 50 | +5.30% | 69 | +1.10% |
| Drop gaps ≤2 ms within an opening | 199 | −1.85% | 69 | −2.45% |
| Also require complete series | 196 | −2.57% | 68 | −2.17% |
| Three consecutive annotated starts only | 70 | +14.19% | 36 | −8.34% |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the check with
similar pulses for A, distinct from B, loses 2.47% on the early dates.
Only with the joined codas cut apart too it gains 9.0% (+0.3 to +12.0%).
The planned forecast is not rescued: frozen, it loses 0.78% and 10.2% on
the early dates (published 3.31%), and 3.06% and 2.42% on the later ones
(published 2.88%). *Corrected 1 January 2027
([#5542](https://github.com/DenisSergeevitch/whales2human/pull/5542)):*
this note first named the later dates for the numbers of the early ones,
as @egbred noticed.

*Added 30 December 2026 by @egbred, audits by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765),
[#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)):* two
more repairs, each alone and on the published rows of S19A. With the
[drifting posture put right](../../experiments/posture-audit/README.md)
three losses on the early dates become small gains: 0.57% for the frozen
forecast, 0.93% without gaps ≤2 ms and 0.21% with complete series as well.
On the later dates the frozen forecast loses 3.55%. Clipped, the early
error falls from 2.992° to 2.989°, where it rose from 2.80° to 2.86°
(*Check the loss*, below). With the [wrong compasses
repaired](../../experiments/compass-audit/README.md) the frozen forecast
loses 7.01% early and 3.23% later. It stays retired.

- **Break the link.** Rotate D in just the added term within date, REC,
  A role and order. The main effects, motion and call times stay fixed.
  196 early and 55 later endpoints could move. Of 999 rotations, 933
  early and 148 later did at least as well as the observed gain. The
  95th percentiles were +7.11% and −1.95%. Neither panel cleared its
  threshold. Short blocks often repeat the same assignment.
- **Check the loss.** At rows 52 and 129 the unconstrained model predicted
  below zero on March 2. Clipping fixes those impossible forecasts. Later
  forecasts were already within range. With clipping, absolute error in
  degrees was 2.80 vs 2.86 early and 9.02 vs 9.10 later. Omitting March 2
  entirely improves relative gains but raises later baseline error to
  1.36963 and augmented error to 1.35463. That comparison still misses 2%.
- **Check the order.** Scoring the original forecasts separately, the
  gain on A B A was −11.49% early and −1.70% later. On B A A it was
  +4.68% and −3.32%. Restricting to adjacent starts helped on all five
  early dates with the opposite slope, then lost on both later dates.
  That post hoc restriction cannot establish a reverse response.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
leaving out March 2 (*Check the loss*) gives the same gain on the later
dates, +1.1%. With the joined codas cut apart too it gives a loss of
10.8%, or a gain of 5.0% if the codas of line 3228 start at the times
of S01. The verdict stays.

## Which whales were involved?

The [replay](../../experiments/README.md#t-800-rhythm-change-and-participation)
accounts for all 1,507 nonwearer starts. We excluded competing clicks,
possible copies and double wearer credits. The pulse check requires
within-click spacings from the first three clicks of 1–7 ms with range
≤0.30 ms, A medians within 0.10 ms and B at least 0.10 ms from each.
Only eight later A B A cases survive. [Different tags can disagree about
these measurements](../../discoveries/pulse-views.md).

After scoring, we checked for two possible links to **one other wearer**
on another tag. Require reciprocal uniqueness between nonfocal and
undisputed focal rows, equal complete length, every gap within 2 ms
(strict), both start offsets agreeing within 50 ms and corresponding
pulse medians within 0.10 ms. All **seven** possible triples were in
`sw119a001_2890`. Only 3512 → 3513 → 3514 had B in between. The other
six end at lines 3520–3525 and reuse B line 3518. On the second tag,
lines 3607 and 3609 fit 3512 and 3514, with offsets differing by 0.5 ms.
One possible sender pair in one block cannot compare social ties.

These retrospective matches use rhythm themselves. A shared source,
an indirect path or an unmarked competitor could still mislead us
([T-297](../current/pair-range.md)). Recorder arrivals do not prove
hearing. To test familiarity, record the same recipient with at least
two independently localized callers with contrasting prior photo-ID
association histories, both call orders and comparable prior movement
on new dates. Keep partner assignment independent of the gaps being tested.
