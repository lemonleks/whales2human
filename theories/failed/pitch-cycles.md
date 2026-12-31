# T01 · Five quick clicks did not predict more rhythmic pitch

**The tempo missed both targets.** On seven dates, adding a fast-opening flag
cut mean squared error by **1.23%**, short of the planned 5%. The model learned
to predict *less* rhythmic motion after fast openings. The separate day had
no eligible fast opening, so it could not test the contrast.

This is an exploratory test of ongoing motion by @SeiOkami with OpenAI Codex
([PR #96](https://github.com/DenisSergeevitch/whales2human/pull/96)).
[W02](../../discoveries/dive.md) asked how long the caller stayed down.
[F05](fast-listener.md) tested a listener's change in depth on the same seven
development dates. Here the sensor measures a second animal's pitch cycles,
conditional on the source labels being correct.
[Whether a call predicts departure](../current/dive-intention.md)
remains open.

## What the forecast could use

On the tag wearer's clock, take the first 10 Hz sample at least 20 ms after
the fifth recorded click of a call marked as coming from another whale.
Five clicks in under half a second count as fast. Predict how much of the
wearer's nose-up and nose-down movement will fall in cycles lasting 2.5 to
5 seconds, over the ten seconds starting one second after the forecast.
The score R is the share of detrended pitch power in that band. Neither a
high R nor a change in R identifies individual fluke strokes.

The rival explanation is shared activity. Both whales may already be moving
together. The baseline uses three ten-second windows of the wearer's rhythm
and movement amplitude, its pitch and depth history, and recent annotated
call counts for both roles. The second model adds just the tempo flag.
Both use ridge regression, with scales and coefficients fit on training dates
only. We predicted a positive slope. We allowed the fit to contradict us.

[Assayag et al. and the Dominica Sperm Whale Project](../../SOURCES.md#s19a-retagged-deployment)
supply the call marks. [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
supply pitch and depth. We used one tag per date and held out whole dates,
including all views of an exchange in the same partition. On 2 March the
CSV has two spellings of the same date, so the deployment is the grouping key.
The [six spent dates](../../experiments/README.md#which-recordings-count)
never enter. Earlier studies of these recordings limit independence.
See the [plan](../../experiments/pitch-cycles-plan.md) for thresholds and related PRs.

All row numbers refer to [S19A](../../SOURCES.md#s19a-retagged-deployment), counting its header as row one. The 12 April 2016 recording (`sw103a`) also appears in [#37](https://github.com/DenisSergeevitch/whales2human/pull/37), [#39](https://github.com/DenisSergeevitch/whales2human/pull/39) and [#114](https://github.com/DenisSergeevitch/whales2human/pull/114). Reusing it adds no independent encounter. The [three-click pitch study](three-click-pitch.md) used a different opening and motion score on overlapping dates.

## Where the gain came from

Each date contributes equally to the two mean squared errors. A miss means
the tempo model made the larger squared error. All misses and both forecasts
are available by source row in the [replay](../../experiments/README.md#pitch-cycles).

| Held-out date | Tag | Fast / scored | Misses | History | History + tempo |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 6 / 7 | 4 | 0.065079 | 0.065998 |
| 2014-04-24 | sw114b | 0 / 9 | 4 | 0.039217 | 0.035706 |
| 2014-04-29 | sw119b | 0 / 11 | 4 | 0.072050 | 0.071488 |
| 2015-03-02 | sw061b | 23 / 163 | 86 | 0.062398 | 0.061892 |
| 2015-03-19 | sw078a | 6 / 33 | 17 | 0.047017 | 0.045588 |
| 2015-03-26 | sw085a | 12 / 77 | 43 | 0.050830 | 0.052088 |
| 2015-03-31 | sw090b | 23 / 77 | 36 | 0.057320 | 0.056328 |
| **Development** | **7 dates** | **70 / 377** | **194** | **0.056273** | **0.055584** |
| Separate 2016-04-12 | sw103a | 0 / 27 | 13 | 0.029664 | 0.028725 |

The largest gain came on 24 April 2014, with **zero fast cases**. Adding a
feature changes the fitted intercept and history coefficients, so forecasts
can improve even when the new feature is constant throughout the test day.
On the five dates with both tempos, the same predictions improved by just
**0.27%** (0.056529 to 0.056379). This last breakdown was prompted by the scores.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides),
on the published rows, these predictions get worse instead, .056853 to
.057019. On all seven dates the flag then cuts the error by 0.44%, not
1.23%, where 5% was planned. Both targets are missed as before.

Across all seven training dates the fitted fast coefficient was **−0.0619**
in R units at fixed history. Two fast calls with distinct pulse intervals
and no prior rise in R illustrate how that direction could help or hurt.
Rows count the header as one in the retagged CSV.

| Row | Observed R | History | With tempo | What happened |
| --- | ---: | ---: | ---: | --- |
| 1872 | 0.613 | 0.389 | 0.324 | Lowering an already low forecast made the largest error increase. |
| 2367 | 0.165 | 0.484 | 0.445 | Lowering the forecast helped, but both forecasts were too high. |

## Attempts to disprove the gain

- **Date uncertainty.** Flipping the sign of each date's error difference
  gave 20 of 128 assignments at least as favorable as observed. The planned
  maximum was 5%. This is a sensitivity check with just seven groups and
  overlapping training sets. Removing the largest date and refitting gave
  0.054044 versus 0.053562 on 214 cases, a 0.89% gain.
- **Misaligned cues.** Only 37 of 999 cyclic shifts within tags did as well
  (mean shifted error 0.056744). A post-score check shifted within two-minute
  blocks anchored at file start. There were both tempos in only 20 of 102
  blocks, covering 114 cases. Here 42 of 999 shifts did as well (mean 0.056426).
  Both checks refit the tempo model. They suggest alignment matters under
  these controls, but cannot establish the predicted direction or remove
  common activity. The planned direction, size and date tests still failed.
- **Source ambiguity.** Keeping the same predictions only where pulse spacing
  within clicks differed from the wearer's recent reference by over 0.10 ms
  gave 0.067828 versus 0.064547 (227 cases, 36 fast, 121 misses). The reference
  uses five prior focal openings. This screen cannot identify a particular
  companion. [PR #71](https://github.com/DenisSergeevitch/whales2human/pull/71)
  describes disputed labels.
- **Change already underway.** Separately dropping calls where the latest
  R exceeded the preceding R gave 0.059774 versus 0.058315 (196 cases,
  35 fast, 108 misses). Neither restriction reached 5% improvement.

  *Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md), 124 of 999 shifts within tags and 59 of 999 within blocks do as well. With the joined codas cut apart too it is 139 and 69. So these checks no longer suggest that alignment matters. The forecast cuts the error by 0.47% and 0.39% instead of 1.23%.

## Coverage and the separate date

Of 2,423 development marks, 1,575 were nonfocal. Exclude 259 short calls,
3 with unusable opening gaps, 144 with competing clicks, 2 possible echoes,
25 without usable follow-up under the release rule, 145 with little prior
motion and 620 within the 11-second spacing rule. None failed the history
coverage check. The replay stops reconstructing each mark at the first
unusable gap or column 40. Twelve marks have incomplete click lists, so some
competition could be missed. We used annotations without manual relabeling.

On **12 April 2016**, 87 of 134 marks were nonfocal. Of these, 38 were short,
one conflicted with another mark and 21 were too close to an accepted forecast.
The sole fast five-click opening, row **3115**, would issue at tick **35967**,
just **98 ticks** after row **3113** at 35869. The rule required 110.
All 27 remaining calls were slow. The 3.17% gain on them cannot distinguish
tempos. Error increased in both restricted subsets (14 distinct, 0.039111
to 0.040749, and 13 without a prior rise, 0.027688 to 0.031033).
This date is now spent for this test.

The 20 ms margin precedes rounding up to a sensor tick. We assume a common tag
time origin. We cannot independently check clock offsets, direct versus
reflected paths, source distance or when a sound reached the whale's ear.
The tag recording establishes neither hearing nor response. Counts of recorded
starts do not establish silence between them. We lack the sender's movement
and direct measures of shared conditions. Repeated windows and individuals
are not independent encounters.

## Decision record

1. [Plan 620faf5](https://github.com/SeiOkami/whales2human/commit/620faf548907c07a9d123ca9bce2e0773813b528)
   preceded scoring. [First replay fac393a](https://github.com/SeiOkami/whales2human/commit/fac393a)
   failed on development. No thresholds or forecasts were changed.
2. [18896d3](https://github.com/SeiOkami/whales2human/commit/18896d3f661e59917619c0fcf5a60ec8216e03e8)
   added only the mixed-date breakdown and local shifts before calculating them.
   We then scored the separate day once. It lacked the planned tempo contrast.
3. A second Codex implementation initially split one date by spelling and used
   different window endpoints. Its first seven-group errors (0.054793 and
   0.053041) used a window starting at issue. Correcting the target, depth and
   call-count windows to the plan and fitting by augmented least squares
   reproduced every development locator, issue tick and flag. Observed R and
   both forecasts agreed within 10⁻¹¹. Direct Fourier sums also reproduced R
   on all 27 separate cases. These are arithmetic checks on the same data.

**Retire this forecast.** For a stronger test, collect both tempos in new
paired-tag encounters, assign sources blind to motion, measure both whales'
prior movement and compare calls within the same activity. An inverse effect
would need its own prediction on untouched encounters.
