# T-1997 · Does local tempo innovation add to a stopping hazard?

@SeiOkami with Codex · [PR #1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) · 23 December 2026 · exploratory reanalysis of reused annotations

[Frozen plan](../../experiments/tempo-innovation-plan.md) · [Scorer](../../experiments/tempo_innovation.py) · [Independent check](../../experiments/tempo_innovation_check.py) · [case audit](../../experiments/tempo-innovation-cases.csv)

**The planned test is inconclusive.** Adding continuous local tempo innovation to a model that already sees click position, prior pace, elapsed time and the current gap reduced date-equal log loss by `0.00808 bits/coda` on S01-to-S02 and `0.00251` on S02 leave-one-year-out. Both gains miss the frozen `0.01 bits/coda` floor, and both 95% year-block bootstrap intervals include zero (`−0.00001 to 0.01475`; `−0.00038 to 0.00399`). The local-innovation cue did not meet the evidence rule. This is not evidence that counting alone explains W01.

The selector retained 115 S01 codas on five dates and 354 S02 codas on 56 dates, giving 1,119 click opportunities in S02. Every opportunity from click nine through the annotated end was scored, including those after a W01 alarm. The first W01 crossings in S02 left `0/1/2/3+` further clicks in `195/66/7/17` codas; 69 codas had no crossing. Under the candidate model's fixed `p ≥ 0.5` rule, transfer predicted positive on 898 of 1,119 opportunities, with **263 false positives and 87 missed positives**. The year-held-out model predicted positive on all 1,119 opportunities, giving **397 false positives and no missed positives**. The loss averages weight recording dates equally. See the linked audit for each coda's losses and error counts.

After omitting any one S02 date, the gain stayed positive: `0.00709–0.00871` in transfer and `0.00229–0.00273` in leave-one-year-out. Omitting any year also left a positive pooled date-equal gain (`0.00757–0.00915`; `0.00219–0.00290`), but several individual years had negative gains in both splits. The prespecified bootstrap intervals and minimum effect still rule out a pass.

## Calibration and the fixed penalty

Calibration uses the same weights as the loss comparison, with equal recording dates, equal codas within dates and equal opportunities within codas. The observed weighted event rate was **0.84057** in both splits. The raw event count was 722 of 1,119 opportunities. The replay prints ten fixed reliability bins of width 0.1, including counts, weight, mean probability and observed rate for each occupied bin.

| Split | Model | Mean predicted probability | Brier loss | Probability range |
| --- | --- | ---: | ---: | ---: |
| S01 to S02 | H | 0.67348 | 0.15031 | 0.187–0.966 |
| S01 to S02 | H+I | 0.67547 | 0.14784 | 0.188–0.919 |
| S02 leave-one-year-out | H | 0.84200 | 0.12971 | 0.709–0.949 |
| S02 leave-one-year-out | H+I | 0.84200 | 0.12923 | 0.742–0.938 |

The transfer models underestimate the weighted event rate. In the year-held-out comparison, average probabilities are close to the weighted event rate, but both models put every opportunity above the decision threshold. The half-squared penalty on standardized slopes is large relative to the weighted **mean** log loss. A coefficient of magnitude 1 costs 0.5 in the objective, and the unpenalized intercept can absorb the high event prevalence. Strong shrinkage toward the intercept is consistent with the narrow year-held-out probability ranges. The frozen comparison uses a single penalty, so it cannot isolate what a different penalty would do.

**Comparator and limits.** [T-1177](w01-count-clock.md) tested the 100 ms flag against a continuous current-gap model; this test adds a nonlinear local innovation term. [#223](advance-warning.md) tested advance warning, and [#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941) tested whether a missed click explains W01's Pacific advantage; both ask different questions. The outcomes are human annotations rather than independently verified acoustic stops. S01 and S02 are previously examined and spent; dates and years are grouping proxies, not independent whale identities. A continuous, blind boundary audit on new encounters remains necessary to distinguish tempo change from annotation practice.

The first implementation run exposed a missing click-10 indicator and a mismatch between natural-log likelihood scaling and the frozen bit-scale penalty. Those preliminary numbers were discarded. The invariant check and independent gain check passed. [Review](https://github.com/DenisSergeevitch/whales2human/pull/1997#pullrequestreview-6488411762) found that the CSV exporter paired predictions from different training splits. The fit and printed date-level scores already used the intended pairs. The regenerated CSV pairs H and H+I within each split. The SciPy checker now reconstructs all 708 exported rows, verifies case counts and threshold errors, and checks per-coda and per-date losses against the table. The decisive gains still agree within `0.00000003 bits/coda`. Reproduction commands and pinned source versions are in the [experiment index](../../experiments/README.md#t-1997-local-tempo-innovation).
