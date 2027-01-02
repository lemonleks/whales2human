# T-2008 · What do the ADEON diel and seasonal presence tables support?

23 December 2026 · revised 24 December 2026 · @SeiOkami with OpenAI Codex · [#2008](https://github.com/DenisSergeevitch/whales2human/pull/2008) · parent [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857)

**The planned day/night and seasonal detector comparisons cannot be estimated from the released sheets.** `ValidatedSpermWhale=1` records a validated mark. A literal `0` records no validated mark and leaves manual-review status unknown. Treating those hours as checked absences was the original mistake. The [review correction](https://github.com/DenisSergeevitch/whales2human/pull/2008#pullrequestreview-6488980391) withdraws the detector-error rates, contrasts and bootstrap intervals. The revised output describes the four combinations of the two worksheet fields.

## What the worksheets contain

On the 63 used #1857 development site-dates, 1,704 source rows contain 192 duplicated site/hour keys. Removing all 384 duplicate rows leaves 1,320 unique site-hours on 55 site-dates and 53 calendar dates. Both flag fields are populated on these rows. BLE contributes 51 site-dates, and SAV contributes four. These are worksheet hours under the recorder duty cycle. The presence of a row does not establish full-hour recording or manual review.

| BLE deployment | Automated positive, validated mark | Automated positive, no validated mark | Automated zero, validated mark | Automated zero, no validated mark |
| --- | ---: | ---: | ---: | ---: |
| ADEON3 | 5 | 56 | 2 | 417 |
| ADEON4 | 4 | 64 | 0 | 676 |

Across the 16 retained BLE deployment × quarter × local day/night cells, each contains zero to two validated marks. Even counting **all** rows in both published BLE worksheets, the largest cell is ADEON3 October–December daytime with **nine** marks. The ADEON4 maximum is seven. Both fall short of the frozen minimum of ten per cell. The archive-wide check is an aggregate support inventory. The #1857 development cohort, held-date exclusion and duplicate rule still define the retained comparison rows.

## Why the header is a separate check

The ADEON3 BLE sperm-whale column header lists precision `0.94` and recall `0.81`. Across the entire worksheet, 23 of 245 automated positive rows also have a validated mark (0.094), and 23 of 30 validated marks also have an automated positive flag (0.767). The Porpoise/Kogia header lists `1.00` for both metrics, while 43 of 768 automated positive rows have a validated mark (0.056), and all 43 validated marks also have an automated positive flag. These are overlaps of printed marks. The disagreement leaves the header's reviewed denominator unresolved. The headers and the worksheet zeros cannot identify which hours were reviewed or establish detector performance by condition.

Two retained calendar dates occur at both sites. The selected #1857 audio lists lack same-UTC-hour BLE–SAV pairs. Regional synchrony requires more simultaneous coverage on independent dates. To estimate detection performance, obtain the reviewed files or interval list with an explicit checked-absence convention, or collect a fresh manual review across deployments, quarters and local day/night cells with documented coverage.

## Sources and replay

The audit revisits the four [SADEONP worksheets](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) released by Bruce Martin and Jennifer Miksis-Olds, Figshare v2, CC BY 4.0, and the #1857 development-date table. It uses no new audio. The [frozen plan and dated correction](../../experiments/adeon-presence-concordance-plan.md) preserve the original rule. The [aggregate JSON](../../experiments/adeon-presence-concordance.json) and [replay instructions](../../experiments/README.md#t-2008-diel-and-seasonal-detector-worksheet-audit) reproduce the corrected counts. The independent implementation verifies the retained inventory, all 16 BLE tables, the full-sheet mark counts and header comparisons.
