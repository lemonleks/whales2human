# T-732 · Does wider within-click pulse variation predict an earlier one-metre depth projection miss?

**Pressure correction, 27 December 2026 · [#3815](https://github.com/DenisSergeevitch/whales2human/pull/3815).**
[@sergey-nechaev's T-2032](../../experiments/fault-audit/README.md#same-verdict-but-a-sentence-no-longer-holds) found that repairing
pressure changes the development result. We reproduce a **0.44%
reduction** across 501 starts, with gains on three of five dates.
The later reduction is 0.24% across 192 starts. Both are below
the required 2%. Four of five development slopes and the fit
used later are negative. [One fault on 119b](../../experiments/pressure-signs/README.md)
accounts for the reversal and affects [T-760](hydrotime.md) too.
The forecast stays retired. The following original results use
unrepaired pressure.

**Original run.** Pulse spread **raised error by 0.51% across 501 starts**. The 0.18% gain on 192 later starts came with a negative slope, opposite to the prediction. Retire this rule.

[Plan](../../experiments/depthreach-plan.md) · [Replay](../../experiments/README.md#depthreach) · [#732](https://github.com/DenisSergeevitch/whales2human/pull/732) · @weals-theater with OpenAI Codex · 2026-12-21

An exploratory test for [T01](../current/dive-intention.md), related to [#536](https://github.com/DenisSergeevitch/whales2human/pull/536), [#644](https://github.com/DenisSergeevitch/whales2human/pull/644) and [#701](https://github.com/DenisSergeevitch/whales2human/pull/701). These recordings have been studied repeatedly. We kept the original score and decision requirements. Extra descriptive checks after scoring do not change them.

## Which observation would help?

If changing geometry around a call disrupts movement, pulse estimates that vary within its opening might precede an earlier departure from a projected depth path. Variation can also reflect measurement noise or multiple sound paths. The quantity here is the spread of within-click intervals across three clicks, not the rhythm between clicks.

Require three positive pulse intervals and two positive click gaps spanning at most one second. At click three flag a range of at least 0.10 ms across IPI1 to IPI3. The baseline knows their median, the opening span and the second gap minus the first divided by their sum. Each estimate is treated as available with its annotated click, an unverified assumption for live use.

Extrapolate the wearer's net vertical speed over the last four seconds. At each of the next eight whole seconds compare depth with this line. Score 9 minus the first second with at least one metre of absolute error. Assign zero to no crossing. Larger scores mean earlier divergence. This is a capped score for first passage. It does not interpolate between future endpoints.

## What the comparison knows

At the third nonwearer click take each depth and pitch reading as the median in the preceding second, excluding its right endpoint. Compute the same outcome over the immediately preceding horizon as a persistence forecast. Include it in history along with depth and pitch now, their signed changes over one and four seconds, total absolute one-second changes over four seconds, and separate wearer and nonwearer start counts in the 12 s before onset. This tests whether the flag helps beyond movement already underway and recent activity. A post-onset change in behavior can still reflect a shared dive or social context.

Fit ridge regression with penalty 10 on slopes after training-only standardization, using equal training rows and a free intercept. Use the fitted sign even when negative. Hold out each of the first five dates in turn and train only on those five for all later predictions. The table gives squared errors averaged within each date, the slope per training standard deviation of the flag and the number of strictly smaller errors than history. Prior repeats the preceding value. Lower error wins.

| Date | Tag | Starts | Flagged | Slope | Prior | History | Added flag | Wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 22 | 1 | -0.015140 | 0.545455 | 0.394350 | 0.387958 | 17 |
| 2014-04-29 | 119b | 32 | 20 | -0.037253 | 3.343750 | 2.166228 | 2.178494 | 14 |
| 2015-03-19 | 078a | 85 | 27 | 0.000477 | 0.458824 | 0.450488 | 0.450584 | 46 |
| 2015-03-26 | 085a | 170 | 48 | -0.049331 | 0.194118 | 0.256030 | 0.264704 | 57 |
| 2015-03-31 | 090b | 192 | 49 | 0.031537 | 2.458333 | 1.504018 | 1.513860 | 99 |
| 2015-04-01 | 091a | 50 | 18 | -0.016957 | 2.360000 | 2.334211 | 2.341784 | 17 |
| 2015-04-07 | 097a | 25 | 5 | -0.016957 | 3.200000 | 1.201018 | 1.189322 | 21 |
| 2015-04-10 | 100b | 86 | 18 | -0.016957 | 1.406977 | 1.813859 | 1.810856 | 30 |
| 2016-05-12 | 133a | 12 | 3 | -0.016957 | 0.833333 | 1.485281 | 1.478833 | 8 |
| 2016-05-13 | 134a | 19 | 5 | -0.016957 | 1.210526 | 0.150673 | 0.151385 | 12 |

## Could the timing be incidental?

| Analysis | Starts | Prior | History | Flag | Previous flag | Next flag | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 501 | 1.400096 | 0.954223 | 0.959120 | 0.956284 | 0.954988 | -0.51% |
| Motion 24 s earlier | 501 | 1.886073 | 0.889909 | 0.896577 | 0.892399 | 0.892398 | -0.75% |
| Half-metre threshold | 501 | 5.230140 | 3.466355 | 3.487316 | 3.459387 | 3.473139 | -0.60% |
| Disjoint outcomes | 258 | 1.879833 | 1.290998 | 1.301385 | 1.284973 | 1.291324 | -0.80% |
| No competing click | 331 | 1.432320 | 0.959251 | 0.959620 | 0.970035 | 0.961781 | -0.04% |
| Later | 192 | 1.802167 | 1.397008 | 1.394436 | 1.399273 | 1.396898 | +0.18% |
| Motion 24 s earlier | 190 | 2.069411 | 1.407086 | 1.402835 | 1.405578 | 1.414922 | +0.30% |
| Half-metre threshold | 192 | 6.028843 | 3.923989 | 3.940500 | 3.905772 | 3.935309 | -0.42% |
| Disjoint outcomes | 111 | 1.916076 | 1.187687 | 1.204884 | 1.212975 | 1.189179 | -1.45% |
| No competing click | 157 | 2.054470 | 1.820701 | 1.820194 | 1.827467 | 1.819075 | +0.03% |

Each column of errors averages dates equally. A positive saving denotes the percent reduction from history to the flag model. Omitting one scored date at a time without refitting gave **-0.71% to -0.35%**, then **+0.02% to +0.44%**. These ranges describe sensitivity to the few dates, not independent-trial confidence intervals. The rotations substitute the previous or next eligible flag around each date in both training and evaluation. The next flag is a decoy using future information. Moving all sensor windows earlier keeps the acoustic features fixed and can change eligibility. Each sensitivity row refits both models. Greedy thinning separates outcome intervals in decision order. Histories and calls can still overlap.

We required at least 40 starts across four dates and ten per flag state in each set. Both sets met that minimum. The rule also required positive slopes throughout, at least 2% savings, wins on most dates, lower loss than the preceding value and both rotations, and more relative savings than 24 s earlier. The proposed direction and minimum gain both failed.

## What the averages hide

At least one miss occurred for 12/145 flagged vs 34/356 other starts, then 7/49 vs 28/143. The cue won 233 and 88 individual forecasts. On line 3605 depth missed the projection at second four (score 5) and a forecast of 1.642 fell to 1.537, worsening error. On line 3640 there was no miss and lowering the score from 0.671 to 0.532 helped.

Three of five development slopes and the full fit were negative. Shifting the motion earlier yielded more relative savings on later data. The linear scores went below zero 97 vs 98 times, then 74 vs 76 times. Neither exceeded eight. Replacing negative scores with zero as a post-score check gave −0.64% and +0.22% savings. Neither this bound nor the planned half-metre threshold supports the prediction.

## Coverage

Development and later files hold 1,048 / 430 rows and 6,014 / 2,547 marked clicks. Exclude 391 / 174 wearer rows, then 8 / 0 unsuitable prefixes, 0 / 0 missing pulse estimates among these prefixes and 148 / 64 competing starts. No further loss to sensor coverage on the primary comparison. The remaining 501 / 192 starts span 52 / 31 recorder segments. A competing start is another onset from 0.1 s before the first click through the decision, inclusive. The stricter check drops 170 / 35 more with any other row's reconstructible click there, using up to 40 listed gaps.

## Attribution and decision

Use [Assayag et al. and DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment) with [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture). Require agreement of Focal and the local wearer code 1. A nonwearer label makes the tag wearer a possible recipient. The [T-207 screen](../../experiments/translator/README.md#selection-and-motion-labels) and its five additional pairs identify disputed wearer credits. Omit them from activity counts and never treat them as known predecessors. Keep all starts as potential competitors. A role does not identify an individual. We cannot resolve direct paths, echoes, travel times, hearing or missing annotations. No time gap proves silence.

One view per date keeps duplicate tags out of the score. Recording segments need not be independent encounters. Individuals recur across dates. The later recordings are already used and cannot provide fresh replication. Pulse intervals are annotation proxies that may reflect geometry, echoes or measurement noise.

OpenAI Codex designed, implemented and replayed this analysis twice with identical output. A separate implementation read decimal times, found windows by integer clock search, recomputed both outcomes and fitted ridge by singular value decomposition. It reproduced the flag, prior, target and all four forecasts across 693 primary cases within 1e−8. This checks arithmetic on the same recordings. Verify pulse estimates on localized sources with independently timed movement.
