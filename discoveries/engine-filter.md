# T-5337 · Take the ship's engine out before the search for whale clicks: with real sounds mixed it finds no more whales, only fewer beats of the ship

31 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#5337](https://github.com/DenisSergeevitch/whales2human/pull/5337), corrected in [#5435](https://github.com/DenisSergeevitch/whales2human/pull/5435) · [First plan](../experiments/engine-filter/plan.md) · [Second plan](../experiments/engine-filter/plan-close.md) · [Third plan](../experiments/engine-filter/plan-real.md) · [Replay](../experiments/README.md#the-engine-filter)

**A ship's engine beats many times a second. Our echo tools can take one beat for a whale's click and the next beat for its echo. So a filter now listens for the engine first and takes its sounds out, and only then the search for whales begins. We tested it three times on ships that the project had already reported off the United States. Each time the plan, the programs and the list were public before the test.**

**Corrected on 31 December, the day it came out: the gain of the second test does not stand with real levels.** The first two tests added loudness curves, and a loud ship did not hide the whale there. The third test adds the sounds themselves, with the same recordings and the same marks:

- **No more whales are found.** Beside a ship within 1 km the finder has 1,640 of 5,561 known whale lines with the filter and 1,675 without it, −0.6 of 100 (−1.6 to +0.2). Not held.
- **Whale lines are lost,** 5.7 of 100 (3.0 to 9.7), where at most 5 were allowed, also at the upper end. Not held.
- **Fewer lines come from the ship.** Of those that seven harmful ships add 47 of 100 are left. Held, but fragile: with the ships drawn again 21 to 84. **Three of the seven ships carry it.** At the other four 70 or more of 100 are left.
- **A close ship hides most of the whale.** Beside one 30 of 100 known lines are found, in quiet recordings 85. The filter cannot bring back a click that lies under the ship's noise.

The first two tests, as they came out:

- **First filter, 98 ship recordings: not passed.** Three of four marks hold. The fourth asked that at most half of the lines that are not the whale's are left. It was 59 of 100.
- **Mended filter, 39 new recordings with a ship within 1 km: passed, all four marks.** Of 5,561 known whale lines the finder has 4,673 instead of 4,546. Of the lines that harmful ships add 46 of 100 are left.
- **The gain was small,** 2.3 of 100 known lines (0.5 to 4.4). Most ships do not trouble the finder. In 13 of the 39 recordings the filter hears no engine, but 12 of these add nothing: 2.0 other lines in a mix, as without any ship (2.1). The thirteenth is one of the eight that harm.
- **The mark on the ship's lines held narrowly and is fragile.** It allowed 50 of 100. With the eight ships drawn again it is 18 to 71, over 50 in 38 of 100 draws. So it held as planned, but we have not measured that the filter halves these lines.
- **All numbers of these two are for mixtures of loudness curves,** each measured over its own noise.
- **Nothing here is about what whales do.** It is a test of a tool.

![Second test: eight ships that harm, one row each. Without a filter 8 to 14 lines in a mix are not the whale's. With the mended filter three ships fall to about the level without any ship, three fall about halfway, one does not change and one rises slightly](../experiments/engine-filter/close.png)

*The second test, with loudness curves. How to read it: each row is one of the eight ships that harm, with its place, date and nearest distance. A dot farther right means more lines that do not come from the known whale. Grey is without a filter, blue with the mended one. The dashed line is what comes up without any ship. At 265 m nothing changes, the blue dot lies on the grey one. At 336 m the filter leaves slightly more, 9.75 instead of 9.625 lines in a mix (78 instead of 77 in the eight mixes).*

## What the filter does

1. **Hear the beat.** In blocks of 6 seconds it asks which steady turn, 4 to 130 a second, explains the ups and downs of the loudness best.
2. **Be sure that it stays.** Only if about a minute around beats at the same turn is it an engine. A hunting whale's quick row lasts seconds.
3. **Lift the limit.** What comes back at the same place of every turn is the engine, or the engine's own echo. A sound must stand 6 dB over it to be kept.

**The mend** ([loud_clicks.py](../experiments/engine-filter/loud_clicks.py)): loud whale clicks hid the beat. In the first test the filter heard an engine in 45 of 98 recordings, but with a whale laid in only in 50 of 135 mixes of these. Now the loud clicks are filled in while the beat is looked for, and five blocks are weighed together. All the rest looks at the sound as it was.

## Who says that there is a ship, and who knows the whales

**Not our filter.** @lemonleks laid the radio positions of ships beside the direction from which four microphones hear the sound ([T-3158](../tools/whale-north.md)). We took the recordings in which at least half of the 5 s blocks sound from within 20 degrees of the ship.

**Nearly none of them has a known whale, so we laid known whales in:** eight recordings of eight recorders. In the first two tests we added not the sounds but their loudness curves. Each curve says how far the sound stands over the noise of its own recording, within a second to both sides.

**So the levels of the recordings are not kept.** Take a click ten times as strong as its noise, and a ship whose steady noise is ten times stronger than that. In our mixture the click still stands 10 times over the noise. If the two sounds were added, it would be 20/11, less than 2 times. The maintainer showed this in the [review](https://github.com/DenisSergeevitch/whales2human/pull/5337#pullrequestreview-6575854218). In a real sea a loud ship hides whales that such a mixture still shows. The numbers of the first two tests hold for these mixtures only.

A *known whale line* is one that the finder has in the whale recording alone and that the four microphones back. An *other line* is one that it does not have there. Other lines are not all wrong and not all the ship's: without any ship 2.1 come up in a mix, too.

## The first test

98 ship recordings on 44 dates, 212 to 868 m deep, and 30 quiet ones. Three whales went into each.

| Mark | Without a filter | First filter | Asked | Verdict |
| --- | --- | --- | --- | --- |
| 1 known whale lines, of 5,014 | 4,315 | 4,381, +1.3 points (+0.3 to +2.5) | more, whole range above 0 | held |
| 2 other lines | 1,392 | 826, 59 of 100 left (33 to 98) | at most 50, also at the upper end | **not held** |
| 3 whale lines lost without a ship | | 0 of 1,289 | at most 1 of 100, upper end 3 | held |
| 4 made-up hunting rows, clicks lost | | 0.0 (quick), 0.1 of 100 (steady) | at most 5 | held |

One ship at 218 m made 515 of the 1,392 other lines, and the filter left 4 of them. Apart from it the filter changed little.

**The second mark was badly chosen.** Some 2 other lines in a mix come up without any ship, so even a perfect filter could hardly have halved them. We saw this after the count. The "not held" stays.

## The second test

Every reported recording with a ship within 1 km that the archive holds in one file and that the first test had not read: 39, with 32 ships on 29 dates at five places, 212 to 460 m deep. All eight whales went into each, 312 mixes.

| Mark | Without a filter | First filter | Mended filter | Asked | Verdict |
| --- | --- | --- | --- | --- | --- |
| 1 known whale lines, of 5,561 | 4,546 | 4,606 | 4,673, +2.3 points (+0.5 to +4.4) | more, whole range above 0 | held |
| 2 lines that the 8 harmful ships add | 547 | 376 | 252, 46 of 100 left | at most 50 | held |
| 3 found whale lines lost | | 54 | 106, 2.3 of 100 (1.1 to 4.0) | at most 5, also at the upper end | held |
| 4 hunting rows while a ship passes, clicks lost | | 1.8 and 3.1 of 100 | 1.9 (quick), 2.5 (steady) | at most 5 | held |

*How to read it: ranges hold 95 of 100 draws of whole dates. A ship "harms" if its recording has more than 8 other lines in a mix without a filter, more than any quiet recording has. "Add" means over the 2.1 that come up without a ship. "First filter" stands beside and had no vote.*

## The third test, with the sounds themselves

The same 39 ship recordings, 30 quiet ones and eight whales, so this is known sound. [run_real.py](../experiments/engine-filter/run_real.py) adds the samples of ship and whale as they stand in the archive, and only then makes the loudness curve. Filter, finder and marks are unchanged. The fourth mark, the hunting rows, needs no second recording and was not asked again.

| Mark | Without a filter | First filter | Mended filter | Asked | Verdict |
| --- | --- | --- | --- | --- | --- |
| 1 known whale lines, of 5,561 | 1,675 | 1,637 | 1,640, −0.6 points (−1.6 to +0.2) | more, whole range above 0 | **not held** |
| 2 lines that 7 harmful ships add | 849 | 341 | 400, 47.1 of 100 left | at most 50 | held |
| 3 found whale lines lost | | 65 | 96, 5.7 of 100 (3.0 to 9.7) | at most 5, also at the upper end | **not held** |

| Known lines found, of 100 | Without a filter | Mended filter |
| --- | --- | --- |
| beside a ship with an engine heard, 26 recordings | 30.0 | 29.0 |
| beside a ship with none heard, 13 | 30.4 | 30.4 |
| in a quiet recording, 30 | 84.6 | 84.6 |

*How to read it: the second table says how much a ship hides. It is the same whether we hear its engine or not.*

- **All other lines** beside ships fall from 1,266 to 694. With no whale added the finder has 193 lines in these 39 recordings without a filter and 108 with it.
- **Mark 2 is fragile here, too.** With the seven ships drawn again 21 to 84 of 100 are left, over 50 in 42 of 100 draws. With other limits for a ship that harms it is 36 to 47. At two of the seven the lines rise, 87 to 98 and 102 to 109.
- **It works at some ships and not at others,** as [@cheack](https://github.com/DenisSergeevitch/whales2human/pull/5435#issuecomment-8265867602) showed after the result, and we get the same from the [output](../experiments/engine-filter/real/count.txt). Of 100 lines over those of quiet recordings 1, 13 and 21 are left at three ships (116, 24 and 647 m), and 70, 100, 108 and 115 at the other four (689, 265, 996 and 803 m). The middle ship has 70 left. So 47 is the sum over all seven and not what one harmful ship can be expected to show.
- **The mended filter is no better than the first one** on whale lines (+0.1 points, −0.4 to +0.5), and it leaves more of the harmful ships' lines, 400 against 341.
- **We expected this.** The rehearsal on 11 other ships had spoken against the filter, and the [plan](../experiments/engine-filter/plan-real.md) says so.
- **Two limits:** all recorders are taken as equally sensitive, because the archive gives no value for each. One of the eight whales comes from AEON, a later project than the rest. Without it the gain is −0.8 points (−2.0 to +0.1) and 6.1 of 100 lines are lost (3.1 to 10.2), so both marks fail as before ([each whale left out](../experiments/engine-filter/real/without_whale.txt)). And the noise of the whale's recording comes along.

**What the filter is good for, then:** to take fewer ships for whales, at the price of some whale lines. It is no tool to hear whales under a ship. [Every ship by itself](../experiments/engine-filter/real/count.txt).

## What speaks against the first two tests

- **Mark 2 is fragile.** It rests on eight ships, and the plan gave it no range. [Without one ship each](../experiments/engine-filter/close/without_one.txt) 38.5 to 52.9 of 100 are left, with all eight 46.1. [@cheack](https://github.com/DenisSergeevitch/whales2human/pull/5337#issuecomment-8257414000) drew the eight ships again after the result: 18 to 71 of 100, over 50 in 38 of 100 draws. The limit of 8 lines for a ship that harms was public before the recordings were read, but it is also the one that is kindest to us: with 4 to 7 it is 50, with 9, 10 or 11 it is 58, 62 or 52. We get the same ([output](../experiments/engine-filter/close/after_review.txt)). Two of the eight ships get no better: at 265 m 85 lines stay 85, at 336 m 77 become 78.
- **We loosened mark 3 before the test.** We had first written 3 of 100, upper end 5. The rehearsal lost 3.1 (1.5 to 5.1), so we asked for 5 and said so in the plan. The test lost 2.3, upper end 4.0, and would have held the first form, too.
- **The direction does not back the filter.** Of the sounds that it takes out 57 of 100 come from the ship's direction, of those that it keeps 66 (chance 11). If it took out the engine alone, it should be the other way round.
- **Against the first filter** the mended one is not surely better on whale lines: +1.2 points (−0.1 to +2.7).
- **Without Jacksonville** the gain is +1.5 (−0.6 to +3.9), within 500 m it is +1.9 (−0.7 to +5.1). Neither range is surely above 0.
- **In single recordings it costs whales.** On 7 May 2019 off Cape Hatteras 129 instead of 141 known lines are found. In the worst recording 24 of 100 clicks of the quick hunting rows go.

[Every ship by itself](../experiments/engine-filter/close/count.txt) stands at the end of the count.

## What it does not show

- **What the filter does beside ships farther than 1 km,** where the whale is less hidden. The third test has none.
- **How it does with faint whales.** The eight whales were chosen because they are known.
- **How it does with real hunts beside a ship.** The rows are made up. A steady row of 90 s was often taken for an engine in practice (58 of 100 clicks lost).
- **That it works in other waters.** The recordings and passages are new to our tools. The recorders are not, others have read this sound, and seven ships and 15 dates of the second test were in the first one.
- **That a ship without a beat can be taken out.** Many ships only hiss. The filter can do nothing there.
- **Anything about old results.** No earlier page was counted again with this filter.

## How it was checked

| | Public (UTC, 31 December) | Result public |
| --- | --- | --- |
| First test | [01:38:17](https://github.com/Tenischev/whales2human/tree/dc0ed51c270efb543da21f5015ebbd040c1e13ad/experiments/engine-filter) | [02:11:30](https://github.com/Tenischev/whales2human/tree/c8da6ba531e78064d56efefe272556b9ecde33a5/experiments/engine-filter) |
| Second test | [09:19:15](https://github.com/Tenischev/whales2human/tree/4b2726c231e16c980c86552f50d0b9a3cfcbab7e/experiments/engine-filter) | [09:59:46](https://github.com/Tenischev/whales2human/tree/a4a1e8f1ac2c48a625de1e804e92ae631543284b/experiments/engine-filter) |
| Third test | [17:57:14](https://github.com/Tenischev/whales2human/tree/4b1c77c21e76ef43db3a341d1bac3c756d09185f/experiments/engine-filter) | [19:04:42](https://github.com/Tenischev/whales2human/tree/fc7d2157e4ee87df22da9ca916353717115e17bc/experiments/engine-filter) |

GitHub's own list of pushes shows the times: `gh api "repos/Tenischev/whales2human/activity?ref=refs/heads/engine-filter"`, for the third test `engine-filter-real`. A second program for each test ([first](../experiments/engine-filter/new/recount.txt), [second](../experiments/engine-filter/close/recount.txt), [third](../experiments/engine-filter/real/recount.txt)) shares no line with the count and gives the same numbers. Both filters have a self-check on made-up engines. Every recording has its SHA-256 ([first](../experiments/engine-filter/new/recordings.csv), [second](../experiments/engine-filter/close/recordings.csv)). None was unreadable. Claude Code wrote the plans, the programs and this page. No person has checked them.

**Counted again from outside.** [@cheack](https://github.com/DenisSergeevitch/whales2human/pull/5337#issuecomment-8257414000) recounted the second test with a program of their own from our tables, on the day it opened: the same numbers, the same four verdicts. They did not check the filter, the finder, the mixing or the first test. The third test they [recounted](https://github.com/DenisSergeevitch/whales2human/pull/5435#issuecomment-8265867602) as well, with a program of their own from our tables, and got the same numbers and verdicts. They played no sound again. The maintainer [reproduced](https://github.com/DenisSergeevitch/whales2human/pull/5435#pullrequestreview-6579113631) the change in whale lines, the 96 lost and the share that is left.

**A rule that was missing in both plans,** found by the same recount: a known line past the end of a shorter ship recording is not asked, because there is nothing to find it in. Both our counts had this rule from the start, the plans did not say it. Without it 5,811 lines are asked instead of 5,561 and the gain is +2.2 (+0.5 to +4.2), in the first test 5,467 instead of 5,014 and +1.2 (+0.3 to +2.4). No verdict changes. A dated note now stands under both plans.

## Who did this before, and what comes next

- **The ships and the directions:** @lemonleks ([T-3158](../tools/whale-north.md)). They also found [propellers among the whales](../tools/whale-minutes.md#some-are-the-propeller-of-a-ship) of the common tables by another way, from the times of the clicks. Use their flag for whales that are already in the tables. Our filter is for sound that nobody has read yet.
- **The sound:** ADEON, University of New Hampshire and JASCO Applied Sciences ([SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)), and for one known whale in all three tests, AE22023-705 of 21 September 2023, AEON, University of New Hampshire and JASCO Applied Sciences 2025 ([S-AEON](../SOURCES.md#s-aeon-aeon-recordings), [doi:10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12)). Both are kept by NOAA NCEI.
- **The order,** engine first and clicks after, and the hint that a near engine has an echo of its own, are @Tenischev's.
- **Next:** real sounds mixed with ships farther away, and sound in which ship and whale are both real.
