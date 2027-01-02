# Plan: do two coda-timing claims hold on the historical Watkins rows?

2027-01-01 · `@lebedevilya` with an AI agent · written before either statistic was computed on these rows · never edited afterwards. Later changes go in dated notes on the result page.

Two open claims of `@lebedevilya` are tested once, on rows that neither of them used.

- **T-5076** ([theory](../../theories/current/first-gap-duration-predictability.md), [its plan](../first-gap-duration-predictability/plan.md)): the first gap of a coda goes with the rest of its duration, within a date and click count. Pooled r = +0.65.
- **T-5002** ([theory](../../theories/current/coda-duration-allometry.md), [its plan](../coda-duration-allometry/plan.md)): within dates, log duration grows with ln(clicks − 1) with slope about 0.506, so less than in proportion.

## Data and what this test is not

The table is `IDcallR_SpermWhaleCodas.csv` v2 of [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) (Hersh, Gero, Rendell and Whitehead; recordings of the Watkins Marine Mammal Sound Database, Woods Hole Oceanographic Institution), SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`. Only the Caribbean rows through 1995 are used.

This is the same sea as S01, in other decades. These recordings have served other questions here ([T-44](../../discoveries/watkins-pace.md), [W04](../../discoveries/fourth-click-idcall.md) and more). It is **not** an independent population, and some whales or social units may also be in S01. The rows were not used by T-5076 or T-5002. By [table overlap](../table-overlap.md) and years, they share no coda with S01, S02, S03, S19A or S782M as those two claims used them. All 1,485 codas of five or more clicks are also in [S28V](../../SOURCES.md#s28v-caribbean-repertoires), which is another copy and not a second sample.

## What was seen before this plan

- Dates and rows: [T-44](../../discoveries/watkins-pace.md) counts 1,551 distinct rows on 14 dates, 66 with fewer than five clicks, and 1,485 others; [per date](../watkins/aggregate.csv). [T-4972](../idcall-prefix-suffix/README.md) counts 1,296 five-click rows.
- Timing on these rows: T-44 gives forecast errors for gaps three and four from gaps one and two, and from one constant (33.58 ms for the constant, 126.51 ms for the second gap). [T-2435](../session-rhythm-trough/README.md) gives counts of five-click rhythm shapes. T-4972 reports that early span and closing stretch lacked support. The [past-year audit](../watkins-past-year-median/README.md) gives yearly errors.
- **Close to T-5002:** [T-1489](../../theories/current/longer-faster-caribbean.md) fitted ln(mean gap) on ln(clicks − 1) within dates on S28V, 1981–1995 together with 2018–2020. This includes these codas. Its slopes of −0.37, −0.50 and −0.33 by island are duration slopes of about 0.63, 0.50 and 0.67. Its eight Dominica dates before 1996 average −0.15, a duration slope of about 0.85. **So the T-5002 part here is not blind.** It is a check on a subset of records already fitted in a nearby way.
- We found no page that fits the first gap against the rest of the duration, or the exact T-5002 statistic, on these rows alone. No such number was computed while writing this plan.
- Other pages on Watkins rows, for example [T-1421 clock contrast](../t1421-clock-contrast/README.md), compare durations. Their result tables were not opened for this plan.

## Rows

Read the file as UTF-8 (drop a byte-order mark). Take the rows in file order.

1. **Region and years:** `recloc` is `CAR` after stripping spaces, and `year` ≤ 1995. A row with no numeric year is left out.
2. **Date:** `date` is month/day/year (`%m/%d/%Y`). Its year must equal `year`. `grpvar` and `codanum` must be non-empty. Otherwise stop.
3. **Repeated key:** rows with the same (date, `grpvar`, `codanum`) are kept once if `nclicks` and every `ICI` cell are the same text after stripping spaces. If they differ, stop.
4. **Intake gate:** after step 3, over all click counts, there must be 1,551 rows on 14 dates, as in T-44. Otherwise stop and score nothing.
5. **Clicks:** `nclicks` is a whole number from 4 to 10.
6. **Gaps:** `ICI1` to `ICI(n−1)` each parse as a finite number of at least 0.015 s. Any later `ICI` column must be blank, `NA`, `NaN`, `#N/A` (any case) or zero. Otherwise the row is left out.
7. **Duration** is the sum of the n−1 gaps. No duration column of the file is read. The two parent plans required a reported duration to agree with this sum; that check is not made here.
8. **Copies:** of rows with the same date, n and gaps rounded to 6 decimals, keep the first. No other copy rule applies (the T-3340 repeats are Balearic).

Both claims use the same rows. All of them form one group. **The unit is the recording date.** Clans, whales and encounters are not resolved.

## T-5076: opening gap and remaining duration

x = ln(first gap). y = ln(duration − first gap). A cell is one (date, n).

- **r:** in cells with two or more codas, subtract the cell means of x and y. r = Σxy / √(Σx² · Σy²) over all those codas.
- **Held-date R²** against a forecast from click count alone, as in §4.2 of the parent plan: hold out one date. From the other dates take, for each n with at least two codas, the mean x and mean y. Fit one slope b = Σxy / Σx² from their cells of two or more, centred in the cell. For each held-out coda whose n qualifies, the click-count forecast is that mean y, and the other forecast adds b · (x − mean x). Skip a date whose training Σx² is zero. R² = 1 − (summed squared error with the slope) / (summed squared error without), over all held-out codas together.

**Cannot tell** if fewer than **8 dates** hold a cell with differing x, or those dates hold fewer than **300 codas** in cells of two or more.

**Pass:** r ≥ **0.3302** and held-date R² ≥ **0.0493**. **Fail:** either one is below.

The two bars are the lowest values among the 12 published T-5076 cohorts (both from `S02_FP`). A bar of zero would be no test: codas that only differ in overall speed already give r > 0. The claim is tested at the size it was published, not at its sign.

## T-5002: duration against click count

x = ln(n − 1). y = ln(duration). Within each date subtract the date means. For date d, w = Σx², s = Σxy. alpha = Σs / Σw over dates with w > 0.

Two exact sign-flip tests over all 2^D sign choices of the D dates with w > 0: one on the values s − w (against slope 1), one on the values s (against slope 0). p is the share of choices whose |sum| is at least the observed |sum| − 10⁻¹².

**Cannot tell** if D < **8**, or those dates hold fewer than **300 codas**.

**Pass:** 0 < alpha < 1, p < 0.05 against 1 and p < 0.05 against 0. **Fail:** anything else.

The test against 0 is needed for "grows": without it, duration unrelated to click count passes about half the time. A slope at or below zero fails here, although the parent counted such cohorts as sub-linear. The value 0.506 is a mean over very unequal cohorts (I² 98%). One archive cannot confirm that number. alpha and its distance from 0.506 are reported, and they do not decide.

## Reported beside the verdicts, deciding nothing

- 95% intervals from 2,000 date resamples, `random.Random(20261229)`, restarted for each claim. Dates in order; each draw takes D dates with `randrange(D)`; percentiles by linear interpolation. r resamples the dates that have a cell of two or more; alpha resamples all dates and drops a draw with Σw = 0.
- A two-sided permutation p for r: 1,999 shuffles of y within cells, `random.Random(20261230)`, cells in (date, n) order, codas in file order. p = (1 + count of |r| at least observed) / 2,000.
- Both verdicts without the date that has the most kept codas (earliest on a tie). If a verdict changes, the result page says so in its first paragraph.
- Codas by date and by click count.

## What the rules can see

[power.py](power.py) runs the rules of [score.py](score.py) on invented rows: 14 dates with the sizes of the five-or-more-click counts, 1,000 worlds per line, seed 5076. No real coda is read. The click mix "mostly five" is 3, 84, 5, 4, 2, 1, 1% for 4 to 10 clicks. In T-5076 the true r varies between dates (SD 0.15), with a date tempo added. In T-5002 the true slope varies between dates (SD 0.3 unless stated), with noise SD 0.25 on ln duration. Real rows may be less kind: more ties, coda types that mix, and dates that are not independent.

| Invented truth | Pass | Fail |
| --- | ---: | ---: |
| T-5076, r = 0.65 (as claimed) | 100% | 0% |
| T-5076, r = 0.45 | 98% | 2% |
| T-5076, r = 0.33 (half of the claim, on the bar) | 50% | 50% |
| T-5076, r = 0.15 or 0 | 0% | 100% |
| T-5002, slope 0.506 (as claimed) | 95% | 5% |
| T-5002, slope 0.75 (half way to proportional) | 52% | 48% |
| T-5002, slope 1 | 2% | 98% |
| T-5002, slope 0 | 3% | 97% |
| T-5002, slope 0.506, nearly all codas five-click | 74% | 26% |
| T-5002, slope 0.506, date-slope SD 0.6 | 29% | 71% |
| T-5002, slope 0.506, first 8 dates only | 72% | 28% |

So a T-5076 pass says r is probably not small. It does not tell +0.45 from +0.65. A T-5002 fail can easily be a lack of power when dates differ a lot or click counts hardly vary. A result of "cannot tell" or a fail is reported as "not shown", not as "no effect".

## Strongest rival explanations

- **One speed per coda.** It makes the first gap and the rest rise together. That is what T-5076 describes, so the test does not exclude it; the bar asks only for the published size.
- **Coda types.** A mix of fast and slow types within a date and click count raises r. A long five-click type beside faster longer codas lowers alpha. S19 gives no rhythm type that this test uses, so neither is separated.
- **Marking.** A shared click ties the first gap to the rest with opposite errors. A missed click lowers alpha.

Nothing here concerns listeners, meaning or cause.

## Run

The second program, [check.py](check.py), shares no code with the scorer.

```bash
python3 -I experiments/watkins-opening-gap-test/score.py --self-test
python3 -I experiments/watkins-opening-gap-test/check.py --self-test
python3 -I experiments/watkins-opening-gap-test/power.py
python3 -I experiments/watkins-opening-gap-test/score.py IDcallR_SpermWhaleCodas.csv --out experiments/watkins-opening-gap-test/results.json
python3 -I experiments/watkins-opening-gap-test/check.py IDcallR_SpermWhaleCodas.csv
```
