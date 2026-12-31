# Plan · Does the T-4957 calibration at `SAV2019-679` depend on a few reused donor whales?

**Sensitivity analysis.** The split between odd and even weeks was known before this plan was written. The same recordings are used again, so nothing here is a confirmation or a replication.

@a-sido with Cursor Auto · 30 December 2026 · committed before the click file or any sound was downloaded for this study, and before any crossed pair was planted.

## The original verdict stays

[T-4957](../../theories/current/beginnings-savannah-later.md) ([#4957](https://github.com/DenisSergeevitch/whales2human/pull/4957), [plan](../savannah-later/plan.md) at `e10ada2957`) passed its planted check at `SAV2019-679`: 106 of 126 trains planted at 5.8 dB were found (84.1%, 101 needed) and 3 of 126 with nothing planted (2.4%). Its corrected share is 57.7% (45.0 to 67.9) and vote 1 repeats. That verdict, its plan, programs and tables are not edited. This study adds a description beside them.

## One sentence

The closest result is T-4957, and this study shares all of its hosts and donors at `SAV2019-679`, 132 of its 134 recordings. In T-4957 the odd weeks gave 75 of 75 finds and the even weeks 31 of 51, and because `gate.py pick` draws donors only from the same half, the published tables cannot separate "the even donors are harder to find" from "the even host recordings are harder". Planting every donor in every eligible host separates them: the first explanation predicts a larger gap between odd and even donors inside one host, the second a larger gap between odd and even hosts for one donor.

No open pull request on 30 December 2026 crosses donors and hosts of this search or studies donor reuse at `SAV2019-679`. Related open work: [#4981](https://github.com/DenisSergeevitch/whales2human/pull/4981) at Jacksonville and [#4988](https://github.com/DenisSergeevitch/whales2human/pull/4988) at Cape Hatteras run the same search elsewhere, and [#4579](https://github.com/DenisSergeevitch/whales2human/pull/4579) covers `BLE2019-705`, `SAV2018-509` and masking by a nearby companion. None of those recorders is scored here, and no masking test is run.

## What this study can settle

It can say whether the 39.2-point gap between the halves follows the donors or the hosts, and whether the 80% line still holds when each donor counts once and when each donor day is left out. It scores no listener and uses no new encounters, so it can pass no check of the [progress bar](../../AGENTS.md#the-translation-progress-bar).

| | |
| --- | --- |
| Acoustic distinction | A minute of clicks of a loud followed whale, made fainter (5.8 dB) and added to the sound before another beginning |
| Prediction time | None. This is a retrospective check of a measurement. Direction and pace come from the minute after the planted one |
| Caller | The donor: one followed track of the T-2986 click file. A track number holds only inside its recording |
| Recipient | None. The host is a recording |
| Behavior | Whether T-3944's search finds the planted train |
| Horizon | 60 to 10 s before the host's beginning |
| Unit | One pair of host and donor. Pairs share donors and hosts, so results are grouped by donor, donor day and host week |
| Expected direction | Open. Either donors or hosts may carry the gap |
| Strongest rival | For a donor effect, a host effect, and the reverse. A donor effect includes the donor's fixed direction and pace |

## What was already seen

- Every published number of T-4957, including 75 of 75 in odd weeks and 31 of 51 in even weeks, and the maintainer's remark on the weaker even weeks. The published results of T-3944 and of the other recorders.
- From the published `planted.csv.gz` files of T-4957, only the identifiers of hosts and donors and how many hosts had a followed whale in that minute (14 odd, 8 even). I did not tabulate finds by donor or by host day before this commit.
- The donors and their uses in T-4957:

| Half | Donor day | Donors | Uses in T-4957 | Hosts on that day |
| --- | --- | ---: | ---: | ---: |
| Odd | 2020-01-06 | 1 | 6 | 2 |
| Odd | 2020-02-19 | 1 | 6 | 4 |
| Odd | 2020-06-08 | 1 | 5 | 0 |
| Odd | 2020-08-17 | 11 | 58 | 12 |
| Even | 2020-04-02 | 1 | 14 | 6 |
| Even | 2020-05-03 | 5 | 37 | 10 |

Because every odd find is known, one consequence for the original 126 pairs is known in advance: without the 58 uses of 2020-08-17, 48 of 68 remain (70.6%). The fragility rule below is therefore applied only to the new crossed table, whose outcome is unknown. The same leave-out on the original 126 pairs is reported for completeness and carries no verdict.

## Recordings and split

All 126 hosts and 20 donors of T-4957. There is no training and no test split. Nothing is fitted for the verdicts.

The hosts lie on 38 days in 28 weeks: 2019-11-12, 2019-11-26, 2019-12-28, 2020-01-06, 2020-01-12, 2020-01-13, 2020-01-29, 2020-02-17, 2020-02-18, 2020-02-19, 2020-02-23, 2020-02-24, 2020-03-05, 2020-03-10, 2020-03-13, 2020-03-17, 2020-03-18, 2020-04-01, 2020-04-02, 2020-04-11, 2020-04-12, 2020-04-17, 2020-04-28, 2020-05-03, 2020-05-08, 2020-05-16, 2020-05-24, 2020-06-10, 2020-06-22, 2020-07-05, 2020-07-24, 2020-08-17, 2020-08-18, 2020-08-22, 2020-08-26, 2020-09-17, 2020-10-24 and 2020-11-28. The six donor days are in the table above. A day is the first eight characters of the recording name, a complete UTC stamp, so no date is partial. A week is the number of days since 1 January 1970 divided by 7, rounded down. The half of a host or a donor is the parity of its own week.

The click file and the sound are two views of the same recordings. Several donors of one day may be the same animal in successive recordings, which is why donor days are left out whole.

## Inputs

- Sound: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences (2020), *ADEON Raw Passive Acoustic Data*, NOAA NCEI, [doi:10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90), folder `adeon/audio/sav/adeon_sav_amar679.1-2-3-4.16/audio/`. The listing of 627 files is checked against [S-AEONS](../../SOURCES.md#s-aeons-adeon-and-aeon-starts-and-stops) [`inputs.csv`](../start-stop/inputs.csv). Each downloaded file must have the object name, MD5 and size in T-4957's [`files.csv.gz`](../savannah-later/files.csv.gz). Terms: no licence named on the landing pages; NOAA asks for the citation and gives no warranty. No sound is published.
- Single clicks: `SAV2019-679.parquet` from the [release of T-2986](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) by @lemonleks, SHA-256 `9bea7fd378bdc0abd2a4009ee56ce4e4c645cae0ffbb66985622b540f1ffde57`.
- Programs of T-3944 by @codeproger and tables of T-2986 and T-4957, with SHA-256 in [inputs.sha256](inputs.sha256). If one differs, the run stops.
- Known faults: the mast leans 4.4 degrees toward −136 and the tables already apply that. `moved.csv` lists no change of lean for this recorder, so a donor's direction is the same in every host.

## Method

### 1. Rebuild and confirm

Run `gate.pick` of [`gate.py`](../turn-to-starter/gate.py) with the recorder set to `SAV2019-679`, for the even and the odd half, 75 hosts each, seeds 20261227 and 20261228, as [`run.py`](../savannah-later/run.py) of T-4957 does. Then run `gate.host` unchanged on those 126 pairs at all four levels.

Every host recording and its donor must equal the published pair, in the same order, and the count at 5.8 dB must be 106 of 126. I report how many rows differ in any field. If the pairs or the count differ, the study stops and the difference is investigated and written down before any crossed pair is scored.

### 2. Which pairs qualify

All 2,520 combinations of the 126 hosts and the 20 donors that T-4957 used. Donors that `gate.pick` could have drawn but did not are counted and left out. A pair is kept when it meets the two rules of `gate.pick`, copied here. The restriction to the same half is the only rule dropped.

1. **Another day.** The donor's day differs from the host's day. This removes 194 pairs, all inside one half.
2. **Free direction.** Busy directions of the host recording are, from clicks without an echo mark: for each followed whale and each whole minute (second divided by 60, rounded down) in which it clicked, the mean direction of those clicks; and for each 60 s window starting at 0, 60, 120 … while the start is before the last click, the direction of every click that has 8 or more clicks of that window, itself included, within 4 degrees. The donor's direction is turned to the arms of the recorder with the vertical of the donor's date and back with that of the host's date. The pair is kept if there is no busy direction or the largest cosine to one is below the cosine of 20 degrees. If both rules fail, the pair is counted as same day.

Every one of the 126 original pairs must be kept, otherwise the study stops.

### 3. Planting and search, unchanged

These rules are those of T-3944's [method in words](../turn-to-starter/method.md) and of the [T-4957 plan](../savannah-later/plan.md#method). The hashed programs decide where the text is shorter.

- **Donor.** A followed whale whose table interval is not 1.4 s or more, with 60 or more clicks and a median loudness of 22 dB or more. Start times run from the first whole second at or after its first click, in steps of 20 s, while more than 120 s remain before its last click. The first start with 20 or more clicks in each of the next two minutes and a median of 22 dB or more in the first is taken. Direction is the mean and pace the median steady interval of the second minute. Intervals of 0.12 s or less are dropped; an interval is steady if it and the one before lie strictly between 0.35 and 2 s and differ by less than a fifth of the one before.
- **Sound.** The host piece runs from 62 s before the beginning to 1 s after it, the donor piece from 1 s before its start to 61 s after, zeros where the recording does not reach. Both are band-passed forwards and backwards (fourth-order Butterworth, 2,000 to 7,600 Hz). The first second of the host piece is then dropped.
- **Planting.** Each donor click in its first minute is cut from 32 samples before to 128 after, with linear ramps of 16 and 32 samples, and added at the same place in the host piece. Power is the sum of the four squares averaged over 8 samples. The host floor is the median over whole seconds of the median power at every eighth sample. All clicks of the donor are scaled by one factor so that their median peak power equals 10^0.58 floors less 1.12 times the median host power at every eighth sample.
- **Search.** The four hydrophones are shifted for the donor's direction along the arms (delay −`VERT` · T⁻¹v / 1,500 m/s). Total is the sum of squares and beam a quarter of the squared sum, averaged over 20 samples; rest is (total − beam) / 3, at least 0. The floor is the median rest of each whole second at every eighth sample. F = beam / max(rest, floor). Peaks have F above 2.5, at least 20 ms apart, rest below 2.5 floors, in seconds 1 to 51. A peak weighs min(2.2 ln F − 4, 4). A link of d seconds costs the least of ½ (ln(d / (m p)) / 0.2)² + 0.7 (m − 1) for m = 1, 2, 3 when 0.3 p < d ≤ 3.6 p, or 3 when d > 0.3 p. With fewer than 3 peaks the score is 0. How far the train is off comes from the summed cross-spectra of its clicks on a 1 degree grid out to 16 degrees.
- **A find** has a score of 3.6 or more and is off by 5 degrees or less, with the score rounded to two decimals and the degrees to one.

For every kept pair, the original ones included, the search runs twice: with the train planted at 5.8 dB and with nothing planted, in the same direction and at the same pace. Other levels are not run.

### 4. Donors or hosts

All rates use finds at 5.8 dB over kept pairs.

- **Donor contrast D.** For each host with at least one kept odd donor and one kept even donor: the rate of its odd donors less the rate of its even donors. D is the mean over those hosts.
- **Host contrast H.** For each donor with at least one kept odd host and one kept even host: the rate in its odd hosts less the rate in its even hosts. H is the mean over those donors.

The larger of D and H, compared as signed values before rounding, names the main source of the gap: **donors** if D > H, **hosts** if H > D. The source is **unsettled** if D equals H or if the larger one is not above zero.

### 5. Weighting and leaving out

- A donor's rate is its finds divided by its kept pairs.
- **Equal donor weighting:** the mean of the 20 donor rates.
- **Equal donor-day weighting:** the mean of the donor rates of each day, then the mean over the six days.
- **Leaving out one donor day:** drop every donor of that day and take the mean of the remaining donor rates. Hosts of that day stay. This is done once for each of the six days.

**Fragility rule, fixed in advance.** The calibration is **fragile** if the equal-donor rate is below 80%, or if leaving out any one donor day puts the rate below 80%. Exactly 80% is not below. Comparisons use exact fractions. Otherwise the calibration **holds up** in this check. Equal donor-day weighting, the pooled rate and the empty-minute rate do not enter the rule.

### 6. When to abstain

The study gives no verdict on either question, and reports only counts, if fewer than 100 hosts have both an odd and an even donor, or if any of the 20 donors lacks a host in either half. A file that fails to download or fails its MD5 is tried up to three times; if sound is still missing, the run stops.

## Reported without a verdict

- Counts of pairs kept and excluded by reason, and the finds in each of the four cells of donor half by host half.
- The pooled rate over all kept pairs, and the pooled rate after leaving out each donor day.
- The rate of each donor and each donor day, with the donor's pace, height, number of planted clicks in the 50 searched seconds, and its finds in the original pairs.
- D and H after leaving out each donor day, and whether the named source stays the same in all six. If it changes, the result page says that the attribution depends on that day.
- D with each donor weighted by its number of uses in T-4957; D with each donor day weighted once inside its half; H with each donor weighted by its uses; H with each host day weighted once inside its half.
- A split of the gap between the two same-half cells into a donor part and a host part, averaging the two orders. Each cell is the mean over its donors of the donor's rate in that host half.
- The spread of donor rates and of host rates, and the shares of variance of the 0/1 finds explained by donor alone and by host alone (between-group sum of squares over total).
- Hosts by host day and host week, and the equal-donor rate without the host week that has the most hosts (the earlier week on a tie).
- Misses split into score below 3.6 and score of 3.6 or more but off by more than 5 degrees.
- The empty-minute rate, pooled, by cell and with equal donor weighting, beside T-3944's 10% line. The equal-donor rate over pairs with no empty-minute find.
- On the original 126 pairs: equal donor weighting and leaving out each donor day.
- How often another draw of one donor per host would reach 101 of 126: 10,000 draws with Python `random.Random(4957)`, hosts in sorted order of recording name, each host taking one kept donor uniformly with `choice`. Once from donors of the same half and once from all donors.

## Uncertainty

Six donor days, two of them in the even half, support a description and leave-one-out ranges. They do not support a precise interval, so no interval over donors is given. For the hosts alone, a 95% range of D, H and the equal-donor rate is given by drawing whole host weeks with replacement inside each half 4,000 times (NumPy `default_rng(0)`, 2.5 and 97.5 percentiles), holding the 20 donors fixed. A draw in which a donor has no host in one half is skipped and counted. This range ignores the choice of donors and is too narrow for the calibration as a whole.

## What could this study detect?

No listener response is interpreted. The useful change is 4.1 points, the margin of T-4957 over 80%. With 11 of 20 donors on one day, leaving out that day moves the equal-donor rate below 80% whenever the other nine average below 80%, so the rule can be met. The two contrasts can differ by the full 39 points. The design goes ahead as a description.

## What follows

If the calibration is fragile, the 57.7% share is qualified on the T-4957 page in an added section, with the original verdict left in place. The share itself is (F − b) / (1 − b) and does not use the recovery rate; what weakens is the condition under which it was counted. If the calibration holds up, the added section says so. In both cases the README discovery table and the progress bar stay unchanged, because T-4957 has no row there.

## Checks

- The 126 original pairs inside the crossed table must give the same finds as the rebuild.
- A second count of D, H, the weighted rates, the leave-outs and both verdicts, written apart from the scorer with exact fractions.
- T-3944's [second program](../turn-to-starter/second/second.py), `one_host` with the donor's date and only the recorder name changed, on 200 kept pairs drawn with `random.Random(20261230).sample` from the pairs sorted by host recording and donor. I report how many finds at 5.8 dB agree. That program scales the planted clicks a little differently, so full agreement is not expected.
- Anything looked at after scoring is marked as chosen afterwards.
