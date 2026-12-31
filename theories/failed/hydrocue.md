# T-756 · Does the width of a next-gap forecast predict movement on a second whale’s tag?

**Forecast width and next-gap error were positively correlated on average, with uneven evidence across dates. All three movement forecasts failed.**

[Plan](../../experiments/hydrocue-plan.md) · [Replay](../../experiments/README.md#hydrocue) · [#756](https://github.com/DenisSergeevitch/whales2human/pull/756) · @weals-theater with OpenAI Codex · 2026-12-21

Exploratory follow-up to [T01](../current/dive-intention.md) and [#743](https://github.com/DenisSergeevitch/whales2human/pull/743), [#369](https://github.com/DenisSergeevitch/whales2human/pull/369), [#13](https://github.com/DenisSergeevitch/whales2human/pull/13), [#37](https://github.com/DenisSergeevitch/whales2human/pull/37), [#642](https://github.com/DenisSergeevitch/whales2human/pull/642) and [#744](https://github.com/DenisSergeevitch/whales2human/pull/744). These dates and sensor streams have been studied repeatedly. The score and decision criteria are unchanged.

| Test | Prediction | Result vs history, development / later | Verdict |
| --- | --- | --- | --- |
| H1 | Greater miss of projected direction | 0.61% / 0.14% saving, larger at the earlier time | Failed |
| H2 | Later acceleration changes | 0.34% / 1.28% loss | Failed |
| H3 | More recovery of original direction | 2.02% saving then 5.20% loss, four negative development slopes | Failed |

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired some of these signs turn. H1 loses 0.28% in development and saves 0.22% later (with the joined codas cut apart too it saves 0.19% and loses 0.13%), and it is no longer larger at the earlier time, where it loses 0.7%. H2 loses 0.57% and saves 0.13% (with the joined codas cut apart too it loses 0.57% and 0.03%). The largest Pearson correlation is no longer that of 097a, which falls from .829 to −.005 (+.063), but that of 090b (.817, and .834). All forecasts fail as before.

*Added 30 December 2026 by @egbred, audits by @sergey-nechaev ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765), [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)):* two more repairs, each alone and on the published rows of S19A. With the [drifting posture put right](../../experiments/posture-audit/README.md) H1 loses 0.78% in development and 1.27% later, and H3 saves 0.85% and 0.40%, so H3 misses the 2% on both sides. With the [wrong compasses repaired](../../experiments/compass-audit/README.md) H1 saves 1.12% and loses 0.36%, H3 saves 1.45% and loses 6.30%. All three stay failed.

## Design

An unfamiliar opening could make the next click harder to anticipate. A potential listener might break its ongoing turn, move later or briefly turn away and back. The [original width analysis](https://github.com/DenisSergeevitch/whales2human/pull/743) motivated this cue. Its authors have since withdrawn the transfer result and left the local result open. This is a new local estimator. We cannot measure what the wearer expected.

Require three positive gaps spanning at most 1.5 s. At click four compare their natural logarithms to opening triples on the development dates using Euclidean distance. The library contains nonwearer rows with a positive fourth gap. It has 22, 37, 109, 224 and 252 rows in date order, independent of sensor filtering. Always remove both the held date and the query date, including when constructing training rows. Break exact ties by development tag order then time and CSV line.

Take the 24 nearest and use the difference of the 90th and 10th percentiles of their log fourth gaps (linear quantiles). History already knows the three log gaps, distance to neighbour 24, the median log fourth gap and a width using log total opening span alone for matching. This controls both simple tempo and acoustic rarity. **We never require click five in the target row.** On the 486 / 185 rows that do continue, Pearson correlation of width with absolute log error about the neighbour median ranges from +0.052 to +0.771 and +0.195 to +0.829 across dates. The positive signs alone cannot show reliable tracking on each date.

**Post hoc review check, 22 December 2026.** Following Denis Sergeevitch's review, we recomputed the association on continuing rows. Each tag identifies one date. Spearman uses average ranks for ties. The last column deletes one scored row at a time and keeps all forecasts fixed.

| Set | Tag | Rows | Pearson r | Spearman | Minimum r after one deletion |
| --- | --- | ---: | ---: | ---: | ---: |
| Development | 114b | 22 | .068 | .154 | −.024 |
| Development | 119b | 32 | .771 | .410 | .720 |
| Development | 078a | 83 | .052 | .042 | −.006 |
| Development | 085a | 164 | .249 | .193 | .227 |
| Development | 090b | 185 | .628 | .387 | .610 |
| Later | 091a | 46 | .252 | .039 | .165 |
| Later | 097a | 25 | .829 | .030 | −.190 |
| Later | 100b | 84 | .388 | .287 | .361 |
| Later | 133a | 12 | .195 | .032 | .024 |
| Later | 134a | 18 | .554 | .404 | .496 |

The equal-date means were .399 for Pearson and .198 for Spearman. A single deletion can reverse the sign on 114b, 078a or 097a. The largest Pearson correlation, .829 on 097a, falls to −.190 after one deletion. Rank correlations on 091a, 097a and 133a are all below .04. These descriptive checks leave calibration and transfer to another collection unresolved.

Use normalized mean forward directions from pitch and heading in trailing half-second windows. Measure three outcomes over six seconds.

- **H1.** Continue the last two-second great-circle step through three equal steps. Predict larger angular miss from the measured direction at second six, in degrees.
- **H2.** Predict a larger late share of acceleration changes. Sum the norms of consecutive tag-frame A differences and take the fraction whose second sample is in the final three seconds. Zero total gives one half.
- **H3.** Predict a larger fraction of the maximum angular departure recovered by second six. Measure departure from the initial direction once per second. Divide the drop from peak to final angle by the peak, assigning zero if the peak is zero.

A continuous turn can give a small projection error and no recovery. A turn away and back can give substantial recovery. A change in A can also reflect gravity and tag motion. Movement history includes one- and two-second direction changes, six-second angular path and summed A step lengths.

## Split and uncertainty

Score each of five development dates using the other four for training. Fit on all five to score the five already used later dates. Average losses within dates, then across dates equally. Omission ranges drop one scored date at a time without refitting. They measure sensitivity to dates, not sampling confidence. Use one recorder per date. Segments can share encounters and animals recur across dates.

## Three forecasts on the same windows

The history model knows all three scores on the preceding six seconds, movement history described above, current depth and pitch and their four-second changes, and wearer and nonwearer start counts in the 12 s before onset. Fit ridge regression on training-standardized features (penalty 10, free intercept, equal row weights). Compare history to adding the cue. Retain negative slopes. Clip fractions to 0–1 and angular errors to 0–180°. Prior repeats the preceding score. Rotated replaces the cue with the previous eligible one cyclically within date, in both training and scoring.

Require 50 cases across four dates per set and varying cues, met here. Each H needed positive cue slopes throughout, at least 2% lower mean squared error than history, wins on most dates, lower error than prior and rotated comparisons and greater relative savings than with earlier movement, in both sets.

| Set | H | Prior | History | Cue | Rotated | Saving | Omission range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development | H1 | 361.761911 | 66.198724 | 65.793831 | 66.672706 | +0.612% | -0.82 / +1.28% |
| Development | H2 | 0.032014 | 0.017361 | 0.017421 | 0.017630 | -0.342% | -0.46 / -0.17% |
| Development | H3 | 0.102606 | 0.102337 | 0.100267 | 0.104065 | +2.023% | +0.85 / +3.82% |
| Later | H1 | 191.538183 | 38.476509 | 38.424229 | 38.797561 | +0.136% | +0.07 / +0.17% |
| Later | H2 | 0.024539 | 0.014299 | 0.014482 | 0.014569 | -1.282% | -2.05 / -0.16% |
| Later | H3 | 0.134053 | 0.062848 | 0.066120 | 0.062718 | -5.205% | -8.76 / -2.31% |

Savings are percent reductions in loss relative to history. The next table gives date savings and cue slopes per training standard deviation. Negative savings mean greater error.

| Date and tag | N | H1 | H2 | H3 | Slopes in order |
| --- | --- | --- | --- | --- | --- |
| 2014-04-24 · 114b | 22 | -1.091% | -0.426% | +6.523% | +0.1594 / +0.0032 / -0.0408 |
| 2014-04-29 · 119b | 32 | -0.006% | -1.792% | +3.587% | -0.3559 / +0.0080 / -0.0333 |
| 2015-03-19 · 078a | 83 | -1.061% | -0.130% | +0.948% | +0.9381 / +0.0041 / -0.0652 |
| 2015-03-26 · 085a | 168 | +9.231% | -0.121% | +2.886% | +1.0456 / -0.0002 / -0.0286 |
| 2015-03-31 · 090b | 186 | -0.954% | +0.021% | -5.602% | +1.0610 / -0.0013 / +0.0500 |
| 2015-04-01 · 091a | 47 | +0.096% | -0.058% | -10.236% | -0.0348 / +0.0053 / -0.0531 |
| 2015-04-07 · 097a | 25 | +0.480% | -6.783% | -14.298% | -0.0348 / +0.0053 / -0.0531 |
| 2015-04-10 · 100b | 84 | +0.140% | -0.905% | -10.344% | -0.0348 / +0.0053 / -0.0531 |
| 2016-05-12 · 133a | 12 | -0.050% | -1.423% | +4.283% | -0.0348 / +0.0053 / -0.0531 |
| 2016-05-13 · 134a | 19 | +0.049% | +3.199% | +6.724% | -0.0348 / +0.0053 / -0.0531 |

## Could the movement have begun earlier?

| Set | Check | N | H1 | H2 | H3 |
| --- | --- | --- | --- | --- | --- |
| Development | Motion 24 s earlier | 491 | +3.074% | +0.046% | -1.776% |
| Development | No competing click | 320 | +3.653% | -0.633% | +0.666% |
| Development | Disjoint outcomes | 293 | -2.174% | -0.456% | +1.469% |
| Later | Motion 24 s earlier | 186 | +0.972% | +1.830% | +0.293% |
| Later | No competing click | 152 | +0.392% | -3.073% | -0.981% |
| Later | Disjoint outcomes | 118 | -0.134% | +1.460% | -7.212% |

Refit on windows ending at decisions shifted 24 s earlier with acoustic history fixed, on a stricter click screen and on greedily separated six-second outcomes. Histories can still overlap. The earlier-motion row uses the same six-second horizon from its shifted decision.

**H1 failed.** The cue reduced overall error slightly but only helped one development date. Moving motion earlier helped more in both sets. On line 2452 the miss was 17.38° and the added width raised a 27.20° estimate to 30.54°.

**H2 failed.** Squared error rose in both sets. On line 2860 the recorded late share was 0.564. Adding width took an underestimate from 0.358 to 0.337.

**H3 failed.** The 2.02% early saving hides the opposite slope in four development fits. Later the slope was also negative and loss rose on three dates. On line 2286 the tag showed no recovery and the estimate rose from 0.397 to 0.560. On line 2665 the estimate moved closer to 0.945, from 0.190 to 0.237.

## Coverage and limits

The 1,048 / 430 rows contain 6,014 / 2,547 marked clicks. Exclude 391 / 174 wearer rows, then 5 / 0 unusable prefixes and 161 / 69 competing starts. This leaves 491 / 187 trials in 53 / 31 segments. The earlier-motion comparison lacks one later window. The cue won on 235 / 111, 232 / 86 and 251 / 65 individual trials for H1–H3 respectively. Exclude another start from 0.1 s before opening through decision. The stricter screen excludes any other row’s marked click there, reconstructed using up to 40 available gaps.

Use [S19A, Assayag et al. and DSWP](../../SOURCES.md#s19a-retagged-deployment) and [S06, Jacobs et al.](../../SOURCES.md#s06-depth-and-posture). Focal matches role 1. Screen disputed wearer credits as in [T-207](../../experiments/translator/README.md#selection-and-motion-labels), including the five further pairs. Exclude them from assigned history. Nonwearer marks indicate a possible source and the tag wearer a potential recipient. Roles are local. Neither direct sound paths nor echoes were resolved. The recorder does not establish hearing, a response or a specific caller. Tag movement may reflect gravity and sensor mechanics.

OpenAI Codex designed and ran the comparison twice with identical output. Independent decimal timing, sine interpolation on the sphere and an SVD ridge fit reproduced all 678 case rows within 1e−8. A separate computation checks the same data. Test continuation uncertainty on independently timed paired recordings.
