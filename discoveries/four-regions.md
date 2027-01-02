# T-5592 · The newest echo tools in four more sea regions: they find more echoes and take more out, the waves are not shown

1 January 2027 · @Tenischev with Claude Code (Claude Opus 5.6) · [#5592](https://github.com/DenisSergeevitch/whales2human/pull/5592) · [Plan](../experiments/six-regions/plan.md) · [Details](../experiments/six-regions/details.md) · [Replay](../experiments/README.md#the-newest-echo-tools-in-four-more-regions)

**A microphone near the sea floor hears a whale's click twice: straight, and again as an echo from the surface. Our tools find whales by the line that these echoes make, and take the echoes out of the sound. Off California the newest version missed one of the marks for finding ([T-5021](california-test.md)). Here it gets the same marks again at Point Sur, Onslow Bay, Blake Plateau and American Samoa, where our tools had never been. All settings were public before the first recording was read whole.**

- **Finding: passed, all four marks.** The newest version has a confirmed echo in 1,624 half-minutes instead of 995, and 71 of 100 of its lines are confirmed instead of 56.
- **Taking out: passed, but the gain is small.** At confirmed lines 37.4 of 100 loud clicks go instead of 31.3. Where no line is, 1.0 of 100 are lost instead of 0.8. About 35 of 100 clicks stand at such a line only by chance, so not all of them should go.
- **Waves: not passed.** The echo's tail does not follow the steepness of the waves surely enough (chance .050, .01 was asked).
- **Distance and ground** had no vote, because nothing here can judge them.
- **By region:** finding more is sure at American Samoa, Blake Plateau and Onslow Bay. At Point Sur it is not sure.
- **The judge has one microphone and is rough,** and the gain in finding hangs on one of its two questions ([below](#what-speaks-against-us)).
- **We had counted "taking out" wrongly at first.** The first public count forgot a rule of our own plan. The numbers here are the right ones ([what went wrong](#two-faults-in-our-count)).

![Three panels, one row for each region. Left, half-minutes with a confirmed echo: the newest version has more in all four. Middle, how many of 100 lines are confirmed: more at American Samoa, Blake Plateau and Onslow Bay, slightly fewer at Point Sur. Right, how many of 100 loud clicks at confirmed lines go: more at American Samoa and Blake Plateau, about as many at Onslow Bay and Point Sur](../experiments/six-regions/six-regions.png)

*How to read it: each row is a region. Grey is version 3, blue the newest version. In every panel farther right is better.*

## What was tested

- **Old:** [version 3](one-against-four.md), as in every test so far.
- **New:** the mended version 4 of T-5021 with one more mend, made on known sound: it leaves out recorder ticks that are wider than the earlier mend expects ([wide_ticks.py](../experiments/engine-filter/wide_ticks.py)). No weight and no limit was changed. The filter for ships' engines ([T-5337](engine-filter.md)) is not used.

**120 recordings with a whale's sound and rhythm,** 30 from each region, by 12 recorders at 750 to 1,412 m. They cover 117 recorder-days (one recorder, one date) on 117 different dates, 1 February 2007 to 3 May 2024. No two recorders share a date. Beside them 20 quiet recordings, 5 from each region, on 20 dates from 10 October 2008 to 14 April 2024. All 140 could be read.

| Region | Recorders | Depth, m | Recorder-days with whales | From ... to |
| --- | ---: | --- | ---: | --- |
| American Samoa | 1 | 750 | 28 | 21 July 2023 to 3 May 2024 |
| Blake Plateau, off Georgia | 1 | 961 | 30 | 12 July 2017 to 8 June 2018 |
| Onslow Bay, North Carolina | 2 | 914 and 952 | 29 | 19 August 2011 to 17 September 2012 |
| Point Sur, central California | 8 | 833 to 1,412 | 30 | 1 February 2007 to 28 March 2012 |

At Blake Plateau the archive gives only the depth of the microphone, 941 m. We take the ground 20 m under it. That is an assumption.

**How the places were chosen.** We looked at six regions, about a minute of each of 9,218 recordings. The Line Islands (4 recordings with a whale) and Tinian (4) had too few and are out. Our first look was too easy: it took knocks for whales, 944 recordings of 7,000. Pictures of the sound showed it, and a second look asks for a whale's sound, too ([look](../experiments/six-regions/look.md)).

**The judge** is the one of T-5021. A whale's click is now louder, now fainter, and a louder click must have a louder echo. A line is **confirmed** if its loudness follows like that and if not much stands at twice the delay. Of lines that four microphones had backed it confirms 55 of 100, of those not backed 37. So "not confirmed" does not mean false, and "confirmed" does not mean proven.

**Ships.** In T-5021 we saw afterwards that ships' beats can pass this judge. So every half-minute whose sounds stand on a row of equal steps is out from the start, for both versions. That takes 257 of 3,621 half-minutes with a line. By lot it would be 58.

## Result

| Step | What had to come out | Version 3 | Newest version | Verdict |
| --- | --- | --- | --- | --- |
| **1 Find,** all four: | | | | **passed** |
| half-minutes with a confirmed line, less those 73 ms later | more, whole range above 0 | 995 (less 18) | 1,624 (less 24); +64 of 100 (+42 to +93) | yes |
| lines confirmed | 50 of 100 | 1,112 of 1,983 = 56.1 | 2,143 of 3,011 = 71.2 (64.5 to 77.1) | yes |
| lines left when all sounds are shaken | at most 10 for 100 | 215 of 2,313 = 9.3 | 42 of 3,580 = 1.2 | yes |
| half-minutes, if both are made equally reliable | more, whole range above 0 | 995 | +63 of 100 (+42 to +91) | yes |
| **2 Take out,** both: | | | | **passed** |
| clicks of 18 dB and more at confirmed lines gone, less those 40 ms later | more, whole range above 0 | 31.3 of 100 (12,207 clicks) | 37.4; +5.2 (+2.6 to +9.3) | yes |
| the same clicks where no line is, lost | at most 3 of 100, surely not 1 more than before | 0.8 of 100 (56,593 clicks) | 1.0; +0.3 (+0.1 to +0.5) | yes |
| **3 Distance** | no vote | | 38 to 64 of 100 over 3 km | none |
| **4 Waves,** tail against steepness | chance .01 or less | +.24 (.065), 49 recorder-days | +.26 (.050), 48 recorder-days | **not passed** |
| **5 Ground** | no vote | version 1: 14 whales can be used | 11 | none |

*Ranges hold 95 of 100 draws of weeks of a recorder: 96 such weeks with all 120 recordings in step 1, 75 with 87 recordings in step 2. Step 2 cleans one piece of each recording where either version has five lines or more. These are 89, and in two of them every line of the piece is in a half-minute of a ship. "Confirmed lines" are there those of both versions together. The shaken lines are counted with ships.*

**The quiet recordings:** version 3 has no line there, the newest version 3, and none is confirmed.

## Each region

| Region | Half-minutes with a confirmed echo | At equal reliability | Of 100 lines confirmed | Of 100 loud clicks at confirmed lines gone |
| --- | --- | --- | --- | --- |
| American Samoa | 279 → 521 | **+87 (+58 to +137)** | 51 → 63 | 13.7 → 21.6, +8.0 (+5.2 to +17.0) |
| Blake Plateau | 226 → 332 | **+47 (+3 to +125)** | 44 → 79 | 45.2 → 53.7, +8.4 (+0.9 to +16.8) |
| Onslow Bay | 145 → 302 | **+108 (+34 to +237)** | 51 → 68 | 48.6 → 50.5, +1.9 (−4.4 to +13.6) |
| Point Sur | 345 → 469 | +31 (−3 to +83), not sure | 78 → 75 | 54.0 → 56.0, +2.0 (−3.6 to +10.8) |

*How to read it: the arrow goes from version 3 to the newest version. Four regions are four tries, so one of them alone weighs less than all together.*

The gain in finding does not hang on one region: without any one of them it is +55 to +80 of 100, and always surely above 0.

**Taking out, by the mark of step 2,** is sure by itself at American Samoa and Onslow Bay. Without American Samoa, which has 6,322 of the 12,207 clicks, it is 50.3 → 54.3 of 100 and passes the mark only just: +4.6 (+1.2 to +9.1) after what goes 40 ms later is taken off. Few clicks go at American Samoa. The sound there is dense, with two and a half times as many loud clicks in a piece as elsewhere. Whether that is the reason we have not tested.

## What speaks against us

- **Without the question at twice the delay the gain is no longer sure:** +20 of 100 half-minutes (−2 to +46), and at equal reliability −13 (−36 to +35). That question is there because a ship's beat goes on and an echo does not. We looked at the 560 lines of version 3 that fail only this question. In recordings with ten or more of them, 98 of 100 stand at whole multiples of one delay, as beats do. By chance it would be 36. For confirmed lines it is 51, by chance 41 ([output](../experiments/six-regions/beats_check.txt)). So we take them for beats. This check was made after the count.
- **Our judge may favour the new version.** The newest version looks at twice the delay when it chooses its lines. The judge asks the same. The loudness, its other question, is used by neither version.
- **Many echoes stay in.** Of 100 loud clicks that stand at a confirmed line for more than chance, about 58 go (43 to 80), with version 3 48. This estimate had no vote and was made afterwards.
- **The recordings were chosen by loud clicks** (18 dB or more). Places with faint whales only are not in the test.
- **One recorder each at American Samoa and Blake Plateau.** What holds there holds for that recorder.

## The waves

The tail of an echo is longer when the sea is rougher. T-5021 had asked for the steepness of the waves and missed it with a chance of .051, so it was asked once more: +.26, chance .050, from 48 recorder-days of 9 recorders (version 3: +.24, chance .065, 49 recorder-days). **Not shown, for the second time.** The height of the waves, which looked better in T-5021, has +.22, chance .089 here (version 3: +.15, chance .173). So neither measure has held up in a planned test at new places.

## Two faults in our count

The plan leaves the half-minutes of ships out for both versions. The count of step 1 did so. Two other steps did not.

- **Step 2.** In the first public count, 9,247 of 25,265 "clicks at confirmed lines" came from one recording at American Samoa with a machine's beat of about 20 ms. That count said 27.4 and 31.1 of 100, and at Onslow Bay it even had the new version worse (55 and 46). The right count leaves out 10,407 clicks in half-minutes of ships. For it every recording was cleaned once more, because the first tables do not say which click stands in which half-minute ([program](../experiments/six-regions/clean_again.py), [output](../experiments/six-regions/new/count_clean.txt)). The verdict is the same with both.
- **Step 4.** The first public count, with ships still in, gave the steepness +.32, chance .020, from 50 recorder-days (version 3: +.17, chance .127, 53) and the height +.16, chance .151. This page now has the right count everywhere ([output](../experiments/six-regions/waves_clean.txt)). It fails either way.

The first output is still there, marked as the wrong one ([count.txt](../experiments/six-regions/new/count.txt)).

## What it does not show

- **How many whales these are,** or how many are missed. Nobody here knows the whales.
- **How far away they are.** At the middle the newest version says 2.6 to 3.8 km, but beyond 3 km our distance was never borne out ([T-2975](distil-echoes.md)).
- **That every confirmed line is an echo.** A machine with two pulses that change together would pass.
- **Anything about what whales say or do.**

## How it was checked

Plan, programs and list were [public](https://github.com/Tenischev/whales2human/tree/aee3b529b2652d90b1132ec31776fbed97e3d598/experiments/six-regions) at 01:03:36 UTC on 1 January, before the first recording of the test was read whole. We had heard about a minute of each. The tables were public at 02:02:43, then came the weather, then the count ([output](../experiments/six-regions/new/count.txt)). Second programs that share no line with the first give the same numbers ([finding](../experiments/six-regions/new/recount.txt), [taking out](../experiments/six-regions/new/recount_clean.txt), from the same table of clicks, and [waves](../experiments/six-regions/recount_waves.txt), written after the review). GitHub's own list of pushes shows the times: `gh api "repos/Tenischev/whales2human/activity?ref=refs/heads/six-regions"`. Every change after the plan is in [its notes](../experiments/six-regions/plan.md#notes-after-the-plan-was-locked).

Every recording has its [SHA-256](../experiments/six-regions/new/islands-recordings.csv.gz). Claude Code wrote the plan, the programs and this page. No person has checked them.

## Who did this before, and what comes next

- **The sound:** NOAA's public archive. Point Sur ([S-MBARC-PS](../SOURCES.md#s-mbarc-ps-mbarc-point-sur-raw-audio)) and Onslow Bay ([S-MBARC-ONSLOW](../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay)) by the Scripps Institution of Oceanography, Blake Plateau ([SNEFSC-WATBP](../SOURCES.md#snefsc-watbp-nefsc-shelf-break-harp-at-blake-plateau)) by NOAA's Northeast and American Samoa ([SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)) by its Pacific Islands Fisheries Science Center. Weather: ERA5 ([Hersbach and colleagues 2020](https://doi.org/10.1002/qj.3803)).
- **In this project** @rskvazh opened the first two for [T-3412](dual-viewpoint-ipi.md) and Blake Plateau for [T-3886](../theories/current/postcoda-departures.md). Recordings that were opened there beyond a first look are not in this test. @vivogf's remarks on T-5021 are why the best line of each half-minute and the half-minutes with few sounds are shown ([details](../experiments/six-regions/details.md)).
- **The question** is @Tenischev's: test the tools in other regions with enough recordings.
- **Next:** find out which echoes stay in and why, on sound that four microphones have judged.
