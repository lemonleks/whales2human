# Does the comparison survive hiding a date's outcomes?

29 December 2026 · T-4928 · after [the first results](results.txt) at
ddb2c2b9, before this check. The date and depth calibration reduced the
expectation from 3.987 to 0.012. It uses event totals from the very
rows being examined. With zero events it must assign zero, and only
April 1 has any remaining expected coincidences. This is a serious
objection to a predictive reading. We also know there were eight
additional wet A-only windows, none with a crossing. No independent
sample or new success criterion for the original question.

**Rival test.** Keep whole dates out of fitting. Do not estimate a
test-day intercept. Require that adding A's depth regime alone removes
at least half the expectation on marked rows **and** improves the total
log score over the same rows including unmarked ones to call that a
predictive explanation of the historical shortage. Report a reversal.
This cannot make the historical eligibility prospective.

For both tables below leave out each deployment day in turn, all
directions together. Repeated individuals can link dates. Use one
logistic fit per column set, minimizing summed natural log loss plus
half squared coefficients (intercept weight 1e−6, others 1 as in
[T-2863](../dive-risk/plan.md)). Use each ordered tick once. Report sum
of predicted probabilities on the actual A-cue rows, log score in
bits over all rows, per-date increments, and unweighted mean of the
day-specific bits per 1000 ticks. No new fitted cutoffs. List joint
support directly by date and A depth.

1. The 2,708 T-1577 rows use the original movement logit as fixed
   offset with a fitted intercept. Add the any-≥50 m A flag.
2. On the 2,454 [forward pairs](plan.md) predict a deep start in
   the bin directly (no fitted crossing submodel). Use intercept,
   B log(age/600), latest completed deep run log(duration/1800)
   and maximum/500, depth at t−1 divided by 10, trailing 30 s slope
   in m/s, proportions ≥2 m for 60 and 300 s and ≥5 m for 60 s,
   log(1+uninterrupted shallow seconds), B's recent end flag and
   min(10, B ends in (t−301,t−61])/10. Compare this B-only model
   with one adding A's prior depth regime (any ≥50 m during the
   same 60 mapped seconds) and movement (last depth ≥10 m, <10
   in previous 120 s and last 5 s slope >0.3 m/s, T-1577). If the
   full 120 s are unavailable at attachment, take the part present.
   Never use A after the last mapped sample.

For each augmented movement model add one binary term at a time:
the same recent A cue, its focal-only version, or the 300 s older
control from the first plan. Compare each against augmented movement.
All three use identical rows and the two clocks retain their original
outcome windows. No claim of a listener response from these checks.
Verify optimization with another solver. Also print how many rows
carry each outcome and exposure in each date × A-depth cell. No
changes to the frozen descriptive test.

## After the date check, before allocating its gains

At a1f90abc the forward cue adds 9.338 bits against the two-tag
movement fit, but that movement fit lost 97.053 bits against B's own
model. 8.868 bits come from day 133 with **no** eligible A cue.
This must be a change to the other coefficients. Keep all those scores.
Separate gains on marked and unmarked ticks and list contributions
by B tag. Print maximum risk and maximum one-row log loss per day
to check for unstable forecasts. Compare against always using the
other dates' deep frequency (Jeffreys half counts, (events+0.5)/(n+1)).

As a diagnostic hold the movement fits fixed. On the training dates
only, add one log-odds term for the recent A cue, same unit penalty
and no intercept change. On held-out dates only marked rows can
change. Repeat with B's own baseline fixed on the forward screen.
Keep the same scores and split. This can isolate changes on marked
rows but is post hoc, with only two marked dates on that screen.
No new decision rule.

## Implementation audit after allocation (29 December)

The forward scores in 9fd43272 are surprisingly poor even without
the coda. Print the sum of the existing predictions by date for
frequency, B alone, both tags' movement and movement plus A cue.
For each date report the largest absolute difference between a term's
average contribution to the movement logit there and its average
in training, giving its sign and feature. Keep the original column
order to break ties. No new fit, exclusions or changes to the score.

Check the cut at 078c both ways. T-1577 trims the high-rate signal
before converting to seconds, T-2863 trims whole seconds. The last
available index differs by one. In the independent audit also retain
the extra historical second and remove it on the forward clock.
Check whether this affects **any** scored wet pair, predictor, event
or overall forward count. Include both the mapped interval and the
actual earlier pressure samples when checking flagged samples.
