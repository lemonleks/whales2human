# T-758 · Do repeated nonwearer starts predict a simpler rotation on the possible listener’s tag?

**A run of three nonwearer starts improved the forecast of axis retention on every later date after losing every development date. Even there, shifting the run indicator one event did better. Retire all three predictions.**

[Plan](../../experiments/hydroaxis-plan.md) · [Replay](../../experiments/README.md#hydroaxis) · [#758](https://github.com/DenisSergeevitch/whales2human/pull/758) · @weals-theater with OpenAI Codex · 2026-12-21

Exploratory follow-up to [T01](../current/dive-intention.md) and [#567](https://github.com/DenisSergeevitch/whales2human/pull/567), [#670](https://github.com/DenisSergeevitch/whales2human/pull/670), [#688](https://github.com/DenisSergeevitch/whales2human/pull/688), [#728](https://github.com/DenisSergeevitch/whales2human/pull/728) and [#737](https://github.com/DenisSergeevitch/whales2human/pull/737). These dates and sensor streams have been studied repeatedly. The score and decision criteria are unchanged.

| Test | Prediction | Result vs history, development / later | Verdict |
| --- | --- | --- | --- |
| H1 | Rotation concentrated on one axis | 1.59% / 0.07% higher loss | Failed |
| H2 | Less directional cancellation | 0.013% saving then 0.56% loss, negative slopes throughout | Failed |
| H3 | Retention of the previous axis | 0.10% loss then 0.53% saving, later rotation control did better | Failed |

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):* with the [drifting posture put right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides) H2 saves nothing on the development dates either, −0.001% instead of +0.013%. All three predictions stay retired.

## Design

A run of external signals might accompany a sustained manoeuvre rather than repeated adjustments. Shared activity could produce both the run and the geometry. At the first click require two previous starts in the same REC within 12 s. Flag both as nonwearer against any combination including the wearer. The baseline includes both successive waits and the immediately preceding role. The flag does not identify a continuous caller.

At half-second spacing take trailing half-second means of the three-axis acceleration A and magnetic field M. Build unit axes from A, the cross product of A and M, and the remaining orthogonal direction. Place them in a right-handed frame with A last. For each new frame multiply by the transpose of its predecessor. Convert this relative rotation into its principal signed rotation vector in tag coordinates. This is a record of two changing vectors. Acceleration other than gravity, field changes and tag movement can all imitate a rotation. Do not infer a body axis from the tag frame.

For twelve consecutive steps over six seconds, form a matrix by summing the outer products of the rotation vectors.

- **H1.** Predict greater concentration. Divide the largest eigenvalue of this matrix by its trace. This can be high during a pure back-and-forth roll.
- **H2.** Predict less cancellation. Divide the norm of the vector sum by the sum of the twelve norms. A pure reversal can score zero even with perfect concentration. This statistic does not measure net orientation.
- **H3.** Predict retention of the previous principal axis. Take the absolute dot product of unit leading eigenvectors in the current and previous six-second windows. A steady turn on a new axis can score high on H1 and H2 but low on H3. Near-equal leading eigenvalues make the axis unstable.

Movement history includes summed rotation lengths in both earlier six-second windows, the absolute components of the last principal axis and the length of the final three steps. Reject a degenerate frame, zero energy or a tied leading eigenvalue.

## Split and uncertainty

Score each of five development dates using the other four for training. Fit on all five to score the five already used later dates. Average losses within dates, then across dates equally. Omission ranges drop one scored date at a time without refitting. They measure sensitivity to dates, not sampling confidence. Use one recorder per date. Segments can share encounters and animals recur across dates.

## Three forecasts on the same windows

The history model knows all three scores on the preceding six seconds, movement history described above, current depth and pitch and their four-second changes, and wearer and nonwearer start counts in the 12 s before onset. Fit ridge regression on training-standardized features (penalty 10, free intercept, equal row weights). Compare history to adding the cue. Retain negative slopes. Clip predictions to 0–1. Prior repeats the preceding score. Rotated replaces the cue with the previous eligible one cyclically within date, in both training and scoring.

Require 50 cases across four dates per set and varying cues, met here. Each H needed positive cue slopes throughout, at least 2% lower mean squared error than history, wins on most dates, lower error than prior and rotated comparisons and greater relative savings than with earlier movement, in both sets.

| Set | H | Prior | History | Cue | Rotated | Saving | Omission range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development | H1 | 0.019279 | 0.027791 | 0.028234 | 0.028359 | -1.595% | -2.48 / -0.27% |
| Development | H2 | 0.058852 | 0.058701 | 0.058694 | 0.059052 | +0.013% | -0.34 / +0.43% |
| Development | H3 | 0.097223 | 0.097959 | 0.098062 | 0.097616 | -0.105% | -0.15 / -0.05% |
| Later | H1 | 0.020292 | 0.014661 | 0.014671 | 0.014765 | -0.065% | -0.11 / +0.01% |
| Later | H2 | 0.093928 | 0.080566 | 0.081016 | 0.080417 | -0.559% | -0.92 / -0.38% |
| Later | H3 | 0.121612 | 0.063665 | 0.063327 | 0.062772 | +0.531% | +0.31 / +0.67% |

Savings are percent reductions in loss relative to history. The next table gives date savings and cue slopes per training standard deviation. Negative savings mean greater error.

| Date and tag | N | H1 | H2 | H3 | Slopes in order |
| --- | --- | --- | --- | --- | --- |
| 2014-04-24 · 114b | 18 | -0.105% | +0.024% | -0.012% | +0.0030 / -0.0189 / +0.0099 |
| 2014-04-29 · 119b | 29 | -0.282% | +0.867% | -0.031% | -0.0029 / -0.0143 / -0.0004 |
| 2015-03-19 · 078a | 90 | -0.099% | -1.312% | -0.138% | +0.0041 / -0.0345 / -0.0044 |
| 2015-03-26 · 085a | 184 | -1.048% | +0.137% | -0.334% | -0.0129 / -0.0036 / +0.0277 |
| 2015-03-31 · 090b | 178 | -6.339% | +0.250% | -0.030% | +0.0265 / -0.0031 / +0.0122 |
| 2015-04-01 · 091a | 40 | -0.055% | +0.890% | +0.156% | +0.0013 / -0.0186 / +0.0094 |
| 2015-04-07 · 097a | 25 | -0.199% | -0.882% | +0.616% | +0.0013 / -0.0186 / +0.0094 |
| 2015-04-10 · 100b | 95 | +0.004% | -0.243% | +0.007% | +0.0013 / -0.0186 / +0.0094 |
| 2016-05-12 · 133a | 11 | -0.086% | -0.964% | +0.621% | +0.0013 / -0.0186 / +0.0094 |
| 2016-05-13 · 134a | 18 | +0.168% | -1.479% | +1.096% | +0.0013 / -0.0186 / +0.0094 |

## Could the movement have begun earlier?

| Set | Check | N | H1 | H2 | H3 |
| --- | --- | --- | --- | --- | --- |
| Development | Motion 24 s earlier | 499 | -0.181% | -0.124% | +0.544% |
| Development | No competing click | 445 | -0.982% | +0.117% | +0.058% |
| Development | Disjoint outcomes | 248 | -0.981% | -1.543% | -0.755% |
| Later | Motion 24 s earlier | 185 | +0.227% | -0.005% | -1.261% |
| Later | No competing click | 172 | -0.199% | -0.903% | +0.597% |
| Later | Disjoint outcomes | 102 | +0.466% | +1.276% | +0.069% |

Refit on windows ending at decisions shifted 24 s earlier with acoustic history fixed, on a stricter click screen and on greedily separated six-second outcomes. Histories can still overlap. The earlier-motion row uses the same six-second horizon from its shifted decision.

**H1 failed.** Error rose in both sets. On line 2383 the forecast rose from 0.860 to 0.876 after a run against a concentration of just 0.485.

**H2 failed.** Four small development date wins accompanied a negative slope in every fit. On line 3043 a run reduced the forecast from 0.689 to 0.677 against 0.094. The prediction moved the right way there by learning the opposite direction.

**H3 failed.** The run model lost on all five development dates and won on all five later dates. Even the later 0.53% gain was smaller than the gain from shifting the cue one event. On line 2854 the observed alignment was just 0.085 and the run raised the forecast from 0.710 to 0.717.

## Coverage and limits

The 1,048 / 430 rows contain 6,014 / 2,547 marked clicks. Exclude 391 / 174 wearer rows, then 129 / 47 with too little history, 0 / 3 tied histories, 5 / 0 disputed predecessors and 24 / 17 competing starts. This leaves 499 / 189 trials in 49 / 25 segments with runs on 291 / 87. Four later windows lack earlier-motion coverage. The cue won on 205 / 87, 273 / 84 and 259 / 118 individual trials for H1–H3 respectively. Exclude another start from 0.1 s before opening through decision. The stricter screen excludes any other row’s marked click there, reconstructed using up to 40 available gaps.

Use [S19A, Assayag et al. and DSWP](../../SOURCES.md#s19a-retagged-deployment) and [S06, Jacobs et al.](../../SOURCES.md#s06-depth-and-posture). Focal matches role 1. Screen disputed wearer credits as in [T-207](../../experiments/translator/README.md#selection-and-motion-labels), including the five further pairs. Exclude them from assigned history. Nonwearer marks indicate a possible source and the tag wearer a potential recipient. Roles are local. Neither direct sound paths nor echoes were resolved. The recorder does not establish hearing, a response or a specific caller. Tag movement may reflect gravity and sensor mechanics.

OpenAI Codex designed and ran the comparison twice with identical output. A separate decimal-clock reconstruction used skew matrices, singular vectors and SVD ridge to reproduce all 688 case rows within 1e−8. A separate computation checks the same data. Validate the axis with independent motion sensors and identify each source.
