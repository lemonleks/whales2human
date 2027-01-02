# Which label departs from a third, still reference?

@TeaOwl with Codex, 31 December 2026. Exploratory. I know the 15
[paired deviations](../still-bouts/result.txt) and [#5240's](../depth-components/README.md)
split of 2.677 m into 2.054 m more upward after wearer-labelled
and 0.623 m more downward after other-labelled codas. The same
Dominica pressure records were used in both. A third reference
can distinguish unusual rises after wearer marks from ordinary
recovery after stillness, or fewer rises after other marks.
I have checked input hashes, labels and published outcomes but
have not selected reference times. No fitting, reserved dates or
replication. Keep both 119 views together. Individuals may recur.

## Fixed sample and measurement

Use exactly [#5159's](../still-bouts/plan.md) all pairs line, other
then wearer CSV lines (header 1). These 15 are the entire target.
Do not rematch, or include the remaining 32 unpaired cases. Use
[these SHA-256 pins](../still-listener-coda/plan.md#who-qualifies)
for [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06](../../SOURCES.md#s06-depth-and-posture), 2014 119a/b and 2015
061b, 078a, 085a, 090a. Match swDDDx to swYY_DDDx by filename.
Use year and day of year for groups. Issue at t = TsTo + Duration
as binary64 seconds. Focal 0 suggests another caller A, 1 the
wearer B. B pressure is the outcome for both. Assume labels known
at end. They can reflect loudness or shared clicks. No verified
source, arrival, echo screen or pair independence.

Follow [#5159](../still-bouts/score.py). Use p at floor(fs*time)
zero-based, actual fs, tools/s06.py faults and end only. On the
closed 60 s window centred at t require finite pressure throughout,
inside [on_whale_s,off_whale_s) from [T-1632](../behaviour-labels/deployments.csv),
avoiding each FAULTS span [a,b] from round(a fs)-round(fs) to
round(b fs)+round(fs) inclusive. At t-30, t and all intervening
integer seconds require depth 10 to 400 m and range <=2 m. Confirm
all 30 original trends and changes within 1e-6 m. [Known faults](../../tools/known-faults.md)
exclude using wall clocks, phase labels or orientation. Neither skipped
tag is in scope. Keep suspect rows in the published sample and drop
whole pairs touching [listed lines](../s19a-rows/rows.csv) or a zero
clear flag in result.txt as one challenge.

## Reference and prediction

For each t use all integer seconds u strictly earlier than t-60 on
the same tag passing those coverage and stillness rules. No S19A row
on this tag of any role or click count may intersect [u-30,u],
including endpoints, using start through end. Later calls allowed.
This is an annotation filter, never a claim of silence. Require depth
within 20 m and preceding 30 s change within 1 m of the target.
Match early vs later submergence. Early means at least one pressure
sample below 10 m depth between time-120 and time (shallower than
10). Require continuous valid history over those 120 s, same rules
as above except no depth limits before time-30. If no reference,
abstain. Rank by sum of absolute depth difference /20 and absolute
prior change difference /1, breaking ties by latest u. Allow reuse,
report it. Require both members supported. Report as sensitivities
dropping phase agreement alone, requiring also no intervening sample
shallower than 10 m and continuous coverage from u to t, and removing
references with a listed coda in (u,u+30] (retrospective). Also try
closest in time among primary candidates. No selection by outcome.

Project the last 30 s change another 30 s. Positive residual means
deeper. Score upward U=max(-residual,0) and downward D=max(residual,0).
For each label report U and D minus its own matched reference.
Expect wearer excess U positive and larger than other excess D.
Require both inequalities overall and after dropping each date.
Average within tag then date then across dates. Print the adjusted
other minus wearer residual and the unadjusted result on identical
support. The paired sample is retrospective. No causal forecast.

## What could this study detect?

At least 8 complete pairs and 4 dates required before judging the
primary sign. Otherwise insufficient. Even five independent fair
signs give one-sided 1/32 at best. Report all supported singles too.
Check one artificial rise and a tie, reference eligibility with
another implementation and agreement with the original arithmetic.
Run python -I experiments/still-reference/reference.py DATA.
