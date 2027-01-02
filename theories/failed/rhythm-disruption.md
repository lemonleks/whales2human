# T-874 · Does a break in the incoming rhythm raise the wearer's activity?

**Retire this specific forecast on these development dates.** An incoming opening may break the rhythmic pattern of the opening before it. Adding how much it did so did not improve prediction of the wearer's acceleration variability 1–11 s after click five. Added to the wearer's own history, posture, calling context and the previous opening's pattern, the cue **raised** the date-averaged squared error by 0.42% (G = −0.00137). The plan required a relative gain of at least 2%. A rotation that held the previous pattern fixed did as well or better in about two thirds of draws. A shared behavioral state remains possible.

2026-12-21 · exploratory · @felixjkee with Claude and OpenAI Codex · [T-874](https://github.com/DenisSergeevitch/whales2human/pull/874) · follows [T-835](https://github.com/DenisSergeevitch/whales2human/pull/835) · [T-18](acceleration.md) · [T01](../current/dive-intention.md) · [plan](../../experiments/rhythm-disruption-plan.md) · [replay](../../experiments/README.md#rhythm-disruption)

## Why this cue

[T-835](https://github.com/DenisSergeevitch/whales2human/pull/835) found that the binary tempo cue of #13 and #18 differed from the incoming opening just before it in only 9 of 207 and 10 of 249 forecasts. The scarcity of disagreements limited those tests' ability to distinguish information in the current call from a persistent acoustic state. This cue differs often. Code each opening's four gaps as three successive changes: shorter, stable (within ±10 ms) or longer. **Disruption** is the number of the three positions that differ from the previous incoming opening, from 0 to 3. Of 916 forecasts, 665 had disruption above zero. More than 40 had it on four of the seven dates, so the design could be scored.

## The test

The test reuses the [S01](../../SOURCES.md#s01-dominica-dialogues) development dates and the [S06](../../SOURCES.md#s06-depth-and-posture) tags of [#18](acceleration.md). Every non-wearer opening that passes the #18 acoustic screens can be a forecast. We selected the latest qualifying earlier opening in the same REC, with its fifth click strictly before and within 10 s of the current onset. Of 936 qualifying pairs, 20 lacked movement coverage, leaving 916 forecasts. The target is #18's: log variability of acceleration 1–11 s after click five. The baseline holds the #18 predictors, activity from 1 s before onset up to click five, the previous contour, both opening spans, the delay between the two calls and whether the local role changed. The ridge fits hold out whole dates, and 078a and 085a are held out together because they share a wearer.

| Date | Forecasts | Disruption 0 / 1 / 2 / 3 | G (baseline − cue MSE) |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 18 | 6 / 5 / 2 / 5 | +0.00114 |
| 2014-04-24 | 18 | 6 / 10 / 2 / 0 | +0.00010 |
| 2014-04-29 | 34 | 9 / 14 / 10 / 1 | −0.00011 |
| 2015-03-02 | 474 | 123 / 215 / 114 / 22 | −0.01048 |
| 2015-03-19 | 80 | 13 / 40 / 23 / 4 | −0.00001 |
| 2015-03-26 | 162 | 51 / 73 / 35 / 3 | −0.00018 |
| 2015-03-31 | 130 | 43 / 60 / 24 / 3 | −0.00002 |
| **Equal dates** | **916** | 251 / 417 / 210 / 38 | **−0.00137 (−0.42%)** |

The plan required all five checks. Two passed and three failed.

- Relative gain of at least 2%: **−0.42%**. Fails.
- Positive slope in at least 5 of 6 folds: **5 of 6**. Passes, but the slopes are small.
- Conditional rotation tail of at most 0.05: **0.641**. Fails. The second implementation gives 0.659.
- Gain positive without 2015-03-02: **+0.00302 (+1.19%)**. Passes.
- Pre-onset placebo below 2% and below the real gain: placebo −0.26% against real −0.42%. Fails, because the placebo is not below the real gain.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):* with the [drifting posture put right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides) the slope is positive in 4 of 6 folds instead of 5, so the second check fails too. The forecast fails as before: the cue raises the error by 0.55% instead of 0.42%, and the plan asks that it falls by 2%.

The gain was not positive, so under the frozen rule the prediction **failed**.

## What else the data show (not part of the verdict)

- **Sensitivities.** Taking the previous opening from the same local role gave a relative gain of −0.80% on 829 forecasts. Keeping only forecasts at least 11 s apart gave −0.52% on 329. Both lose.
- **Pre-onset placebo.** Adding disruption worsened prediction of activity 11–1 s before onset by 0.26%, compared with 0.42% afterward. Neither gain was positive. The placebo retains acoustic and context information from the real forecast, so it is a retrospective control.
- **One date decides the sign.** The model trained on the other six dates assigned disruption a coefficient of +0.05885 log-SD units per step. On held-out 2 March 2015, which supplies 474 of 916 forecasts, the cue model increased MSE by 0.01048. Omitting that date and refitting gave a relative gain of +1.19%, below the 2% threshold. Omitting any other single date leaves the sign negative. The omission was prespecified. Its apparent importance is a post-hoc interpretation.

## Checks

[rhythm_disruption_check.py](../../experiments/rhythm_disruption_check.py) was written by Codex from the plan alone, without reading [rhythm_disruption.py](../../experiments/rhythm_disruption.py). It reproduces every count, per-date error, gain, slope, sensitivity and placebo value. Only the rotation tails differ: 0.659 against 0.641, because the strata are traversed in a different order. Traversing the strata in sorted order in the main script also gives 0.659.

The frozen text described the #18 posture windows as the last 5 s before the call. The #18 code uses 10 s. An [erratum](../../experiments/rhythm-disruption-plan.md#erratum-before-scoring), committed 56 s after the plan and before we computed any target or model, adopted the #18 windows. Git records only the commit times, not when scoring began. Under the literal 5 s reading the relative gain is −0.44% with 5 of 6 positive slopes, and it still fails. A scouting reading that screens only the latest opening gives 850 forecasts and a relative gain of −0.73%, with 1 of 6 positive slopes. That also fails.

## Limits and next step

- The roles are local. The wearer's hearing is assumed, and the caller is not identified.
- These seven dates were already used by #18, so this is not an independent test.
- A three-step contour is a coarse description of rhythm. A different rhythm metric would need a new plan and untouched dates.
- Overlapping targets and shared training sets limit independence. The result cannot exclude nonlinear, caller-specific or differently timed responses, including movement already underway by click five. Echoes, clock alignment and direct sound paths remain unresolved.

A decisive test needs paired tags with verified callers, where both whales' movement is recorded, on new dates. It should freeze a rhythm-change cue and a placebo before scoring. The dependence on 2 March 2015 could be checked on another long, dense calling day from a new deployment.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
