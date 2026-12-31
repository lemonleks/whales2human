# Can a better depth forecast tell two whales apart?

30 December 2026 · @astandrik with OpenAI Codex · Exploratory reanalysis

This is the first **public** plan for a completed local series. The earlier decisions are preserved below, including those made after seeing results. The Blake recordings and prior findings were already known. No new encounter was reserved. The local revision labels are for chronology, not a claim of public preregistration.

## The prediction

If another whale's hunting clicks reveal more than a common feeding layer, the information should help forecast the **difference** in depth between two simultaneous tracks. A shared layer or a common error in acoustic localization can improve the group mean even if that prediction fails.

Start with the [T-4784 protocol](https://github.com/levdikpavel/whales2human/blob/6468bf07eba296db350a249f513fa11a2e53c4f0/experiments/depth-from-clicks/plan.md) and [14 minute tables](inputs.sha256) from [T-2986](../../tools/whale-minutes.md), derived from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Train through 2018, evaluate 2019–20. At the end of a minute use the two preceding minutes including the one just ended. Forecast the following minute's echo-derived depth. A source is a local click track at least 15° from a target. Its identity and whether any animal received a signal are unresolved. File quality, day labels and track membership can use later sound.

First test a second lander as a check on the measurement. Then decompose the score by recording and minute. For the paired prediction exclude **both** targets from both source sets. Abstain if either has no remaining source. Compare against the same target histories, including two previous depths per target when available. Keep the outcome pairing, model, issued rows and file weights explicit. See the dated decisions for the precise cutoffs, controls, regularization and eligibility rules.

## What could this study detect?

The practical criterion inherited from [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784) is a reduction of at least 5% in squared error, applied here to a different target. For the pair model require a positive lower block endpoint, at least six blocks and a gain after each block deletion. For the missing-label audit, give the fixed predictor its most favourable completion and separately its choice of which missing depths to recover. An upper bound below 5% retires this rule on the specified panel. It leaves different predictors and new encounters open. With fewer than six independent blocks even perfect sign agreement cannot pass a two-sided .05 sign test. We do not estimate the prevalence of an absent biological response.

## When decisions were made

The [nine local snapshots](plans/history.tsv) have times, byte counts and SHA-256. For the two shorter versions of the cumulative notes take the prefix of the indicated length. All times below are UTC on 30 December.

| Time | Decision | What was known |
|---|---|---|
| 05:48 | [First plan](plans/PLAN.md) and [timing conventions](plans/DECISIONS.md) | Published scores, prior work, recording schedules, no new linked outcomes |
| 05:50 | [Identity stress and mirrored controls](plans/DECISIONS.md) | Coverage of the pre-issue links |
| 05:54 | [Same-minute assignment and group error](plans/IDENTITY-PLAN.md) | Linked outcomes and initial fixed-denominator stress |
| 05:56 | [Zero within-loss cases](plans/DECISIONS.md) | Strict numerical check had stopped on an uninformative block |
| 05:58 | [Signed pair fits, nondecreasing adjustments and measurement error](plans/CHALLENGE.md) | Decomposition and frozen pair scores |
| 06:02 | [Shared labels and common counts](plans/COMPLETION-PLAN.md) | Initial fits and [the single-target bounds](https://github.com/abarsegov/whales2human/blob/d703c9cc94b7c0fdfc49eab3227d24273fb88cfc/experiments/depth-step/completion.md) |
| 06:03 | [Selective recovery](plans/SELECTIVE-PLAN.md) | Full-recovery bounds and missing counts |
| 06:24 | [Clock and release checks](plans/CLOCK-CHECK.md) | All headline scores |

## Checks after posting

30 December 2026, 07:31 UTC. [@cheack’s independent check](https://github.com/DenisSergeevitch/whales2human/pull/5100#issuecomment-8213630099) supplied the results for excluding all graded targets. This is a retrospective sensitivity analysis. We knew those numbers before our calculation. We will also exclude every issued target before consulting the next depths.

Keep the original H and P coefficients, feature counts and issue-date blocks. Change only the depth mean A in P. Within each recorder/file/minute remove either (i) every target with a measured next depth or (ii) every issued target, including those ungraded. Do this once, before requiring a remaining source. Keep occasions with at least two scorable survivors. Compare original P with the modified P on the same survivors against H. Recompute the file weights and centre on those survivors. Report total savings, relative change of within error, paired difference and 95% block intervals using the original seed. Count occasions where the remaining means differ. Split off the direct contribution of variation in the remaining A from the change in the other fitted terms. Report both arms even if a sign changes. The first mask uses future availability. The second uses the issuance list in retrospective tables.

This entry records the local plan after review. It was added to the public branch with the results. [Implementation](source_control.py) · [Results](results.md#excluding-targets-from-the-source-means).

## Relationship to other tests

[#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) forecasts against a local baseline. [#4486](https://github.com/DenisSergeevitch/whales2human/pull/4486) compares an earlier whale. [#5065](https://github.com/DenisSergeevitch/whales2human/pull/5065) changes time order within track pairs. We hold the minute fixed and vary the correspondence of the **targets**. For the two-recorder comparison we use the timing evidence of [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) with the public [individual clicks](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) from @lemonleks. The second outcome window is displaced in time and uses the same encounters.
