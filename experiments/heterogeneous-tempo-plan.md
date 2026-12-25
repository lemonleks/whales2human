# Prospective calibration: opposite listener tempo shifts can cancel

@hey-dmitri, 2026-12-25. Engineering stress test, not a new whale discovery.

## Question, prior evidence, decision

Can a direction-adaptive statistic detect a **synthetic** recipient-specific
tempo response that an ordinary equal-date signed average misses, when
direction is estimated exclusively from earlier exchanges? T-891
(injected-response.md) and T-1667 (listener-map.md) bound average/immediate
effects but explicitly do not exclude sign reversals or individual effects.
Draft #2818 tests common-sign movement plants; #2806 tests sparse/delayed
plants. T-314 (sequence-heldout.md) tests sequence prediction of nonwearer
ICI1, fails against own history; T-770 (repeat-transfer.md) tests fixed
attraction; the previous S01 tempo-forecast fails on reused dates. None of
those results establishes a listener-specific sign. This tests the
measurement/design limitation, not their hypotheses again.

Strong rival: noisy estimated directions, shared bout rhythm and the shared
previous-wearer denominator can create apparent signed associations even
without a listener response. A sign-adaptive approach must pass independent
synthetic null and homogeneous positive controls. The observation that
would distinguish the two designs is high detection for a balanced sign
plant *only* with earlier calibration, accompanied by acceptable null
false positives. We will stop after this fixed design, not tune it for a win.

## Source and prior exposure

[S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and
Diamant (2026), DSWP field team, original author repository
https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93 .
Input dataset/dswp-2014-2016-retagged-maor-2025.csv, Git blob
2a84f92cfd0ca4472e30b9913afc2c291b161834, SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
No separate dataset license identified; reference and local analysis only,
no source rows or case-level values redistributed. Source header, published
counts/outcomes and original T-314 implementation were seen. The file was
requested to access its header; no case-level outcomes have been scored for
this design. All dates overlap prior work. Not biological replication.
Identity assigned by source Focal flag, no independent acoustic separation.
One synthetic sign per date/tag group is NOT a persistent individual identity.

## Conditional case design

Read original rows with zero-based row IDs; use Tag day-of-year and final
four-digit Date year, as T-314. Verify English DD-MM-YYYY dates where present.
Exclude sw133b (known bad assignment); choose per date the tag with the most
source rows, ties lexicographically. Group by (date, Tag, REC, Bout); do not
combine missing group labels; sort by TsTo then original row. Drop a whole
group if any start is nonfinite or timestamps tie. All source rows remain
barriers, including invalid calls. Identify B (Focal==1 wearer) as target
immediately preceded in time by A (Focal==0 nonwearer). Require the most
recent earlier B in the same group, P, not necessarily adjacent to A.
No other intervening annotated start between A and B. Require P ends no
later than A starts, 0 < A.start-P.start <=60 seconds, and target starts
0.05 to 10 seconds inclusive after A ends. P/A/B all have at least two
clicks, finite strictly positive Duration and ICI1, ICI1<=Duration. Cue
x=+1 if log(A.ICI1/P.ICI1)>=log(1.1), -1 if <=-log(1.1); otherwise exclude.
Greedily select non-overlapping row IDs in earliest B-start order within
each selected date; break identical target starts by original row ID.
No P,A,B can be used twice. Order eligible cases by B start then row ID.
The target is log(B.ICI1/P.ICI1), i.e. relative first-gap tempo;
we condition on a later annotated wearer coda, not reply probability.
Require >=8 cases/date and at least two cues of each sign in each half
(first floor(n/2) earlier, remainder later). Minimum four eligible dates.
Show input and exclusion counts including raw/selected rows, group skips,
valid candidates, deadband, disjoint selection, group support. If minimum
fails, report coverage failure and do not relax criteria. No real
cue-outcome association statistic will be reported.

## Synthetic worlds, primary statistics and thresholds

Date lists sorted ISO; seed Python random.Random(202612251) for 2000
threshold-calibration null worlds and random.Random(202612252) for 2000
independent evaluation worlds. In each world draw one circular shift in
[1,n-1] for each date in order; cyclically rotate the target log gap
sequence forward (at case i take original B log gap at (i+shift)%n).
Subtract original P log gap for each case. This explicitly retains shared
P-denominator associations and target serial order apart from wrap; it is
a constructed null, not a validated natural null or exchangeability claim.
Each evaluation world also shuffle a balanced list of date signs (+1 for
ceil(D/2), -1 otherwise), using the same RNG after offsets. Use identical
offsets for no-plant, homogeneous, balanced conditions. Add
delta*s_date*x to log-gap residual. Primary delta=log(1.25) (25%
multiplicative per cue direction); also log(1.10), log(1.50) for balanced
and homogeneous. Plants are additive in log space, not inserted in audio.
Keep case geometry and selection fixed; this does not test annotation,
detection, call propensity, causality, movement or real whale effects.

For each date compute d_train and d_test: half the difference of mean
residual for x=+1 and x=-1 in earlier and later half, respectively.
Pooled statistic U=abs(mean_date(d_test)); direction-adaptive statistic
S=mean_date(sign(d_train)*d_test), sign(0)=0. Neither uses later outcomes
to set a date sign. Each statistic gets its own threshold: sorted 2000
calibration-null values, item 1900 (1-based), detect strictly above it.
Record thresholds, rates as counts/2000 and Wilson 95% intervals for
simulation error only. Main success requires both null rates <=7.5%,
homogeneous 25% U detection >=80%, balanced 25% U <=20%, balanced 25%
S >=80%. Any missed gate is a negative/inconclusive design result.
Report all conditions and compare balanced learned-sign accuracy (sign
of d_train versus plant sign; ties are incorrect). Same simulation
repeated after excluding each eligible date in turn (seeds reset, no
date exclusions selected by result); if fewer than four dates remain,
skip and explicitly say so. Report range and group counts; this is
sensitivity, not a fresh experiment. No biological p-values.
 
## Reproducibility

Standard-library Python, independent SQL window/recount of exact selected
row IDs and independent contrast calculation (coefficient dot products)
on the same seeds. Match case IDs and all simulation event counts plus
thresholds within 1e-12 before conclusions. Scripts and aggregate JSON
with commands to be included; no source rows. The preregistration commit
and draft PR precede running the scorer.
