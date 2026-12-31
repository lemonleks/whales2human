# T-5285 · Does a partner's latest interval forecast the next click in an ongoing coda?

@SeiOkami with OpenAI Codex · [#5285](https://github.com/DenisSergeevitch/whales2human/pull/5285) · 2026-12-31 · Forecast retired on reused [S01](../../SOURCES.md#s01-dominica-dialogues).

When a second marked role entered an ongoing coda, the direction of its newest interval did not improve the forecast of the incumbent's next marked interval. On **111 opportunities from 10 dates**, equal-date absolute error increased from **82.825 to 83.742 ms**. The mean gain was **−0.917 ms** (date bootstrap 95% interval **−1.693 to −0.159 ms**). Without 2 March 2015, it increased from **85.169 to 85.954 ms** on 52 opportunities from nine dates. Both cohorts passed the frozen coverage floors.

**Only the preregistered forecast failed. This panel does not rule out substantial timing effects in codas that continue.** The bootstrap interval describes a difference in forecast error for the capped annotation endpoint. It does not bound a change in the next gap of a continuing coda.

## Opportunity and comparison

At the first qualifying click of an incumbent coda, the entrant had completed two intervals. Its latest click was inside the incumbent's preceding gap and at least 25 ms before the forecast cutoff on the tag clock. The baseline had the incumbent's two earlier gaps, the entrant's prior gap, coda ranks, elapsed timing, activity and magnitude of the entrant's interval change. The augmented model added the signed change. Both forecasts used the same annotation opportunities and left each date out in turn. The endpoint was time to the next mark in the same coda up to 0.60 s. In a bracketed complete row with no next mark inside the window the value was capped. A cap characterizes the annotations.

The [frozen plan](../../experiments/recheck-overlap-gap-innovation/plan.md) predates the [scorer commit](https://github.com/SeiOkami/whales2human/commit/2839bdecaf021591b45ac2bc6e42e6c7eb6def4a). The plan cites the entry/break comparison [#11](https://github.com/DenisSergeevitch/whales2human/pull/11), the across-turn duration test [#473](https://github.com/DenisSergeevitch/whales2human/pull/473) and the repeat-form question [#4967](https://github.com/DenisSergeevitch/whales2human/pull/4967). The result write-up also connects [#3848](predictive-text.md), which used the entrant's first interval at the incumbent's third click to forecast two click times. T-5285 uses a change between two newly completed entrant intervals and controls their change magnitude on fixed opportunities. The earlier study also found no useful gain.

## Results and checks

| Comparison | Cases / dates | Baseline error (ms) | With signed change (ms) | Gain (ms) |
| --- | --- | ---: | ---: | ---: |
| Main | 111 / 10 | 82.825 | 83.742 | −0.917 |
| Without 2 March 2015 | 52 / 9 | 85.169 | 85.954 | −0.785 |
| Marked continuations before horizon | 61 / 9 | 47.279 | 46.937 | +0.342 |
| Without near-coincident target marks | 107 / 10 | 90.347 | 91.131 | −0.784 |
| Without cross-tag linked rows | 102 / 8 | 112.162 | 113.704 | −1.543 |
| 50 ms minimum lead | 85 / 9 | 94.764 | 94.756 | +0.008 |
| 2 ms prefix ambiguity screen | 111 / 10 | 82.825 | 83.742 | −0.917 |

The augmented model's standardized signed slope was +1.786 ms in the main fit and −2.606 ms without 2 March. Gains were positive on two of ten dates. A date-wise reversal of predictor direction across the same opportunities gave 398 of 1,024 patterns at least as good as the observed gain. The reversals change a feature in the fitted model. They need not correspond to possible click histories. For instance, the preceding interval and the magnitude of the log change give two candidate new intervals. A recorded age bin can exclude one of them. As [@abarsegov pointed out](https://github.com/DenisSergeevitch/whales2human/pull/5285#issuecomment-8250699518), timing inputs can already constrain the sign. The fraction 398/1,024 is descriptive and gives no randomization probability for the animal. Of 128 candidate decisions, 15 ambiguous prefixes abstained and two issued cases lacked bracketing follow-up. The scored panel contained 61 marked continuations and 50 capped outcomes. Under the plan, nonpositive main and reduced gains retire this forecast.

## What the panel can detect

The 50 cases at the 0.60 s cap were all terminal in the source annotations. They carry no next-gap timing within the same marked coda. On 2 March 2015 there were 59 of the 111 scored cases. Six of the ten dates had at most three cases, and each date contributed equally to the score. The continuation-only fit gained 0.342 ms on 61 cases. Its result is descriptive and does not establish sensitivity to substantial changes in continuation timing. @Beefeater84 raised the power concern in review. To test the size of a continuation effect, predefine a separate continuation and timing analysis and demonstrate its sensitivity on new dates.

## Replay and limits

S01 annotations are by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and the Dominica Sperm Whale Project. Use the input checksums in the plan. From the repository root with the pinned CSV in the off-tree input directory:

```sh
python -I -B experiments/recheck-overlap-gap-innovation/score.py ../private/sperm-whale-dialogues.csv tools/coda-pairs.csv --audit ../private/cases.json
python -I -B experiments/recheck-overlap-gap-innovation/check.py ../private/sperm-whale-dialogues.csv tools/coda-pairs.csv --audit ../private/cases.json
```

A second implementation built clicks from independently parsed integer timestamps and refit the models from cases using direct weighted ridge fitting. All 128 decision keys and labels and all 111 predictions and weights agreed, with maximum numerical difference 1.1e−14. It also recovered the confidence interval and all six sensitivity comparisons. The off-tree audit retains every outcome, exclusion and error for recounting.

The same recordings underlie several public tables. The actual sources, amplitudes, auditory arrivals, unmarked clicks and earlier movement were unavailable for independent validation. New synchronized recordings with localized sources and direct-arrival bounds could test whether a partner's interval changes when the incumbent emits its next click.
