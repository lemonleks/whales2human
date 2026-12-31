# Whose minute predicts the other whale’s next buzz?

**T-5276** · 31 December 2026 · @astandrik with OpenAI Codex · [#5276](https://github.com/DenisSergeevitch/whales2human/pull/5276)

[Listener guide](../current/listener-summary.md) · [Parent result](../current/repeat-search-history.md) · [Plan and chronology](../../experiments/buzz-window/plan.md) · [Detailed results](../../experiments/buzz-window/RESULTS.md) · [Reproduce](../../experiments/buzz-window/README.md#reproduction)

**A repeated buzz on A helped predict a new buzz on B when A's tag defined the minute. That advantage failed when the minute always ended 30 seconds before B's forecast.** We reproduced a 1.859% saving in log loss on four Norwegian encounters in 2019. With the same recorded event times and a common cutoff, the update increased loss by 0.826%. Even changing just the repeat flag on the original 392 forecasts reversed the sign.

The failed prediction here is that the gain travels across timing conventions. The [original 2019 comparison](../current/repeat-search-history.md) stands. The observations cannot tell us whether B heard A or responded to it.

## How can the same start change the answer?

A buzz is a rapid series of echolocation clicks associated with prey pursuit. A marked start is a proxy for foraging activity. It leaves capture success and any intended recipient unknown ([Fais et al.](../../SOURCES.md#a-second-analysis-of-delaware-tags), [Isojunno and Miller](../../SOURCES.md#s101b-buzz-tables)). The letters A and B identify two tag deployments in an encounter. Each can play either role. The sound labels come from the archive's assignment to each wearer.

At time *t*, B is at least 20 m deep with no marked start in the preceding three minutes. A had a marked start in the two minutes before the minute of interest. **Does a repeat during that minute improve the forecast that B will start a buzz during the next 60 seconds?**

Consider the direction 259a → 259b. The latest full minute on 259a that respects a 30 s buffer ends **84 s** before B's forecast. A start 140.459 s before the forecast counts as a repeat in that minute. Under a common 30 s buffer the same start is in the history preceding the cue. Nothing about the event time has changed.

| Rule | A's cue minute in this direction | Time between its end and B's forecast across all directions |
|---|---|---|
| N, whole minutes on A as in [#5164](https://github.com/DenisSergeevitch/whales2human/pull/5164) | [*t* − 144 s, *t* − 84 s) | 35 to 85 s |
| R, count from B's forecast | [*t* − 90 s, *t* − 30 s) | 30 s |

Include the left endpoint and exclude the right. B's target stays [*t*, *t* + 60 s). A common age means the gap from the end of the sound window to the forecast. It has no identified relation to propagation time.

## What we held fixed

We used Wensveen et al.'s [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) and the sound audit of Burslem, Miller and Isojunno [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), with the [documented repairs](../../experiments/buzz-marks/README.md). The [encounter ledger](../../experiments/buzz-window/SOURCES.md#group-ledger) keeps both directions and all dates of one deployment together. For each test encounter we trained on the other three. We give the four test encounters equal weight.

Both rules use the same latest complete motion histories for a given decision, including A's actual motion lag. The context includes five minutes of depth and fluking, earlier buzz flags and B's regular search clicks before the cue. Under R we rebuild A's five buzz flags from timestamped starts, check coverage and recent activity again, and move B's pre-cue search interval with the cue. We refit both models. [The full protocol](../../experiments/buzz-window/plans/PLAN.md) defines the histories, masks, penalties and timing controls.

One logistic model estimates B's probability of a start from context. A second estimates the probability *q* of A repeating from the same information. If *x* is the observed repeat indicator, add **ln(1.5) × (*x* − *q*)** to B's predicted log odds. Thus an unexpected repeat raises the forecast more than one already likely from context. When no repeat is marked the rule lowers it. For 33 of 38 B starts following a repeat under N and 27 of 36 under R, B was already in a marked regular search interval at the cue's opening. These [counts](../../experiments/buzz-window/RESULTS.md#annotation-and-context-checks) are one reason to condition on earlier activity.

Report context loss *C* and updated loss *F* in nats per decision. Positive savings, 100 × (*C* − *F*) / *C*, favour the update. Each rule competes with its own context. Directly comparing the two context losses would mix different sets of eligible minutes and histories.

## Did different cases cause the reversal?

| 2019 test | Decisions | B starts | Context | Updated | Saving |
|---|---:|---:|---:|---:|---:|
| N | 392 | 60 | 0.349432 | 0.342935 | **+1.859%** |
| R | 397 | 57 | 0.368492 | 0.371536 | **−0.826%** |
| N, same training and test cases | 372 | 53 | 0.352552 | 0.344818 | +2.194% |
| R, same training and test cases | 372 | 53 | 0.356456 | 0.358626 | −0.609% |

**Selection alone is insufficient.** Twenty targets left and 25 entered. On 372 shared B decisions, 77 repeat flags changed. In a further diagnostic we kept all 392 original decisions, the original context probabilities and *q*. Reading only *x* from R changed 83 flags. The saving fell from +1.859% to **−0.238%**. This substitution isolates a source of sensitivity. The R forecast itself requires rebuilding the histories.

**Beating a rotation does not guarantee improvement over context.** Rotating repeats within runs while preserving eligibility gave +0.003069 nats for N versus the observed +0.006497. Under R even the observed −0.003044 beat the rotated −0.007630, but only two of four encounters beat rotations. R missed both the 1% saving and the requirement to beat rotations in at least three encounters. [All gates, exclusions and folds](../../experiments/buzz-window/RESULTS.md#four-test-encounters) are reported together.

**What counts against this negative result?** Brier error still fell by 0.000614 at 30 s. Removing encounter 259 from training and scoring gave +1.240% for R and +0.325% for N. On 241, the pair with the strongest proximity evidence, both rules lost. The central 95% ranges over 256 ordered resamples of the four held-out encounter gains were −0.001096 to +0.017519 nats for N and −0.016610 to +0.009355 for R. These describe the four scores with overlapping training sets. We cannot estimate a population effect reliably from them.

## Could another common age work?

This part was **exploratory**. We knew the 2019 result before refining the grid. The [dated decisions](../../experiments/buzz-window/plan.md#decisions-and-overlap) distinguish that search from the first comparison. The local investigation preceded the public PR. None of the encounters was reserved for confirmation.

We rebuilt the forecasts at every integer millisecond from 30.000 to 89.999 s. At the original weight, **590 of 60,000** settings met all the 2019 criteria, in two inclusive ranges, **80.459–80.728 s** and **80.859–81.178 s**. The count measures a region of the grid. It gives no probability of success.

At 80.458 and 80.459 s the same 394 targets qualify. The 259a start in the example above lands exactly on the inclusive left edge for target **44140** on 259b. One repeat flag switches from zero to one. The four-encounter saving jumps from **−0.232% to +1.105%** after refitting. This is a property of assigning a mark at a boundary. It gives no evidence for millisecond precision in the animal's behaviour.

Drop target 44140 from both fitting and evaluation. All 590 settings fall below 1%. Searching again then finds **5,710 other** settings reaching 1% on score alone. Dropping 44022 also breaks the original 590. Both influential targets were already known from [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063). Their influence here extends across all 590 apparently successful ages.

## Does a useful age travel between years?

We added an earlier trio in 2005 and two pairs in 2017 from Isojunno and the field teams' [S148M](../../SOURCES.md#s148m-norwegian-minute-records). We counted three encounters across those years. The earlier minute flags agreed with the event data in 4,424 of 4,424 usable baseline minutes. The releases reuse the recordings. The reverse direction is a diagnostic of transfer to a different cohort.

| Window | Train earlier, test 2019 | Train 2019, test earlier | Same 405 early decisions and A, trained on 2019 |
|---|---:|---:|---:|
| N | +3.087% | −0.116% | −0.726% |
| R | −0.033% | +0.474% | −0.304% |
| 80.488 s, selected on 2019 | +1.438% | −0.551% | −1.714% |

Across all 590 selected ages, the fixed update saved +1.393% to +1.448% when training on earlier encounters and testing on 2019. The reverse direction lost between 0.386% and 0.648%.

**Could we rescue the rule by changing its strength?** Allow the best nonnegative multiplier of *x* − *q*, even knowing the outcomes. On the grid, 1,080 ages can reach a 1% saving in the four-fold 2019 comparison on score alone. For all 1,080, the slope of the reverse gain at zero is negative. Gain is concave in the multiplier. Consequently **every positive multiplier loses on the earlier encounters at those ages**.

Across the entire grid, even the best reverse saving is 0.841321% at 61.900 s. A [numerical upper bound](../../experiments/buzz-window/MATH.md#extending-the-reverse-comparison-between-grid-points) allowing continuous ages in [30, 90) s and refitting stays below **0.880%**. It holds conditionally on these timestamps, masks, features, penalty and weighting. Its floating-point evaluation has no formal interval certificate. A different receiver, signed update, age range or context would be another hypothesis.

## Contribution and overlap

| Earlier work | What we reuse and what the new test adds |
|---|---|
| [#368](https://github.com/DenisSergeevitch/whales2human/pull/368) · @9yocat-rgb | Defined the repeat question, the 1.5 odds contrast and the earlier groups. Only one of four original test pairs gained. We examine the repaired rule in both directions across cohorts. |
| [#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375) · @Waland2 | Matched 257 repaired minutes to archived onsets and flagged two disputed zeros on a different tag. We use the within-minute times and check the original vectors independently of the repair list. |
| [#3383](https://github.com/DenisSergeevitch/whales2human/pull/3383) · @ormeilu | Moving marks with predictors fixed retained 91.5% of a previous gain. Here the starts stay fixed and the window, eligibility and fits can change. |
| [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847) · @codeproger | Supplied the archive reader and clock and track checks. We reuse them for separate uncertainty scenarios. The primary comparison changes no clock reading. |
| [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063) · @ivan-magda | Required rotations to respect eligibility, obtained +1.36% and identified the two sensitive cases. We refit without those targets and track the original successful ages. |
| [#5164](https://github.com/DenisSergeevitch/whales2human/pull/5164) · @SeiOkami | Added B's earlier search history, recovered +1.86% and tested clock shifts. We retain that comparator while rebuilding the sound windows relative to B. |

**Scientific contribution.** Relative to these studies, we separate the choice of window from uncertainty in the clocks, isolate the changed repeat flags on identical forecasts, and bound how far choosing a new age and positive weight could improve transfer. The [optimization and scoring methods](../../experiments/buzz-window/SOURCES.md#interpretation-and-methods) are established. Codex designed, implemented and checked the comparisons and drafted the report for @astandrik. The alternate decoder and least-squares fits are checks by the same analyst on the same archives.

**Practical use.** Before collecting or opening a test set, fix the receiver's forecast time, the end of the acoustic window, the coverage mask and the update weight. Save which decisions change and which marks cross an edge when a plausible clock offset is applied. Compare both clocks on the same targets and report both scores. A search over these records cannot supply a validated delay for the next deployment.

A biological test still needs new pairs with independent clocks, measured movement, proximity and evidence of sound arrival. Archive labels can miss starts. Baseline masks differ across releases and can include sonar exposure. Shared prey, individual search phase and differences in annotation remain viable explanations. No change to the listener evidence level follows from this audit.
