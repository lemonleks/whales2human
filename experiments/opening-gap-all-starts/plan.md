# Plan: the opening gap at click two, over every coda that gets there

Written 1 January 2027, before any number of this question was computed. This file does not change later. Anything changed afterwards is a dated note on the result page.

Owner: @lebedevilya with an AI agent. Label: **exploratory**. It is not a new discovery.

## Why

[T-5076](../../theories/current/first-gap-duration-predictability.md) (@lebedevilya) scores only completed codas of 4 to 10 clicks, chosen by their final count. At click two nobody knows that count. [T-5078](../gap-score-audit.md) (@loglapa, #5078) counted 5,244 rows of the four main catalogues that the count check leaves out and asked to test all eligible prefixes separately.

## Question

At click two, knowing only the first gap and what other recording dates of the same group show, is the time that the coda still has to run forecast better than by the training mean?

A catalogue row exists only because somebody marked a whole coda. Noise filtering, the choice of rows and the end of the coda were all decided with the whole coda in view. **This is not a live forecast.** It removes one screen, the final count.

## What was seen before

The outcomes of T-5076 on most of these rows (4 to 10 clicks) and its two log scores. The exclusion counts of T-5078. The prefix comparison of @abarsegov on S19A, quoted in T-5078, which pools click times and caps the target. The rows of 2, 3 and more than 10 clicks were not scored for this question by us. Nothing in this plan was chosen after a run on the data: the programs were written with invented rows only.

## Files

| Source | File | SHA-256 |
| --- | --- | --- |
| S01 | `S01/DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| S02 | `S02/pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| S03 | `S03/codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` |
| S782M | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |
| S19A | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |

A file with another digest stops the run. Line numbers count the header as line 1.

## Groups

The twelve groups of T-5076, from four catalogues. S02: `clan_name` in FP, PALI, PO, REG, RI, SH, SI. S782M: `loc` BAL or HEL, `codacontam` equal to `clean` (without case and outer spaces). S01: `Clan` EC1 or EC2. S03: one group, Galápagos 2023. Other labels, `#N/A` included, are left out and counted.

S19A with `Focal` = 1 is a thirteenth group, reported beside the twelve and **not** part of any pooled number or of the pass rule, because it shares recordings with S01.

## Dates

One form, year-month-day. S02 `date` must read as year-month-day. Where the table has a `year` that differs from the year of `date`, the row is left out (known fault `pacific-dates`, @vicistomin #54: year-only rows fail the first test). S782M from `year`, `month`, `day`. S01 `Date` as day/month/year with `/` or `-` (`coda-two-dates`, @NikitaZhidkov #2793). S19A the same, Hebrew month names first turned into numbers. S03 `date` as eight digits. A row without a date is left out.

## Known faults left out from the start

From [known-faults.csv](../../tools/known-faults.csv), by the people named there.

| Rule | Where | What is done | By |
| --- | --- | --- | --- |
| `mediterranean-second-rows` (T-3340) | S782M | Leave out the `second` rows of [repeats.csv](../mediterranean-repeats/repeats.csv), matched on region (HEL, else BAL) and `codanum` | @sergey-nechaev #3340 |
| `pacific-coarse-days` (T-3399) | S02 | Leave out **every** row of the 21 days below, whole days, so that no coda's own gaps decide | @sergey-nechaev #3399, @yesetsissenov #1650 |
| `coda-second-tag` (T-3074) | S01, S19A | Leave out the second rows of [coda-pairs.csv](../../tools/coda-pairs.csv) (table `DominicaCodas` or `S19A`): the line named in `click_twice`, else the later of `line` and `other_line` | @lemonleks #3074 |
| `s19a-click-twice`, `s01-click-twice` | S01, S19A | A click less than 1 ms after the one before is not a click: gaps are added up until 1 ms is reached, and that sum is the first gap | @stghoul #2127 and others named there |
| `coda-empty-gaps` | all | An empty cell and 0 both mean no gap | @AnvarBakiyev #5153 |
| `coda-after-tag-off` | S19A | `sw106a` rows with `TsTo` of 30,625 s or more, or without `TsTo`, are not the wearer | @eugeneasib #298 and others named there |
| `s19a-joined-codas` | S19A | Leave out the lines of [rows.csv](../s19a-rows/rows.csv) whose `clicks` cell holds two or more numbers | @aumkara #1187 and others named there |

The 21 days: 1992-06-24, 1992-09-11, 1992-09-12, 1992-09-14, 1992-10-02, 1992-10-03, 1992-10-04, 1992-10-22, 1993-01-11, 1993-02-04, 1993-02-26, 1993-02-27, 1993-03-28, 1993-04-13, 1993-04-15, 1993-04-16, 1993-04-23, 1993-04-24, 1993-04-26, 1993-04-27, 1993-04-28 ([T-3399](../pacific-steps/README.md#the-days)).

**Exact repeats**, as in T-5076, in S02, S782M and S03: of rows with the same date, group, count cell, gaps (to 6 decimals) and length, the first stays. This and the two lists of repeats read whole rows. They remove copies, never a coda for how it ends.

No other screen of the later gaps, of the count or of the type is used. Rows that T-5076 dropped because the gaps and the length disagree stay in.

## Who is in

A row of a group, after the rules above, whose first gap `g` (`ICI1`, after the 1 ms rule) is a finite number of at least 0.015 s, the floor of T-5076, now asked of the first gap only. The final count does not matter.

- A row with one click has no first gap and never reached click two.
- A row with a first gap between 1 and 15 ms is left out and counted.

## Target

`R = length − g` in seconds, where length is the column `duration` (S02, S782M), `Duration` (S01, S19A) or `codadur` (S03). The column is used because the gap columns can be fewer than the clicks.

- **A coda that ends at click two has R = 0.** It is in, and it is scored.
- A small negative value, down to −0.010 s, is rounding and becomes 0.
- A row with a missing or non-finite length, a length of 0 or less, or a length more than 0.010 s shorter than the first gap has no target. It is left out of fitting and scoring and counted.
- An unclear final count (the count cell disagrees with the gaps, or the gaps disagree with the length) does **not** remove a row.

Seconds, not logarithms: the logarithm of 0 does not exist, and those codas are the point.

## Forecasts

Each group by itself. Leave one recording date out. Every training date has the same total weight: a row of a date with `n` rows weighs `1/n`.

1. **Mean:** the weighted mean of R in the training dates.
2. **Opening gap:** `max(0, a + b·g)`, with `a` and `b` by weighted least squares on the training dates. If `g` does not vary, `b = 0`.
3. **Same tempo** (the rule from tempo, which needs only `g`): `k·g`, with `k` = weighted mean of R over weighted mean of `g` in the training dates. It says: the coda goes on at this tempo for the usual number of gaps.

A tempo from earlier codas of the same recording is not used, because the order of rows is not the order in time in several of these tables.

## Score

For each date of a group the mean squared error of its rows, in s². Squared error, because the mean and the least-squares line are the forecasts that it asks for, and it takes R = 0. The loss of a group is the mean over its dates. The pooled loss is the mean over all dates of the twelve groups, a date of two groups counting twice.

**Skill** = 1 − loss of the forecast / loss of the mean. Positive means better than the mean.

Beside it, with no part in the pass rule: the same with absolute error, and skill against the same-tempo rule.

## Uncertainty

The forecasts stay fixed. Dates are drawn with replacement, 2,000 times, Python `random.Random(20270101)`, and the 2.5 and 97.5 percentiles are taken with linear interpolation. For the pooled number a draw is a pair of catalogue and date, with all groups of that pair. For a group it is its dates. For differences between forecasts the same draws are used.

## Pass and failure

**Holds** if all four are true:

1. pooled skill against the mean is above 0, and the lower end of its 95% interval too,
2. skill is above 0 in at least 9 of the 12 groups,
3. the median skill of the 12 groups is at least 0.02,
4. pooled skill stays above 0 with each of the four catalogues left out in turn.

**Fails** if the upper end of the pooled interval is below 0, or skill is above 0 in 6 groups or fewer. Anything else is **not shown**.

**Beats tempo** is said only if the interval of the pooled loss of the same-tempo rule minus the loss of the opening gap lies wholly above 0.

## Strongest rival explanation

Long codas have shorter first gaps in some groups (T-5076 reports it), and the mix of coda types differs between dates and clans. A gain can come from the gap naming the type of coda rather than its tempo. Nothing here separates the two.

## Fixed sensitivity runs

Each changes one thing. None can change the verdict.

1. `ln g` instead of `g` in the forecast.
2. Only rows that agree: left out are rows whose gaps add up to more than length + 0.010 s, and rows with an unused gap column whose sum differs from the length by more than 0.010 s.
3. Exact repeats kept.
4. The 21 coarse days kept.
5. S782M with every `codacontam`.
6. S19A without the lines of [shared-clicks.csv](../../tools/shared-clicks.csv) (`line` and `other_line`), known fault `coda-shared-click`, @NikitaZhidkov #2524.

## Described after scoring

The errors of the same forecasts, split by final count: 2, 3, 4 to 10, above 10, unclear. The count is the count cell (S03: gaps plus one). Unclear is: no whole number, or the gaps and length disagree as in run 2, or the number of gaps is not the count minus one while a gap column is unused. Nothing is refitted.

## Limits known before the run

- Second-tag copies were found by three clicks that fall together, so copies of codas of one or two clicks stay in.
- `DominicaCodas.csv` has nine gap columns and no coda above 10 clicks (`dominica-ten-clicks`, @stghoul #2127).
- Near repeats that are not equal stay in.
- Missing rows are not silence, and unmarked or abandoned sequences are not in any table.
- No claim about listeners, meaning or cause.
