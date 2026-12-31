# T-728 · Does a switch from wearer to nonwearer predict more metres of travel against body tilt?

The role change reduced error by **0.25% on 563 starts and 1.31% on 208 later starts**, below the required 2% twice. Repeating the previous measurement beat both models in development. Retire this rule.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):* with the [drifting posture put right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides) the role change raises the error on the 563 starts by 0.05% and lowers it on the later ones by 1.64%. With one later date left out it now saves 0.52 to 1.99%, before −3.11 to +4.83%. Still below 2% twice, so the rule stays retired.

[Plan](../../experiments/depthcurve-plan.md) · [Replay](../../experiments/README.md#depthcurve) · [#728](https://github.com/DenisSergeevitch/whales2human/pull/728) · @weals-theater with OpenAI Codex · 2026-12-21

An exploratory test for [T01](../current/dive-intention.md), related to [#30](https://github.com/DenisSergeevitch/whales2human/pull/30), [#336](https://github.com/DenisSergeevitch/whales2human/pull/336), [#670](https://github.com/DenisSergeevitch/whales2human/pull/670) and [#693](https://github.com/DenisSergeevitch/whales2human/pull/693). These recordings have been studied repeatedly. We kept the original score and decision requirements. Extra descriptive checks after scoring do not change them.

## Which observation would help?

Suppose the wearer is descending. It may level its body and pitch up while depth still increases. If it reorients at a change of speaker, a switch might precede more travel in this configuration. A steady dive can also carry a tag through changing angles. Pitch can be miscalibrated. This test measures neither backward swimming nor a turn toward the source.

Use the last strictly earlier marked onset in the same REC, up to eight seconds ago. A wearer label sets the flag. Several nonwearer labels need not refer to one caller. The baseline knows seconds since that previous onset. For each of the next eight one-second steps, count absolute metres only when the end pitch (nose up positive) and depth increment (deeper positive) have the same nonzero sign. Sum the counted metres. A descending track can score even if it never reverses.

## What the comparison knows

At the first nonwearer click take each depth and pitch reading as the median in the preceding second, excluding its right endpoint. Compute the same outcome over the immediately preceding horizon as a persistence forecast. Include it in history along with depth and pitch now, their signed changes over one and four seconds, total absolute one-second changes over four seconds, and separate wearer and nonwearer start counts in the 12 s before onset. This tests whether the flag helps beyond movement already underway and recent activity. A post-onset change in behavior can still reflect a shared dive or social context.

Fit ridge regression with penalty 10 on slopes after training-only standardization, using equal training rows and a free intercept. Use the fitted sign even when negative. Hold out each of the first five dates in turn and train only on those five for all later predictions. The table gives squared errors averaged within each date, the slope per training standard deviation of the flag and the number of strictly smaller errors than history. Prior repeats the preceding value. Lower error wins.

| Date | Tag | Starts | Flagged | Slope | Prior | History | Added flag | Wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 21 | 14 | 0.048916 | 0.000000 | 0.259954 | 0.263153 | 12 |
| 2014-04-29 | 119b | 34 | 4 | 0.047356 | 0.027885 | 0.044366 | 0.044168 | 23 |
| 2015-03-19 | 078a | 99 | 42 | 0.035576 | 0.117231 | 0.172130 | 0.169284 | 50 |
| 2015-03-26 | 085a | 202 | 108 | 0.057920 | 0.089009 | 0.086817 | 0.088155 | 98 |
| 2015-03-31 | 090b | 207 | 12 | 0.029360 | 0.632322 | 0.449800 | 0.445751 | 124 |
| 2015-04-01 | 091a | 46 | 27 | 0.047580 | 0.044554 | 0.037677 | 0.034193 | 28 |
| 2015-04-07 | 097a | 27 | 12 | 0.047580 | 0.000000 | 0.006923 | 0.010303 | 6 |
| 2015-04-10 | 100b | 102 | 33 | 0.047580 | 0.021262 | 0.020829 | 0.020938 | 58 |
| 2016-05-12 | 133a | 13 | 6 | 0.047580 | 0.000000 | 0.002602 | 0.002033 | 8 |
| 2016-05-13 | 134a | 20 | 9 | 0.047580 | 0.055193 | 0.037396 | 0.036579 | 8 |

## Could the timing be incidental?

| Analysis | Starts | Prior | History | Flag | Previous flag | Next flag | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 563 | 0.173289 | 0.202614 | 0.202102 | 0.202140 | 0.201966 | +0.25% |
| Motion 24 s earlier | 563 | 0.446824 | 0.471596 | 0.472192 | 0.472699 | 0.473798 | -0.13% |
| Require both 10° and 5 cm | 563 | 0.051091 | 0.127567 | 0.127725 | 0.128376 | 0.127569 | -0.12% |
| Disjoint outcomes | 248 | 0.210073 | 0.218347 | 0.218010 | 0.219823 | 0.216004 | +0.15% |
| No competing click | 505 | 0.183848 | 0.200583 | 0.199951 | 0.200707 | 0.199992 | +0.32% |
| Later | 208 | 0.024202 | 0.021085 | 0.020809 | 0.021195 | 0.021857 | +1.31% |
| Motion 24 s earlier | 204 | 0.016905 | 0.136670 | 0.136147 | 0.136803 | 0.136513 | +0.38% |
| Require both 10° and 5 cm | 208 | 0.002850 | 0.005975 | 0.005993 | 0.006365 | 0.006014 | -0.30% |
| Disjoint outcomes | 104 | 0.014476 | 0.017485 | 0.017239 | 0.017502 | 0.018721 | +1.40% |
| No competing click | 189 | 0.024892 | 0.022118 | 0.022097 | 0.022049 | 0.022390 | +0.10% |

Each column of errors averages dates equally. A positive saving denotes the percent reduction from history to the flag model. Omitting one scored date at a time without refitting gave **-0.27% to +0.76%**, then **-3.11% to +4.83%**. These ranges describe sensitivity to the few dates, not independent-trial confidence intervals. The rotations substitute the previous or next eligible flag around each date in both training and evaluation. The next flag is a decoy using future information. Moving all sensor windows earlier keeps the acoustic features fixed and can change eligibility. Each sensitivity row refits both models. Greedy thinning separates outcome intervals in decision order. Histories and calls can still overlap.

We required at least 40 starts across four dates and ten per flag state in each set. Both sets met that minimum. The rule also required positive slopes throughout, at least 2% savings, wins on most dates, lower loss than the preceding value and both rotations, and more relative savings than 24 s earlier. The gain fell short in both sets.

## What the averages hide

The wearer flag occurred on 180 of 563 and 87 of 208 starts. Pooled flagged vs unflagged travel averaged 0.229 vs 0.285 m, then 0.118 vs 0.069 m. The cue won on 307 and 108 individual forecasts. Line 1833 of S19A illustrates a gain. With zero previous mismatch, the update from 0.094 to 0.165 m came closer to 0.394 m. On the same date, line 1792 changed from 0.190 to 0.312 m against just 0.102 m.

On three dates persistence has zero loss. The other models extrapolate poorly when the target is often exactly zero. There were 54 vs 55 negative forecasts, then 80 vs 83. As a post-score diagnostic, replace negatives by zero in both forecast columns and repeat the same averaging. Savings rise to 0.66% and 3.65%. The first still misses the target. In the planned larger-angle and larger-step comparison both savings reverse. This weakens a physical interpretation of the small gains.

## Coverage

Development and later files hold 1,048 / 430 rows and 6,014 / 2,547 marked clicks. Exclude 391 / 174 wearer rows, then 38 / 22 without a prior start in the segment, 28 / 9 tied or too late, 4 / 0 disputed predecessors and 24 / 17 with a competing start. No further loss to sensor coverage on the primary comparison. The remaining 563 / 208 starts span 51 / 27 recorder segments. A competing start is another onset from 0.1 s before the first click through the decision, inclusive. The stricter check drops 58 / 19 more with any other row's reconstructible click there, using up to 40 listed gaps.

## Attribution and decision

Use [Assayag et al. and DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment) with [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture). Require agreement of Focal and the local wearer code 1. A nonwearer label makes the tag wearer a possible recipient. The [T-207 screen](../../experiments/translator/README.md#selection-and-motion-labels) and its five additional pairs identify disputed wearer credits. Omit them from activity counts and never treat them as known predecessors. Keep all starts as potential competitors. A role does not identify an individual. We cannot resolve direct paths, echoes, travel times, hearing or missing annotations. No time gap proves silence.

One view per date keeps duplicate tags out of the score. Recording segments need not be independent encounters. Individuals recur across dates. The later recordings are already used and cannot provide fresh replication. Coasting, sensor alignment and shared activity can all separate tilt from vertical motion.

OpenAI Codex designed, implemented and replayed this analysis twice with identical output. A separate implementation read decimal times, found windows by integer clock search, recomputed both outcomes and fitted ridge by singular value decomposition. It reproduced the flag, prior, target and all four forecasts across 771 primary cases within 1e−8. This checks arithmetic on the same recordings. Use independently measured travel and body angle on new paired tags.
