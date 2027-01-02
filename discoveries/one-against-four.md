# T-4255 · One microphone against four: our echo tools find whales and take their echoes out, the distance needs to know the whale, the waves miss their mark

28 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#4255](https://github.com/DenisSergeevitch/whales2human/pull/4255), corrected in [#5447](https://github.com/DenisSergeevitch/whales2human/pull/5447) · [Plan](../experiments/one-against-four/plan.md) · [Details](../experiments/one-against-four/details.md) · [Replay](../experiments/README.md#one-microphone-against-four)

**Our echo tools hear a single microphone. [At the islands of the Pacific](echo-steps.md) nobody could say of a single click whether it really was an echo. On the slope of the US Atlantic each recorder has four microphones, and together they tell for about a third of the clicks whether they came straight or were an echo. So our tools listened to one of them, and the four together judged the result wherever they could. The other clicks have no judge. All settings were locked in public before we opened the 305 recordings. Finding and taking out hold. So does cleaning all four microphones. The distance passed its rule, too, but @abarsegov showed that this rule was too easy, and without help one microphone does worse. The waves miss their mark.**

- **Finding holds.** Of the lines of echoes that the four can judge, 1,041 of 1,158, 70 of 100 really come from straight above their clicks (64 to 75), 60 were asked. 100 ms later 777 can be judged, and 2 of 100 do.
- **Taking echoes out holds.** 98 of 100 lines go. Of the 39,710 clicks that the four know as straight 0.6 of 100 are lost with them. Of the 100,506 clicks that they do not know, 64 of 100 on the list, 5 of 100 go, and nobody can say whether that is right.
- **Distance: right if one knows the whale, rough without.** For the right echo one microphone and four agree at +.67 on who is farther away (+.49 to +.77). Left to itself, in the 328 minutes with one known whale, one microphone has a line in 248 and it is that whale's in 146 (corrected, 130 before). The agreement is +.40 (+.11 to +.60). Beyond about 3 km nothing is shown, with help or without.
- **Waves: not shown.** We had asked for a longer tail in higher waves: +.24, chance .042, and .01 was needed. The wind stood beside it without a vote: +.51, chance .0001.
- **The sound stays true.** With the echoes taken out at each of the four microphones, 97.8 of 100 clicks known as straight are heard again, and 99.5 of 100 of these come from the same direction as before.
- **Two things one microphone cannot do.** It finds a whale in only 40 of 100 minutes in which four know one (corrected on 1 January 2027, we had written 36), and minutes with an echo earlier than 26 ms are not even counted there. And of the echoes that the four know on the list of clicks only 28 of 100 go.

![Three panels. Lines: at six places 50 to 78 of 100 lines come from straight above, 100 ms later almost none. Remover: it takes 16 to 68 of 100 echoes off the list of clicks and at most 1.3 of 100 straight clicks. Distance: most whales lie along the diagonal, many outside of the band of a factor of 1.5](../experiments/one-against-four/one-against-four.png)

*How to read it: left, a blue dot far to the right is good, an orange one should be at zero. In the middle, long blue and short orange bars are good. On the right each dot is a whale at Blake, Savannah or Wilmington, with the four microphones saying which echo is its own, and on the line both distances are the same. Jacksonville, with six clean recordings, stands only in the [details](../experiments/one-against-four/details.md).*

## Step by step

| Step | What had to come out | What came out | Verdict |
| --- | --- | --- | --- |
| **1 Find,** both: | | | **held** |
| false lines, time turned round | at most 10 for 100, upper end 15 | 58 for 1,416 = 4.1 (2.3 to 6.3) | yes |
| lines from straight above, Blake, Savannah, Wilmington, if the four can judge them | 60 of 100, lower end 50; 100 ms later at most 15 | 725 of 1,041 = 69.6 (63.6 to 75.0); 18 of 777 = 2.3 | yes |
| **2 Take out,** all five: | | | **held** |
| lines gone | 80 of 100, lower end 70 | 1,246 of 1,275 = 97.7 (96.7 to 98.6) | yes |
| the same cuts 40 ms too late, a control | at most 30 | 11.1 | yes |
| known echoes off the list, version 3 less version 2 | above 0 | 28.5 less 7.8 of 16,204 = 20.7 (16.7 to 25.0) | yes |
| known straight clicks lost | at most 3 of 100, upper end 5 | 246 of 39,710 = 0.6 (0.3 to 0.9) | yes |
| strange clicks laid into the echoes stay | loud 95, faint 90 | 98.9 and 94.2 | yes |
| **3 Distance** | tie above 0, middle of one over four .67 to 1.5 | +.67 (+.49 to +.77), 1.00, 155 whales | **held, but the rule was too easy** (below) |
| **4 Waves** | tail against height, chance .01 | +.24, chance .042, 57 days | **not shown** |
| **5 Ground** | cannot be read here, said beforehand | | none |
| **All four cleaned** | same direction 95 of 100, still heard 90 | 19,980 of 20,081 = 99.5 and 20,081 of 20,528 = 97.8 | **held** |

No verdict of steps 1 to 3 changes if any one of the seven places is left out ([side counts](../experiments/one-against-four/more.txt)).

## Of how many each number speaks

@DenisSergeevitch asked for this in [the review](https://github.com/DenisSergeevitch/whales2human/pull/4255#pullrequestreview-6527453274). The four cannot judge everything ([output](../experiments/one-against-four/sets.txt)):

| Number | Judged | Left out | If all that was left out went against us |
| --- | --- | --- | --- |
| lines from straight above, 69.6 | 1,041 of 1,158 lines | 117 with fewer than 8 pairs of sounds | 62.6 |
| the same 100 ms later, 2.3 | 777 of 1,158 | 381, for the same reason | |
| echoes off the list, 28.5 | 16,204 of 156,420 clicks | 100,506 clicks not known, 4,986 of them taken off | not to be said |
| straight clicks lost, 0.6 | 39,710 of 156,420 | the same 100,506 | 11.7 |
| whale-minutes found, 39.6 (corrected, was 36.1) | 2,187 of 2,384 | 197 with an echo earlier than 26 ms, where our finder does not look | 36.3 |
| right whale, 58.9 (corrected, was 52.4) | 248 of 328 minutes with one known whale | 80 without a line | 44.5 |

*How to read it: of the 768 lines that can be judged at both delays 68.0 of 100 come from straight above, and 2.3 of 100 100 ms later. So the two sets do not make the difference. The 11.7 takes every unknown click that went as straight and every unknown one that stayed as an echo. That is the worst case, not a guess.* No verdict of the plan changes. **But "it takes hardly any real click" is shown only for the quarter of the list that the four know as straight.**

## What was new in the programs

At the islands the first version of the remover had missed its mark (71 of 100 lines, 80 asked). @Tenischev's rule for changes: we must be able to say why, and nothing may get worse on the sound already processed. Here is what each version does with the same new sound:

| Of 100, in the 108 clean recordings | Version 1, islands | Version 2, faint clicks, too | Version 3, asks the neighbours |
| --- | ---: | ---: | ---: |
| lines gone | 74.1 | 97.2 | **97.7** |
| known echoes off the list | 14.7 | 7.8 | **28.5** |
| the same, if one microphone had found their line | 23.9 | 12.2 | **46.3** |
| known straight clicks lost | 0.4 | **0.2** | 0.6 |
| clicks not known, taken off | 3.6 | 2.2 | 5.0 |

**Version 3 asks the neighbours.** A loud echo looks like a click of its own. But if the clicks before and after it, too, have something at the same delay, to within half a thousandth of a second, it is an echo. At the islands, in calm recordings, it leaves 49 of 100 loud echoes standing on the new sound instead of 77, and 59 instead of 91 on the older. The lines vanish as before (95 and 98 of 100). That has a price there, too: of faint strange clicks that we laid exactly into echoes 93 of 100 stay instead of 96 ([table](../experiments/one-against-four/details.md)).

**Correction, 28 December: one step of version 3 does nothing.** We wrote that an echo named by its neighbours is pressed down by itself. It is not. The program that presses also guards the whale's own clicks, and we gave it the echo itself as such a click, so it left the sound as it was. Such an echo only fell when the next step, which presses behind all clicks of a line, came by. Every number on this page was measured on the sound that really came out, so none of them changes. But the program does less than we said. [A small test](../experiments/one-against-four/press_check.py) shows it (`python3 press_check.py`). We leave the program as it was counted, and the mended one will be tested as a new version.

**Correction, 28 December: 281 of our 4,888 lines are a machine, 30 more perhaps.** Off Hatteras and Virginia Canyons an echosounder beats every 3 s with a gap of 550 ms ([#4601](https://github.com/DenisSergeevitch/whales2human/pull/4601)), and our finder took it for echoes. We counted without it ([T-4607](version-4.md), [output](../experiments/mended-finder/without_beat.txt)). No verdict changes: lines found with time turned round 3.0 of 100 instead of 4.1, tail against height +.28 (chance .026) instead of +.24, against wind +.48 instead of +.51. The numbers above are left as they were counted.

**Correction, 1 January 2027: our count of "found" was wrong.** Our rule compared a line with the middle of all delays of a whale in a minute. If the delay moves, that middle belongs to another moment than the line's, and good lines counted as missed. The right rule lays the line beside each known echo at its own time ([explained with a picture](version-4.md#correction-of-1-january-the-count-of-found), [program](../experiments/found-again/right_line.py), [output](../experiments/found-again/right_line.txt), [second program](../experiments/found-again/recount_right.txt)). It was made after the test and has no vote. **No verdict changes.**

| | Old rule | Right rule |
| --- | --- | --- |
| whale-minutes found, of 2,187 | 789 = 36.1 (32.2 to 40.1) | **865 = 39.6** (35.7 to 43.5) |
| the same, delays 40 ms too long, and too short (chance) | 68 and 27 | 56 and 16 |
| distance with help: whales, agreement | 155, +.67 (+.49 to +.77) | 167, +.67 (+.49 to +.78) |
| the same, within a factor of 1.5; always 2.31 km | 89; 103 of 155 | 98; 108 of 167 |
| without help, right whale, one known | 130 of 248 lines | 146 |
| the same, one or more known | 255 of 606 lines | 277 |

*How to read it: the agreements without help do not use this rule and stay as they are. The season before the test was not counted again, because it would have to be read again.* The tables of the steps keep the count of the plan.

## Where it falls short
**Why do seven of ten single echoes stay?** Four in ten belong to whales whose line one microphone never finds. The more whales, the worse: with one whale 42 of 100 echoes go, with two or three 31, with four or more 19. **So nobody should count whales by the clicks that are left.**

**Why does it miss six of ten whale-minutes?** Faint whales give few clicks with an echo: with fewer than 15 in the minute it finds 27 of 100, with 60 or more 53. And an echo that comes early is harder to tell from the click itself: 25 of 100 below 50 ms, 53 above 200 ms. So even in good minutes it misses nearly half. (Corrected numbers.)

**The waves.** In the season before, the height had done better than the wind (+.68 and +.56, 35 days), as in all our earlier tests, so we asked for the height. Now it is the other way round. With the wind taken out nothing is left for the height (+.02). With the noise of the sea taken out +.23 is left for the wind (chance .06). So we cannot say here whether waves make the tail longer or whether noise makes it look longer. Where the tail and the height did go together, at Savannah (+.65, 12 days), days are few. At Blake it was +.12 in 26 days. In [the Gulf](echo-and-waves.md) the step had held clearly.

**The distance.** The plan gave a line to a whale if its delay lay within 4 ms of the one that the four microphones know. The distance is reckoned from the delay. So this help alone nearly guarantees the agreement, as [@abarsegov showed](https://github.com/DenisSergeevitch/whales2human/pull/4255#issuecomment-8133678115) a few minutes after this page was open: any line that the plan lets through gives +.64 or more by their count. The delay of the four microphones, with no line of ours at all, gives the same +.67. What the step shows is the formula: a right delay gives a fair distance, although we take every whale to be 430 m deep. It does not show that one microphone finds that delay by itself.

So we counted once more, without a vote ([blind.txt](../experiments/one-against-four/blind.txt)). One microphone picks its strongest line in each minute, and only then we look at the four:

| Blake, Savannah, Wilmington | Minutes with a line | Of these the right whale | Agreement | Within a factor of 1.5 |
| --- | ---: | ---: | --- | ---: |
| with help, as in the plan | | | +.67 (+.49 to +.77), 155 whales | 57 of 100 |
| without, four microphones know one whale | 248 of 328 | 59 of 100 (corrected, was 52) | +.40 (+.11 to +.60), 79 whales | 52 of 100 |
| without, one whale or more | 606 of 727 | 46 of 100 (corrected, was 42) | +.55 (+.32 to +.66), 159 whales | 55 of 100 |

**The last column is a weak mark.** Found on 28 December, after the count ([output](../experiments/one-against-four/fixed_distance.txt)): a guess that hears nothing and always says 2.31 km, the middle of the season before, comes within a factor of 1.5 for 103 of the 155 whales, 66 of 100. One microphone does so for 89, 57 of 100. The difference is not shown (−9, −26 to +9). So this column does not speak for the distance. The agreement does, because one distance for all whales gives none. The guess is right for all 76 whales between 1.5 and 3 km and for none of the 25 that are nearer.

In the season before, the two last rows give +.27 and +.26, and both ranges reach below zero. So take the distance of one microphone as a hint, best where a second sign says that the echo belongs to the whale.

**It reaches to about 3 km.** In the review of our page about the islands @sergey-nechaev [showed](https://github.com/DenisSergeevitch/whales2human/pull/4244#pullrequestreview-6525608706) that the distance is borne out only that far, and advised to ask both ranges here, too. We did so after the count ([output](../experiments/one-against-four/near_far.txt)). With help the agreement is +.72 (+.44 to +.86) for the 85 whales that one microphone puts within 3 km, and +.22 (−.05 to +.52) for the 70 beyond. Without help it is +.51 and +.16 for any number of whales. Of the whales that one microphone puts beyond 3 km the four put only about half there. So a short delay does not mean "far".

**Correction, 31 December: at `VAC2019-510`, Virginia Canyons, the water is 257 m deep, not 212 m.** @lemonleks found it ([#5198](https://github.com/DenisSergeevitch/whales2human/pull/5198)). We reckoned with 212 m, so the distances and heights at this recorder in our tables are too small. The distance test above took its whales from Blake, Savannah and Wilmington and does not change.

## What it does not show

- **That three in ten lines are wrong.** The judge misses some, too. @abarsegov found that [one echo in five](../experiments/adeon/echo-check.md) of four-microphone tracks does not come from where flat geometry puts it. Why is open, layered water can bend sound.
- **What the unknown clicks are.** Six in ten clicks on the list have no judge. They can be faint clicks, echoes or other sounds.
- **That it works everywhere.** 108 of 305 recordings were clean. At Cape Hatteras it was 2 of 40, at Jacksonville 6 of 40. The settings of version 3 were chosen with this judge at the same places, in the season before.
- **That nobody knew this sound.** Others in this project have read all of it with four microphones, and we chose by [their tables](../tools/whale-minutes.md) where whales are. New is only that a program with one microphone met it.
- **Anything about what whales say or do.**

## How it was checked

The plan with all programs and the list was public at 22:00:38 UTC on 27 December ([version](https://github.com/Tenischev/whales2human/blob/bb6e8db93effd9c49a74b76f469c4bf532eb0dc8/experiments/one-against-four/plan.md)), before we opened any of the recordings. The tables of the reading were public at 22:55:23 ([version](https://github.com/Tenischev/whales2human/tree/07e2de8fb33d92e263e557d45724d3661c4359c9/experiments/one-against-four/new)). Then came the weather, then one count. No setting, rule or program of the test changed. GitHub's list of pushes shows these times: `gh api "repos/Tenischev/whales2human/activity?ref=refs/heads/one-against-four"`. A second program counts the [same numbers](../experiments/one-against-four/recount.txt). Every recording has its [SHA-256](../experiments/one-against-four/new/recordings.csv). No person has checked the programs.

## Who did this before, and what comes next

- **The judge** stands on @abarsegov's [four-microphone tracks](../experiments/adeon) and on @lemonleks' [tables and shapes of the recorders](../tools/whale-minutes.md) (T-2986). That distances by echoes with four microphones are right was shown with [two recorders side by side](two-landers.md) (T-3512). Distance from echoes at one microphone: [Laplanche and colleagues 2005](https://doi.org/10.1121/1.2033567).
- **The sound:** ADEON and AEON, University of New Hampshire and partners, from NOAA's archive ([SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [S-AEON](../SOURCES.md#s-aeon-aeon-recordings)). Weather: ERA5 ([Hersbach and colleagues 2020](https://doi.org/10.1002/qj.3803)).
- **Next:** a distance test in which one microphone names its line and its whale before anybody looks at the four, the echoes that no line explains, and the waves with the noise measured at the same second as the echo.
