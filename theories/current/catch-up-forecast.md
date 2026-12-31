# T-949 · Does the catch-up shape forecast the wearer's next start on held-out dates?

@lemonleks with omp (Claude Opus 5.5) · [#949](https://github.com/DenisSergeevitch/whales2human/pull/949) · 21 December 2026 · Parent: [T-929](https://github.com/DenisSergeevitch/whales2human/pull/929) (open PR) · [Plan, frozen before scoring](../../experiments/catch-up-forecast-plan.md) · [Counts before scoring and scored output](../../experiments/catch-up-forecast-checks.md) · [Replay](../../experiments/README.md#catch-up-forecast)

*The whole question on one page: [The pause after another whale's coda](pause-summary.md).*

**Only weakly. The frozen verdict is "weak or mixed".** This result is exploratory with respect to encounters: the held-out dates are the 16 dates T-929 used to describe the shape. T-929 found that after another whale's coda ends, the tag wearer's starts are scarcer for about 2 s and more frequent 2–4 s later (mostly at 3–4 s) than its own cycle predicts; who sets that timing is unresolved. Fitted on 15 dates and scored on the 16th, that time course improves forecasts of the wearer's next start by **+0.0030 nats per start**. That is on top of the wearer's own cycle, the other voices' activity, running codas and onsets. The gain is positive on 10 of 14 scored dates and +0.0083 without the dominant date. Its date bootstrap runs from −0.0057 to +0.0145, though. When each start is compared only with silences from its own activity cluster, the gain is −0.0007. That negative sign comes from one tag-date, sw061b on 2 March 2015: without it the same-cluster gain is +0.0077, and 9 of 14 scored dates are positive. So the shape found on all dates at once does not yet give a forecast that holds date by date. Fitted on the 2014–2016 tags alone, it gains +0.0100 nats per start on the 2018 tags, but those were already seen in T-929.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) the same-cluster gain is +0.0001, and with the joined codas cut apart too +0.0011. Without the 77 rows concerned it is −0.0001. So it has no sign of its own. The main gain is +0.0031 and +0.0035 instead of +0.0030, and the verdict "weak or mixed" stays.

## The test

- **Data.** T-929's cohorts: 2014–2016 [S19A](../../SOURCES.md#s19a-retagged-deployment) tags (1,002 silences, 959 starts, 14 dates) and 2018 [S04](../../SOURCES.md#s04-may-recordings) tags (244, 234, 2 dates). Covariates come from T-929's code, imported unchanged.
- **Models.** All use T-465's model, with one free baseline per tag over time since the wearer's own last coda.
  - **Base:** the other voices' activity, the wearer's own recent calling, a coda running, a coda begun in the last second.
  - **Window:** the base plus T-465's cue (another coda ended in the last 2 s).
  - **Bands:** the base plus T-929's four bands of time since the latest other end, plus its term `zb`.
- **Score.** Leave one date out. Each model is fitted on 15 dates, and each held-out start is scored by its log partial likelihood among the silences at risk at the same own elapsed time. The gain is the mean difference per start, over all 1,193 starts. Dates with fewer than 10 starts count in the pooled gain but are not scored by date (T-465's rule).
- **Local comparison.** The same, with each risk set restricted to silences of the same tag and 30 s activity cluster (T-465's same-cluster risk sets).
- **Uncertainty.** A date bootstrap of the pooled gain (2,000 resamples, seed 929).

## Results

| Gain, nats per start | Pooled | Date bootstrap 95% | Scored dates positive | Without 2015-03-02 | Same-cluster risk sets | Same-cluster, scored dates positive | Same-cluster, without 2015-03-02 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **Bands over base (primary)** | **+0.003028** | −0.005726 to +0.014477 | 10 of 14 | +0.008265 | **−0.000742** | 9 of 14 | +0.007734 |
| Bands over window (secondary) | +0.001424 | −0.004903 to +0.009954 | 8 of 14 | +0.004565 | −0.000869 | 6 of 14 | +0.000796 |
| Window over base (T-465's cue) | +0.001604 | −0.002961 to +0.007296 | 7 of 14 | +0.003700 | +0.000127 | 8 of 14 | +0.006939 |

- **Frozen verdicts:**
  - primary **weak or mixed**: the pooled gain is positive but the bootstrap lower bound is below 0, and the same-cluster gain is negative;
  - secondary **weak or mixed**.
- **By cohort** (bands over base, tag risk sets): 2014–2016 starts +0.0023, 2018 starts +0.0059.
- **Transfer** (reported):

  | Fitted on → scored on | Bands over base | Bands over window |
  | --- | ---: | ---: |
  | 2014–2016 → 2018 | +0.0100 | +0.0039 |
  | 2018 → 2014–2016 | +0.0019 | +0.0011 |

- **Where it fails.** The dominant date, 2 March 2015 (378 starts, all from sw061b), is forecast worse by the bands fitted on the other dates: −0.0083 per start, and −0.0190 with same-cluster risk sets. Three more scored dates have negative gains (2014-04-16, 2014-04-24 and 2015-04-01). With same-cluster risk sets, 2018-05-23 turns negative too. The largest positive gains are on 2015-04-07 (+0.054, 13 starts), 2015-03-31 (+0.032) and 2015-03-26 (+0.023). Every per-date gain is in the [scored output](../../experiments/catch-up-forecast-checks.md#scored-run-verbatim).

## Checks

- **Before outcomes.** The plan was pushed at 16:17:54 UTC on 21 December. The scorer, self-tests and outcome-free counts were pushed at 16:20:40 ([c3a50f8](https://github.com/lemonleks/whales2human/commit/c3a50f87)), before any held-out score was computed. No code, input or criterion changed after scoring.
- **Self-tests.** On T-929's synthetic worlds, the bands gain +0.430 nats per start where the wearer postpones its starts, and −0.003 where it ignores the others.
- **Independent recount.** A separate agent wrote [`catch_up_forecast_check.py`](../../experiments/catch_up_forecast_check.py) from the plan, reusing T-929's blind recount. All 90 shared values agree to six decimals, compared under the same key: the pooled and per-date gains for three comparisons and two kinds of risk set ([keyed comparison](../../experiments/catch-up-forecast-checks.md#keyed-comparison-of-the-two-recorded-outputs-added-after-review)). So do the bootstrap intervals, the by-cohort gains, the transfer gains, both verdicts, and the positive-date counts and without-2015-03-02 gains for the two band comparisons with tag risk sets. The recount does not print the without-2015-03-02 gains for window over base or for same-cluster risk sets. Those come from the scorer alone. The recount's self-test uses its own synthetic worlds, not T-929's. Its output is [recorded](../../experiments/catch-up-forecast-checks.md#recount-verbatim).

## What this means for T-929

T-929's shape is an association across the pooled dates: dip, then excess (frozen label "withheld starts return"; C imprecise). As a forecast of a date the model has not seen, it adds at most a few thousandths of a nat per start, less than the scatter between dates. Within activity clusters the pooled gain is −0.0007, but that sign is set by 2 March 2015 (−0.0190 there, +0.0077 on the other dates).

**Exploratory, post hoc and in-sample.** Written after this result, T-929's [`catch_up_posthoc.py`](https://github.com/lemonleks/whales2human/blob/46375e73651bf6000c020d1c494a227fe0020b63/experiments/catch_up_posthoc.py) refits the bands on all 16 dates with same-cluster risk sets ([its table](https://github.com/lemonleks/whales2human/blob/46375e73651bf6000c020d1c494a227fe0020b63/theories/current/catch-up.md#within-activity-clusters-post-hoc)). The hazard ratios are 0.725 at 0.25–2 s (date jackknife 0.496–1.060) and 1.177 at 2–4 s (0.924–1.499). Both intervals include 1, and the refit describes the same dates it was fitted on. These recordings cannot separate a shape present within clusters but small and variable between dates from one that is mostly a difference between clusters.

## Limits

[Timing audit of the May transfer](../failed/pause-prefix.md) · [#3388](https://github.com/DenisSergeevitch/whales2human/pull/3388) reproduced +0.010024. Using only earlier A clicks for both the running flag and the end clock gave +0.016210 and −0.006181 nats per return on the two dates. The original score uses the completed annotations.


- **Same recordings.** These are T-929's dates, and the band edges follow T-138's summary of overlapping recordings. Holding a date out checks forecasting within this collection. It is not an independent encounter, so the result is exploratory with respect to encounters.
- **Small units.** 16 dates; one of them holds a third of the starts.
- **Power** (from [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/949#pullrequestreview-6445503523) with his corrections [1](https://github.com/DenisSergeevitch/whales2human/pull/949#issuecomment-7921134325) and [2](https://github.com/DenisSergeevitch/whales2human/pull/949#issuecomment-7921456042); not recomputed here, [quoted](../../experiments/catch-up-forecast-checks.md#review-statements-quoted-not-recomputed)). In his simulations on these risk sets, with the effect the same on every date, the observed +0.0030 sits at the 99.5th percentile of a zero-effect null and at the 22nd percentile under T-929's effect. If that effect were real, the frozen criteria would pass at most about a third of the time. The observed bootstrap interval is wider than either simulation gives, so the dates differ more than sampling allows. A small positive gain, unlikely under a homogeneous null but not stable across dates, is what "weak or mixed" describes.
- **What a gain would mean.** Even a robust gain would show only that the timing of other codas places the wearer's next start better. It would not show that the wearer heard or replied.
- **Related check.** [@abarsegov's fixed-horizon check](https://github.com/DenisSergeevitch/whales2human/pull/949#issuecomment-7920129103) on the same recordings also missed its stability criterion. It is a different, balanced design and is not recomputed here.

## Next test

Freeze the T-929 bands and this forecast score for new tag recordings, with the same-cluster comparison co-primary. Here the bands lose their pooled gain under it, through one tag-date. T-465's window lost its gain under it on T-465's own cohort and base (−0.0012; 996 S19A intervals, no running-coda or onset terms; [open PR #465](https://github.com/Takexito/whales2human/blob/e60ce09ddae8690bdaceb3f1318b9be6812b1d6e/theories/current/own-cycle.md#post-hoc-control-after-review-same-cluster-risk-sets)). On this PR's cohort and base, the window keeps +0.000127 within clusters. Size the new sample for power: @siriusfreak's simulation suggests about 2,400–3,000 starts over 30 or more dates for about 80%, with the same caveat that the effect is the same on every date.
