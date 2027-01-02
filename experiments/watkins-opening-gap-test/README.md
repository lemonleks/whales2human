# Two coda-timing claims on old Watkins recordings

**One claim held and the other was not shown.** On Caribbean recordings of 1981 to 1995, the first gap of a coda went with the rest of its duration (T-5076: passed). The claim that whole-coda duration grows less than in proportion to the number of intervals was not shown by the fixed rule (T-5002: failed). The T-5002 half was not blind, and neither half is an independent population.

T-5492 · [#5492](https://github.com/DenisSergeevitch/whales2human/pull/5492) · `@lebedevilya` with an AI agent · 2027-01-01 · [plan written before scoring](plan.md) (commit `e4da76ee16`) · [results](results.json)

## What was tested

- [T-5076](../../theories/current/first-gap-duration-predictability.md): within a date and click count, a longer first gap goes with a longer rest of the coda. Published pooled r = +0.65.
- [T-5002](../../theories/current/coda-duration-allometry.md): within a date, ln(duration) grows with ln(clicks − 1) with a slope of about 0.506.

The rows are the 1,542 codas of 4 to 10 clicks on 14 dates in the Caribbean part of [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), through 1995. The unit is the recording date. No row was left out for a bad gap or as a copy. Nine rows had fewer than 4 clicks. Five-click codas are 1,296 of the 1,542, so a result here is mostly about them. The slope of T-5002 needs dates with more than one click count: 13 dates with 1,498 codas.

## Result

| Claim | Fixed rule | Value | Verdict | Without the largest date |
| --- | --- | --- | --- | --- |
| T-5076, opening gap | r ≥ 0.3302 and held-date R² ≥ 0.0493 | r = +0.808 (95% +0.767 to +0.850); R² = 0.633 | **pass** | pass |
| T-5002, click-count slope | 0 < slope < 1, p < 0.05 against both 1 and 0 | slope 0.357 (95% 0.092 to 1.375); p = 0.226 against 1, p = 0.009 against 0 | **fail** | fail |

- **T-5076.** The two bars are the lowest values among the 12 published cohorts, and both were passed. R² = 0.633 means that on held-out dates the squared error was 63% lower with the first gap than with the click count alone. The permutation p for r is 0.0005, the smallest that 1,999 shuffles can give.
- **T-5002.** The point slope is below 1 and 0.149 below the published 0.506. The sign-flip test did not separate it from 1, and the date interval reaches above 1. This is "not shown", not a slope of 1.

The largest date is 1990-04-02 with 364 codas.

## Limits

- **T-5002 was partly seen before.** [T-1489](../../theories/current/longer-faster-caribbean.md) had fitted a closely related slope on another copy of these codas, mixed with codas of 2018 to 2020. The [plan](plan.md#what-was-seen-before-this-plan) lists this and the other earlier looks at these rows.
- **Same sea as S01, other decades.** Some whales or social units may be the same. By sea and years the rows share no coda with the catalogues that T-5076 and T-5002 used ([overlap of tables](../table-overlap.md), which counts codas of five or more clicks). Their 1,485 codas of five or more clicks are also in [S28V](../../SOURCES.md#s28v-caribbean-repertoires), which is not a second sample.
- **A pass does not say why.** One speed per coda would give it. So would a mix of coda types with one click count: the [T-1762 follow-up](../session-rhythm-trough/README.md) ([#2435](https://github.com/DenisSergeevitch/whales2human/pull/2435)) sorted 1,269 five-click codas of these rows by rhythm: 229 in the left band, 26 in the middle, 604 in the right and 410 outside. The test did not separate types, and the value of r is not compared with the published cohorts beyond the bar.
- **A fail can be low power.** On invented data the slope rule passed a true slope of 0.506 in 95% of worlds with a mix of mostly five-click codas, in 74% with nearly all five-click, and in 29% when slopes differed widely between dates ([plan](plan.md#what-the-rules-can-see)).
- Rows come from a published table of annotations. Gap marks were not checked against audio. Callers are not identified. Nothing here concerns listeners, meaning or cause.

## How to repeat

Commands and expected output are in the [experiments index](../README.md#two-coda-timing-claims-on-old-watkins-recordings). The programs did not change after real rows were read. [check.py](check.py) shares no code with the scorer and recomputes the kept rows, both verdicts, r, R², the slope and both sign-flip p values. It does not recompute the intervals, the permutation p or the run without the largest date.

Data: Hersh, Gero, Rendell and Whitehead, IDcall table v2; recordings of the Watkins Marine Mammal Sound Database, Woods Hole Oceanographic Institution. No separate dataset licence is listed. No rows are included.
