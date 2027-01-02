# At click two, how long does the coda still run?

**By the rule fixed in advance, the first gap forecasts the time left better than the training mean, over the catalogued codas of twelve cohorts that reached click two.** Pooled skill is 0.191 (95% interval 0.160 to 0.227): the mean squared error goes from 0.127 to 0.103 s². Skill is above 0 in 9 of 12 cohorts, the fewest that the rule allows. **For codas that ended at click two or had three clicks the forecast is worse than the mean.** That split was described after scoring.

Exploratory, on catalogues whose 4 to 10 click codas were already scored. No new discovery. @lebedevilya with an AI agent · [#5491](https://github.com/DenisSergeevitch/whales2human/pull/5491) · [Plan](plan.md), committed before any number of this question · [Scorer](score.py) · [Check](check.py) · [Results](results.json) · [Input hashes](inputs.sha256)

## Why

[T-5076](../../theories/current/first-gap-duration-predictability.md) scored completed codas of 4 to 10 clicks, chosen by their final count. At click two that count is not known. [T-5078](../gap-score-audit.md) by @loglapa asked to test all eligible prefixes. Here every catalogue row of the same cohorts with a first gap of at least 15 ms that passes the record rules is in, whatever its final count. The target is the length of the coda minus the first gap, in seconds. It is 0 for a coda that ends at click two. The forecast is a straight line in the first gap, fitted on the other recording dates of the cohort.

## Result

Skill is 1 minus the error of the forecast over the error of the training mean. Each date has equal weight.

| Cohort | Codas | Dates | Skill, squared error | 95% interval | Skill, absolute error |
| --- | ---: | ---: | ---: | --- | ---: |
| Pacific FP | 1,836 | 22 | −0.009 | −0.023 to 0.004 | −0.007 |
| Pacific PALI | 2,118 | 15 | −0.006 | −0.016 to 0.005 | 0.002 |
| Pacific PO | 1,863 | 13 | 0.075 | 0.046 to 0.113 | 0.007 |
| Pacific REG | 8,286 | 50 | 0.252 | 0.205 to 0.298 | 0.137 |
| Pacific RI | 1,770 | 19 | 0.032 | −0.063 to 0.113 | 0.024 |
| Pacific SH | 3,913 | 41 | 0.066 | −0.027 to 0.152 | 0.077 |
| Pacific SI | 1,065 | 14 | −0.026 | −0.048 to −0.010 | −0.018 |
| Mediterranean BAL | 2,550 | 71 | 0.608 | 0.525 to 0.678 | 0.449 |
| Mediterranean HEL | 2,299 | 41 | 0.312 | 0.219 to 0.392 | 0.226 |
| Dominica EC1 | 7,311 | 91 | 0.651 | 0.560 to 0.731 | 0.540 |
| Dominica EC2 | 948 | 6 | 0.128 | −0.041 to 0.229 | 0.118 |
| Galápagos 2023 | 682 | 23 | 0.020 | −0.009 to 0.046 | 0.024 |
| **Twelve together** | **34,641** |  | 0.191 | 0.160 to 0.227 | 0.206 |
| S19A wearer, apart | 1,265 | 14 | 0.586 | 0.398 to 0.820 | 0.543 |

- The interval lies above 0 in five cohorts (PO, REG, both Mediterranean, Dominica EC1). It holds 0 in six. For SI it lies below 0.
- With any one of the four catalogues left out, pooled skill stays above 0: from 0.138 without S01 to 0.376 without S02.
- Median skill of the cohorts is 0.070.
- Against the rule "same tempo" (the time left is a fixed multiple of the first gap) pooled skill is 0.406 (95% interval 0.354 to 0.455). By the plan the forecast beats it. This is pooled: in REG alone the interval holds 0.
- S19A shares recordings with Dominica and has no part in the pooled numbers. There the interval of the difference from the same-tempo rule holds 0.

## By final count, described after scoring

The same forecasts, nothing refitted. No intervals. These errors weigh the dates that have such codas.

| Final clicks | Codas | Squared: mean | Squared: gap | Squared: tempo | Absolute: mean | Absolute: gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2, ends at click two | 117 | 0.245 | 0.335 | 0.851 | 0.490 | 0.505 |
| 3 | 3,261 | 0.183 | 0.202 | 0.456 | 0.373 | 0.377 |
| 4 to 10 | 30,636 | 0.118 | 0.096 | 0.129 | 0.243 | 0.189 |
| above 10 | 622 | 1.686 | 1.643 | 1.829 | 0.946 | 0.939 |
| unclear | 5 | 0.087 | 0.025 | 0.187 | 0.274 | 0.141 |

Only 117 codas ended at click two: 109 in SH, 6 in Dominica EC1 and 2 in Galápagos. Most codas (30,636) have 4 to 10 clicks. The pooled result does not show that the first gap helps with very short codas.

## Fixed sensitivity runs

Each changes one thing and by the plan none can change the verdict. On the twelve cohorts pooled skill is 0.178 with the logarithm of the gap in the forecast (10 cohorts above 0), 0.191 with exact repeats kept, 0.175 with the coarse days kept and 0.189 with every Mediterranean `codacontam` (9, 9 and 9 cohorts above 0). The run that keeps only rows whose gaps and length agree left out no row of the twelve cohorts, so it tests nothing. S19A without the lines with a shared click: skill 0.601, 1,126 codas.

## Which rows are in

Of 38,934 rows of the four tables, 34,641 are in. Left out: 2,602 on the 21 Pacific days with coarse timing (whole days), 682 of other clan labels, 445 second-tag copies, 412 Mediterranean rows not marked clean, 50 exact repeats, 37 without a usable date, 30 marked twice, 26 with a first gap under 15 ms and 9 without a second click.

## Note on a rule settled while coding

1 January 2027, before any run on the data: the plan says both that 0 means no gap and that a click under 1 ms after the one before is not a click. In S01 and S19A a 0 that stands before a further gap is therefore added up as a doubled click. The programs have not changed since the first run on the data.

## Limits

- **Not a live forecast.** A row exists only because somebody marked a whole coda.
- **Codas that stop at click two are mostly missing.** Eight of the twelve cohorts list none (FP, PALI, PO, REG, SI, both Mediterranean and Dominica EC2) and RI lists one. Whether that is the whales or the catalogue is not known here.
- Squared error lets long codas and dates with long codas weigh most. Absolute error is beside it and has no part in the rule.
- The gap may name the type of coda and not its tempo. Nothing here separates the two.
- Second-tag copies of codas with one or two clicks can remain, and near repeats stay in.
- `DominicaCodas.csv` holds no coda above 10 clicks.
- The skill here is not comparable with the `R²` of T-5076: other rows, other target, other error.
- No claim about listeners, meaning or cause.

## How to repeat

Put the five files of the plan in one folder with subfolders `S01/`, `S02/`, `S03/`, `S782M/`, `S19A/` and run from the root, with the commands in the [index](../README.md#the-opening-gap-at-click-two-over-every-coda). [check.py](check.py) has its own reader and fit and recomputes the skill of the twelve cohorts, the pooled skill and the skill against the tempo rule. It does not recompute intervals, S19A or the sensitivity runs. Data: Sharma and colleagues ([S01](../../SOURCES.md#s01-dominica-dialogues)), Hersh and colleagues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects)), Beguš ([S03](../../SOURCES.md#s03-galapagos-codas)), Assayag and colleagues ([S19A](../../SOURCES.md#s19a-retagged-deployment)). Known faults were found by the people named in the [plan](plan.md#known-faults-left-out-from-the-start). No rows are copied here.
