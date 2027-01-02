# Plan: the newest echo tools against version 3 in four regions where they have never been

1 January 2027 · @Tenischev with Claude Code · written before any recording of the test was opened whole by us

## The question

Our echo tools find whales by the line that their surface echoes make, and take the echoes out. Off Southern California ([T-5021](../../discoveries/california-test.md)) the newest version took out more echoes than version 3, but finding missed one of its four marks, because of the ticks of one recorder. **Does the newest version find more true echoes, and take more of them out without losing clicks, in other regions: Point Sur, Onslow Bay, Blake Plateau and American Samoa?**

Six regions were looked at. The Line Islands and Tinian had too few whales ([look.md](look.md)).

## The two versions

- **Old:** version 3 ([T-4244](../echo-steps/look_twice.py)), as in every test so far.
- **New:** the mended version 4 exactly as in T-5021, with one more mend that was made afterwards on known sound: [wide_ticks.py](../engine-filter/wide_ticks.py) (T-5337), for recorder ticks wider than the earlier mend expects. On the known California recordings this takes the two ticking recordings away that spoiled the test. No weight and no limit is changed.
- The engine filter (T-5337) is not used. It did not find more whales.

## The judge

One microphone stands at each place. So the judge is that of T-5021: a whale's louder click must have a louder echo ([louder_too.py](../california-four/louder_too.py)). A line is **confirmed** if the loudness follows (.15 or more) and if nothing much stands at twice the delay (at most half). On lines that four microphones had judged it confirms 55 of 100 backed ones and 37 of 100 of those not backed, so it is rough: "not confirmed" does not mean false.

**New from the start: ships.** In T-5021 we found after the count that the beat of ships passes this judge. So [ship_rows.py](../california-four/ship_rows.py) now asks each half-minute with a line whether its sounds stand on a row of equal steps. **A half-minute with a row of strength 4.41 or more is out, for both versions.** That limit is from T-5021, where 1 of 100 half-minutes reach it by lot. How many reach it by lot here is printed. A half-minute with under 30 sounds cannot be asked. It stays in, because an engine of 25 beats a second would leave hundreds. Whales that click while a ship goes by are thrown away with it.

Counted again by this rule, the known California recordings give 715 half-minutes for version 3 and 975 for the new one, 61 of 100 of its lines confirmed. That is known sound and no test.

## Which recordings

[choose_here.py](choose_here.py) wrote [test.csv](test.csv), with the MD5 of the archive ([test.txt](test.txt)).

- **30 of each region with a whale's sound and rhythm,** drawn by lot, evenly over the weeks of a recorder, at most two from a day: Point Sur 30 weeks of eight recorders, Onslow Bay 19 of two, Blake Plateau 27 and American Samoa 20 of one each. We have heard about a minute of each. The look asked for clicks of 18 dB or more, which if anything favours version 3.
- **5 quiet ones of each region** without one loud low click in that minute. No vote.
- Out are recordings that others here had opened beyond a first look ([opened.txt](opened.txt)). Others had screened the first 30 s of some of the rest (T-3412) or looked for calls in them (T-3886, and our own T-3247 at American Samoa). No echo line finder had heard them.
- We rehearsed on three recordings that are not in the list, one from American Samoa and two from Tinian.

## What must come out

Ranges hold 95 of 100 in 10,000 draws of weeks of a recorder. **The marks are those of T-5021, unchanged.** They are asked of all four regions together.

| Step | The new version passes if |
| --- | --- |
| 1 find | it has a confirmed line in more half-minutes than the old one, less those confirmed 73 ms later (whole range above 0), **and** at least 50 of 100 of its lines are confirmed, **and** at most 10 lines are left for 100 when all sounds are shaken, **and** with its limit raised until as large a share of its lines is confirmed as of the old one's, it still has more (whole range above 0) |
| 2 take out | it takes more clicks of 18 dB or more at confirmed lines off the list, less those 40 ms later (whole range above 0), **and** loses at most 3 of 100 at no line, and surely not over 1 of 100 more than the old one (upper end) |
| 3 distance | no vote. Nothing here knows the true distance. Shown for each region, with the share over 3 km, where our distance was never borne out |
| 4 waves | the tail of the echo is longer in steeper waves (height over period squared), all new lines, days of one recorder against each other: chance .01 or less. **The steepness is the one measure with a vote.** T-4607 showed it afterwards, T-5021 missed it with .051. The height, which looked better in T-5021, stands beside without a vote |
| 5 ground | no vote. The two numbers are shown for the whales that can be used |

**Each region also gets its own line,** because the question is where the tools work: **more, sure** if the ranges of both the first and the last mark of step 1 are above 0 there, **fewer, sure** if the first is below 0, else **not sure**; and step 2 by the same marks. With 30 recordings a region can easily stay "not sure". That is then no proof of failure. Four regions are four tries, so one "sure" among them weighs less than the vote of all together.

Each step has its own verdict. No step is dropped and none makes up for another. Shown beside: everything with the half-minutes of ships, everything without the question at twice the delay, each region left out, only the best line of each half-minute, and the quiet recordings.

## Order

1. This plan, the programs, the list: public before the first recording is read.
2. [run.sh](run.sh) holds every command. The recordings are read once. Tables public, then the weather, then the count: [count_six.py](count_six.py), and once more [recount_six.py](recount_six.py), which shares no line with it.
3. A recording that cannot be read is named. None is put in its place. If our machine stops, the reading goes on where it stopped with the same programs.

## Notes after the plan was locked

- **1 January, 01:10 UTC, a wrong number:** "our own T-3247 at American Samoa" above is T-2994. Nothing else is changed.
- **1 January, 02:02 UTC, before any count:** the program for the two numbers of the ground stopped, because our table of recorders has no column `hydrophone`. [places_six.py](places_six.py) now gives the name of the deployment there. It is only printed and enters no number.
- **1 January, 02:05 UTC, after the count, step 5, which has no vote:** [count_six.py](count_six.py) had printed all whales that were followed as "can be used". Now it prints both numbers. No other line of [count.txt](new/count.txt) changes.
- **1 January, 17:34 UTC, after the count, step 2:** a fault of ours. The plan takes half-minutes with the beat of a ship out for both versions. The count of step 1 did so, the count of step 2 in [count_six.py](count_six.py) did not. So 9,247 of its 25,265 "clicks at confirmed lines" come from one recording with a steady beat of about 20 ms (American Samoa, 21 July 2023, 22:00). The numbers of step 2 in [count.txt](new/count.txt) are not those of the plan.
- **1 January, 20:07 UTC, the right count of step 2:** each recording was cleaned once more by the same two versions ([clean_again.py](clean_again.py)), and every click of 18 dB or more now has its own line ([clicks.csv.gz](new/clicks.csv.gz)). Without the half-minutes of ships 31.3 of 100 of 12,207 clicks at confirmed lines go with the old version and 37.4 with the new one, +5.2 (+2.6 to +9.3) less those 40 ms later. At no line 0.8 and 1.0 are lost ([count_clean.txt](new/count_clean.txt), [second program](new/recount_clean.txt)). **The verdict of step 2 stays yes.**
- **The same fault in step 4.** The waves were counted with the half-minutes of ships in, too. Without them the steepness is +.26 with a chance of .050 instead of +.32 with .020 ([waves_clean.txt](waves_clean.txt)). **The verdict of step 4 stays no.** Step 5, without a vote, follows whales over whole recordings and was left as it is.
- **1 January, 22:20 UTC, after the review of T-5592:** the page and the entries now give step 4 without the half-minutes of ships everywhere, for both versions and the height, and the first numbers only as history. [recount_waves.py](recount_waves.py) counts the waves by another way and agrees. The details had said "three lines or more" for the recordings that step 2 cleans. The locked program asks for five lines or more by either version, which are 89 recordings. Two of them have lines in ships' half-minutes only in the cleaned piece, so 87 are counted. No number of step 2 changes.
