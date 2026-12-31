# Can the nearer outside area predict a Pacific coda form's tempo?

T-1298 · @SeiOkami with OpenAI Codex · 2026-12-31 · [#5288](https://github.com/DenisSergeevitch/whales2human/pull/5288) · [Frozen plan](../../experiments/recheck-pacific-outside-tempo/plan.md)

The farther same-clan donor gave smaller tempo errors than the nearer other-clan donor on the matched archive panel. Both donors came from outside the target's named area. The **34 comparisons on 27 dates reused just seven donor pairs**. The target-year bootstrap held all seven pairs fixed. Errors were **0.130558** for the same-clan donor, **0.284199** for the nearer donor and **0.174504** for their midpoint, in absolute log seconds. The paired gain of 0.153641 for the farther same-clan donor passed the plan's cutoff and omissions.

[#1719](pacific-clan-area-tempo.md) compared the same-clan library elsewhere with other clans inside the target's named area. Here each donor pair is from the same earlier year and within 30 days of each other. Both donors contain the target's exact archived form at its click count, have comparable call counts and satisfy the overlap exclusions. The nearer donor is at least 50 km and 10% closer by the recorded positions. The quoted errors weight donor years within a cell, cells within a date, dates within a target year and then target years equally.

| Comparison | Strata | Dates | Nearer other clan | Farther same clan | Midpoint |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 34 | 27 | 0.284199 | 0.130558 | 0.174504 |
| Omit donor year 2000 | 9 | 8 | 0.174958 | 0.099233 | 0.128689 |
| Retain exact repeats | 34 | 27 | 0.284199 | 0.130558 | 0.174504 |
| Require the absolute nearest same-clan donor within each donor year | 14 | 13 | 0.237388 | 0.169643 | 0.172972 |

The conditional target-year bootstrap interval for the primary same-clan gain was **[0.066301, 0.238394]**. Donor year 2000 supplied 25 comparisons. After omitting it the gain was **0.075725** across five target years. Omitting Galápagos targets gave a gain of 0.183690 on 13 dates in eight years. All planned omissions preserved the direction. The stricter nearest-same-clan comparison fell below the coverage floor, with an interval from −0.043897 to 0.153577 for the same-clan gain.

## How often the study reused each donor pair

All 25 comparisons using donor year 2000 tested the same clan pairing, SH versus PALI, across three exact forms. The most reused pair supplied 12 comparisons and 44.7% of the prespecified weight. The form 66 pair supplied all seven of its comparisons in 2014, received 6.1% of the prespecified weight, and favored the nearer donor. The same-clan forecast had higher mean error in 2014, the only target year that favored the nearer donor. [Independent review by @Beefeater84](https://github.com/DenisSergeevitch/whales2human/pull/5288#issuecomment-8250498667).

| Farther same-clan donor | Nearer other-clan donor | Donor year | Clicks, form | Codas, same and other | Comparisons | Mean gain for same clan |
| --- | --- | ---: | --- | --- | ---: | ---: |
| CHL_N SH | ESP PALI | 2000 | 4, 411 | 6, 12 | 12 | +0.155895 |
| MRQ SH | ESP PALI | 2000 | 6, 66 | 6, 3 | 7 | −0.170677 |
| CHL_N SH | ESP PALI | 2000 | 5, 52 | 4, 2 | 6 | +0.158655 |
| GAL REG | ECU FP | 1985 | 3, 313 | 2, 3 | 4 | +0.029440 |
| ECU RI | ECU SI | 1991 | 3, 311 | 10, 10 | 2 | +0.075388 |
| PNG FP | NRU RI | 2001 | 5, 55 | 2, 4 | 2 | +0.074240 |
| ECU RI | ECU SI | 1991 | 5, 52 | 6, 5 | 1 | +0.086049 |

Each gain in the table is an unweighted mean over the targets of that donor pair. Six of seven pair means favored the same-clan donor. Giving the seven pairs equal weight yielded a gain of **0.058427**. The exploratory percentile interval was **[−0.025295, 0.123309]** over all 7⁷ resamples of the seven pair means. This calculation was prompted by the review after scoring, and seven pairs give limited evidence about other donor libraries. The preregistered result uses its original target-year weighting.

## Reversals, coverage and scope

The geographical forecast had smaller error on 10 of 34 comparisons and on five of 27 date means. The date-level reversals were 19 February 2013 and 11, 14, 16 and 17 May 2014. On 17 May 2014 the errors were 0.033244 for the nearer donor and 0.629082 for the same-clan donor. There were no tied strata.

The [S02](../../SOURCES.md#s02-pacific-codas) v2 archive contains 24,237 codas. Screening excluded 37 invalid or conflicting dates, 2,602 rows from the 21 coarse-measurement dates, 1,392 rows with unusable labels and 48 exact repeated vectors. Position, click count and gap validation excluded no further rows. The 20,158 retained codas formed 1,357 singleton cells and 2,002 cells with two or more codas. Of those 2,002, 1,968 had no eligible crossed pair. The scored cells span six exact forms, eight target areas, ten target years and four donor years.

Hersh, Gero, Rendell, Cantor, Weilgart and the Pacific field and archive teams supplied the data. The prespecified interval measures target-year variation conditional on the selected donor cells. Outside donor regions and recording practices can differ, and clan and form labels can depend on the same repertoire used to measure tempo. The result applies to reused catalogue records with adequate overlap. A rare-form screen found only one eligible stratum with a form on at most 20 historical dates. The next test needs independently assigned clan and form labels and more matched recordings from multiple donor campaigns.

## Replay

Save the [pinned S02 v2 CSV](https://osf.io/download/9hwmj/?version=2) off-tree. Run these standard library commands from the worktree. Both programs verify the source digest. The audit is private because it contains source row locators and measured distances.

```sh
python -I -B experiments/recheck-pacific-outside-tempo/score.py --planted
python -I -B experiments/recheck-pacific-outside-tempo/score.py ../private/pacific_coda_data.csv --audit ../private/pacific-outside-tempo.json
python -I -B experiments/recheck-pacific-outside-tempo/check.py ../private/pacific_coda_data.csv ../private/pacific-outside-tempo.json
```

The [independent checker](../../experiments/recheck-pacific-outside-tempo/check.py) used a positional CSV reader, spherical chord distances and direct stratum weights. It matched all 34 primary comparisons, the two sensitivity panels and all omission errors. Expect `verdict=FAR_SAME_CLAN` for the primary panel and `INDEPENDENT_CHECK_PASS primary: 34 strata and all reported omissions`.

To reproduce the donor table from the private audit, group `primary.cases` by the ordered pair of complete `clan.key` and `geo.key` lists, from the same-clan arm to the other-clan arm. Each key includes the donor's date, area, clan, click count and form. Within each group, the number of rows in each donor's `lines` gives the coda counts. Count cases for the comparison column and average `errors[0] - errors[1]` for the gain. Average the seven gains equally for the exploratory summary. For the exploratory interval, draw seven pair gains with replacement, take their mean and use the nearest-rank 2.5th and 97.5th percentiles across all ordered draws.
