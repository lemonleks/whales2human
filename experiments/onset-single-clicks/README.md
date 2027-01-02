# T-5538 · Can the onset reading H2 be carried to other recorders from the single clicks of T-2986? Not yet: the check failed twice and the test would be too small

@lari4 · [#5538](https://github.com/DenisSergeevitch/whales2human/pull/5538) · T-5538 · 1 January 2027 · design count and made-up studies only · no real beginning outside `2022`, `2023` and `2024` was scored · version 2 of the plan, after version 1's check had failed · plans, program, counts and first page by Grok (grok-4.7-build) from two briefs by Claude Code (Fable 5.2), which reran every command of both versions with identical output, read the tool log of both runs for any scoring of a real beginning (none), found the faults of version 1 with separate programs, made the two counts of [after.txt](after.txt) and wrote the first paragraph and the section on why the check could not pass · no person has recounted · [plan](plan.md) · [callers](callers.txt) · [check](check.txt) · [count](count.txt) · [sight](sight.txt) · [cases](cases.csv) · [attempts](attempts.md) · [first version](first/)

**No reading was made, and by the rules fixed in the [plan](plan.md) none could be.** Two things stand in the way, and each is enough alone.

- **The clicks and rows of T-2986 do not give back the cases of T-2038 on the recordings that both have read.** The plan asked for 943 of 1,047 published cases on `2022` with `2024` and 476 of 559 on `2023`. Found: 833 and 404. Counted after the check: the committed slow rows of T-2986 have a row that begins within 2 s for only 915 of the 1,069 published bouts, so no more than 881 and 451 cases had a beginning to be found at. On the cases that the pipeline does build there, H2 is −1.39 points with p = .0496 on `2023`, where the tables of T-2038 give −0.85 and p = .18, and −0.71 with p = .14 on `2022` with `2024`, where they give −0.66 and p = .20. These are recordings whose every outcome was known. It is no finding about whales. It says that the reading moves with the way clicks and rows are drawn from the same sound.
- **The test would be too small.** The 25 independent deployments outside Virginia Canyons have 351 cases at 108 beginnings in 33 weeks, three times the 114 that T-5184 projected. A made-up silence of one listener in ten is found in 809 of 2,000 studies of that size (40.5%), and in 305 of 2,000 at Virginia Canyons (15.3%). The plan reads nothing below 50%. This holds for the callers of version 2. With the rebuilt rows of version 1 the same deployments gave 454 cases in 47 weeks and 1,166 of 2,000 (58.3%), above that floor, so the size is no fixed property of these recordings.

No real beginning outside `2022`, `2023` and `2024` was scored. The count below is from a pipeline that failed its check. This page is no evidence about whales.

Version 2 was written after the check of version 1 had failed and after the counts of version 1 were seen. No real beginning outside the spent deployments was scored before it. A reader may weigh the check of version 2 as a second attempt. If it failed, the plan allows no version 3 in this pull request. It failed. Thresholds were not moved.

The question is the one [T-5184](../onset-elsewhere/README.md) named as next: five-second steps, the listener rule of [T-2038](../../discoveries/slow-click-listeners.md), and the last quarter minute before the onset, from the single clicks of [T-2986](../../tools/whale-minutes.md), and whether H2 with p by F finds a change on the recorders that do not share that sound. H2 and F are the scores of [T-5080](../../tools/onset-lean.md), [T-5134](../../tools/onset-level.md) and [T-5183](../../tools/onset-flip.md). Callers in version 2 are the committed rows in `experiments/whale-minutes/slow/`, not rows rebuilt with `bouts`. This run stops at the count and at what a test of this size could detect. `score` was not run.

## The count, beside the projection of T-5184

T-5184 projected about **114** cases on the 25 independent deployments outside Virginia Canyons, about **270** at Virginia Canyons, and about **385** on the 28 independent deployments, by multiplying minute-level pairs by 1,606 / 380. Those were not counts. The deciding reading here leaves out every committed beginning within 2 s of one of the 83 minute-level cases. It does not add a beginning that appears only after a dropped row, or an examined row, is taken out of the list.

| Set | Cases | Beginnings | Weeks | Recordings with a case | Rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary, 25 deployments, deciding | 351 | 108 | 33 | 89 | 268 |
| of which 8 kHz | 283 | 77 | 17 | 64 | 164 |
| of which 16 kHz | 68 | 31 | 16 | 25 | 104 |
| Virginia Canyons, deciding, not pooled | 90 | 40 | 22 | 40 | 124 |
| `AE22023-705`, no test set | 9 | 7 | 6 | 7 | 29 |
| All 29 other deployments, deciding | 450 | 155 | 57 | 136 | 421 |

Beginnings in the table are beginnings that have a listener. The 28 independent deployments have 351 + 90 = **441** deciding cases, against the projection of about 385. The primary set is larger than about 114. Virginia Canyons is smaller than about 270.

The same count with every beginning kept is 398 cases (120 beginnings, 36 weeks) on the primary set, 125 (48, 27 weeks) at Virginia Canyons, and 13 (10, 7 weeks) at `AE22023-705`. Twelve of the primary beginnings are within 2 s of an examined minute-level case (47 cases), eight at Virginia Canyons (35 cases), and three at `AE22023-705` (4 cases). The identification of those minute-level cases found **83**, **80** independent and **23** outside Virginia Canyons, which is the published second reading.

Applying the beginning rule again after the dropped rows and the examined rows are removed, which is what the made-up studies do, gives the same 351 cases at 108 beginnings on the primary set, and the same 9 cases at 7 beginnings at `AE22023-705`. At Virginia Canyons it gives 93 cases at 41 beginnings in 23 weeks. The deciding count does not add that one beginning.

`listeners` on a reading line in [count.txt](count.txt) is every listener centre on every recording that remains, including recordings with no beginning. It is not the number of listeners on a counted case. In [cases.csv](cases.csv) the sum of `listeners` over the deciding rows equals the case count (351, 90 and 9).

The frame check passed on every deployment. The lowest mean is 0.9992, on `VAC2018-510`. `CHB2017-507` has no committed row in a kept recording, so its mean is none, and it passes. No deployment was left out. Of the committed rows in kept recordings, the caller screens drop 16 sounder rows on the primary set (284 to 268 callers) and, at Virginia Canyons, 14 sounder rows and 693 rows with scatter at least 0.06 (831 to 124 callers). Screen 2, the propeller and double-click majority, drops no row on any deployment. The twelve deployments at 8 kHz stay in the deciding primary set. They hold 283 of its 351 cases.

### By place, beside the minute-level cases of T-5184

Minute-H is the screened minute-level count of T-5184, from its [`design.txt`](../onset-elsewhere/design.txt). It was not recounted here. The single-click columns are the deciding reading of version 2.

| Place | Minute-H cases (beginnings, weeks) | Deciding cases (beginnings, weeks) | Rows |
| --- | ---: | ---: | ---: |
| Virginia Canyons | 51 (33, 15) | 90 (40, 22) | 124 |
| Blake Escarpment | 7 (3, 2) | 12 (6, 6) | 31 |
| Cape Hatteras | 7 (5, 2) | 75 (25, 11) | 51 |
| Jacksonville | 3 (1, 1) | 66 (29, 10) | 67 |
| Gulf of Maine, second site | 2 (2, 1) | 9 (7, 6) | 29 |
| Savannah Deep | 0 | 1 (1, 1) | 11 |
| Charleston Bump | 0 | 30 (10, 8) | 25 |
| Wilmington | 0 | 167 (37, 8) | 83 |

Recording screens partition the same recordings T-5184 counted: 35,669 on the primary set (19,680 kept), of which the `fit` screen removes 15,365, and 8,345 kept at Virginia Canyons, of which the moved-hydrophone screen removes 810. `AE22023-705` keeps 933. Shared dates inside a place are the six pairs T-5184 listed. Cases on those dates stay in the count. `AE22023-705` shares 116 UTC dates with `2023` and is in no test set. `WIL2020-371` shares the date 20220109 with the spent deployments. That one recording is left out of the deciding primary population. It held no case.

At Virginia Canyons, 106 of 124 caller rows and 77 of 90 deciding cases fall in a recording whose stamp hour is 23 or 0 through 11 UTC. The plan does not cut the night. A caller there may be no sperm whale. The set is not pooled with the primary set.

Of the listener centres, 34,974 of 41,183 on the primary set, 10,621 of 11,632 at Virginia Canyons, and 1,538 of 1,730 at `AE22023-705` have no whale-track row of that recording within 6°. The listener is the rule of T-2038, not a row of `whales`.

## The pipeline check

The same program on the spent deployments must find again at least 943 of 1,047 published cases on `2022` with `2024`, and 476 of 559 on `2023`, and must land H2 and F p inside the bands in the plan. All six have to hold. They do not. [attempts.md](attempts.md) records the miss. No floor, band, cut or screen was loosened.

The frame check passed (means 1.0000 on 427, 342 and 306 rows). Screens C1 and C2 would have removed no published row. One transform was fitted on the committed rows of each deployment. No listener entered the fit. `2022` is a rotation by −23.2000° (379 pairs, largest gap of the differences 355.4°). `2023` is a reflection about 64.9000° (280 pairs; the differences have gap 20.7°, the sums 354.5°). `2024` is a reflection about −129.3000° (251 pairs; differences 23.3°, sums 349.6°). Published cases with a beginning within 2 s are 489 of 591, 451 of 559 and 392 of 456. Recovered cases are 478, 404 and 355. The pools are **833 of 1,047** and **404 of 559**.

H2, on every case the pipeline builds on these three deployments, is −0.7053 points on `2022` with `2024` (band −1.16 to −0.16; 1,035 cases, 450 beginnings, 53 weeks) and −1.3859 points on `2023` (band −1.35 to −0.35; 565 cases, 207 beginnings, 25 weeks). The first is inside its band. The second is outside it. F p is 0.141400 and 0.049550, against 0.1529 to 0.2529 and 0.1327 to 0.2327. Both miss. Bearings are not an input of H2. The function is the one version 1 checked against the published strings. This run did not feed it those strings again.

Recording screens remove one published case on `2022` and one on `2023`. Length mismatches are zero.

## Why the check could not pass

Counted after both checks had failed, from committed tables alone: [program](after.py), [output](after.txt). Nothing here was planned.

**The slow rows of T-2986 are a second reading of the sound, not a copy of T-2038's.** Of the published bouts of T-2038, 380 of 439 on `2022`, 281 of 332 on `2023` and 254 of 298 on `2024` have a committed slow row in the same recording that begins within 2 s: **915 of 1,069**. [tools/whale-minutes.md](../../tools/whale-minutes.md#does-it-give-the-numbers-published-before) says that all 1,069 are there "with the directions used there", and its [check](../whale-minutes/check.txt) says how: with the array of the earlier page the clicks of T-2986 give every row. The committed tables and the release carry the corrected directions of T-2986, and with those about one bout in seven has no row that begins within 2 s, and other rows appear. Some of these bouts do have a row that begins at another time: the same check finds 957 of the 1,069 by overlap in time. So the beginnings of 489, 451 and 392 published cases exist in this pipeline, of 591, 559 and 456. The floors of the plan, 943 of 1,047 and 476 of 559, lay above the 881 and 451 that could be reached at all. Where the beginning exists the listener is mostly found: 478 of 489, 404 of 451 and 355 of 392.

**What this does to the reading.** Both versions built their cases from T-2986's clicks, and version 2 from its rows too. H2 on those cases, beside the published reading of [T-5134](../../tools/onset-level.md) on the tables of T-2038, with the p of [T-5183](../../tools/onset-flip.md) from 19,999 sets of signs:

| | T-2038's tables | Version 1 here | Version 2 here |
| --- | --- | --- | --- |
| `2022` with `2024` | −0.66 points, p = .20 (1,047 cases) | −0.77, p = .088 (1,099) | −0.71, p = .14 (1,035) |
| `2023` | −0.85 points, p = .18 (559 cases) | −1.14, p = .11 (550) | −1.39, p = .0496 (565) |

The four numbers of versions 1 and 2 come from one program that failed its check twice, on recordings whose every outcome was known, and one of four lies at the line of .05. Nobody should read a response of whales in it. What it shows is that the p of the reading on one season moves from .18 to .05 with the extraction, and that the made-up studies of T-5134 and [T-5183](../../tools/onset-flip.md) could not see this, because all of them redraw the one set of tables.

**The rows that the sounder screen drops begin just after the full hour.** All 57 rows with `scatter < 0.01` and a gap within 0.02 s of 6.00 s begin 0.8 to 8.1 minutes after a full hour, none in minutes 47 to 58, and all lie at Cape Hatteras, Jacksonville and Virginia Canyons. [T-4601](../../discoveries/sounder-beat.md) names these three places and says that after some three months the pings of the echosounder run into the first recording of the next hour. None of the 57 recordings is among the 425 that T-4601 tested, so this agrees with that page and is no test of it.

## What the study could detect, and rule 1

Made-up studies use each set's own listener tables, on caller rows with examined rows removed, and then apply the beginning rule again. World U draws beginnings evenly. World R moves bouts onto other recordings, at their own times. A real beginning is never paired with its own listeners. Weeks are redrawn. The silence is the one from T-5183: each listener silent for 13 steps, with probability 5% or 10%. Null studies are 8,000 per world. Silence studies are 2,000 per world. Seeds start at 30,000,000. The 99.5% Wilson rule calls F too generous at 455 or more of 8,000, and too strict at 345 or fewer.

| Set | World | Nothing found | Flag | Silence 10% found in U |
| --- | --- | ---: | --- | ---: |
| Primary | R | 406 of 8,000 | level |  |
| Primary | U | 435 of 8,000 | level | 809 of 2,000 |
| Virginia Canyons | R | 437 of 8,000 | level |  |
| Virginia Canyons | U | 382 of 8,000 | level | 305 of 2,000 |

No null world is generous or strict. Primary world U includes 5% in its interval (4.77% to 6.19%). A silence of one listener in ten is found in 40.5% of primary studies in U and in 15.3% of Virginia studies in U. The floor for a reading is 50%. The stronger bar, 80%, is rule 2, and rule 2 is not reached because there is no reading.

Rule 1:

- **Primary: no reading.** The pipeline check failed, and a silence of one listener in ten is found in fewer than 1,000 of 2,000 studies in U. The set has 33 weeks and a study can be formed (210 recordings with a caller row left, 116 of them with a listener).
- **Virginia Canyons: no reading.** The pipeline check failed, and a silence of one listener in ten is found in fewer than 1,000 of 2,000 studies in U. The set has 22 weeks and a study can be formed (112 recordings with a caller row left, 57 of them with a listener).

The sets are not pooled. The primary set would have decided the page. Virginia Canyons would have been secondary whatever it gave. `AE22023-705` is in neither study.

The 16 kHz part of the primary set is a side line and decides nothing. It has 68 deciding cases at 31 beginnings in 16 weeks. Nothing is found in 401 of 8,000 studies in R and 411 of 8,000 in U, both level. A silence of one listener in ten is found in 295 of 2,000 studies in U. It is not an input of rule 1, and it is not a reason to drop the 8 kHz deployments. No silence of 5%, and no silence of 10% in R, was drawn for it.

## The first version

Version 1 rebuilt slow-click rows by running `bouts` on the admitted clicks of the release. Those rows are mostly not the committed rows. In the recordings it kept, the primary set had 284 committed rows, 306 rebuilt rows and 115 pairs within 2 s. Virginia Canyons had 831 committed rows before the scatter cut, 151 rebuilt rows after it and 46 pairs. `AE22023-705` had 29, 32 and 23. On the spent deployments the rebuilt beginnings existed for 485 of 591 published cases of `2022`, 426 of 559 of `2023` and 372 of 456 of `2024`, so about a fifth of the published cases were lost before a listener was matched. The plan of version 1 also forbade a reflection. On `2022` a rotation recovered 467 of 591 cases. On `2023` and `2024` the bearing differences do not lie in an open semicircle, the sums do, and the rule recovered no case. The pools were 467 of 1,047 and 0 of 559. H2 was inside its bands (−0.7720 and −1.1384) and F p was outside them (0.08795 and 0.10600). `pipeline pass=no`.

Its deciding count was 454 cases at 132 beginnings in 47 weeks on the primary set (360 of them at 8 kHz, 94 at 16 kHz), 110 cases at 44 beginnings in 25 weeks at Virginia Canyons, and 12 cases at 10 beginnings in 7 weeks at `AE22023-705`. The made-up studies gave no reading either: primary world R was generous (477 of 8,000), and Virginia found the silence of one listener in ten in 396 of 2,000 studies in U. The primary set found it in 1,166 of 2,000 (58.3%), above the floor of 1,000. Version 2 found it there in 809, with fewer cases, because it takes other rows as callers, a choice made after these counts were seen. The outputs are [first/check.txt](first/check.txt), [first/count.txt](first/count.txt), [first/sight.txt](first/sight.txt), [first/cases.csv](first/cases.csv) and [first/attempts.md](first/attempts.md).

## Two facts about the callers

Both were found after the outputs of version 1 were seen. Neither is a threshold of the check, the level, the sight or rule 1. The sounder rule was not tuned on the cross-table below, and not on any listener quantity.

**The echosounder.** A committed row with `scatter < 0.01` and `|gap − 6.00| <= 0.02` is very likely the recorder's own echosounder, the beat in [T-4601](../../discoveries/sounder-beat.md), and is not taken as a caller. On the rows in kept recordings the screen drops 16 of 284 on the primary set, 14 of 831 at Virginia Canyons, and none of 1,075 on `2022`, `2023` and `2024`. Over every committed row of the 32 tables, the same rule marks 57 rows. All 57 sit in recordings that `experiments/sounder-beat/test.csv` does not list. The one row in a recording classed `beat`, and the three in recordings classed `none`, are not marked. T-4601's rule classifies recordings, not slow rows, so it is not the screen. A row that fails this screen is not a caller, and its bearing still removes clicks within 15°.

**At 8 kHz the gate `low > 0.55` removed no admitted click.** On the admitted clicks of every deployment at 8 kHz the share with `low > 0.55` is 1.0000 (10,368,142 of 10,368,142). That is a result of the threshold on these files, not a constant column: 782,858 of them (7.55%) have a `low` other than 1.00, the lowest 0.56, and of the 6,748,504 clicks there that are not admitted 3 do not pass ([callers.txt](callers.txt), lines `low_values`). The first version of this page said that the gate cannot act there because all energy lies below 4 kHz. That was wrong, and @DenisSergeevitch found it in review. At 16 kHz the share is 0.6212 (18,449,635 of 29,698,755). The three deployments named with the finding sit at 1.0000 (`WIL2018-379`, `HAT2018-381`, `JAX2018-494`) and, at 16 kHz, at 0.4841, 0.6790 and 0.7362 (`WIL2019-532`, `HAT2019-378`, `BLE2019-705`). Version 2 does not apply the gate to a committed row. The 8 kHz deployments stay in the set that would have decided.

## Why the rows are the committed ones

For each deployment, in the recordings that pass screens 1 to 6, [callers.txt](callers.txt) prints the committed rows before the caller screens, the rows `bouts` returns on the admitted clicks (and at Virginia Canyons only those with scatter under 0.06), and the greedy pairs within 2 s. The primary set is 284, 306 and 115. Virginia Canyons is 831, 152 and 46. `AE22023-705` is 29, 32 and 23. `HAT2018-501` is 7, 9 and 0. `JAX2018-494` is 27, 36 and 5. `WIL2018-379` is 38, 37 and 7. Those rebuilt rows are not the callers, not the beginnings, and not an input of H2. The committed rows are in the release at the row's bearing: the frame share is at least 0.9992 wherever a deployment has a row.

## Limits, and what was not checked

- **No real beginning was scored** on the primary set, on Virginia Canyons, on the 16 kHz side line, or on `AE22023-705`. The after-minus-before of a listener at a real beginning was not computed, printed, or read there. The H2 numbers above are the spent deployments `2022`, `2023` and `2024`, whose outcome was already published.
- **The pipeline is unchecked.** Version 2 missed the recovery floors, the `2023` point band and both p bands. The count is not a warrant for a later score. There is no version 3 in this pull request.
- **The check is a second attempt.** The reflection on `2023` and `2024` is the change version 1 refused. It was written after that refusal, because the paired bearings are mirrored there and rotated on `2022`. It was fitted on caller rows only. It was not applied when H2 was computed.
- **What a comparison could not have excluded,** had a reading been made: distance is unknown, whether the listener heard the bout is unknown, silent whales are untested, a row can be chance, and one detector made the clicks. A state that the caller and the listeners share is the competing explanation named in the plan, together with rows that are no sperm whale. At Virginia Canyons that second explanation is the point of the separate set.
- **Not checked:** the sound itself, a second detector, and any recount by a person. Another person can repeat the callers, the check, the count and the made-up studies. No person has recounted them.

The comparisons that sent version 1 back — rebuilt rows against committed rows, the frame share, the mirrored bearings, the echosounder rows and the `low` column at 8 kHz — were first made by Claude Code with separate programs after version 1, on callers and on bearings, not on a listener's clicking, and then again by the program of version 2, with the same numbers except one rebuilt row at Virginia Canyons (152 for 151). Every command of both versions was run a second time by Claude Code and gave the committed files byte for byte. That is a repeat of one program, not a second program. No person has recounted anything here.

## What would have to come first

- **A check that can pass.** Run the listener rule on the clicks of the release with the array that T-2038 used, as `check.py clicks` of T-2986 does for the rows, and ask for the published cases there. Then the loss that comes from the corrected directions is measured apart from a fault of the pipeline, and a floor can be set below what is reachable.
- **The reading of T-2038 on the corrected directions, under a plan of its own.** The table above is the reason. It needs a rule, fixed before the run, for which of the two extractions a later page should trust.
- **More recordings at 16 kHz.** The thirteen deployments at 16 kHz, where the low-frequency gate removes admitted clicks, give 68 cases in 16 weeks, and a silence of one listener in ten is found in 295 of 2,000 studies of that size.

## Repeat it

From the repository root. `DATA` is a folder of the single-click release, one Parquet file for each deployment named in [plan.md](plan.md). `DIR` is a folder for the intermediate tables. The release is tag `whale-minutes`:

```sh
curl -L -o DATA/BLE2018-384.parquet \
  https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2018-384.parquet
```

The same URL with each other file name. `noise.parquet` is not an input. The program checks the SHA-256 in the plan and stops on a mismatch. A derived table of version 1 is refused: the program writes schema 2.

```sh
python3 -I -B experiments/onset-single-clicks/test_single.py
python3 -I -B experiments/onset-single-clicks/single.py callers DATA --derived DIR --jobs 8
python3 -I -B experiments/onset-single-clicks/single.py check DATA --derived DIR --jobs 3
python3 -I -B experiments/onset-single-clicks/single.py count DATA --derived DIR --jobs 8
python3 -I -B experiments/onset-single-clicks/single.py sight DATA --derived DIR --jobs 8
python3 -I -B experiments/onset-single-clicks/after.py | diff experiments/onset-single-clicks/after.txt -
```

The tests and the four lines with `single.py` need numpy and pyarrow, and scipy and numba because `slow.py` of T-2038 imports them (tested with Python 3.13, numpy 2.5.5, pyarrow 27.0.0, scipy 1.18.1 and numba 0.68.1). The four lines also need the release, 783 MB. `after.py` needs only the standard library.

Expect the tests to pass, `pipeline pass=no` in the check, the deciding counts in the table above, `side set=primary16 decides=no`, and `rule1 set=primary reading=no` and `rule1 set=virginia reading=no`. `score` refuses to run unless it is given the plan commit and the confirmation sentence in the plan. This run did not execute it. As written it holds only the pipeline clause of rule 1 and does not print rule 2 (a dated note in the plan), so a later plan must not use it as it is.

Sources: ADEON ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)) and AEON ([S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). The single-click release and the minute tables are T-2986 by @lemonleks. The listener rule and the published Northeast Channel cases are T-2038 by @abarsegov.
