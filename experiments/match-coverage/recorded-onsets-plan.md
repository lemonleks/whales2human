# Follow-up: distinguish excluded starts from unmarked returns

2027-01-01 · @linwetalion · [PR #5436](https://github.com/DenisSergeevitch/whales2human/pull/5436).
**Exploratory reproduction: outcomes already reported by another analyst.**

The closest result is [@abarsegov's comment](https://github.com/DenisSergeevitch/whales2human/pull/5436#issuecomment-8266744647)
and [pinned report](https://github.com/abarsegov/whales2human/blob/b87d46d2b2bd3bed4a4a6b87c7c3b3ad5bb74c8a/experiments/marked-returns/README.md),
which share **every S01 encounter** with T-380 and this PR. They report
that the excluded start at line 3514 changes one of 598 frozen outcomes
and gain from -0.00159491 to -0.00375730; line 129 supplies a return
for one formerly unresolved decision, while line 52 changes none. I have
read these values and the reported S19A locators, including all nine
negative full replays. This is an independent calculation check, not
a new discovery or confirmation. No collaborator's code will be run.

**Question.** Does excluding an unreliable complete call also remove
a separately supported onset that matters to the frozen score? The
competing explanation is a genuinely absent annotation. Distinguish
them by tracing every excluded start through the original S01 and
S19A rows, and by recounting all originally issued opportunities,
without selecting them from the reported cases. The acoustic matching
rule and forecast remain the earlier T-380 rules: same coda shape as
B's previous call, at A's end +0.5 s, predicting the next B-labelled
start by A's end +10 s. Expected biological direction was faster
return and positive gain; the prediction failed. This follow-up can
check cleanup and score arithmetic only. It cannot detect or rule
out a listener response, pass a progress check, or estimate power.

## Inputs, reuse and attribution

Use S01 (Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas,
CETI/DSWP; 2024), collected/originally annotated by Gero and DSWP:
the original dialogue CSV, release `7228c8eed2cc27ddd23b74c51aeccec9d762389e`,
SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Use S19A (Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant,
DSWP; 2026), release `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`,
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Full credit and terms: [S01](../../SOURCES.md#s01-dominica-dialogues),
[S19A](../../SOURCES.md#s19a-retagged-deployment). S01's article/Zenodo
are CC BY 4.0; separate GitHub table terms are unclear. S19A has
conflicting code notices and no separate table licence. Link only;
keep both CSVs outside the public checkout. Use no prepared pairs
or history fields from S19A, no audio, downloaded notebooks or models.
Credit @abarsegov's report for the cleanup hypothesis and prior scores;
do not describe the report as independent field observations.

The seven selected tags/dates, simultaneous views kept out, cleaned
rows, faults, shape rules, forecast variables and folds remain exactly
as in [the frozen parent plan](plan.md). No later dates are scored.
S19A is another annotation of the same recordings; its names are not
proof of source identity, reception or continuous coverage. `REC`
roles may restart between bouts, especially on 061b. Use a same-bout
anchor check only as a reported subset; no animal-level inference.
No clock adjustment is fitted: match rows only on the same tag clock.
The unused 133a offset and tag-on clock faults cannot enter.

## All rules before this reproduction

1. Reconstruct every original offered decision from `audit.clean` and
   `audit.issue`, in REC, A.start, A.line order, then role order. Use
   the parent's future-mask and cutoff tests. The ledger consists of
   (A, P, previous A, original X or 0, match). Require exactly 1,256
   keys and digest `ff448825d7f8a1becfbc53b8f15a1e0e86cfb145fd70f72e6dc5366585770bbb`.
   Require 598 scored, 658 unresolved and 397 distinct targets.
2. Take **all three** excluded S01 rows 52, 129 and 3514, with original
   `REC`, `Whale` and `TsTo` only. Do not use their disputed ending,
   length or shape to admit a return. Each row is tried separately,
   then all three jointly. On the frozen REC/role timeline restore
   their listed starts and recompute first start in [t,u+10] for
   **all** original decisions. If another retained start is earlier
   it wins. Keep original A, P, decisions, histories and models fixed.
3. For every changed original target, print original source locators,
   onset, role, decision, old/new delay and whether it was originally
   scored or unresolved. Report counts by date, class, REC and candidate;
   print unchanged/changed denominators and all misses. A target with
   no original X stays out of the 598-score metric, even if restored.
4. Verify listed onset/role in S19A for every restored row using same
   numeric role, lower-case first-six-character tag and |TsTo
   difference|<=0.002 s, inclusive. Require one unique match, otherwise
   label ambiguous and show all locators. Report raw first two gap
   differences for diagnostic purposes, not as an onset screen.
   Also compare row 3514's first four intervals to S01 row 3419,
   which is a view on another tag already reported by the commenter.
   Do not derive an offset or treat that second view as replication.
5. Define a conservative descriptive anchor subset before inspecting
   new counts: S01 A and P must each have exactly one same-tag S19A
   match with onset and ICI1/ICI2 differences <=0.002 s. Require the
   match to be reciprocal among **all** original S01 rows on that
   tag, same numeric role, same nonempty S19A Bout for A, P and any
   restored target. S19A rows need not have usable full shapes. List
   eligibility failures; do not change the primary frozen-score sample.
   This subset is our explicit check, not a promise to reproduce the
   commenter's 551/583 anchors under unspecified alternative details.
6. Fit the original two models on the original marked outcomes in
   the other dates exactly as in `analyze.forecasts`. Keep all fits
   fixed. Compute equal-date original and restored losses on the
   **same 598** cases. Report baseline and cue MSE, gain, every date
   and omission of each date's contribution without refitting.
   Compare to reported -0.00375730 within 1e-8; any mismatch must be
   traced and retained. Do not rescue a sign or refit a repaired model.
7. Negative controls: restoring the same starts to a role absent
   from all offers changes no targets or score; adding 30 s to them
   is a timing diagnostic only and may legitimately affect later
   decisions. Print it rather than demanding no change. No
   interpretation of shifted starts as recordings. Synthetic checks:
   restoring a start already retained must change zero targets;
   an earlier start inside a decision window changes the target;
   a start before the decision does not.
8. A separate program will use the parent's integer-time reconstruction
   and Cholesky model fit, build each timeline directly from original
   S01 starts with only the cutoff and excluded rows, merge restored
   starts and recount changed scored/unresolved keys. It must not
   import the primary follow-up until after its own calculation.
   Compare every restored target, date loss and overall gain to 1e-8,
   then directly reread the decisive source rows for the S19A match.

## Decision and stopping

`EXCLUDED ONSET REPRODUCED` requires the directly reconstructed changed
target, unique same-tag S19A onset/role support and agreement of both
scorers. A mismatch, ambiguity or absent independent calculation is
reported explicitly. A supported start corrects a coverage description,
not the original failed forecast's conclusion or the frozen baseline.
The original synthetic result and every earlier plan/output remain.

Stop after checking this comment. Do not reproduce its nine full
history replays, hunt new cutoffs or open a second PR. Update #5436
with credit, observed versus synthetic distinction, ledger entry in
place, commands and the strongest remaining uncertainty.

```sh
python -I experiments/match-coverage/recorded_onsets.py ../sperm-whale-dialogues.csv ../retag.csv
python -I experiments/match-coverage/recorded_onsets_check.py ../sperm-whale-dialogues.csv ../retag.csv
```

No manual scoring. Python 3.11+ standard library only. This plan is
committed before the new programs are scored, while the original
reported outcomes above have already been inspected.

### Implementation clarification, before the reproduction run

2027-01-01: compare decimal CSV times and raw intervals at integer
nanosecond precision (nearest, ties to even), with the inclusive 2 ms
limit equal to 2,000,000 ns. Numeric role equality uses decimal values.
The anchor link is reciprocal under the same onset/first-two-gap/role
rule among all original S01 rows on that tag, including excluded rows.
For each scenario the same-bout subset checks A and P and, only when
the target changes to a restored start, that restored target. Report
unchanged targets separately; no subset refits or additional score
are used to choose a preferred result. The primary metric continues
to use all and only the original 598 scored forecasts.
