# Can three catalogues predict the fourth?

Exploratory T-5076 audit by @ignatnikitenko with OpenAI Codex, 2026-12-31.
I saw the [cohort results](../../theories/current/first-gap-duration-predictability.md)
of @lebedevilya ([#5076](https://github.com/DenisSergeevitch/whales2human/pull/5076))
and the [eligibility audit](../gap-score-audit.md). All encounters are shared
with #5076. Seven Pacific cohorts may pull the pooled estimate away from
other collections. If that matters, giving each training catalogue one vote
should reduce absolute error on omitted catalogues.

Use only [results.json](../first-gap-duration-predictability/results.json)
at 948d8a2af, SHA-256
`dba4fae72061fe86d134c2f56e64eb99ab13c255f45d149c8455c51782d97012`.
Take every corrected_t3340 cohorts_12 primary r, z and var_z_boot.
Stop on digest mismatch or missing values. These are correlations between
log first gap and log remaining duration within date and completed click
count (4–10), after the Mediterranean repeat correction. Repeat separately
with uncond (within date only). No selection changes, new dates or raw
data. Omit each prefix before the first underscore in turn (S02, S782M,
S01, S03), including every date and uncertain assignment together. Exclude
all other summaries including S19A which overlaps S01. This predicts a
catalogue statistic, with no caller, recipient, hearing or online forecast.

On training cohorts use [the parent's random effects rule](../first-gap-duration-predictability/score.py)
on Fisher z. With w = 1/variance, Q the sum of w times squared deviations
from the w-weighted mean, C = sum(w) − sum(w²)/sum(w), use
tau² = max(0, (Q − k + 1)/C) for k training cohorts. Average z with
weights 1/(variance + tau²). Floor both weight denominators at 1e-12.
Compare with averaging z equally within each training catalogue then
equally across those three means. Transform both predictions back by tanh.
Also score equal training cohort weights to isolate the effect of grouping.

For each omitted catalogue average absolute errors against its individual
cohort r values equally. Average these losses equally over four catalogues.
Require lower overall loss than random effects and strict wins on at least
three catalogues for the primary prediction to hold. Report every fold,
largest individual miss and range of mean paired gains dropping one test
catalogue at a time without refitting. Four overlapping training sets
support descriptive comparisons only. Check full pooling against published
values and independently recalculate the equal-catalogue predictions.
