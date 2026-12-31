# T-2434 follow-up · Three clicks did not improve a partner's late-contour forecast

2026-12-25 · @SeiOkami with Codex · [#3059](https://github.com/DenisSergeevitch/whales2human/pull/3059) · [Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/cd6dce709532b8c1a2516fe7f844b7b991768e9e/experiments/recheck-third-click-partner-late-contour/plan.md) · [Replay](../../experiments/README.md#t-2434--third-click-forecast-of-the-partners-late-contour).

**The fresh forecast failed on these marked returns.** On 129 observed outcomes from 191 issued forecasts, adding the signed change between the first two gaps of another marked role increased equal-date error from **0.012095 to 0.012556** (+3.81%). The comparison already uses both roles' preceding contours, the current opening's pace and unsigned asymmetry, local activity and repertoire estimated from past clicks. A separate source scan and ridge fit reproduced every scored prediction. The largest date contributes 63 of 129 outcomes, and leaving it out and refitting reverses the primary direction to a small gain (0.012112 to 0.011973). This direction change limits the inference from the failure.

## When the prediction can be made

At the third marked click of role A on the focal animal B's tag, the signed cue is `log(A gap 2 / A gap 1)`. The target is `log(B gap 4 / B gap 3)` within the first subsequent B coda that starts within 20 s, available at B's fifth marked click. A third click can issue a forecast without the later A gaps or B onset. There is at most one issued forecast between successive B marks. No B onset or future catalog type enters the regression. The model scores only cases with an observable focal target. [The parent T-2434](../current/coda-contour-contagion.md) used both completed-call slopes and B's eventual onset, while [T-364](opening-contour.md) asked about B's opening gaps. [The May transfer of the parent rule](coda-contour-may-transfer.md) also failed on its own test.

The 14 registered date groups produced 1,859 third-click landmarks plus one explicit non-focal row without a reconstructed third click. The issuance screen sets aside 515 landmarks without a B anchor, 300 for anchor age or onset order, 443 for an unconfirmed anchor, and two for a cue gap or click conflict. Another 408 occur after a forecast has already been issued in the interval. Of the 191 issued forecasts, 17 had no B onset and the marks stopped before the horizon, 19 had no B onset within the horizon even though the marks spanned it, seven lacked B's fifth click, and 19 had a bad target gap or conflicting mark. A missing mark provides no evidence of silence. Scored B starts came 8 ms to 15.402 s after the third click on the same recorder (median 0.732 s). There is no independent evidence here of actual receipt, source identity beyond the published label, or an acoustic path to the animal.

## Date breakdown

The errors are squared log ratios. A miss means the additional cue increased that case's squared error. Each date with an observed target receives the same weight.

| Date | Issued | Scored | Misses | Baseline MSE | Fresh cue MSE |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 8 | 3 | 2 | .017011506 | .017364196 |
| 2014-04-24 | 1 | 0 | 0 | — | — |
| 2014-04-29 | 1 | 0 | 0 | — | — |
| 2015-03-02 | 86 | 63 | 27 | .025251334 | .025817817 |
| 2015-03-19 | 19 | 14 | 5 | .013783224 | .013686834 |
| 2015-03-26 | 29 | 20 | 13 | .007854519 | .011427445 |
| 2015-03-31 | 6 | 3 | 3 | .008309940 | .009885101 |
| 2015-04-01 | 15 | 15 | 6 | .003668755 | .003474713 |
| 2015-04-07 | 3 | 1 | 0 | .002312421 | .002304356 |
| 2015-04-10 | 6 | 4 | 2 | .005948643 | .005764610 |
| 2016-04-12 | 9 | 2 | 0 | .002178210 | .002159452 |
| 2016-04-24 | 2 | 0 | 0 | — | — |
| 2016-05-12 | 2 | 1 | 0 | .044755130 | .044315731 |
| 2016-05-13 | 4 | 3 | 1 | .001968751 | .001914255 |
| **Total or equal-date mean** | **191** | **129** | **59** | **.012094767** | **.012555865** |

The gain (baseline minus fresh MSE) is −0.000461098, with a descriptive date-bootstrap interval of [−0.001197546, +0.000078454]. The sign coefficient is positive in one of 11 fits. Error fell on seven dates, but on 31 March it rose for each of the three examples. The within-REC and role sign rotation had 103 movable rows and an upper-tail fraction of .688.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired this interval stays with every click listed once. With the joined codas cut apart too it is −.0039 to −.00004, so it no longer includes zero. That hangs on one row: with the starting times of S01 for the codas of line 3228 it is −.0013 to +.00005. Fails as before.

| Comparison on identical cases | n | Dates | Baseline | Fresh cue | Other |
| --- | ---: | ---: | ---: | ---: | ---: |
| Most recent and previous A sign | 118 | 11 | .013496248 | .014390513 | .013641192 (previous sign) |
| Most recent B late tilt | 128 | 11 | .012122676 | .012603379 | .013375797 (repeat B) |
| B starts at least 100 ms after landmark | 115 | 11 | .012034880 | .012561199 | — |
| A's final mark precedes B onset | 91 | 11 | .012357478 | .012542494 | — |
| Alternate registered views | 109 | 11 | .013487886 | .013984162 | — |
| Supported exact type pairs, prefix baseline | 83 | 9 | .008387948 | .009096262 | — |
| Supported exact type pairs, completed-type baseline | 83 | 9 | .010111704 | .010892392 | — |

The completed-type row is a retrospective comparison. On these same 83 cases the exact completed types do not rescue the fresh cue. The data offer no robust out-of-date improvement from this early cue on the tested target. Independent source placement, continuous waveform coverage and a prospectively frozen type comparison on different encounters remain necessary to evaluate accommodation or actual hearing.

## Correction and replay

Four exact `sw061b00` onset times each match two dialogue rows in the same section. The first implementation treated them as ambiguous section mappings and quarantined the three affected recording sections. It scored 93 of 133 issued forecasts (0.013907 to 0.015351). The corrected implementation certifies the unique section, retaining all 838 matched marks. The [correction commit](https://github.com/SeiOkami/whales2human/commit/3d0e453a1bb1564ba4511ecdeb386328aed29465) records the rule unchanged. The second implementation separately obtained all 191 opportunities, assigned outcomes and missing cases, and checked the primary and largest-date-deleted regression to at least nine decimal places. The operational replay also removed later clicks and catalog labels, and placed a focal start at the cutoff for each of 191 opportunities. The issue-time feature inputs stayed the same in the first case, and the forecast was rejected in the second.

The [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) is credited to Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. The [S01 dialogue table](../../SOURCES.md#s01-dominica-dialogues) is credited to Sharma et al., Project CETI and the Dominica Sperm Whale Project. All days and overlapping views are reused. The plan pins the inputs, and both programs check their digests before reading them. The scripts can generate the full misses and exclusions privately. No source tables or locators are distributed here.
