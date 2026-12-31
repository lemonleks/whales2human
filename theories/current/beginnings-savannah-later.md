# T-4957 · Does a faint train lie before about half of the beginnings at the later Savannah Deep recorder?

**The unchanged search passed its check, and the planned share repeats.** At `SAV2019-679` the search found 106 of 126 trains planted at 5.8 dB (84.1%) and 3 of 126 with nothing planted (2.4%). Both T-3944 lines hold: 80% planted and 10% empty. A faint train lies before 111 of 180 beginnings, 61.7% (49.5 to 71.2). Taking off what the search finds 12 and 16 degrees to the side leaves **57.7% (45.0 to 67.9)**, against 48.3% at Blake Escarpment. Vote 1 asked for 35% or more with the interval starting at 25% or more, and that holds.

**The rougher rule without the sound does not carry over.** Only 25 beginnings are 18 dB or louder with no click in the minute before, below the floor of 50. Among those 25 a faint train lies before 7, 28.0%. That share is reported without a vote.

@a-sido with Cursor Auto · [#4957](https://github.com/DenisSergeevitch/whales2human/pull/4957) · plan at `e10ada2957`, before any sound of this recorder was opened · [plan](../../experiments/savannah-later/plan.md) · [replay](../../experiments/savannah-later/README.md) · follows [T-3944](already-clicking.md), [#4510](https://github.com/DenisSergeevitch/whales2human/pull/4510) and [#4565](https://github.com/DenisSergeevitch/whales2human/pull/4565) · no listener

## Why this recorder

[T-4565](beginnings-savannah.md) ran the same search at `SAV2018-509` and missed the planted check by one train, so it named the same search at another deep recorder, with the planted check read before the share. `SAV2019-679` is the later Savannah Deep deployment. The published list has 180 beginnings in 128 recordings, on 38 days from 12 November 2019 to 28 November 2020, in 28 weeks. Those dates do not overlap `SAV2018-509`, whose last beginning is 13 August 2019. No recording name is shared. Ninety-one days lie between the two deployments. Same site, later season: this is a new deployment, not a new population, and whales may recur.

The mast leans 4.4 degrees. The tables already apply the lean. Depth in the recorder table is 790 m. One beginning date, 12 November 2019, is also a beginning date of `BLE2018-384`. Seven beginning dates overlap `BLE2019-705`. Those are other places and other recordings.

Every rule is that of T-3944, run by its own programs with only the recorder and the archive folder set anew. The 80% and 10% lines were not changed after the `SAV2018-509` miss. `SAV2018-509` was not rescored.

## Calibration, read before any share

| | Later Savannah Deep | Blake Escarpment |
| --- | ---: | ---: |
| Hosts | 126 | 230 |
| Planted at 5.8 dB, found | 106 of 126 (84.1%) | 195 of 230 (84.8%) |
| Found with nothing planted | 3 of 126 (2.4%) | 20 of 230 (8.7%) |

The even half alone found 31 of 51 planted trains at 5.8 dB. The plan pools the halves, and the pooled check holds. The planted check was written down before any share of the beginnings was read.

## What we found

| | Later Savannah Deep | Blake Escarpment |
| --- | ---: | ---: |
| A faint train before | 111 of 180, 61.7% (49.5 to 71.2) | 708 of 1,272, 55.7% |
| Less the finds 12 and 16 degrees to the side | 57.7% (45.0 to 67.9) | 48.3% |
| Rule of use, 18 dB or louder and no click in the minute before | 7 of 25, 28.0% | 53 of 210, 25.2% |

Intervals are 95% over whole weeks. A standard-library recount gave the same calibration counts, the same 111 finds and the same corrected share. Its interval ends differ slightly, 45.7 to 68.2, because it uses a different generator. T-3944's second program agreed on every find among 169 beginnings and 1,158 turned directions. Run on the published Blake tables, the scorer reproduces T-3944's numbers.

The published beginning list was rebuilt from the click file before scoring. Both lists have the same 180 starts. Five fields of one beginning differ by rounding or by one click, and none of them decides who qualifies. The published list was scored.

Without a vote: the older correction with turned directions leaves 58.7%. By the rhythm, 89 of the 111 trains can be read, and the share called the same whale is 108% (78 to 149). A share above 100% is the ratio of two estimates, not a count of whales. On days of kind `sperm` the corrected share is 70.4% (60.7 to 83.0). Without the largest week it is 56.6% (42.8 to 68.2). Two weeks have 23 beginnings; the scorer drops the earlier one, 11 and 12 April 2020. December 2019 has 0 finds in 2 beginnings; November 2020 has 0 in 2. April 2020 holds 46 of the 180 beginnings.

## What this does not show

It does not show that a particular whale had already been clicking, or that any other whale heard it. A recorder hearing a train from the same side does not separate the beginner from another faint whale nearby. The rhythm count does not close that gap. It does not rescue the failed checks at Virginia Canyons or at `SAV2018-509`. It says nothing about a listener, and it moves no check of the progress bar. Same site, later season is not a new collection or population.

The next useful test is a listener score only after enough clean beginnings, or the same search in another collection. Changing a calibration line after a miss would not be that test.

Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, kept by NOAA. Single clicks: @lemonleks, [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). No sound is published here.

## Sensitivity to the donor whales

**Sensitivity analysis, 30 December 2026. The original verdict above stands: calibration holds with 106 of 126.** @a-sido with Cursor Auto · [#5123](https://github.com/DenisSergeevitch/whales2human/pull/5123) · [plan](../../experiments/savannah-donors/plan.md) at `de88671df6`, committed before any crossed pair was planted · [replay](../../experiments/savannah-donors/README.md)

**The gap between odd and even weeks follows the planted whales, and the calibration is fragile by the rule fixed in advance.** The 57.7% share should be read with that qualification. The share itself is computed without the recovery rate. What weakens is the condition under which vote 1 was counted.

T-4957 planted only 20 donor tracks, every one this recorder offers under T-3944's rules, in 126 host recordings. They come from six days, and 11 of them from 17 August 2020. Odd weeks gave 75 of 75 finds and even weeks 31 of 51, a gap of 39.2 points that was known before this analysis. Each host had received a donor of its own half, so donors and hosts could not be told apart.

The rebuild from the sound gave the same 126 pairs and the same 504 rows. Every donor was then planted in every host at 5.8 dB with T-3944's unchanged search and thresholds. Of 2,520 pairs, 194 share a day and 442 point within 20 degrees of a busy direction. The other 1,884 were searched, and all 126 hosts and 20 donors contribute to both comparisons.

| Donors | In odd-week hosts | In even-week hosts |
| --- | ---: | ---: |
| 14 from odd weeks | 717 of 735 (97.6%) | 563 of 588 (95.7%) |
| 6 from even weeks | 239 of 340 (70.3%) | 143 of 221 (64.7%) |

- **Donors or hosts.** Inside the same host, odd-week donors are found 30.8 points more often than even-week donors. For the same donor, odd-week hosts are 2.7 points better than even-week hosts. Donors are the main source by the planned rule, and they remain so after leaving out any one donor day (22.2 to 52.1 points against 1.7 to 3.1). Weighting donors by their original uses gives 34.2 against 3.7. Drawing host weeks again with the donors fixed gives 27.0 to 35.6 and 0.6 to 4.2.
- **Weighting.** With each donor counted once the search finds **88.0%**. With each donor day counted once it finds 85.5%, and over all pairs 1,662 of 1,884 (88.2%).
- **Leaving out one donor day.** Without 17 August 2020 the remaining nine donors average **78.6%**, below 80%, so the calibration is **fragile**. Pooled over pairs it is 79.0% (674 of 853). Leaving out any other day gives 87.4 to 93.2%.
- **Nothing planted.** The search found a train in 61 of 1,884 pairs (3.2%), under T-3944's 10% line. One donor direction, `20200503T091359Z-0`, reached 14 of 89.

| Donor day | Half | Donors | Original pairs | Crossed pairs | Without this day |
| --- | --- | ---: | ---: | ---: | ---: |
| 2020-01-06 | odd | 1 | 6 of 6 | 107 of 107 (100%) | 87.4% |
| 2020-02-19 | odd | 1 | 6 of 6 | 101 of 101 (100%) | 87.4% |
| 2020-06-08 | odd | 1 | 5 of 5 | 84 of 84 (100%) | 87.4% |
| 2020-08-17 | odd | 11 | 58 of 58 | 988 of 1,031 (95.8%) | **78.6%** |
| 2020-04-02 | even | 1 | 5 of 14 | 44 of 99 (44.4%) | 90.3% |
| 2020-05-03 | even | 5 | 26 of 37 | 338 of 462 (73.2%) | 93.2% |

Four donors fall below 80%. `20200503T083401Z-1` was found in 3 of 91 hosts; only 13 of its clicks lie in the 50 searched seconds. `20200402T063401Z-0`, used 14 times in T-4957, was found in 44 of 99 despite 80 clicks. `20200503T065359Z-0` reached 60.7% and `20200817T225401Z-0` 66.3%. The first three account for all 20 original misses. The halves are not uniform: three of the six even-week donors reach 99% or more, and one donor of 17 August is weak. Donor rates span 3.3 to 100% and host rates 75 to 100%. In 220 of the 222 misses the score was below 3.6. Without the largest host week the rate is 87.5%. Drawing one donor per host again from the same half reaches 101 finds in 93.3% of 10,000 draws.

**Chosen after the score, without a verdict.** The four weak donors hold 210 of the 222 misses. Leaving out any single donor keeps the rate between 87.4 and 92.5%. The drop below 80% needs both the loss of 17 August and the weakest donor: without that one donor as well, the other eight average 88.0%. Counting each of the five remaining days once gives 83.4%. The planned rule decides the verdict.

**Checks.** The 126 original pairs inside the crossed table give the same finds. A separate recount agrees on every decisive number. T-3944's second program agrees on 199 of 200 sampled pairs.

**Limits.** Six donor days, two in the even half, support a description and leave-out ranges and no precise interval. Several tracks of one day may be one animal. A donor carries its fixed direction and pace with it, so this analysis does not say which property of a donor makes it hard to find, or whether such donors resemble real faint trains. The same recordings were used again, no listener was scored, and no other recorder was examined.

**Next.** A calibration that counts donor days, with a minimum number of them and a cap on the weight of any one day, fixed before it is run on a recorder not yet scored. A listener score still needs enough clean beginnings.
