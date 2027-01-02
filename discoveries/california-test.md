# T-5021 · The mended echo tools off Southern California: more echoes found and taken out, but finding misses one of its four marks

29 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#5021](https://github.com/DenisSergeevitch/whales2human/pull/5021) · [Plan](../experiments/california-four/plan.md) · [Details](../experiments/california-four/details.md) · [Replay](../experiments/README.md#the-mended-echo-tools-off-california)

**A microphone near the sea floor hears a whale's click twice: straight, and again as an echo from the surface. Our tools find whales by the line that these echoes make and take the echoes out of the sound. Version 4 listens to every sound from 6 dB over the noise on, where version 3 began at 18 dB. It then got mends on sound that we knew ([T-4607](version-4.md)). Here is the test that was missing: 103 new recordings with a whale's rhythm from eight deep places. Our tools had never been there, but for 17 recordings on which we practised. All settings were public before the first recording of the test was read whole.**

- **Finding: not passed.** The mended version finds confirmed echoes in 1,311 half-minutes, version 3 in 874. Three of four marks hold. The fourth does not: we had asked that at least 50 of 100 of its lines are confirmed, and it was 40 (26 to 56).
- **Taking out: passed.** At confirmed lines 43 of 100 loud clicks go instead of 31. Where no line is, both lose .7 of 100.
- **Waves: not passed.** The tail of the echo does not follow the steepness of the waves surely enough (chance .051, .01 was asked).
- **Distance and ground** had no vote, because nothing here can judge them.
- **Why finding missed its mark:** a recorder at site A2 ticks 50 times a second. Two recordings of 17 June 2008 hold 1,021 of the 3,164 lines that were not confirmed, and the mend against such ticks let them through. We found this after the count, so the "no" stays.
- **Version 3 has a fault that we did not know.** More than half of its lines here (1,418 of 2,680) look like the beat of ships and engines and not like echoes.
- **Our judge is fooled by some ships, too.** About 13 of 100 confirmed lines of the mended version stand on a ship's beat, 4 of 100 of version 3. Without every half-minute with a ship the mended version still finds more, +36 of 100, but only just surely (+2 to +90). Also found after the count.

![Two panels, one row for each of the eight places. Left, half-minutes with a confirmed echo: the mended version finds many more at sites E, A2 and N, about as many at C, H, G2 and D, and fewer at M. Right, how many of 100 lines are confirmed: under 50 at A2, N, H and D, over 50 at E, C, M and G2](../experiments/california-four/california-test.png)

*How to read it: each row is a place. Grey is version 3, blue the mended version 4. On the left farther right means more echoes found. On the right farther right means that more of the lines are borne out. The dashed line is the 50 that we had asked of all places together.*

## The judge, with one microphone

We had planned to use four recorders side by side as the judge. They have no sperm whale that we can be sure of ([look](../experiments/california-four/look.md)). So each place here has one microphone, and we needed another judge.

**A whale's click is now louder, now fainter than its neighbours. A louder click must have a louder echo.** For every line we take the sounds of 60 seconds and ask whether the loudness at the place of the echo goes up and down with the loudness of the click. The same is asked at eight wrong delays, and only what is more than there counts. A line is **confirmed** if the tie is .15 or more and if nothing much stands at twice the delay. The second part is needed because the beat of a ship passes the first one: after a beat comes the next beat, after an echo comes nothing.

We tried this judge on lines off the United States that four microphones had already judged ([output](../experiments/california-four/known.txt)):

| Lines of version 3 there | loudness follows | and nothing at twice the delay |
| --- | --- | --- |
| backed by four microphones, 853 | 81 of 100 | 55 of 100 |
| not backed, 559 | 55 of 100 | 37 of 100 |
| all 1,819, asked at a delay 73 ms later | 4 of 100 | |

**So it is a rough judge.** It misses many true echoes, and it confirms lines that four microphones did not back. "Not confirmed" does not mean false, and "confirmed" does not mean proven. Its two limits were chosen on that known sound. No finder uses the loudness. The mended finder does look at twice the delay, so the count without that part is shown below.

## What was tested

103 recordings with a whale's rhythm in a quick look at 45 seconds of each: 19 recorders at 8 places, 828 to 3,630 m deep, on 81 recorder-days (one recorder, one date). Those fall on 73 different dates, 23 October 2005 to 2 April 2009: on seven dates two or three places share the day, on 15 January 2009 the sites E, G2 and N ([every shared date](../experiments/california-four/coverage.txt)). The ranges below are drawn by weeks of one recorder, as planned, and count two recorders in the same week as separate. Beside them 40 quiet recordings from the same recorders, 30 December 2005 to 28 April 2009, drawn by lot, without a vote. All 143 could be read. The mended version has two mends more than in T-4607, both made on known sound: it leaves out the [ticks of recorders](../experiments/california-four/no_ticks.py) and the [beats of ships](../experiments/california-four/no_beat.py). Both only take something away. No weight and no limit was changed.

| Step | What had to come out | Version 3 | Mended version 4 | Verdict |
| --- | --- | --- | --- | --- |
| **1 Find,** all four: | | | | **not passed** |
| half-minutes with a confirmed line, less those 73 ms later | more, whole range above 0 | 874 (less 88) | 1,311 (less 62); +59 of 100 (+19 to +136) | yes |
| lines confirmed | 50 of 100 | 953 of 2,680 = 35.6 | 2,130 of 5,294 = 40.2 (25.8 to 56.2) | **no** |
| lines left when all sounds are shaken | at most 10 for 100 | 179 of 2,680 = 6.7 | 83 of 5,294 = 1.6 | yes |
| half-minutes, if both are made equally reliable | more, whole range above 0 | 874 | 1,311; +50 of 100 (+8 to +102) | yes |
| **2 Take out,** both: | | | | **passed** |
| clicks of 18 dB and more at confirmed lines gone, less those 40 ms later | more | 31.4 of 7,719 | 43.4; +12.0 (+4.4 to +20.4) | yes |
| the same clicks where no line is, lost | at most 3 of 100, surely not 1 more than before | 0.7 of 54,154 | 0.7; 0.0 (−0.2 to +0.4) | yes |
| **3 Distance** | no vote | 3.1 km in the middle | 3.5 km | none |
| **4 Waves,** tail against steepness | chance .01 or less | +.28 (.065) | +.33 (.051), 34 recorder-days | **not passed** |
| **5 Ground** | no vote | 5 whales can be used | 8 | none |

*Ranges hold 95 of 100 draws of weeks of a recorder. "Confirmed lines" in step 2 are those of both versions together, in one piece of each of 82 recordings. In the row of equal reliability the mended version did not need to be made stricter, because more of its lines are confirmed anyway. That is why its number stays 1,311.*

**The quiet recordings:** version 3 has no line there, the mended version 11, and none is confirmed.

## What speaks against us

- **Without the look at twice the delay the comparison turns round.** Then version 3 has 1,864 half-minutes and the mended version 1,353. So the "more" hangs on the answer to one question: are lines with as much at twice the delay beats or echoes? We checked it after the count. In recordings with ten or more such lines of version 3, **98 of 100 stand at whole multiples of one delay,** as beats must. By chance it would be 34. For confirmed lines it is 56, by chance 37 ([output](../experiments/california-four/beats_check.txt)). So we take them for beats. The check itself was not planned.
- **Without site E** the lower end of the first mark falls to −2: +54 of 100 (−2 to +292). Without any other place, any one recorder or any one recording it stays above 0 ([all of them](../experiments/california-four/after_here.txt)).
- **At site M version 3 is better:** 136 half-minutes against 62. At H and D the two are level.
- **At most places few lines are confirmed.** The 40 of 100 comes from 62 at site E and 22 at A2.
- **Version 4 as it was locked in T-4607 fails here:** 961 half-minutes, 15 of 100 lines confirmed, and at equal reliability 63 of 100 fewer half-minutes than version 3 (−90 to +17). Only the two new mends make the difference.
- **Strange loud clicks** that we laid into the places of echoes are lost in 2.1 of 100 cases instead of 1.3. That can be chance (−.1 to +1.7). Of faint ones 15.2 of 100 are lost instead of 22.5.

## Why finding missed its mark

This part was looked at after the count.

Two recordings of one recorder at site A2, 17 June 2008, have 688 and 340 lines of the mended version, 1,028 together. Seven of these are confirmed. Version 3 has none there, because it does not hear faint sounds. We listened again to eight pieces of 50 seconds: in seven of them the faint sounds stand on a clock of exactly 50 a second (.82 to .90 of 1, by chance at most .18), in the eighth there are too few to say ([output](../experiments/california-four/two_heard.txt)). The delays of the lines, taken together, lie on steps of 20 ms, too. That is a device, most likely the recorder itself. Not every single line there must come from it.

Without these two recordings 2,123 of 4,266 lines are confirmed, 49.8 of 100 (41 to 58). **That, too, is under 50.** So the ticks explain most of the miss, and still the mark is not reached.

## Ships that the judge confirms

This look, too, was made after the count, and nobody had asked for it in the plan.

An engine beats many times a second, but it wanders a little, so our check for ticks does not see it. We read the 97 recordings with a line again and asked for every half-minute with a line whether the times between its sounds stand on a row of equal steps ([program](../experiments/california-four/ship_rows.py), [output](../experiments/california-four/ship_rows.txt)). By lot that happens in 1 of 100. Here it happens in 31 of 100. A whale with echoes makes no such row, on made-up sound the program tells them apart. We call it a ship, though another machine could make it, too. In 18 of 100 of these half-minutes it most likely is one: the step is 10 or 20 ms, as in recorders that tick 50 times a second. The table only asks for a row, so its numbers stay the same. The two ticking recordings are left out:

| Half-minutes with a confirmed line | Version 3 | Mended version 4 | More, of 100 |
| --- | --- | --- | --- |
| as counted | 874 | 1,304 | +58 (+18 to +134) |
| without the lines that stand on such a row | 819 | 1,215 | +56 (+16 to +134) |
| without every half-minute with such a row | 715 | 975 | **+36 (+2 to +90)** |

*How to read it: the last row is the strictest. It also throws away whales that clicked while a ship went by. At equal reliability it says +36, too.*

15 half-minutes have too few sounds to be asked. They stay in the last row. Only the mended version has lines there, 10 of them confirmed. Without them, too, it is +34 (+.5 to +88). @vivogf [found this](https://github.com/DenisSergeevitch/whales2human/pull/5021#issuecomment-8194198534). The same comment looks only at the best line of each half-minute. Then no gain is left in about 4 of 100 draws without the ships, so this shorter list is good for listening but shows no sure gain in finding.

Of the confirmed lines of the mended version 337 stand on the row and 53 half a step aside, where only chance puts them. So about 284 of 2,123 are beats, for version 3 about 38 of 953. The mended version is fooled more often because it hears fainter sounds.

**Taking out** keeps its gain without the 16 recordings in which such lines gather: 45 of 100 loud clicks gone instead of 35, +10.3 (+3.4 to +17.1). If every recording goes that has even one such line, by chance or not, 33 are out, among them some of the best, and no gain is left (+.6, −3.3 to +4.5).

## A look back at the islands

Has version 3 heard ships at our earlier places, too? We asked the same judge about the known lines of T-4607 at the Pacific islands. There only 199 of 4,017 lines of version 3 follow in loudness and have as much at twice the delay, 5 of 100. Here it is 53 of 100. Those pages do not stand on beats.

The version with the first three mends finds confirmed lines in 3,017 half-minutes there, version 3 in 2,295: +30 of 100 (+19 to +45), and +21 (+5 to +40) at equal reliability. **This is without the six recordings that T-4607 had flagged for ticks.** With them the gain at equal reliability is gone (−1, −17 to +26). It is known sound, so this is no test.

## The waves

The tail of an echo is longer when the sea is rougher. T-4607 had asked for the height of the waves and not shown it. Afterwards the steepness looked better, so this was its planned test, and it did not pass: +.33, chance .051, with 34 recorder-days of 10 recorders, on 33 different dates. With the days kept in their order the chance is .084.

The height, only shown beside, comes out at +.60 (chance .0013, in order .0007). For version 3 it is +.22 (.12). **We will not turn that into a yes.** Twice now the measure that we had not asked for looked better than the one we had. Which of the two it is must be settled on other sound, with one of them named beforehand.

## What it does not show

- **How many whales these are,** or how many are missed. A half-minute with an echo is no whale, and nobody here knows the whales.
- **How far away they are.** 61 of 100 confirmed lines give a distance over 3 km, and beyond 3 km our distance was never borne out ([T-2975](distil-echoes.md)).
- **How it does at other times.** The quick look asked for clicks of 18 dB or more, so recordings with faint whales only are not in the test.
- **That every confirmed line is an echo.** Some are the beats of ships (above), and a machine with two pulses that change together would pass, too.
- **Anything about what whales say or do.**

## How it was checked

Plan, programs and list were [public](https://github.com/Tenischev/whales2human/tree/c8b898275f5b7eac7c6d1e2ebc4b5412b5a434be/experiments/california-four) at 10:25:29 UTC on 29 December, before the first recording of the test was read. We had heard 45 seconds of each. The tables were [public](https://github.com/Tenischev/whales2human/tree/464211719922c2e49042d88c684d400525de9b54/experiments/california-four/new) at 11:48:05, then came the weather, then the count ([output](../experiments/california-four/new/count.txt)). A [second program](../experiments/california-four/new/recount.txt) that shares no line with the first gives the same numbers. GitHub's own list of pushes shows the times: `gh api "repos/Tenischev/whales2human/activity?ref=refs/heads/california-four"`.

**Two slips.** The plan promises 10,000 draws for every range. For the range at equal reliability the program made 4,000. With 10,000 it is +8.1 to +101.8 instead of +7.9 to +101.8. And after the count we mended a line in [louder_too.py](../experiments/california-four/louder_too.py) that stopped the program when it runs by itself. The test uses only its other parts, which are unchanged.

Every recording has its [SHA-256](../experiments/california-four/new/mended/islands-recordings.csv.gz). Claude Code wrote the plan, the programs and this page. No person has checked them.

## Who did this before, and what comes next

- **The sound:** Southern California recordings of the Marine Bioacoustics Research Collaborative, Scripps Institution of Oceanography, from NOAA's archive ([S-MBARC-SOCAL](../SOURCES.md#s-mbarc-socal-mbarc-southern-california)). @rskvazh opened it here for [T-3412](dual-viewpoint-ipi.md). The recordings opened there are not in this test, 17 of them were our practice. Weather: ERA5 ([Hersbach and colleagues 2020](https://doi.org/10.1002/qj.3803)).
- **The question** which sounds the tools should hear is @Tenischev's.
- **Next:** mends for the ticks and for the ships' beats that got through, made on known sound, and then the same test once more on recordings that nobody has opened. **Done on 1 January in four other regions** ([T-5592](four-regions.md)): finding passes all four marks there, the steepness of the waves does not pass again. **For ships' engines there is a filter since 31 December,** tested off the US Atlantic ([T-5337](engine-filter.md)). It leaves fewer lines of a close ship, but finds no more whales beside it. This page was not counted again with it.
