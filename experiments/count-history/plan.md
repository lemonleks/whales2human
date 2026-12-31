# T-896 audit · Can disputed history hide a useful cue?

@ivan-magda with OpenAI Codex, 2026-12-31. Exploratory. I inspected the published
scores, code, source ledger and pair file header/example before this plan.
No reserved data. See the [guide](../../theories/current/coda-choice-summary.md).

Closest is [T-896's target-only screen](../../theories/failed/heard-count.md)
on exactly the same S19A Dominica dates below. If disputed history masks a
useful cue, the refitted cue model should clear +0.02 bits per return after
screening both earlier calls and beat a future-call control, whereas shared
repertoire or overfitting can leave it behind either comparator.

This audits robustness of the published **score**, with no inference from a
miss about an absent response. [#5237](https://github.com/DenisSergeevitch/whales2human/pull/5237)
and [#5247](https://github.com/DenisSergeevitch/whales2human/pull/5247)
study count matches on overlapping returns, not this refit. No progress check.

## Fixed replay

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), original SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
All REC sections, whole dates held out together, including alternate views.
No other tags, S01 reannotations or later dates enter. No independent sample.

| Date | sw tags |
| --- | --- |
| 2014-04-16 | 106a,b |
| 2014-04-24 | 114a,b |
| 2014-04-29 | 119a,b |
| 2015-03-02 | 061b |
| 2015-03-19 | 078a,b,c |
| 2015-03-26 | 085a |
| 2015-03-31 | 090a,b |

Follow [T-896](../omnibus_form.py) literally. Within Tag and literal REC sort
by TsTo seconds then CSV line (header 1). Focal 1.0 is B, 0.0 pooled A,
skip others. End = start plus first nClicks−1 ICIs summed if complete and
positive, else Duration. No offsets. At first mark of B's Q predict total
count class (≤3,4,5,6,7,≥8) given previous B call P ended in (0,30] s
before Q. Take P2 immediately before P if present even across long gaps.
A cue is latest end strictly between P end and Q start (higher line wins
ties). Overlap with P allowed. Keep no-cue cases. These are retrospective
boundaries and local labels, with no guarantee of online availability,
attachment, separate sources, direct arrivals or hearing.

1. Reproduce target-only removal. Flag both B rows on different tags of a
   date for equal nClicks and all corresponding first nClicks−1 ICI
   differences strictly below .002 s (equal vector lengths). Remove flagged Q.
2. Primary change, also drop if P or P2 flagged, in training and test.
   Never splice gaps. Count losses in Q, P, P2 order.
3. Stress test, union flags with both endpoints of every S19A pair in
   [T-3074](../../tools/coda-pairs.md) where both are B, including partial
   matches. Repeat step 2. These are exclusion diagnostics using full tables,
   never real-time features.

Refit [original models](../omnibus-form-plan.md) leaving each date out.
M1 uses P and P2 class indicators, P2 missing indicator, natural logs of
gap and P duration, log(1 + A starts in [Q−60,Q)), no-cue indicator.
M2 adds cue class indicators, log duration, class match to P and log delay
from end. Control adds instead to M1 the same block for first A start in
(Q,Q+30] (lower line first), delay from Q to start and missing indicator.
Absent blocks zero. Floor durations and A delays at .001 s. Standardize
on training rows (population SD, replace zero by one). Six-class logistic
regression, first class reference, L2 half squared norm with weight 1,
**.001 on intercepts as coded**. Zero start L-BFGS-B, max 5000, gtol 1e−9,
other SciPy defaults.

Report mean log2 probability gain over M1 by date then equal-date mean,
number of positive dates and worst row per date. Require primary ≥.02,
above control, and positive after omitting each date score without refit.
Missing date or fit failure is inconclusive. To separate test selection
from training effects also evaluate step 1 fits on step 2 test rows.
Independently reconstruct exclusions from CSV. Run
`OPENBLAS_NUM_THREADS=1 python3 -I experiments/count-history/audit.py "$S19A"`.

[T-3378](../../theories/failed/count-at-entry.md) already showed why a visible
prefix and a completed catalogue can disagree. Do not interpret this replay
as a deployable forecast. Next test would require localized callers, causal
boundary detection and full follow-up on fresh dates.

## [Known faults](../../tools/known-faults.md)

Isolate the double-credit change. Keep shared marks, odd, missing (52/129),
duplicate and joined clicks as published, including possible echoes. Retain
sw106a after release and loudness-based labels only as table roles. Never
infer silence from missing surface annotations. Group second tags and both
date conventions by deployment day above. Use relative times only, no
wall-clock or movement joins, no Whale IDs, IPI, sw133b or notebook.
The link stress uses merged S3092L SHA-256
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b.

Synthetic check before replay: repeat balanced 4/5 targets for each date,
same P and timings. A always five should tie M1. A equal to Q should win
against M1 and constant future calls. These test the fitted contrast only.
