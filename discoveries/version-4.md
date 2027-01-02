# T-4607 · Version 4 of our echo tools on new recordings: it hears faint whales and takes more echoes out, the distance and the waves do not hold

29 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#4607](https://github.com/DenisSergeevitch/whales2human/pull/4607), corrected in [#5447](https://github.com/DenisSergeevitch/whales2human/pull/5447) · [Plan](../experiments/echo-version-4/plan.md) · [Details](../experiments/mended-finder/details.md) · [Replay](../experiments/README.md#version-4-of-the-echo-tools)

**A microphone near the sea floor hears a whale's click twice: straight, and again as an echo from the surface. Our tools find whales by the line that these echoes make, take the echoes out of the sound, and read the distance and the sea from them. The version so far, version 3, listened only to clicks 18 dB over the noise. @Tenischev asked why, and there was no reason. Version 4 listens to everything from 6 dB on. We locked it in public and only then read 392 recordings that no echo tool of ours had met, with the old and the new version side by side.**

**Corrected on 1 January 2027: our own count of "found" was wrong.** Off the United States version 4 finds a known whale in 58 of 100 minutes, not in 45, and version 3 in 39, not in 32. In the Gulf of Maine both find fewer than we wrote. No verdict of the test changes. [What was wrong](#correction-of-1-january-the-count-of-found), old and new side by side.

- **Taking echoes out holds in both regions.** Off the United States 43 of 100 loud echoes go instead of 30. Of the clicks known as straight 203 of 13,970 go with them, 191 before. That is within what the plan allowed. The islands have no such known clicks.
- **Finding holds at the Pacific islands and not off the United States.** At the islands there are more lines, and fewer are left when the sound is shaken. But 1,906 of them stand in six recordings flagged for a steady tick, and many are second lines in the same half-minute (found on 29 December, see below): half-minutes with a line are 16 of 100 more, not twice as many. No microphone there can say how many of the lines are true. Off the United States it finds whales in 58 of 100 whale-minutes instead of 39, and of faint whales in 46 instead of 18 (corrected). But we had also asked for more at the same reliability, and there the gain of 17 could be chance (−10 to +26).
- **The distance and the waves do not hold.** The new way to reckon the distance is no better than always saying 2.31 km. The tail of the echo does not follow the height of the waves in both regions.
- **Three faults came to light.** The new finder threw away one of the best whales because its echo was too strong, it took an echosounder for whales, and it had no way to look back from a loud echo to a faint click. Three mends for this, made on the same sound, bring it to 61 of 100 whale-minutes off the United States (corrected). At the islands they change next to nothing. **That is practice and no proof.**

![Two panels, one row for each place. Found: version 4 lies right of version 3 at eight of nine places off the United States, at Savannah left of it, and the mended version brings Savannah back to version 3. Taken out: version 4 takes more loud echoes than version 3 nearly everywhere, but not at Saipan](../experiments/mended-finder/mended-finder.png)

*How to read it: the left panel still shows the old count of "found", the corrected one is [below](#correction-of-1-january-the-count-of-found). Each row is a place. Grey is version 3, blue version 4, orange version 4 with the three mends. Farther to the right is better. The bracket says of how many: Hatteras 2019 has only five minutes. Each version is shown by its own reading.*

## The locked test, step by step

| Step | What had to come out | Version 3 | Version 4 | Verdict |
| --- | --- | --- | --- | --- |
| **1 Find, US Atlantic,** all three: | | | | **not shown** |
| whale-minutes found, less chance | more, whole range above 0 | 239 of 739 = 32.3 | 336 = 45.5; +12.0 (+5.3 to +20.8) | yes |
| lines that four microphones back | 60 of 100 | 771 of 1,141 = 67.6 | 1,187 of 1,774 = 66.9 | yes |
| found, if both are made equally reliable | more, whole range above 0 | 32.3 | 45.1; +12.7 (−8.6 to +21.4), corrected, see below | **no** |
| **1 Find, islands,** both: | | | | **held** |
| lines left when the sound is shaken | at most 10 of 100 | 404 of 4,069 = 9.9 | 116 of 8,756 = 1.3 | yes |
| lines less those left | more | | +136 of 100 (+83 to +219) | yes |
| **2 Take out, US Atlantic,** both: | | | | **held** |
| loud echoes gone (18 dB and more) | more | 1,407 of 4,736 = 29.7 | 2,052 = 43.3; +13.6 (+9.1 to +19.3) | yes |
| loud straight clicks lost | at most 3, surely not 1 more than before | 191 of 13,970 = 1.4 | 203 = 1.5; +0.1 (−0.4 to +0.6) | yes |
| **2 Take out, islands,** both: | | | | **held** |
| loud clicks at a line gone, less chance | more | 4,207 of 24,930 = 16.9 | 5,299 = 21.3; +4.0 (+0.2 to +7.2) | yes |
| loud clicks elsewhere lost | at most 3, surely not 1 more | 119 of 112,173 = 0.1 | 234 = 0.2 | yes |
| **3 Distance,** all three: | | | | **not shown** |
| rank tie with four microphones | above 0 | +.68, 66 whales | +.71 (+.46 to +.83), 89 of 161 whales | yes |
| within a factor of 1.5, against the assumed depth | more | | 69.7 against 42.7; +27.0 (+10.7 to +42.4) | yes |
| the same, against always 2.31 km | more | | 69.7 against 68.5; +1.1 (−13.8 to +17.3) | **no** |
| **4 Waves,** tail against height | chance .01 in both regions | +.02 and +.39 | +.05 (.35) and +.19 (.044) | **not shown** |
| **5 Ground** | no vote | 45 whales | 57 whales, but less steady | none |

*"Less chance" takes off what a tool finds 40 ms later, where no echo should be. Of the lines, 290 of version 3 and 801 of version 4 could not be asked. The four microphones know only whales that they followed, so whales that they missed are in no row.*

**Corrected on 29 December after the review of [#4607](https://github.com/DenisSergeevitch/whales2human/pull/4607).** Two parts of the count were not as planned, and no verdict changes ([program](../experiments/mended-finder/whole_scores.py), [output](../experiments/mended-finder/whole_scores.txt)). The locked count stays as it was ([output](../experiments/echo-version-4/new/count.txt)).

| | Locked count | Corrected |
| --- | --- | --- |
| Limit for the same reliability | −1.60, with 1,157 of 1,715 lines backed = 67.46 of 100, below the 67.57 asked | −1.59, with 1,156 of 1,710 = 67.60 |
| Found at the same reliability, version 4 less version 3 | +12.7 (−7.6 to +21.4) | +12.7 (−8.6 to +21.4) |
| Rank tie of the distance, version 4 | +.71 (+.47 to +.84) | +.71 (+.46 to +.83) |

The program had put backed lines first among lines of one score and could stop in the middle of them. Then it counted the minutes with all of them. Now a limit is tried only where a score ends, in every draw. This changed 1,800 of 10,000 draws. And it had drawn the first range 4,000 times and the second 2,000 times, where the plan says 10,000.

## Correction of 1 January: the count of "found"

A line of echoes has a delay and a slope. A whale that dives or swims changes its delay, sometimes by more than 1 ms in a second. **Our rule took the middle of all delays that the four microphones know in a minute and asked whether the line passes within 4 ms of it at the middle of the minute.** But if the whale clicked more in the first half, that middle belongs to an earlier moment. A line that ran through every echo then counted as missed. We found this when we sorted the missed minutes by cause.

**The right rule** lays the line beside each known echo, at that echo's own time, and asks whether the middle of these differences is under 4 ms. All else is as before. It was made after the test and with the result known, so it has no vote.

![Left, one whale at Blake: the delay of its echo grows from 80 to 500 ms, and the lines of version 4 lie on it. Of 13 minutes the old rule missed 7, the right rule 2. Right, for nine places the share found by both rules: at Blake, Savannah and Wilmington all three versions gain, in the Gulf of Maine all three lose](../experiments/found-again/found-again.png)

*How to read it: left, each cross is a minute that the old rule called missed, although the blue line follows the grey echoes. Right, hollow marks are the old count and full ones the new.*

| Whale-minutes found, US Atlantic | Old rule: version 3, 4, mended | Right rule: version 3, 4, mended | Version 4 less version 3, right rule |
| --- | --- | --- | --- |
| places that voted, 739 | 239, 336, 357 | **290, 427, 451** = 39.2, 57.8, 61.0 | +18.5 (+11.4 to +27.0) |
| faint, 339 | 51, 131, 138 | 62, 155, 164 | +27.4 (+19.4 to +37.5) |
| Savannah, 66 | 14, 5, 14 | 21, 16, 25 | −7.6 (−55.6 to 0.0) |
| Gulf of Maine, 78 | 29, 47, 47 | 21, 29, 29 | +10.3 (−8.8 to +59.1) |
| 40 ms too late, 739 (chance) | 28 (27 in the locked count, by rounding), 35, 35 | 19, 22, 22 | |
| 40 ms too early, 739 (chance) | 17, 23, 23 | 11, 18, 18 | |
| found, equally reliable, of 100 | 32.3, 45.1, 48.3 | 39.2, 56.7, 61.0 | +17.5 (−10.0 to +26.2) |

- **No verdict changes.** The gain less chance is +18.1 (+11.0 to +26.7) instead of +12.2, counted the same way. At the same reliability it is still **not shown**. The mended version has +21.8 there (+6.4 to +29.7), but it had seen this sound.
- **It also takes away.** In the Gulf of Maine 18 of the 47 minutes do not pass the right rule. In 12 of the 78 minutes there no straight line, whatever its slope up to 2 ms a second, comes within 4 ms of more than half of the echoes that the four microphones give to one whale, so these most likely come from several. The middle of such a mixture belongs to nobody, and the old rule could be met by accident. **So the gain there is no longer shown.** At the voting places 13 minutes of version 4 fell away and 104 came in.
- **Distance: still not shown.** 97 of 161 whales have a distance instead of 89. The rank tie stays at +.71 (+.48 to +.85). Within a factor of 1.5: 69.1 of 100, and always 2.31 km 68.0.
- **Without the two recordings with a propeller** ([#5228](https://github.com/DenisSergeevitch/whales2human/pull/5228)) the gain at the same reliability is +18.5 (+7.7 to +26.7). They were left out after the fact, so this has no vote.
- **Not touched:** taking out, the lines that four microphones back, the islands, waves and ground. They do not use this rule.

[Program](../experiments/found-again/right_line.py), [every number and place](../experiments/found-again/right_line.txt), [a second program](../experiments/found-again/recount_right.txt), [without the propellers](../experiments/found-again/propeller.txt). The tables above and below keep the locked count where they say so.

**What the shaken sound says and what not.** We shake the times of all sounds, so echoes should no longer make a line. Fewer lines left means that fewer come from chance. But a strong echo can survive the shaking, and a machine or a wrong delay is not noticed by it. So these numbers are no count of false detections. How many of the lines at the islands are false stays open.

**Found by us on 29 December, after the test: ticking recorders.** Six of the 187 island recordings are flagged for periodicity: taken together, the delays of version 4's lines in each of them lie close to steps of 20 ms. These six recordings hold 1,906 of its 8,756 lines. **That is a count of all lines in flagged recordings, not of ticks.** A single line there need not follow the clock: one at Saipan in July 2012 has a corrected delay of 289.4 ms, about midway between 280 and 300. How many of the 1,906 come from the recorder is open. In four of the six the sound itself, in the two short pieces that we looked at, has a tick 50 times a second, 6 to 8 dB over the noise. That is a device, most likely the recorder. Version 3 never hears it, because it starts at 18 dB. Version 4 can take such a row of ticks for echoes, and shaking the sounds does not give it away. We looked for this after the count, so the rule that flags a recording was made with the numbers known ([program](../experiments/mended-finder/ticks.py), [output](../experiments/mended-finder/ticks.txt), [the sound](../experiments/mended-finder/ticks_sound.txt)).

| Islands | Version 3 | Version 4 | Version 4 more by |
| --- | --- | --- | --- |
| lines, 187 recordings | 4,069 | 8,756 | +136 of 100 (+83 to +219) |
| lines, without the six recordings | 4,017 | 6,850 | +86 (+69 to +107) |
| half-minutes with a line, 187 recordings | 3,600 | 4,158 | +16 (+4 to +30) |
| the same, without the six | 3,559 | 4,011 | +13 (+2 to +26) |
| loud clicks at a line gone, without the six | 4,207 of 24,902 | 5,299 | +4.0 less chance (+0.4 to +7.2) |

*How to read it: the first two rows count every line, less those left in shaken sound for the last column. One whale can get several lines at once, so the rows with half-minutes say better how much more is heard.* The rules of the plan hold in every row, so no verdict changes. But "twice the lines" said too much. The mended version has the same fault: 1,909 of its 8,999 lines stand in the same six flagged recordings.

## Atlantic cutoff calibrated on other dates

[The T-4607 reanalysis](../experiments/recheck-atlantic-finder-cutoff/README.md) screened propeller recordings and set each v4 cutoff using other UTC date groups. V4 matched 333 of 736 reference whale-minutes and v3 matched 236 (gain +13.18 points, 95% date interval +6.19 to +22.24). Four-microphone backing among issued lines that could be judged changed by +0.21 points (−4.02 to +4.37), leaving a loss beyond the planned three-point margin possible. The joint verdict remains inconclusive on these reused recordings. [#5251](https://github.com/DenisSergeevitch/whales2human/pull/5251)

*Added by @Tenischev on 1 January: 333 and 236 come from our tables and so from our old rule. We have not counted this reanalysis again with the right one.*

## Better and worse, both

**Better.** Faint whales (middle under 21 dB): 155 of 339 minutes instead of 62 (corrected). Faint strange clicks that we laid into the places of echoes are lost in 16 of 100 cases instead of 24, at the islands in 16 instead of 30. The Gulf of Maine, where no echo tool of ours had been and which had no vote: 29 of 78 minutes instead of 21, which can be chance (corrected).

**Worse.**

- **Savannah:** 16 of 66 whale-minutes instead of 21 (corrected).
- **Fainter echoes** do not go more often: 14 to 18 dB 32 of 100 instead of 34, 10 to 14 dB 22 instead of 27.
- **Loud sounds that the judge does not know** are taken off twice as often, 10 of 100 instead of 5. Many may be echoes. Nobody can say.
- **Strange loud clicks** in the places of echoes: 3.4 of 100 lost instead of 1.8.
- **Saipan:** 26 of 100 clicks at a line go instead of 29.
- **Waves at the islands:** on the same 93 days the tie with the height falls from +.42 to +.21.
- **The two numbers of the ground** are less steady with the new lines. They keep the lines of version 1.

Every place and range is in the [details](../experiments/mended-finder/details.md) and in the [output](../experiments/echo-version-4/new/count.txt). A [second program](../experiments/echo-version-4/new/recount.txt) that shares no line with the first counts the same.

## Three mends

We looked for the causes in the sound of the test itself. So everything from here on is practice: it shows what the mends do to known faults and proves nothing. The plan of this second reading was [public](https://github.com/Tenischev/whales2human/blob/fd9cacbcaac220316fc2c4f9eade4cc22a871d3e/experiments/mended-finder/plan.md) at 23:15 UTC, four minutes after the reading had begun and before anything was counted.

1. **A whale is no machine because its echo is strong.** The finder checks itself: it shakes all sounds by up to 20 ms, which should destroy every true echo, and gives nothing if many lines are left. At Savannah on 7 June 2019 the echo was so strong that the shaking only smeared it. The finder then dropped all nine minutes of the whale. Now it shakes by up to 40 ms.
2. **A machine keeps a clock.** Off Hatteras and Virginia Canyons an [echosounder](https://github.com/DenisSergeevitch/whales2human/pull/4601) (T-4601) beats at 550 ms, and both versions took it for whales. Now a line goes if its pairs of sounds stand on one steady period.
3. **It looks backwards, too.** An echo can be louder than its click, because a whale can point its beam at the surface. So the finder also starts at the loud sounds and looks for what came before. The weights for this were taught in five parts, and no recording was judged by weights that had seen it.

Nothing else changed. The weights and the limit of version 4 stay as they were locked.

| All of the same 392 recordings | Version 3 | Version 4 | Mended | Mended less version 4 |
| --- | --- | --- | --- | --- |
| Whale-minutes found, US Atlantic, of 739, right rule | 290 = 39.2 | 427 = 57.8 | **451 = 61.0** | +3.2 (+0.5 to +7.4) |
| of them faint, of 339 | 62 = 18.3 | 155 = 45.7 | **164 = 48.4** | +2.7 (+0.3 to +6.4) |
| Savannah, of 66 | 21 | 16 | **25** | |
| Gulf of Maine, of 78 | 21 | 29 | 29 | none |
| Lines that four microphones back | 771 of 1,141 = 67.6 | 1,187 of 1,774 = 66.9 | **1,480 of 2,158 = 68.6** | |
| Lines at the islands | 4,069 | 8,756 | **8,999** | |
| the same, 114 recordings not looked at for the mends | 2,433 | **4,505** | 4,490 | −0.3 of 100 (−1.4 to +0.5) |
| Lines left at the islands, shaken by up to 40 ms | 173 = 4.3 of 100 | not asked | 103 = 1.1 | |
| Loud echoes gone, US Atlantic, of 4,736 | 1,407 = 29.7 | 2,052 = 43.3 | **2,147 = 45.3** | +2.0 (+0.3 to +4.4) |
| Loud straight clicks lost, of 13,970 | **191 = 1.4** | 203 = 1.5 | 226 = 1.6 | +0.2 (0.0 to +0.5) |
| Loud clicks at a line gone, islands, sound that both cleaned | 17.9 of 100 | 22.2 | 22.4 | +0.2 (−0.2 to +0.7) |
| Distance within a factor of 1.5, own lines | 68.5 of 73 whales | 69.1 of 97 | 70.6 of 102 | |
| the same, always 2.31 km | 69.9 | 68.0 | 65.7 | |
| Tail against height, US Atlantic and islands | +.02, **+.39** | +.05, +.19 | +.13, +.22 | |

- **Off the United States they help a little.** 9 of the 24 minutes that they add come from one recording at Savannah. If the mended version is made as reliable as version 3, it finds 61.0 instead of 39.2, and here the range stays above zero (+6.4 to +29.7). The locked version had missed exactly this question. But the mends had seen this sound, so it does not turn the "no" into a "yes".
- **At the islands they do nothing for a recording that we had not looked at.** All of the 243 additional lines come from the recordings on which the mends were chosen.
- **What got worse:** 23 more straight clicks are lost. At Pearl and Hermes A 18 of 557 lines are left when the sound is shaken (1 of 477 before, by the milder shaking).
- **Shaking by 20 ms had been too hard on version 3.** By 40 ms 4.3 of 100 of its lines at the islands are left, not 9.9. Its smeared strong echoes had been counted with the chance lines. The verdict of the test does not hang on it.
- **Distance and waves stay open** with every version.

## Correction to T-4255

The sounder is also in [one microphone against four](one-against-four.md). We counted that page once more without its lines, by the page's own program ([output](../experiments/mended-finder/without_beat.txt)). **No verdict changes.** Of 4,888 lines 281 were the beat. 30 more have its delay but come after the last ping that was heard, so they are only possible ones. Without them, too, every number below [stays the same](../experiments/mended-finder/without_beat_delay.txt). Most stood in recordings that the page had already left out as not clean. Lines found with time turned round fall from 4.1 to 3.0 of 100. The tie of the tail with the height goes from +.24 to +.28 (chance .042 to .026, .01 was asked), with the wind from +.51 to +.48. The share of lines gone could not be counted again without the sound.

## What it does not show

- **That the mended version is better.** The mends were made for the faults of this sound. It needs recordings that nobody has looked at.
- **How far away a whale is.** One delay fits a near deep whale and a far shallow one. A better curve does not help. The depth of the whale is needed.
- **How high the waves are.** Asked afterwards, the tail goes with how steep the waves are (+.41 to +.45 off the United States and +.35 to +.44 at the islands, chance .003 or less for each version). The noise of the sea is not taken out there. That is a lead for a planned test.
- **How many lines at the islands are false.** Nobody there can judge them.
- **That it hears every whale.** Off the United States version 4 misses 42 of 100 whale-minutes and the mended one 39. We had written "more than half", by the old rule.
- **Other places.** The recorders were known to us, but for the Gulf of Maine. Only days and whales are new.
- **Anything about what whales say or do.**

## Two slips in our plan

The list of island places in the plan leaves out Kauai (nine recordings) and Howland (two), and one line says that Howland is not in this test. Both were in the [public list](../experiments/echo-version-4/islands.csv), were read and are counted. They change no verdict.

## How it was checked

Plan, programs, weights and lists were public at 18:14:03 UTC on 28 December ([version](https://github.com/Tenischev/whales2human/tree/fa36fbc94323cff087ee39b55a84baa240762f88/experiments/echo-version-4)), before we opened any of the sound. The tables were public at 19:53 ([version](https://github.com/Tenischev/whales2human/tree/018223701a/experiments/echo-version-4)), then came the weather, then one count. None of the locked programs has changed since. Every recording has its SHA-256 ([Atlantic](../experiments/echo-version-4/new/atlantic-recordings.csv.gz), [islands](../experiments/echo-version-4/new/islands-recordings.csv.gz)). Claude Code wrote the plan, the programs and this page. No person has checked them.

## Who did this before, and what comes next

- **The judge** stands on @abarsegov's [four-microphone tracks](../experiments/adeon) and on @lemonleks' [tables and shapes of the recorders](../tools/whale-minutes.md) (T-2986). It is the one of [T-4255](one-against-four.md).
- **The sound:** ADEON and AEON, University of New Hampshire and partners, and the Pacific Islands recorders of NOAA, from NOAA's archive. Weather: ERA5 ([Hersbach and colleagues 2020](https://doi.org/10.1002/qj.3803)).
- **Next:** version 3, version 4 and the mended one side by side at a place where none of them has been, with a plan before the sound is opened. **Done on 29 December off California** ([T-5021](california-test.md)): taking out passes, finding misses one of its four marks, the steepness of the waves does not pass. **And on 1 January in four more regions** ([T-5592](four-regions.md)): finding and taking out pass, the waves do not.
