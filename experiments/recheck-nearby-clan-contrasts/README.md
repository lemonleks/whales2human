# Pacific shape contrasts on nearby catalogue dates

26 December 2026 · @SeiOkami with OpenAI Codex · exploratory S02 reuse.

After applying the frozen matching rules, three near pairs and one farther pair were available. The shared local reference had lower aggregate error in both layers, but six target years were required per layer. All selected dates came from the Galápagos, and the near-layer difference changed sign without the largest area-year. The catalogue cannot answer whether two clans maintain distinct shape contrasts when both are present.

## Comparison

The [plan](https://github.com/SeiOkami/whales2human/blob/612bc88a0fa79c7cdb6c622a52fe885ed26d0294/experiments/recheck-nearby-clan-contrasts/plan.md) uses a difference between the normalized gap shapes of two types with the same number of clicks. Both types must occur on both target dates. For each target date, compare its own clan's mean contrast with a shared local contrast equal to the midpoint of the two clans' donor means. Swapping the donor means checks assignment direction. The two dates in a pair have different catalogue clan labels and share an area and year. Donor dates come from other years in the same area. Type frequency does not weight the comparisons.

| Date separation | Pairs selected / supported | Dates | Years | Own error | Common error | Swapped error | Gain of own over common |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1–7 days | 3 / 4 | 6 | 3 | 0.00638377 | 0.00496564 | 0.01263879 | −0.00141812 |
| More than 7 days, within area-year | 1 / 2 | 2 | 1 | 0.02814164 | 0.01369865 | 0.00723946 | −0.01444299 |

The gain is common minus own mean squared error. The near-layer year resampling interval was −0.00647990 to +0.00219595. Resampling the one farther year repeats the observed gain and supplies no estimate of between-year uncertainty. Own beat common in two of the three near pairs on average across the two dates. It beat common on both dates in zero of the three pairs. Removing the largest area-year changed the near gain to +0.00111276, and omitting any one of two clans also reversed the sign. Removing the Galápagos left both layers empty. Dropping repeated same-date gap vectors left the scores unchanged. The same data underlie both implementations.

## Coverage and replay

Of 24,237 v2 rows, 719 failed the date or assignment rule, 204 had ambiguous date or repertoire metadata, and 4,478 lacked an eligible type or click count. The remaining 18,836 calls span 192 dates. Fifteen dates lacked a within-date contrast. Among otherwise available pairs with different clan labels in the same area and year, 341 lacked a shared pair of types, 115 had shared types with insufficient donor coverage, and six had enough donor dates for at least one type pair. Two of those six pairs reused a date selected earlier in the matching. The six supported candidates could not supply the frozen six-year floor in either layer even without the non-reuse rule. There were 11 distinct donor dates in the near layer and four in the farther layer. The layers shared no target date or repertoire. The private case list contains every refusal, paired loss and source locator.

Use Python 3.11+ and [S02 Pacific table v2](../../SOURCES.md#s02-pacific-codas) at a local path. The scorer and checker verify SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. The source is Hersh, Gero, Rendell, Cantor, Weilgart and colleagues, with the field, archive and annotation teams credited in the [original study](https://doi.org/10.1073/pnas.2201692119). A separate dataset licence was unclear. Source data and source locators are kept private.

```sh
python -I -X utf8 experiments/recheck-nearby-clan-contrasts/score.py DATA/pacific_coda_data.csv
python -I -X utf8 experiments/recheck-nearby-clan-contrasts/check.py DATA/pacific_coda_data.csv
```

The scorer accepts `--cases PRIVATE/cases.json` to retain cases locally. Save its standard output as `PRIVATE/summary.json` and pass `--cases PRIVATE/cases.json --summary PRIVATE/summary.json` to the checker to verify individual case membership and losses as well as the aggregate comparison. The checker reconstructs the cases independently of the scorer.

The plan was committed before scoring, and local clearance was granted before the first run. Scoring preceded the external draft. No unused encounters were opened. The comparison is limited by the available date pairs and the repertoire-derived clan assignments. To measure actual co-presence, use independently identified clans and sources observed in overlapping monitored intervals, with multiple site-years in each comparison group. Document synchronized coverage before drawing any inference from a record without another clan.
