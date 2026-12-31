# The shortest gap and the pace of the whole coda

31 December 2026, T-5199, [#5199](https://github.com/DenisSergeevitch/whales2human/pull/5199), @antonakulov with Codex. Exploratory sensitivity analysis of
[T-4569](../../theories/current/min-ici-refractory-floor.md) by @lebedevilya
([#4569](https://github.com/DenisSergeevitch/whales2human/pull/4569)).
[Plan](plan.md) frozen in `4293d0c9b1` before scoring. [Full numerical output](summary.txt).

**FAIL for persistence after tempo normalization.** The original excess slope
reproduces at −0.33874. Once each gap is expressed relative to the average gap
in its own coda, the estimate is +0.03046. The lower confidence bound, −0.03828,
exceeds the prespecified half-effect threshold of −0.16937. Under this model
the interval excludes a negative effect as large as half the published point
estimate. Smaller effects remain possible.

## What changed

A coda with more clicks gives more chances to observe a short gap. T-4569
accounts for this by subtracting the expected log minimum of as many
independent draws as there are gaps, drawn from all gaps in that cohort.
This also compares fast and slow calls against the same distribution. A common
multiplier on every gap changes the minimum by precisely that multiplier.

We divided every gap by its coda mean and rebuilt the reference from those
ratios, including in every date resample. Both the observed minimum and its
comparison now ignore a uniform rescaling of any coda. We retained the
original within-date regression on log gap count and the DerSimonian-Laird
random-effects pooling. All 12 cohorts qualified, with 31,374 codas of 4–10
clicks on 425 cohort-days, 360 with variation in click count. These are
cohort-day counts. Dates can recur across cohorts.

| Adjusted minimum | Pooled slope | 95% CI | Two-sided p | Negative cohorts | Omitting one cohort |
| --- | ---: | --- | ---: | ---: | --- |
| Original seconds | −0.33874 | −0.56987 to −0.10761 | 0.00407 | 9/12 | −0.43991 to −0.27582 |
| Divide by mean | +0.03046 | −0.03828 to +0.09920 | 0.38515 | 8/12 | +0.00565 to +0.04179 |
| Divide by median | −0.03822 | −0.14548 to +0.06905 | 0.48497 | 7/12 | −0.07598 to +0.01389 |

The primary fit passes the negative-cohort count alone. Each of the eight
negative cohort estimates has a date-bootstrap interval spanning zero.
The Galápagos estimate is −0.21963 (−0.49766 to +0.00856). Pacific RI and
Hellenic estimates are +0.344165 and +0.314035. Heterogeneity remains high
(I² 79.3%, originally 96.1%). Even the choice of scale matters locally.
The Hellenic estimate is −0.648055 under median normalization.

The paired shift is +0.36226 (95% CI +0.14196 to +0.58256, p = 0.00127).
This uses differences within cohort and bootstrap draw, then estimates
weights for those differences. Subtracting two pooled estimates uses
different weights. The half-effect benchmark treats the published estimate
as fixed. The paired analysis accounts for joint sampling variation.

### One numerical difference in a secondary diagnostic

The original pooled slope, interval and p, and all cohort slopes and bootstrap
SEs pass the replay tolerance. For S02_PO the date sign-flip p is 0.000300
here versus 0.000100 in the parent JSON. Draws 8,043 and 8,333 assign all
15 dates positive signs and must tie the observed sum. With the parent's
saved expectations and Python 3.15, sequential addition on those draws gives
71.71983153247145 in absolute value, while the built-in sum for the observed
statistic gives 71.71983153247146. The difference exceeds the 1e-15 tolerance.
Both reconstructions use the same summation method on both sides of the
comparison and count the two ties. This diagnostic has no role in the pooled
Wald test or the decision. The other 12 baseline sign tests, including S19A,
and all 13 baseline bootstrap intervals and leave-one-date-out ranges agree
at the precision shown.

## Do other intervals shorten too?

| Log outcome in seconds | Pooled slope | 95% CI | Negative cohorts |
| --- | ---: | --- | ---: |
| Minimum | −0.72481 | −0.95222 to −0.49740 | 11/12 |
| Arithmetic mean | −0.49330 | −0.71995 to −0.26665 | 10/12 |
| Maximum | −0.31326 | −0.50779 to −0.11872 | 9/12 |
| Maximum less its own independent-draw expectation on the log scale | −0.59248 | −0.80229 to −0.38268 | 11/12 |

All three unadjusted slopes are negative together in nine cohorts. In Pacific
FP the maximum rises, in REG both mean and maximum rise, and in the Hellenic
sample all three rise. The maximum is informative because taking more draws
alone tends to increase it. The joint pattern supports a whole-coda tempo
component. It leaves room for changes in shape. Even the unadjusted log
minimum-to-mean ratio declines in all 12 cohorts (pooled −0.21255).
Only after accounting for the extra opportunities to draw a small ratio does
the pooled negative slope disappear.

## Separate Dominica focal labels

[S19A](../../SOURCES.md#s19a-retagged-deployment) overlaps S01 and never enters
the pool. We applied the [four screens](../../tools/known-faults.csv) separately
to the retained rows and then together. Both numeric columns are adjusted
log-minimum slopes, each with its own refitted reference.

| Exclusion | Flagged focal before filters | Removed | Left | Seconds | Divide by mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0 | 0 | 1,224 | −1.04670 | +0.09127 |
| sw14_106a after 30,625 s | 25 | 24 | 1,200 | −1.00462 | +0.10771 |
| Both tags claim the call | 102 | 51 | 1,173 | −1.03713 | +0.08186 |
| Joined calls | 9 | 2 | 1,222 | −1.09433 | +0.09088 |
| Repeated click | 11 | 0 | 1,224 | −1.04670 | +0.09127 |
| Union | 146 | 77 | 1,147 | −1.04187 | +0.09828 |

The duplicate screen had already removed one side of each disputed pair.
None of the focal [repeated-click rows](../s19a-rows/rows.csv) survived
the parent filters. Exclusion does not measure what splitting or repairing
calls would do. After the combined screen 12 of 13 tag-days contribute
within-day variation, down from 13. The seconds slope retains its sign
(bootstrap interval −1.45995 to −0.64905, sign-flip p = 0.01150).
For ratios the interval is +0.00749 to +0.22743 but the sign-flip p is
0.08739. These procedures differ, especially with few dates. There is no
separate claim of a positive effect or verified wearer identity.

## Interpretation and next test

The original seconds result stands for its specified comparison. That
comparison alone cannot isolate a mechanism specific to the shortest gap.
Dividing by a sample mean also couples the gaps, which must sum to the gap
count. Independent draws from a pool of ratios need not obey this constraint.
A stronger null would generate entire calls of the observed lengths and
normalize every simulated call before taking its minimum. Test that contrast
on independent dates with known callers and comparable timing resolution.

This is a retrospective reanalysis of the same labels, with the same 15 ms
threshold, coarse Pacific measurements, possible annotation errors, truncation
in Dominica and repeated animals. Date resampling within cohorts cannot remove
all dependence between them. The normal random-effects intervals rely on
these 12 groups and the parent weighting model. No new encounters, listening
test, physiological floor estimate or change to the discovery table or bar.
The audit covers the full endpoint only. It leaves the original terminal-gap
and Pacific subset analyses as published.

## Offline replay

Obtain the following five original tables outside Git under the relative
names in the [plan](plan.md). Each source entry records the researchers,
release and terms. Use the parent cache layout. Neither script downloads data.

| Source and credit | Original table |
| --- | --- |
| [S02](../../SOURCES.md#s02-pacific-codas), Hersh et al. and Pacific teams | [Pacific v2](https://osf.io/download/9hwmj/?version=2) |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh et al. and Mediterranean survey teams | [Analyzed codas](https://osf.io/download/hvj6k/) |
| [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., Project CETI and Dominica Sperm Whale Project | [DominicaCodas](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) |
| [S03](../../SOURCES.md#s03-galapagos-codas), Beguš | [Galápagos](https://osf.io/download/tgn2u/) |
| [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al., Dominica Sperm Whale Project | [Retagged table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) |

From the repository root, Python 3.11+ standard library, single process.
Set `WHALES_DATA_DIR` if using another directory. Both comparisons should
exit zero.

```sh
cd experiments/min-ici-tempo-norm
export WHALES_DATA_DIR="$HOME/whales2human-inputs"
OMP_NUM_THREADS=1 nice -n 10 python3 -I -B analyze.py | cmp - summary.txt
OMP_NUM_THREADS=1 nice -n 10 python3 -I -B recount.py | cmp - summary.txt
```

[Analysis](analyze.py) accumulates the jumps of a weighted polynomial of
tail probabilities. [Recount](recount.py) parses the original rows again,
centers both variables within day and integrates survival probabilities over
log-gap spacings, using negated logs for maxima. Both verify the plan and
ten inputs before scoring. The parent JSON supplies verification targets only.
The summary reports `seconds`, `mean` and `median` for the three adjusted minima,
`change` for the paired shift, `average` for log mean in seconds, `max_adj`
for adjusted maximum and `ratio` for the log of the minimum-to-mean ratio
before order-statistic adjustment. Cohort limits use 2,000 date
resamples. Sign tests use 10,000 date flips. LODO and LOCO omit one effective
date or one cohort at a time. No rule changed after scoring.
