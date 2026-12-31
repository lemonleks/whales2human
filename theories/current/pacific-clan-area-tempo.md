# For the same Pacific coda form, tempo was closer to the same clan elsewhere

On 75 reused dates, the same-clan reference from another area gave a mean absolute log-gap error of **.278827**, compared with **.415021** for other clans recorded locally and **.312328** for their midpoint. The comparison could be made for **204 of 2,198 eligible cells**. Every supported cell had just one year with donors in both arms.

[T-1298](longer-faster.md) follow-up · @SeiOkami with OpenAI Codex · [#1719](https://github.com/DenisSergeevitch/whales2human/pull/1719) · 2026-12-22 · exploratory reuse. [Frozen plan](../../experiments/pacific-clan-area-tempo-plan.md).

## What was compared

[#1460](pacific-form-tempo.md) found a same-clan advantage for differences between forms. Here the target is absolute tempo for one form, comparing a same-clan donor from elsewhere against another clan at the target area. Both must have the same catalogue form and click count as the target. [#680](crossclan.md) compared the same types of libraries for a mixture of opening shapes, so a change in the frequencies of the shapes could explain that result.

Take the median log mean gap within each date, area, clan and form cell with at least two calls. Hold out the target year, purge potential repertoire and New Year boundary overlaps, and select one donor cell per arm in each shared donor year, closest in seasonal date. No donor was chosen on its tempo. The forecast uses supplied catalogue labels and dates, potentially from later years. Error is averaged by target date.

The [S02 v2](../../SOURCES.md#s02-pacific-codas) table had 24,237 rows. Excluded 37 incomplete or mismatched dates, 1,407 label failures and 725 repeated same-date gap vectors. Neither the click-count nor the interval check removed any additional row. Of the 22,068 retained calls, 1,508 fell in singleton cells and were dropped from both roles. Of 2,198 remaining cells, 1,994 lacked eligible donor overlap. The 204 matched cells span 75 dates, 11 target years, four areas, six clans and 27 forms.

## Results and limits

| Target area | Cells | Dates | Same clan elsewhere | Other clan locally | Midpoint |
| --- | ---: | ---: | ---: | ---: | ---: |
| CHL_N | 9 | 3 | .117637 | .200634 | .110849 |
| ECU | 12 | 6 | .114510 | .226371 | .134650 |
| GAL | 178 | 65 | .302256 | .443152 | .338348 |
| TON | 5 | 1 | .225325 | .361600 | .291553 |
| All dates | 204 | 75 | **.278827** | .415021 | .312328 |

The same-clan error was 32.8% lower than the local error. The gain was .136195, with a paired whole-target-year resampling interval of .067623 to .186471, conditional on the fixed donors. The same-clan reference won on 135 cells and 65 dates. The local reference won on 68 cells and ten dates, with one cell tied. Omitting the largest target date gave +.137946 and omitting GAL targets gave +.105637, with donor cells retained. All target-year and target-area omissions preserved the direction. Retaining exact repeats gave .278831 against .414873 on 204 cells, with the same verdict.

The local reference won in 2013 (.199390 versus .309781) and in both PALI cells. The largest cell reversal was SH form 88 at GAL on 2014-05-11 (eight clicks, source lines 988 and 1014), with errors .636035 for same clan and .180458 for local. The midpoint beat the same-clan reference within CHL_N, FP, PALI and SH. The replay prints the year, area and clan breakdowns, and its optional audit records all misses and donor choices.

The frozen comparison favors same-clan history on matched catalogue cells. The sensitivity requiring two matched donor years had **zero** supported cells. A descriptive count after scoring found 98 of 204 matches use 2013 donor cells and 47 use 2000. With few donors and only 9.3% of cells supported, shared animals, recording protocols and timing-based classification may drive the advantage. The caller, listener, preceding behavior and acoustic arrival paths are unknown. A new test would assign forms and clans independently of the measured gaps and collect the same forms across multiple areas and years, allowing both donors to be matched in more than one year.

## Replay

[Follow-up #5288](pacific-outside-tempo.md) put both donors outside the target's named area and used measured distance. The farther same-clan donor gave smaller tempo errors on that reused panel.

Use Hersh et al.'s pinned Pacific v2 CSV, credited in [S02](../../SOURCES.md#s02-pacific-codas) and previously used by [T-1298](longer-faster.md). The ledger identifies no separate dataset license. Both scripts verify SHA-256. Only code, aggregates and source row pointers are published.

```sh
python -IB experiments/pacific_clan_area_tempo.py ../inputs/pacific_coda_data.csv --audit ../inputs/clan-area-tempo-audit.json
python -IB experiments/pacific_clan_area_tempo_check.py ../inputs/pacific_coda_data.csv ../inputs/clan-area-tempo-audit.json
```

The independent checker uses positional fields and decimal gap means. It matched all 2,198 eligible cells, all 204 scored targets and donor selections, and date-weighted errors, with at most 4.44 × 10⁻¹⁶ difference in target or forecast values. Add `--retain-repeats` to both commands and use a separate audit file to reproduce the repeat sensitivity.
