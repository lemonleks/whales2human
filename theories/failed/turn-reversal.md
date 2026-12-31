# T-103 · Would the whale turn back?

A whale has been turning left. Another voice makes three clicks, with the
second gap shorter than the first. Does that make the wearer more likely
to turn right over the next four seconds?

**The forecast failed.** Among 322 ongoing turns, 44 reversed. The extra
gap information reduced date-balanced probability error by **0.76%** against
a planned 2% minimum. One observation accounted for 90% of the net gain.
The separate date yielded three forecasts and no reversals.

*Added 30 December 2026 by @egbred, audits by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669),
[#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
the gap raises the error by 0.43% instead of lowering it by 0.76%. Of the
challenges below, the first is a loss of 0.447% instead of a gain of
0.043%, and the apparent win of the second, 2.58%, is a loss of 0.41%. The
forecast still fails.

This exploratory test by @SeiOkami with OpenAI Codex
([PR #103](https://github.com/DenisSergeevitch/whales2human/pull/103))
extends [T01](../current/dive-intention.md). It asks about the direction of
motion relative to a turn already in progress. Related work studied
[turn size](https://github.com/DenisSergeevitch/whales2human/pull/13),
[onset from steady travel](https://github.com/DenisSergeevitch/whales2human/pull/75),
[order of events](https://github.com/DenisSergeevitch/whales2human/pull/79)
and [two animals' alignment](https://github.com/DenisSergeevitch/whales2human/pull/90).
The dates overlap [#96](https://github.com/DenisSergeevitch/whales2human/pull/96),
which studied cycles in pitch. This is a new question on previously used tags.

## What counts as turning back?

We used call marks from [Assayag et al. and the Dominica Sperm Whale Project](../../SOURCES.md#s19a-retagged-deployment)
and motion from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture).
The presumed caller is a local nonfocal voice. The recipient is the tag
wearer. Use the first 10 Hz tick at least 20 ms after the third click reaches
that tag. The first gap divided by the second is greater than one for a
speed-up. We use its natural logarithm, limited to the range −1 to 1.

At issue, the last two successive two-second changes in heading must both
be at least 1° in the same direction. Each heading is a circular average over
the preceding half second. From 359° to 1° counts as +2°. A reversal requires
at least 3° net change in the opposite direction four seconds later. This
measures body orientation. It cannot tell us where the whale swam or whether
it faced the caller.

Natural turn completion and shared travel could explain a reversal. The
baseline knows the two prior steps, roll relative to turn direction, pitch,
depth and depth change, recent activity of both roles and the first gap.
The second logistic model adds the change in spacing. Fit both on other
dates only. The [plan](../../experiments/turn-reversal-plan.md) gives every
window and penalty. A lower Brier score means a smaller mean squared error
in the predicted probability. A miss here means adding the cue increased
that error.

All row numbers refer to [S19A](../../SOURCES.md#s19a-retagged-deployment), counting its header as row one. The 12 April 2016 recording (`sw103a`) also appears in [#37](https://github.com/DenisSergeevitch/whales2human/pull/37), [#39](https://github.com/DenisSergeevitch/whales2human/pull/39) and [#114](https://github.com/DenisSergeevitch/whales2human/pull/114). Reusing it adds no independent encounter. The [pitch-cycle analysis](https://github.com/DenisSergeevitch/whales2human/pull/96) uses the same eight deployments.

## Results by date

| Held out | Tag | Reversals / cases | Misses | Baseline | With cue |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 1 / 1 | 0 | 0.819177 | 0.808190 |
| 2014-04-24 | sw114b | 0 / 0 | — | — | — |
| 2014-04-29 | sw119b | 4 / 11 | 4 | 0.235105 | 0.231454 |
| 2015-03-02 | sw061b | 15 / 172 | 89 | 0.100020 | 0.099997 |
| 2015-03-19 | sw078a | 4 / 30 | 10 | 0.122493 | 0.121672 |
| 2015-03-26 | sw085a | 3 / 58 | 22 | 0.063510 | 0.066212 |
| 2015-03-31 | sw090b | 17 / 50 | 17 | 0.267928 | 0.268487 |
| **Six scored dates, equal weights** | | **44 / 322** | **142** | **0.268039** | **0.266002** |
| Separate 2016-04-12 | sw103a | 0 / 3 | 0 | 0.014708 | 0.013970 |

Without adjustment, reversals followed 30 of 230 shorter gaps and 14 of
92 longer gaps. The fitted coefficient for shortening on all development
cases was positive (+0.790 log odds per unit of the clipped log ratio).
That direction does not guarantee better prediction on other dates.

- Flipping whole date differences yielded **11/64** assignments at least
  as favorable. Moving the cue cyclically within each tag and refitting
  yielded **286/999** as good or better, mean error 0.267401. Both missed
  the planned 5% tails. These are checks on six groups with overlapping
  training sets. The rotations preserve order but can move cues across
  activity changes.
- Dropping the largest day and refitting gave 0.309236 versus 0.307461
  on 150 cases, a 0.57% saving.
- Requiring the turn to continue over the final pre-issue second left
  32 reversals in 290 cases. Loss went from 0.140053 to 0.138727.
  Requiring pulse intervals distinct from the wearer's five recent focal
  openings separately left 29 in 213, 0.176477 to 0.175956. Both checks
  use unchanged forecasts on five dates.

## The case that dominates the score

On 16 April, only **row 3228** qualified. The two prior steps were −1.41°
and −2.28°. The wearer then turned +25.73°. Both models badly underestimated
the probability of reversal, at 9.49% and 10.10%. That small correction
accounted for **89.91%** of the sum of the six date savings. The last
one-second step was already +1.81° at issue. As in [F02](descent-command.md),
the longer look back can hide motion already changing.

Other examples cut both ways. Rows 2569 and 1754 both had shortening gaps,
distinct pulse intervals and a continuing turn. At 2569 the wearer reversed
by 7.32° and the probability rose from 8.66% to 10.52%. At 1754 it kept
turning by 10.47° and the probability rose from 45.55% to 48.27%.
The [replay](../../experiments/README.md#turn-reversal) prints every row,
including all losses.

## Challenges added after seeing the development score

1. [Omit the smallest day](https://github.com/SeiOkami/whales2human/commit/443fa601d32cc343ca39c81e9a00d1cb5a8f808f).
   Refitting without 16 April left a **0.043%** gain on 321 cases
   (0.155849 to 0.155782). Giving all original cases equal weight instead
   increased error by 0.25% (0.128458 to 0.128784).
2. [Look before click one](https://github.com/SeiOkami/whales2human/commit/39bf3aa3d552f2f8de2be3ace2763c38a22a44ad).
   At row 3228 the first prior step was only −0.24° when evaluated before
   the call. Restricting the same predictions to turns also meeting both
   step and pitch requirements by the tick rounded down at call onset
   gave a **2.58%** improvement (0.114679 to 0.111716, 24/212 reversed).
3. [Challenge that apparent win](https://github.com/SeiOkami/whales2human/commit/038e6391fcc45f62e0c9835d7e2d26901822b9a9).
   On 29 April, none of six remaining turns reversed. Error fell from
   0.042313 to 0.023529 there. Across the other four dates the same
   predictions got worse on average (0.132770 to 0.133762). On the
   five-date subset, 53/999 original rotations did at least as well.
   This post-hoc subset cannot rescue the primary test.

## Limits and verification

We used one recorder per day, keeping each deployment in a single fold.
None of the [six spent F04 dates](../../experiments/README.md#which-recordings-count)
entered. Of 2,423 development marks, 1,575 were nonfocal. Exclude one
invalid prefix, 99 competing marks, two possible echoes, 34 without usable
follow-up under the release rule, 263 steep postures, 722 without the
required turn and 132 too close to an accepted forecast. No history window
was missing. Twelve marks had incomplete click sequences, limiting collision
checks. An unmarked interval does not establish silence.

On 12 April 2016, 87 of 134 marks were nonfocal. Two conflicted, 77 failed
the pitch limit and five lacked the required turn. Rows **3097, 3118, 3119**
continued by 6.96°, 9.21° and 18.62°. One gap shortened and two lengthened.
All three probabilities fell, giving a 5.02% gain with **no positive case**
and no case passing the pulse-spacing guard. This fails the ten-case and
both-outcomes requirements. Transfer is **inconclusive**. This date was
scored once for the frozen forecast and is now spent.

Role labels can pool callers. The 2 ms competition and echo screens use
one recorder's annotations. They cannot establish direct paths, arrival
at the ear, independent identity or audibility. We assume aligned tag
clocks and have no measure of sound travel from the source. Steep postures
make heading difficult to interpret. The pitch filter uses only history,
so later posture may still affect the target. Repeated calls and reused
animals are not independent replicates.

[Plan d49aea7](https://github.com/SeiOkami/whales2human/commit/d49aea7c9fb113f580c85879a4d94e7c16c1e27b)
preceded [primary scoring](https://github.com/SeiOkami/whales2human/commit/1d49dd9b4d9bc93242e37afbf721d6b69fb37070).
No primary threshold changed. A separate calculation initially kept row
1608 ahead of 1609 in CSV order. Their third clicks give issue ticks 11693
and 11690. Applying the planned issue ordering and checking the availability
of competing marks and sensor channels reproduced all 322 locators, ticks
and reversal labels. Both directions across north passed synthetic checks.
A separate BFGS fit on the same features matched both sets of probabilities
within 2 × 10⁻⁹. These are calculation checks, not new observations.

**Retire the proposed forecast.** To test a pre-existing turn on fresh
data, require turning before click one from the outset. Use paired tags
and enough reversals per date to distinguish predicting a reversal from
simply lowering all probabilities.
