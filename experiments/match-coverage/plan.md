# Can an unmarked earlier return reverse the fixed T-380 score?

2026-12-31 · @linwetalion · **Exploratory sensitivity analysis.**

The closest result is [T-380](../../theories/failed/match-latency.md),
on exactly the same seven S01 dates. Its forward comparison scored 598
issued forecasts with marked returns, from 1,256 opportunities. Adding
an indicator that A copied B's previous rhythm increased equal-date
squared log-time error by 0.00159491. I have read that result and its
date table, including the 658 unresolved opportunities. I have not run
the new sensitivity. No encounter is reserved or described as unseen.

**Question:** could an earlier unmarked return change the sign of the
published comparison even among its 598 scored forecasts? A source
annotation is an upper bound on the first post-decision start, unless
coverage establishes that none was missed. This audits outcome
measurement, rather than trying another pause cutoff. An independently
verified earlier start is the observation that would distinguish
complete follow-up from the competing explanation of missed returns.

This study can quantify sensitivity of a fixed published score. It
cannot pass a translation progress check, estimate biological power,
exclude a listener response, or improve the failed forecast by tuning.

## Inputs, overlap and acoustic limits

Use only the pinned [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues),
Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), CETI/DSWP,
revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Article/Zenodo CC BY 4.0; standalone GitHub terms unclear; distribute
no source rows. Download outside the checkout. No audio or models.

All encounters overlap T-380, W03 and other work on S01. S19A
reannotations and S06 motion describe the same dates; neither is a new
sample. The six later spent dates, S04 and S05 are unused here.

| Date | Selected tag | Other views kept out of this calculation |
| --- | --- | --- |
| 2014-04-16 | 106a | 106b |
| 2014-04-24 | 114b | 114a |
| 2014-04-29 | 119b | 119a |
| 2015-03-02 | 061b | same-day S06/S19A views |
| 2015-03-19 | 078a | 078b, 078c |
| 2015-03-26 | 085a | same-day S06/S19A views |
| 2015-03-31 | 090b | 090a, 090c motion |

Read the [overlap ledger](../../SOURCES.md#which-recordings-overlap),
[data audit](../../.agents/skills/whale-data-audit/SKILL.md),
[acoustic validation](../../.agents/skills/whale-acoustic-validation/SKILL.md)
and [known faults](../../tools/known-faults.md) before scoring.

Times are seconds on one selected recording's clock. No cross-tag
offset is fitted. A and B are different local `Whale` labels, not
validated animals. Source separation, direct versus reflected paths,
received time at B, source motion and pre-cue movement are unverified.
Labels can restart in conversations, especially 061b. The frozen sample
retains that limitation: do not interpret a shared label across bouts
as a single whale. Anonymous fixed-score sensitivity is the claim.
The [pause guide](../../theories/current/pause-summary.md) stops another
biological pause test on these data; this audits a specific published
score and makes no new pause estimate. Issue #1062 was checked; no
contact, data request or field work is authorized or needed.

## Reconstruct the published decisions and predictions

Use T-380's [forward audit plan](../match-latency-audit.md#fix-the-decision-before-the-return)
and reviewed functions in `match_latency.py` and `match_latency_audit.py`.
The following rules are copied here so the inherited choices remain
explicit. Header is line 1; sort each REC by start, then source line.

* Select only the seven tags above. A coda starts at TsTo, has nClicks
  marks with ICI1 through ICI(nClicks-1), and ends at their sum plus
  start. Omit source lines 52, 129, 3514. End 106a at 30,625 seconds:
  omit later starts; an interval straddling the end has an unavailable
  ending/shape. Collapse marks less than 0.001 s after the last retained
  mark, preserving every later retained mark's original time. Count again.
* Usable shape: 3 through 12 clicks, all retained intervals in [0.02,
  1.5] s. Type is (count, R) if the largest gap is at most 1.5 times
  the median, otherwise (count, first largest gap's 1-based position).
  Median averages the middle two for an even number of gaps.
* For each usable A, u = A.end and decision t = u + 0.5 s. Require t
  within the recording stop. Consider every other role with a start
  strictly before t. Its latest such row P must be usable, end strictly
  before A.start, and start at most 30 s before t. Require immediately
  preceding same-role A row usable, ending no later than A.start and
  starting at most 30 s before A. No future row selects the role.
* Match is equality of A's type and P's type. Outcome X is the first
  B-labelled start in [t, u+10], regardless of shape or intervening
  other labels. No X means unresolved, never silence. Use y=ln(X.start-u)
  only on scored cases. Keep repeated predictions of a target; report
  counts and a secondary first-prediction-per-target analysis (earliest
  t, then smallest A line). Group target by REC and X source line.
* Baseline at u: ln(P.start-Q.start) for the preceding B row Q if usable,
  finished by u, and 0<P.start-Q.start<=30; otherwise ln(30), with
  missing flag. Shape switch Q/P is 0/1 when available, else 0.5.
  Add ln(max(.001,u-P.end)); preceding reply delay from P.start to
  latest other-role ending <=P.start, capped at 10 with missing flag
  when absent or >10, log-floored at .001; ln(1+B completions in 30 s);
  ln(1+all completions in 10 s); A count, ln duration, ln mean gap
  (floors .001); smoothed shares of A and P types among usable
  completions in [u-120,u], (count+.5)/(total+1). Add separate A/P
  regular-five-click indicators to both models. The full model adds match.
* Leave each whole date out. Standardize using training means and
  population SD (use 1 for zero SD); fit summed squared error with
  ridge penalty 1 on slopes, no intercept penalty, on other dates'
  marked outcomes only. No fitting or standardizing on held-out date.
  Predictions remain unbounded log seconds, exactly as in T-380.
  Primary gain = equal-date mean of baseline loss minus full loss.
* Verify all 1,256 decision keys against T-380's SHA-256
  `ff448825d7f8a1becfbc53b8f15a1e0e86cfb145fd70f72e6dc5366585770bbb`,
  and reproduce its 598 scores and both MSEs within 1e-8 before continuing.
  Keep and run the parent's future-masking and cutoff-insertion checks.

## Frozen-score sensitivity

Do not refit, change features, select new opportunities or claim that
the old decisions would remain the same under complete annotation.
An inserted mark can change a later history; that is precisely why
these are measurement sensitivities of fixed forecasts, not repaired
forecasts or latent fully annotated datasets. The 658 unresolved cases
stay outside the score and are explicitly reported.

1. For each scored opportunity permit its true first post-decision log
   delay z anywhere in [ln(.5), observed y]. Evaluate gain
   g(z)=(baseline-z)^2-(full-z)^2 at both endpoints. Their extrema
   give a conservative outer envelope for the equal-date mean. Different
   opportunities can overlap and share targets: do not call this envelope
   jointly attainable or a confidence interval. Report date tables,
   leave-one-date-out averages (fixed fits, no refit), and the secondary
   distinct-target selection. This separates sampling uncertainty from
   unknown observation coverage.
2. Construct coherent **start lists** for the frozen score, rather than
   only independent row-wise endpoint choices. Candidate one-missed-call
   times are t+0.001 s for every scored opportunity. Group by REC and B
   role; deduplicate identical candidates. A candidate represents a
   3-click call with gaps .02,.02 s. Reject it if its closed 0.04 s
   duration overlaps any recorded same-role call. Check against all
   retained calls, not only scored outcomes. Retain only candidates that
   precede at least one scored X while at/after its decision.
3. For **every** admissible candidate add that one start to the existing
   B-labelled start list. Recompute the first post-decision target for
   every frozen scored opportunity it affects, preserving REC and role.
   Evaluate fixed predictions on the new delays. Report number tested,
   min/max gain, whether either sign occurs, number of changed forecast
   outcomes for each extremum and source locators. A single concrete
   candidate with opposite sign disproves robustness of that score to
   one missed start. If none does, say only that this grid found none;
   do not claim a global minimum. No greedy search or tuned times.
4. Repeat each extreme with that synthetic start moved to another role
   absent from all frozen decisions. The score must equal the unchanged
   score: an irrelevant-start negative control. Never describe a
   synthetic return as an observed counterexample or an actual missing call.

Expected direction of the original hypothesis is positive gain (match
predicts faster response beyond history); its published forecast failed.
The new audit's verdict is `SIGN NOT ROBUST` only with an explicit
admissible one-start witness; otherwise `NO ONE-START REVERSAL FOUND`.
No biological null is accepted in either case. Stop after this audit,
even if the envelope spans both signs. No new timing threshold.

## Verification and outputs

Python 3.11+ standard library, from repository root:

```sh
python -I experiments/match-coverage/analyze.py /external/sperm-whale-dialogues.csv
python -I experiments/match-coverage/check.py /external/sperm-whale-dialogues.csv
```

The first script prints all counts, input and prediction fingerprints,
source locators, date scores, outer bounds and one-start extrema. An
independent implementation will reconstruct opportunities directly from
the CSV, fit with a different solver, and recompute witness effects by
merging sorted start lists. It must agree on decision keys, predictions
within 1e-7, the envelope and witness scores within 1e-8. Synthetic
checks cover equal predictions (gain always zero), a planted timing
advantage, the affine endpoint identity, changed shared targets and
wrong-role control. Publish aggregate output and original code only.
No new discovery-table row or progress change is anticipated.

### Implementation note before the first sensitivity score

Candidate starts, recorded starts/ends, decision times and cue ends are
rounded to integer nanoseconds (nearest, ties to even) for deduplication,
overlap checks and insertion comparisons. Inherited predictions and
observed log delays remain the original floating-point values. A changed
delay is computed from the integer start minus cue end. Both the
distinct-target subset and date deletions keep the full sample's
out-of-date fits fixed; neither is a refit. The independent path reads
decimal source times into nanoseconds directly.
