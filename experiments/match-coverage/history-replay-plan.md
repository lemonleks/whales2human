# Reissue the forecasts after repairing recorded calls

2027-01-01 · @linwetalion with Codex · [#5436](https://github.com/DenisSergeevitch/whales2human/pull/5436).
**Exploratory independent reproduction on known outcomes.**

The closest result is [the full-history report by @abarsegov](https://github.com/abarsegov/whales2human/blob/b87d46d2b2bd3bed4a4a6b87c7c3b3ad5bb74c8a/experiments/marked-returns/README.md),
especially [its FL297 plan](https://github.com/abarsegov/whales2human/blob/b87d46d2b2bd3bed4a4a6b87c7c3b3ad5bb74c8a/experiments/marked-returns/history-plan.md).
Every encounter is shared with that report, T-380 and our earlier
[fixed-forecast audit](plan.md). Reissuing decisions and refitting models
is the observation that separates a failure robust to these documented
readings from a result specific to deleting complete calls. This is an
independent calculation check, never independent biological replication.

The previous [follow-up](recorded-onsets-plan.md) stopped after checking
fixed predictions. It deliberately did not verify the nine full replays.
This new research cycle addresses that remaining limitation with a new
plan; it preserves that earlier stopping decision, output and conclusion.
We have read the other analyst's entire nine-row table: all-score gains
-0.0030460755 to -0.0015949086, all first-target gains negative, and a
596-key common subset whose sign changes on 29 April. We also know all
earlier scores, onsets and source discrepancies. No outcomes are sealed.
No collaborator code will be acquired or executed.

## What this can decide

Hypothesis under audit: the original forecast's negative all-score and
first-target mean gains persist when every opportunity, history, target
and training fit is rebuilt under all nine recorded alternatives.
An independently reproduced positive gain, source disagreement or
different eligible key falsifies the corresponding reported arithmetic.
Report differences openly, without modifying a policy to restore agreement.
This audit resolves implementation and measurement sensitivity only. It
cannot establish absence of a listener response, estimate its power,
pass an evidence check or justify a new translation-progress level.

The biological prediction remains: A matching B's previous coda shape
predicts an earlier B start beyond B's own calling and shared activity.
Its decision time is A's ending plus 0.5 s; target horizon is through
A's ending plus 10 s inclusive. A and B are different local role labels,
not independently verified whales. The strongest rival is own rhythm and
the shared calling situation; the additional measurement rival is cleanup
changing histories and training as well as the observed return.

## Inputs and encounter audit

Use only the original S01 dialogue CSV, Sharma, Gero, Payne, Gruber, Rus,
Torralba and Andreas (2024), Project CETI/DSWP; field collection and
original annotation by Gero and DSWP, curation by Sharma, Gero and team.
Revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e, SHA-256
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
Article/Zenodo CC BY 4.0; separate GitHub table terms unclear. Keep the
input outside the public checkout. Publish original code, locators and
derived summaries only. No audio, external code, pickles or notebooks.

The alternative marks come from existing published project evidence:
[T-2698, missing clicks](../../theories/current/ending-sound.md), credited
to @maksim201242, and [the 3514 disagreement](../../theories/current/gap-deadline.md#two-clocks-one-changing-mark),
with earlier checks by @AlexVolkov31, @weals-theater and @Waland2.
Credit @abarsegov for combining these as a nine-policy full-history audit.
Their rounded added-mark times are sensitivity readings, not our own
acoustic measurements. We do not replay the sound or acquire new S07 data.

The entire seven-date/tag split and exclusions are copied from
[the original plan](plan.md#inputs-overlap-and-acoustic-limits):
2014-04-16/106a (106b out), 2014-04-24/114b (114a out),
2014-04-29/119b (119a out), 2015-03-02/061b,
2015-03-19/078a (078b/c out), 2015-03-26/085a,
2015-03-31/090b (090a and the same-day 090c motion view out).
Other tags, reannotations in S19A, S06 motion and every overlapping
excerpt stay within these reused encounter/date groups, never a holdout.
No later dates are scored. Partial/uncertain dates are not introduced.

Known faults: stop 106a after 30,625 recording seconds; collapse duplicate
marks less than 1 ms after the last retained click; try the three disputed
rows as below. Use no IPI filler codes, notebook forecasts, prepared
S19A histories, TagOnTime or the unused 133a clock. Retain role-restart,
shared-click, source, echo and incomplete-coverage limitations. A tag
hearing a click proves neither emitter identity nor reception by B.
No offset is estimated: all comparisons use one recording's seconds.

## Exactly nine policies, before computing

Header is line 1. Use the Cartesian product in this fixed order:

| March policy | S01 rows 52 and 129 |
| --- | --- |
| omit | Remove both complete rows, as originally. |
| listed | Keep their original starts, roles and complete listed gaps. |
| add | Start from listed. On 52 split the gap closest to 0.205 s (first index if tied), placing one new mark 0.093 s after that gap starts; keep all later click times. On 129 append one gap of 0.172 s. |

| April policy | S01 row 3514 |
| --- | --- |
| omit | Remove the complete row, as originally. |
| six | Retain the complete six-click source row, including its final long gap. |
| five | Keep its start, role and first four gaps only, discarding click six. |

Apply these changes before the standard duplicate-mark collapse. Apart
from the named rows, no original start, role or click time changes. Check
the start and ending of 52 unchanged to 1 microsecond and all original
clicks retained in the add policy; check the five-click prefix of 3514
unchanged exactly in integer nanoseconds. Keep both supplied and added
interpretations visible. No new threshold is tried.

## Rebuild each comparison, not just its outcomes

All shape, eligibility, feature and fitting rules are copied in full in
[the parent method](plan.md#reconstruct-the-published-decisions-and-predictions).
That linked method is part of this plan: count 3..12, intervals 0.02..1.5 s,
regular if max gap <=1.5 times median; else first-largest-gap position.
Sort by REC/start/source line. Require valid prior A ending by A.start
and starting within 30 s; choose every other role's latest start before
the decision, requiring usable P ending strictly before A.start and
within 30 s. Never select an opportunity from its future outcome.

At each eligible cue, mask future marks and insert a same-role start
exactly at the decision; its pre-decision features and offered roles
must stay unchanged. Report checked cutoffs. The next target is the first
same-role start in the inclusive window, regardless of shape. Missing
targets are unresolved, not silence. Enumerate all issues and scores.
Key an opportunity by (REC, A source line, B role). Keep its P/previous-A
locators, feature vector, match, decision and target for comparisons.

For each policy, make new leave-one-date-out fits on marked outcomes
only. The 15 baseline features, training-only scaling, population SD
(zero ->1), ridge 1 on slopes and no intercept penalty are unchanged;
add match alone for the second model. Score natural log of seconds.
Give dates equal weight. Report both MSEs, baseline minus match gain,
per-date counts/gains, pooled-row gain, all-row match slope and the
original criterion (positive mean, negative slope, at least five of
seven date gains positive, >=20 matches and >=5 scoreable dates).
No missing outcome is imputed. Unbounded log forecasts remain unbounded.

Repeat with only the earliest issued forecast for each distinct
(REC, target source line), ties by smallest A line; restrict both
training and grading to that policy's first-target sample and refit.
As a declared post-selection sensitivity, find the intersection of scored
opportunity keys across all nine policies, restrict training and grading
to it in each policy, and refit. This intersection uses observed future
eligibility and can reverse a result by weighting one case as a whole
date; it is not a prospective performance estimate or replacement test.
Report its date counts and gains and omit each date with fresh refits.

Against the omit/omit original, list every lost/new issue, scored key,
changed retained target and changed retained features/match, with dates
and A/P/X locators. Separate unresolved-to-scored and scored-to-unresolved.
Report opportunity-key digests, counts at issue/cue/target/REC/date levels,
and original plus policy source-row/click counts. One row is not a whale.

## Verification, uncertainty and stopping

The original policy must recover 1,256 issues (598 scored, 658 unresolved,
397 targets), original key digest ff448825d7f8a1becfbc53b8f15a1e0e86cfb145fd70f72e6dc5366585770bbb,
and MSEs 0.53126503 / 0.53285994 within 1e-8 before interpreting variants.
Check each of the nine published gains/counts, retaining disagreements.
Report date breakdowns, largest-date omission with refitting, and full
range over the finite policy set. These are sensitivity measures, not
population confidence intervals or probabilities for policy truth.

Synthetic controls: unchanged input reproduces the original; a duplicate
mark less than 1 ms later changes no retained later click; a valid newly
restored start can both change a target and a later P/history; an added
start outside a REC or in an absent role changes no frozen target.
The two forecast models must tie with no planted effect and favor match
on the parent's planted negative-delay effect. Include future-cutoff
and endpoint checks, rather than claiming every restoration is inert.

A second program will rebuild clocks, retained marks and opportunities
directly from decimal source values using integer nanoseconds, independently
apply the nine edits, and use the parent's independent Cholesky fit. It
must not import the primary new program until completing its own counts,
features, targets and all three fitted comparisons. Compare every issue
and target, features within 1e-7, predictions within 1e-7, and every date
MSE and overall gain within 1e-8. Same author/session, not separate review.

Verdict: REPRODUCED only if the separate implementation agrees and the
reported policy counts/gains agree to the printed precision (1e-8).
Otherwise NOT REPRODUCED, with the exact discrepancy and corrected result.
Negative gains concern these forecasts, not absence of communication.
Stop after all nine and their specified weighting/group checks; no audio
search, new cutoff, new dataset or extra PR. Update #5436 with credit,
complete commands and the existing ledger entries in place.

~~~sh
python -I experiments/match-coverage/history_replay.py ../sperm-whale-dialogues.csv
python -I experiments/match-coverage/history_replay_check.py ../sperm-whale-dialogues.csv
~~~

Python 3.11+ standard library only; no manual scoring.
