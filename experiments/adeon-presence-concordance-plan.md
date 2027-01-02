# Plan · Diel and seasonal detection agreement at ADEON

**T-1857 · @SeiOkami with Codex · 23 December 2026**

## Question

Within already used ADEON date groups, does the automated sperm-whale presence flag agree with the worksheet's validated flag differently by local day/night or season? This audits a possible detection bias that could make presence comparisons misleading. The validated flag is a comparator, not perfect truth. Even stable agreement cannot establish regional synchrony or communication.

The closest work is [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857), which developed click-train tracking on 63 site-dates selected from worksheet-marked whale hours. It reports detector limitations and says the recordings are not suitable for estimating absence or season-wide trends. The worksheet rows and date groups here were already used in #1857 and earlier ADEON cohort selection in [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060), [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152), [#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435), [#1524](https://github.com/DenisSergeevitch/whales2human/pull/1524), and [#1858](https://github.com/DenisSergeevitch/whales2human/pull/1858). This is an exploratory reanalysis, not independent replication.

## Inputs and scope

Use only `part=dev` rows from #1857's `experiments/adeon-trains/dates.csv`, as recorded at commit `c40e0cf23139af78eca6f34fe0b5c036086f491b` (SHA-256 `ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6`). This is 63 unique site-dates (BLE 59, SAV 4). Exclude `held` and `marked`. Also exclude any dev site-date within two calendar days of any held date, across either site; this is the encounter rule used by #1857. The metadata audit found zero dev date-sites removed. The #1857 README reports its remaining #1545 reserved date groups are at least eight days from the dev sample.

Read the four SADEONP hourly worksheets, Figshare v2, CC BY 4.0. SHA-256 values are pinned in [adeon-listener.sha256](adeon-listener.sha256): `ADEON3_2018-11_BLE.csv` `ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047`; `ADEON3_2018-11_SAV.csv` `2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960`; `ADEON4_2019-10_BLE.csv` `11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b`; `ADEON4_2019-10_SAV.csv` `716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b`.

Join rows to the selected set by `site` and the calendar date in `Time(UTC)`. Define a worksheet hour by flooring `Time(UTC)` to the hour, keyed by site and UTC hour. Some site-hours occur in both deployment worksheets. Exclude **all** source rows for any duplicated site/UTC-hour key; do not select a preferred deployment copy. The pre-score metadata inventory gives 1,704 source rows before this rule, 192 duplicated keys (384 rows removed), and 1,320 unique retained hours across 55 site-dates (BLE 51, SAV 4) and 53 calendar-date clusters. The two sites share only two of these dates, so there is no regional synchrony test.

A row exists only where the sheet contains that hour. `ValidatedSpermWhale` and `AutomatedSpermWhale` are the two binary labels. A literal `0` is a negative label; an absent row or blank field is missing and never becomes a zero. Exclude a row from the paired comparison if either label is missing, report its count, and preserve the missingness separately. The four sheets had no blank values in either field in the metadata audit. The denominator is paired worksheet rows, not all clock hours or continuous recording time; the 5- or 9-minute-per-hour duty cycle and any unlisted hour remain coverage limits. The worksheet validation label is an imperfect reference, so conclusions concern detector agreement with that label only.

## Frozen comparison

The inferential sample is BLE only, with ADEON3 and ADEON4 reported separately. SAV is descriptive only because it contributes four used site-dates. Use `Time(local centered on noon)` to assign day as local hour 06:00–17:59 and night as 18:00–05:59. Assign seasons by UTC calendar quarter: Q1 January–March, Q2 April–June, Q3 July–September, Q4 October–December.

For each deployment × quarter × day/night cell, calculate false-negative rate, false-positive rate, and balanced error rate `BER = (FNR + FPR) / 2`, with the validated label as reference. Each cell needs at least 10 validated-positive hours, 10 validated-negative hours, and five contributing calendar dates. Do not merge unsupported quarters. The day/night contrast is the equal-weight mean across quarters supported in both day and night of `BER(day) − BER(night)`. The seasonal contrast is the range of quarter BERs after equal-weighting supported day/night cells within quarter. A deployment needs at least two common supported quarters for either contrast; otherwise mark that contrast not estimable. Report every cell, confusion count, exclusion, and support failure.

Resample calendar-date clusters, keeping all rows on a sampled date together, for 10,000 bootstrap draws with seed `20261223`. Report percentile 95% intervals for each contrast. A condition effect is materially suggested only if the absolute point estimate is at least 0.10 BER and its interval excludes zero. A material shift is ruled out only if the largest absolute interval endpoint is below 0.10. Otherwise the result is inconclusive. No model tuning or threshold search is allowed.

## Replay and limits

The planned standard-library-only command is `python3 -I experiments/adeon_presence_concordance.py --inputs "$D" --dates "$D/dates.csv"`. The script must verify all five input hashes, emit the selected/duplicate/retained row counts, per-cell confusion tables and bootstrap contrasts, and fail if date selection or duplicate handling changes. An independent check will recompute row keys, exclusions and the final confusion counts directly from the four worksheets and date file.

A diel or seasonal difference could identify a detection-agreement bias within these already used groups; it would not show that any apparent multi-site co-occurrence is caused by that bias. Stable agreement would not rule out shared whale activity, unequal recorder exposure, false negatives against both labels, or regional synchrony. No raw sound or source table will be redistributed.

### Dated clarification before scoring · 23 December 2026

The #1857 `dates.csv` remains an external input at its pinned revision: [c40e0cf23139af78eca6f34fe0b5c036086f491b](https://github.com/DenisSergeevitch/whales2human/blob/c40e0cf23139af78eca6f34fe0b5c036086f491b/experiments/adeon-trains/dates.csv). Save it outside the checkout as `$D/dates.csv`, verify SHA-256 `ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6`, and replay with `python3 -I experiments/adeon_presence_concordance.py --inputs "$D" --dates "$D/dates.csv"`. This path clarification does not change the date rule or any scoring constant.

### Dated review correction · 24 December 2026

The registered experiment became T-2008 in [PR #2008](https://github.com/DenisSergeevitch/whales2human/pull/2008).

This frozen plan records the original interpretation. The [#2008 review](https://github.com/DenisSergeevitch/whales2human/pull/2008#pullrequestreview-6488980391) identified an unsupported assumption. A literal `ValidatedSpermWhale=0` establishes only that the worksheet contains no validated sperm-whale mark. Review coverage for those hours is unknown. Withdraw the detector-error estimates, the planned contrasts and their intervals. The revised replay and independent check report four literal label combinations, including blanks as missing, with the original cohort and duplicate rules. The archive-wide BLE audit separately counts marks by deployment, quarter and day/night and compares worksheet header values with the raw counts. It uses the two BLE worksheets for aggregate coverage checks without joining new dates to the inference cohort. The largest cell contains nine sperm-whale marks, below the frozen minimum of ten even before restricting to used dates. Obtain a manual-review file or interval list with explicit checked absences, or conduct new manual review with documented coverage.
