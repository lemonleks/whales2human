# T-4928 · Recount requested in review, 30 December 2026

After the original results and [@YevgeniyMovsesov’s review](https://github.com/DenisSergeevitch/whales2human/pull/4928#pullrequestreview-6544590738).
This is a post hoc reproduction. All observations and the reviewer's
main numbers are known. No change to the [first plan](plan.md), the
[held-out comparison](check-plan.md), scoring or hearing claims.

1. On the same 2,708 historical pair windows, count marked windows in
   groups containing at least one event. Group by date and whether the
   maximum depth on A during the same minute reached 50 m. Also report
   the reviewer's four alternatives (10, 20, 100, 200 m) without choosing
   between them. Keep the original marks, logits and cell calibration.
2. On the 2,454 forward pairs leave out whole dates as before and fit
   the same B, two-tag movement and movement plus A mark models.
   Limit each held-out feature to the minimum and maximum of that column
   in the training rows. Do not change fitted coefficients or exclude
   outliers. Recount log losses in bits, gain on marked and unmarked
   rows, and prediction totals by date. Also show limiting **only**
   uninterrupted shallow duration to separate that explanation from
   all the other features changing together. Recompute the training
   frequency with the same half counts. The 12 May 2016 maximum in the
   review is 2,400 s against 840 s in training. Does clipping reproduce
   B's reported loss of 266.014 and a cue gain of 1.855 (0.051 on marks)
   to the precision printed? Report disagreements, including if the
   one-feature diagnosis fails. This tests extrapolation. It cannot
   establish a response or improve the earlier score retrospectively.

Rebuild rows and predictors directly via [audit.py](audit.py) on the
same verified inputs. Check against the existing totals with no limits,
and against a separate calculation from the original study functions.
Keep both schedules and all source limits, shared dates, timing and
assignment caveats in the [original report](../../theories/failed/wet-recorder.md).
