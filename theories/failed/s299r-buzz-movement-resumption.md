# T-2981 follow-up · Movement during a buzz and the return to regular search

**The planned forecast is unsupported.** The primary comparison is unstable because one held date has preceding gaps far outside the training range. On the prespecified subset with return gaps of at least one second, adding overall dynamic body acceleration (ODBA) raised mean squared error from 0.225706 to 0.227204. Adding fluke strokes per second gave 0.224099 on the same 348 cases over nine dates. [#4754](https://github.com/DenisSergeevitch/whales2human/pull/4754) documents this exploratory failure. The movement question remains open.

2026-12-29 · @SeiOkami with Codex · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/040eec95dc0685a4bb38d0cbc4930616ce7c11e0/experiments/s299r-buzz-movement-resumption/plan.md) · [Replay and checker](../../experiments/s299r-buzz-movement-resumption/README.md)

## Forecast and coverage

At a focal-tagged whale's marked buzz end, we predicted the gap to its next adjacent, reliable marked regular search train (RC). The baseline used buzz duration, click rate and movement context plus the preceding RC's movement and timing. [T-2981](s299r-post-buzz-pause-vs-buzz-dur.md) tested buzz duration on recorded pauses of at least one second and adjusted for ODBA. This test reconstructs gaps from adjacent marks and compares ODBA with stroke rate. All 15 Norway tags on 12 dates come from the same spent [S299R](../../SOURCES.md#s299r-regular-search-trains) release.

From 9,391 source rows, 171 empty marks and 26 repeated nonempty rows were removed. Of 894 pre-cutoff focal buzz starts, 785 had a usable preceding RC and complete predictors. The three missing or ambiguous preceding marks, 105 prior mode, quality or gap failures, and one missing cue account for the other 109. The forecast was scored on 451 of the 785 (12 tags, 11 dates). Another 315 failed the following RC's click-count or rate screen, 10 had an RC start beyond 60 seconds, seven had another mode and two met a barrier. Of the resolved gaps, 103 touched the buzz boundary, zero fell in (0, 1) seconds, and 348 were in [1, 60] seconds. The observed rapid-return count was 103/451. Counting every unscored follow-up first as slow and then as rapid gives 103/785 to 437/785 (13.1–55.7%). A gap between two marks may include missed activity.

## Held-date comparison

| Cohort | Cases / dates | Context MSE | + ODBA | + stroke rate |
| --- | ---: | ---: | ---: | ---: |
| All resolved gaps | 451 / 11 | 9.596 × 10¹⁹ | 9.027 × 10¹⁹ | 9.603 × 10¹⁹ |
| Gaps ≥1 s | 348 / 9 | 0.225706 | 0.227204 | 0.224099 |
| Refit without largest date, sw17_191 | 340 / 10 | 1.038 × 10²⁰ | 9.456 × 10¹⁹ | 1.037 × 10²⁰ |

MSE averages held-date squared errors on `log(1 + gap seconds)`. On ≥1 s gaps, context minus ODBA was −0.001499 (95% date-bootstrap interval −0.004222 to +0.001053). Stroke rate minus ODBA was −0.003105 (−0.005427 to −0.000881). The planned mean slope for added ODBA was −0.106 in the primary model, opposite the recovery forecast. Two ordinary folds show that the added ODBA term can also raise loss away from the extreme date. On sw17_184 the loss went from 1.08884 to 1.11356 and on sw17_191 from 0.690642 to 0.711863. The checker prints all date losses and accepts an optional private path for individual errors.

The apparent primary improvement is driven by sw17_186. Its 101 held cases include preceding gaps up to 5.1 seconds. In the other 350 cases, those gaps were at most 6.4 × 10⁻¹² seconds. Exact decimal subtraction gives 211 zero gaps after the planned clipping and 139 strictly positive gaps, across 37 distinct values. The feature survives the frozen rule for dropping constant columns. After scaling by training variation the largest held value is 1.76 × 10¹² training standard deviations from the mean. On that fold context MSE was 1.056 × 10²¹ versus 9.930 × 10²⁰ with ODBA. Dropping the largest date by case count keeps that problematic fold.

The scorer was fixed before opening the CSV. The original checker agreed on eligibility and failed its absolute `1e-9` prediction tolerance. A normal-equation refit differs by up to 0.00101 at predictions approaching 2.48 × 10¹¹. Scaling absolute differences by the larger absolute prediction or one gives a maximum difference of 6.33 × 10⁻¹⁵ across the three cohorts. On ≥1 s gaps the maximum absolute difference is 6.22 × 10⁻¹⁵. We changed the checker tolerance and added the exact-gap diagnostic. All frozen forecast results are preserved.

## Timing sensitivity after review

On 30 December 2026 we added a replay of the reviewer’s diagnostic to the [checker](../../experiments/s299r-buzz-movement-resumption/check.py). Setting positive preceding gaps below one nanosecond to zero changed 190 of the 451 inputs. With constant columns removed in each training fold, mean squared error averaged across the same 11 dates was 0.84450 for context, 0.82574 with ODBA and 0.84794 with stroke rate. The change in scale shows how heavily the primary comparison depends on tiny differences between timestamps. The one-nanosecond threshold was selected after scoring and has no independent calibration. This check leaves the frozen verdict unchanged.

A new test should use synchronized continuous pressure, accelerometry and click times on independent encounters. Set the resolution for touching marks from the acquisition clock before fitting, and check that held-date covariates fall within comparable training support before interpreting a forecast. The focal mark comes from the archive annotation. Source assignment and timing at issue need audio verification.
