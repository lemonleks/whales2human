# Does a short opening interval forecast another tag's acceleration?

T-3818, exploratory by @TeaOwl with Codex, 31 December 2026.
Same July 1 and 5, 2017 Norway deployments as [#3818](../paired-foraging-four/plan.md).
H3 failed for next median interval. #4857 reports a negative association
within the same train. A gain on the other tag after controlling for
movement on both would distinguish a useful cross-tag predictor from
an own-train correlate. Known outcomes above, no new scores seen.
Use S299R at the parent hash and main 9fe4f7a0dc.

At the end of a B regular train, select the latest A regular train
ending 30 to 600 s earlier before any quality checks. Use #3818 H3
clocks and eligibility including the immediate predecessor and common
pre-sonar period, with no Focal filter. Require A first interval like
H1. Replace next median with log odba_rms in B's immediately following
mark, conditional on it being regular and starting within 600 s.
Require positive finite outcome. Abstain on missing predictors.

Fit ridge alpha 10 on the other date only with training standardization.
Compare own B features from H3, both histories as H1 (including A
median and motion), and adding log(A first / median interval).
Also score persistence of log B activity for positive B values.
Expect a negative coefficient. Use mean absolute error per test date.
On common rows compare with replacing the cue by the previous eligible
A train's opening from the same age window, refitting both.
As a backwards check use B's last completed regular activity before A
started as the outcome on the same features, excluding reuse of the
B anchor as that target. This is a diagnostic association only.

## What could this study detect?

Require lower error than both baselines and negative coefficients
on each date, better than older openings on both common panels and
greater gain than in the backward check. Otherwise retire or report
missing support if a comparison lacks ten distinct A trains per date.
Show recipient breakdown, equal weighting per A train, omission of
each A train from scoring, +/-10 s A clocks, 60 s minimum age and
parent click quality guard. Shared dive stage and repeated cues may
explain gains. A listed train does not establish reception. Next use
independent pairs with verified paths and continuous movement coverage.
