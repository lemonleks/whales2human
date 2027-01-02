# T-553 · Pursuit timing and the following shallow spell

2026-12-31 · @SeiOkami with OpenAI Codex · [#5398](https://github.com/DenisSergeevitch/whales2human/pull/5398) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/868ff3e2d63609adb8fece67250a0b3314ca353e/experiments/recheck-s2648r-pursuit-timing-next-shallow-occupancy/plan.md)

**The fixed forecast failed.** Across **69 complete returns on 12 tags in 10 reused encounter groups**, adding the timing of the wearer's marked buzzes raised mean absolute error from **1.411 to 1.513 shallow minutes**. The training-group median scored **2.046**. The gain was **−0.102 min** against the planned **+0.25 min**, with a descriptive fixed-fit group bootstrap interval of **−0.220 to +0.003 min**. The estimated direction was positive in all 10 folds. Positive fitted slopes did not translate to better forecasts.

At the end of the first shallow minute after a complete dive reaching at least 100 m, both forecasts used the wearer's dive duration, depths, ascent, earlier shallow activity and aggregate acoustic effort. The expanded forecast added the mean normalized position of at least two buzz starts within the completed deep span. The outcome counted mean-depth minutes at most 10 m over the next 12, allowing exits and reentries. Each encounter group was held out of its own fit.

| Held-out group, first UTC date | Issued / complete | Rival MAE | Expanded MAE | Gain |
| --- | ---: | ---: | ---: | ---: |
| 2009-05-22 | 3 / 3 | 1.022 | 1.483 | −0.461 |
| 2009-06-09 | 2 / 2 | 0.647 | 0.833 | −0.186 |
| 2010-05-27 | 12 / 12 | 2.554 | 2.546 | +0.008 |
| 2010-05-29 | 29 / 27 | 1.339 | 1.495 | −0.157 |
| 2016-05-05 | 2 / 2 | 2.354 | 2.266 | +0.088 |
| 2016-05-10 | 4 / 4 | 1.473 | 1.365 | +0.107 |
| 2016-05-13 | 4 / 4 | 0.272 | 0.633 | −0.361 |
| 2017-07-03 | 3 / 3 | 0.853 | 0.881 | −0.028 |
| 2019-09-01 | 2 / 2 | 1.394 | 1.455 | −0.061 |
| 2019-09-16 | 10 / 10 | 2.198 | 2.168 | +0.030 |
| **Equal-group mean** | **71 / 69** | **1.411** | **1.513** | **−0.102** |

The gain was positive on 4 of 10 groups and 27 of 69 complete returns. For example, on a May 2009 return the wearer spent five shallow minutes. The rival predicted 6.56 and the expanded forecast 7.44. The model altered all 71 forecasts. Across the complete cases, 10 totals were below six minutes, 17 equaled six and 42 were above six. The descriptive fixed-fit group bootstrap intervals were 0.972–1.865 min for the rival, 1.143–1.903 for the expanded forecast and 1.496–2.557 for the training median.

Of 233 candidate arrivals, 23 failed run continuity, 29 failed dive length or depth, 2 lacked pre-dive depth history and 108 failed the acoustic screen. The 71 issued cases used 704 distinct buzz starts, each used once as a feature input. Two gaps censored follow-up in the largest group, leaving possible totals of 11–12 and 5–12 minutes. Allowing both full ranges in predictions fitted on complete labels gave a gain between −0.100758 and −0.099919 min over all 71 issued cases. These bounds do not account for how complete-case training selected labels.

Full refits omitting one group gave gains from −0.136 to −0.005 min. Omitting the largest group, with 27 complete returns, gave −0.136 min. Holding out years gave −0.119 min. Requiring agreement between audit starts and the count in every deep minute gave −0.025 min on 51 complete returns. The bootstrap holds model fits fixed and resamples groups. It does not test independence across groups or generalization to new animals.

## Scope and replay

[#4847](https://github.com/DenisSergeevitch/whales2human/pull/4847) tested a different adjustment, whole-dive buzz amount for first shallow departure. [#4434](https://github.com/DenisSergeevitch/whales2human/pull/4434) tested the shape within a single buzz for immediate movement on other tags. This comparison concerns the placement of multiple marked pursuits across the deep span. The pressure summary measures shallow occupancy. The marks indicate attempts. The archive does not measure respirations, recover an individual's identity across deployments or show a listener response. The failure retires this predictive rule on reused data. Other effects remain open. A next test would use new deployments with independently annotated calls and continuous pressure and breathing observations.

The [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) adaptation is CC BY 4.0. Credit Alec Burslem, Patrick Miller and Saana Isojunno, the Norwegian field and acoustic audit teams, and the credited [#3107](../../experiments/dc-blackfish-audit/extract/README.md) and [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847) exports. Both replays read and hash-check the three pinned Git blobs. Python 3.11+ and Git suffice, with no network or input downloads.

From the repository root run:

~~~sh
python -I -B experiments/recheck-s2648r-pursuit-timing-next-shallow-occupancy/score.py
python -I -B experiments/recheck-s2648r-pursuit-timing-next-shallow-occupancy/check.py
~~~

The [scorer](../../experiments/recheck-s2648r-pursuit-timing-next-shallow-occupancy/score.py) and [checker](../../experiments/recheck-s2648r-pursuit-timing-next-shallow-occupancy/check.py) were committed before scoring ([commit](https://github.com/SeiOkami/whales2human/commit/88c02447690b793657cf7365a0a603916013632c)). The checker shares the binary input reader, reconstructs eligibility and allocation by contiguous runs and endpoint sweeps, and refits using Cholesky factors with an explicit intercept. It matched all 233 candidate decisions, 71 issued forecasts and aggregate error contrasts. The optional scorer argument `--details` writes case-level evidence to a user-specified path outside the tree.
