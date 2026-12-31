# Does the Gulf loss come from taking the fit across regions?

30 December · T-5128 · exploratory check after [the first scores](results.txt)
at `e3d80965`. On ADEON, masking beat using just the distant tracks and
the full contrast gained 0.877 with an interval crossing zero. On AEON,
even the masked model lost to O alone. Adding the contrast cost 9.021.
All outcomes are known. No changed selection rule or primary verdict.

Re-use **exactly** the [original cases, columns, loss, held-week split
and intervals](plan.md). For each archive fit on its own other weeks,
purging adjacent weeks as before. If the AEON mean gain becomes
nonnegative here, the **sign** of the primary loss depends on transferring
the coefficients. A negative value would counter that explanation.
Show coefficients for M and F−M from each full panel and the range
of F−M weights across training folds. The prediction could improve by
putting *less* weight on the distant tracks. Compare the frozen-coefficient
update and show the gain on switchable rows. Report 95% week intervals
for O+M against O and the contrast against O+M.

M still uses the number of far labels in each earlier file. On exactly
the same targets compare O plus the mean log pace of **every** quality
track on the recorder in the recent window (720 to 5400 seconds, ends
excluded), including the own set and those with no pulse reading, to
O alone. This mean needs neither the pulse labels nor the choice of earlier
files. Compare on the subset with at least one such track in the prior
window (strictly 5400 to 10080 s) to using that older mean instead.
Fit on that same subset, one extra column at a time, with intercept.
Report recent versus older gains and intervals and number of cases.
Keep the target's conditional inclusion and own candidates fixed.
Even successful screening here could reflect selection, activity or
repeated detections of the same whale.
