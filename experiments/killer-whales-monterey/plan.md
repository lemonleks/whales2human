# Plan: do sperm whales fall silent when killer whales call?

@lemonleks with omp (Claude Opus 5.6). Written on 24 December 2026, **before any month that counts was opened**. Programs: [monterey.py](monterey.py) for the recordings, [silence.py](silence.py) for the score, [hidden.py](hidden.py) for the check of a yes to question 2. [How to run them](../README.md#killer-whales-and-sperm-whales-off-monterey).

## Questions

Killer whales hunt sperm whales. Off Norway people played killer whale calls to five tagged male sperm whales. The males broke off their dives and clicked less. Two of them were also played noise, and that did not do it ([Curé and colleagues 2013](https://doi.org/10.1038/srep01579)). What happens when real killer whales call, and nobody plays anything?

**Asked before in this project:** [T-2672](https://github.com/DenisSergeevitch/whales2human/pull/2672) by @NikitaZhidkov, off Alaska. In the hours after the first calls of 85 visits 7% of the clicking was missing (-11 to +23%), and he left the question open. The times of the killer whales had to be read off printed drawings, and most of the callers there probably eat fish. His page says what would settle it: mammal-eating killer whales, sperm whales clicking nearby, and certain times.

A hydrophone off Monterey may have that. The killer whales heard there are mostly of the kind that eats mammals, say the makers of the detector that we use, and we take both species from the same recording.

Take a stretch of time. Sperm whales were heard in the three hours before it. Do they click less in it than their last hours let us expect, if the stretch is

1. **after the call:** the hour after a killer whale call has become certain?
2. **around the call:** the two hours that begin one hour before that?

**What a yes would mean.** To question 1: after a call there are fewer whale minutes than the whales' own last hours let us expect. To question 2 alone: silence and calls go together, and the silence may begin before we hear a call. It would not say who began.

**What we expect:** a yes to question 2. For question 1 we are not sure. In the months that we have looked at, the sperm whales were last heard before the call was certain, so there was little clicking left that could stop. Off Alaska, too, there was a fifth less clicking already in the three hours before the first call (at one recorder, seen afterwards).

## Recordings

The MARS hydrophone of MBARI lies at 891 m in Monterey Canyon and has recorded since July 2015, with a few breaks. We use the daily files at 16 kHz ([AWS Open Data](https://registry.opendata.aws/pacific-sound/), CC BY 4.0, [S470M](../../SOURCES.md#s470m-monterey-recordings)): 3,816 complete days up to 1 December 2026.

- **Development:** April 2018, October 2020 and April 2026, 91 days. The detector for killer whales was trained on these months, so they cannot count.
- **Test:** the other [3,725 days](days-test.txt). We have listed their names and sizes and opened none.

**Seen before.** In the development months we looked at both species together. There are eight encounters in April 2018, none in October 2020 and four in April 2026. Before five of them sperm whales had been heard in the last three hours. In none of the five hours after the call did we hear one. The last minute with clicks was 13, 53, 74, 74 and 170 minutes before the call was certain. One of the five would not count for question 1 and another not for question 2, because the background changed by more than 3 dB.

The public table of sperm whale clicks for 2015 to 2022 ([S470O](../../SOURCES.md#s470o-monterey-catalogue)) was used alone, to choose the comparison and to see how often the rule errs with made-up encounters. Its 164 visits from 17 December 2018 on are [reserved](../monterey-accuracy-reserved.csv) for later plans by [#1670](https://github.com/DenisSergeevitch/whales2human/pull/1670). Of these, too, we used the minutes in which whales clicked, and nothing about their pace or their trains. The test covers the days of 160 of them. The other four fall into October 2020. It needs the times of the clicks to find a whale, but does not look at their pace.

The authors of the detector name the days of May 2018 on which they heard killer whales. Nobody has told us anything about sperm whales on those days.

## What is counted

**Killer whales.** The detector [orca_v10](https://doi.org/10.5281/zenodo.22574816) of Duane Edgington and John Ryan (MBARI, 2026), with their own limit of 2.31, in every window of 5 s. In April 2018, a month it was trained on, it finds 360 of the 374 windows again in which they had confirmed a call by ear, although our files have half their sampling rate, and gives no alarm in 400 random windows. An alarm counts only if it is also at least 2 above the detector's value for humpback song. That keeps 93% of the 374 windows and all eight encounters of April 2018. It removes four of eight in April 2026, a month full of humpback song. **We take a call as certain** with the third alarm within an hour.

**An encounter** begins with a certain call after twelve hours without one. It counts if sperm whales were heard in the three hours before the stretch, nothing is missing from the recording, and the background stays about the same.

**Sperm whales.** In every minute we search for the chain of clicks of one whale, as in [T-2565](../../discoveries/air-guns.md), between 2.5 and 7.5 kHz. A minute with such a chain is a **whale minute**.

**Background.** Noise can hide clicks, and boats may come with the killer whales. In April 2018 a whale that we laid into the sound was found in 65% of the quieter minutes and in 35% of those that were 9 dB louder. So a moment counts only if the background between 2.5 and 7.5 kHz changes by at most 3 dB against the last three hours, and what we expect takes the background into account.

## Compared with what

With at least 200 other moments at the same hydrophone, twelve hours or more away from any certain call, after which **we would expect the same**.

What to expect we learn from all these other moments together, by least squares, separately for every length of the silence just before (0, 1, 2 ... minutes since the last whale minute, in 16 steps). The forecast uses

- the number of whale minutes in the last 5, 10, 30, 60, 90, 120, 150 and 180 minutes,
- the background in the last three hours and in the stretch itself.

For each encounter we then take the 200 or more moments whose forecast is most like its own. **Expected** is what really followed at those.

In the public table, which has no background, such a forecast explains 46% of the differences in the next hour, on days from which it has not learned. The last 6, 12 and 24 hours add 0.02 points to that, the time of day and the month nothing. Nor do surprises come again: how far an hour differs from its forecast says almost nothing about the hours 4 hours to a year later (18 distances, correlations between -0.03 and +0.03).

## Rule

Each question has a limit of 1.25%.

- **Yes** needs three things, and to question 2 a fourth.
  - If we take one of these moments at random for each encounter, so few whale minutes in all, or fewer, come out in at most 1.25% of cases. This chance is calculated exactly.
  - If all encounters are moved together by 4, 5, 6 ... days through the whole record, they fall as far short of what is expected in at most 1.25% of these moves.
  - We could hear them as well as before. Whales that we lay into the sound, no louder than those heard before the call, are found equally often in the stretch and in the three hours before, up to a factor of 0.8. And if they are found less often in the stretch, what we expect is reduced by as much for the two tests above.
  - For question 2: we would have noticed the killer whales almost as often if the sperm whales had clicked, see [the check](#the-check-of-a-yes-to-question-2).
- **No:** the whales keep more than 70% of what was expected, with the lower end of the 95% interval, and we could hear them as well as before. If the moved encounters spread more than they should by chance, the interval is widened as much.
- **Undecided** otherwise. **Too few** with fewer than 12 encounters.

**Also reported, not part of the verdict:** the same hour up to six hours earlier and later, which shows whether the change sits at the call. Question 1 whatever the background does, with comparable moments 6, 24 or 48 hours away from any call, and with one, two or five alarms in place of three. How often there is a ship in the hour after the call and otherwise. Both questions for dolphins, found by the same detector.

## What could this study detect?

The smallest change that we care about is a loss of **half of the clicking** in the hour after the call, on average over all encounters. We tried the rule on made-up encounters in the real sperm whale minutes of the public table, 400 worlds of each kind ([program](worlds.py), [all 42 kinds](worlds.txt)). The random numbers of world i with k encounters are `default_rng([i, k])`. No world failed to give an answer. Too few encounters count as open.

- **If they fall silent for an hour**, the rule finds it in 84% of the worlds with 32 encounters that count, and in 50% with 17.
- **If half of the whale minutes are gone**, until half an hour after the last call, it finds that in 46% and 16%, and says no in 0 of 800. If they are silent in every second encounter only, it says no in 1%.
- **If nobody reacts** and the killer whales call at any time, question 1 says yes in 1.5% and no in 37%. In the other worlds without a reaction it says yes in at most 9 of 400, with two exceptions: 32 of 400 if killer whales always call two minutes after a last click, and nearly always if they only come on days on which the sperm whales fall silent anyway.

So a yes and a no will mean something, and an "undecided" leaves a halving open. How many encounters there will be we do not know. The development months gave five with sperm whales in 91 days, but they were chosen because killer whales had been heard. We go on, because an hour of silence would probably be found with some thirty encounters, and because the recordings exist already.

| World | Count | After the call: yes / no / open | Around the call: yes / no / open |
| --- | ---: | ---: | ---: |
| **Nobody reacts.** The killer whales call | | | |
| at any time | 33 | 6 / 148 / 246 | 5 / 152 / 243 |
| in April, May, September and October only | 31 | 1 / 160 / 239 | 4 / 166 / 230 |
| at any time, and every second encounter is 6 dB louder | 18 | 1 / 81 / 318 | 4 / 99 / 297 |
| at any time, and something hides 17% of the whale minutes | 33 | 9 / 27 / 364 | 6 / 70 / 324 |
| at any time, and something hides 65% of the whale minutes | 33 | 0 / 0 / 400 | 0 / 0 / 400 |
| at any time, and clicks hide half of the calls | 33 | 6 / 134 / 260 | 8 / 127 / 265 |
| only three times each, and clicks hide half of the calls | 39 | 5 / 112 / 283 | 0 / 11 / 389 |
| on 60 following days | 9 | 3 / 31 / 366 | 3 / 38 / 359 |
| only when sperm whales are around, and it is 2.5 dB louder each time | 38 | 0 / 42 / 358 | 1 / 176 / 223 |
| only when the clicking has dwindled | 49 | 1 / 196 / 203 | 169 / 12 / 219 |
| only two minutes after a last click | 49 | 32 / 187 / 181 | 0 / 399 / 1 |
| only after 30 silent minutes | 145 | 9 / 231 / 160 | 400 / 0 / 0 |
| only on days on which the sperm whales fall silent anyway | 33 | 395 / 0 / 5 | 252 / 0 / 148 |
| **They react.** From the first call on they are | | | |
| silent until half an hour after the last call | 32 | 396 / 0 / 4 | 373 / 0 / 27 |
| the same, half as many encounters | 16 | 330 / 0 / 70 | 232 / 0 / 168 |
| silent for one hour | 32 | 334 / 0 / 66 | 287 / 0 / 113 |
| the same, half as many encounters | 17 | 202 / 1 / 197 | 126 / 0 / 274 |
| silent until half an hour after the last call, and already 45 minutes before the first | 28 | 183 / 0 / 217 | 400 / 0 / 0 |
| heard in half as many minutes until half an hour after the last call | 33 | 183 / 0 / 217 | 88 / 4 / 308 |
| the same, half as many encounters | 17 | 63 / 0 / 337 | 26 / 1 / 373 |
| silent until half an hour after the last call, in every second encounter | 32 | 145 / 5 / 250 | 110 / 14 / 276 |
| silent for 15 minutes | 33 | 2 / 175 / 223 | 16 / 68 / 316 |

"Count" is the median number of encounters that count for question 1, "open" is undecided or too few. A silence that is common to all sperm whales in the same hours, whatever brings it, looks like a reaction: no rule can tell it apart. "Around the call" also says yes if killer whales call only after half an hour of silence, and often if they call when the clicking has dwindled. That is no error, it is what the question asks. The check of question 2 is only imitated in these worlds: how many calls the clicks hide is known there.

## Checked before the test

**The rule.** Three sessions of another model (GPT-6.3 Astra) were asked to break it, and did so four times. They made up worlds in which nobody reacts and the rule said yes, or in which half of the clicking stops and it said no. Each time it was changed and tried on the same worlds again. All this was before anything was published. The worst of these worlds are in the table.

**The programs.** Two more sessions of that model, which did not know our programs, wrote both of theirs from the last section of this plan alone.

- **From the whale minutes to the answer:** [their program](second/second.py) gives the same as ours in [48 of 48 answers](second/compare.txt) in made-up worlds, with the same encounters, chances and intervals. (The check of question 2 needs the sound and is not part of it.) It was written again after every change of the rule, from the new text.
- **From the sound to the whale minutes:** [their program](second/scan.py) agrees in twelve stretches of ten minutes from the development months: 120 of 120 minutes, 18 of them with a whale and 1,057 clicks, 120 of 120 values of the background, 102 of 102 laid whales and all alarms. Of 7,200 values of the detector two differ, by 0.01.

**The machines.** The same day (18 April 2018) on six rented machines with five kinds of processors: 21 of 86,400 values of the detector differ, by 0.01, and nothing else.

**When it runs.** The scan of 3,725 days takes about a day and a half on 20 machines and gives no answer by itself. The score comes after it, once. If somebody finds a mistake in the rule before that, it will be corrected here with the date. Until then we do not look at the lines of the scan.

## What could fool us

| Danger | What we do |
| --- | --- |
| Killer whales call because the sperm whales have already gone or are about to go | Question 1 compares with moments after which the last hours let us expect the same. Question 2 cannot tell, and does not claim to |
| Something else drives the sperm whales away in the same hour in which the killer whales come: food, weather, a boat | **We cannot rule this out.** The hours before and after the call show whether the whole day turned quiet, and the ship alarms whether boats came |
| Loud clicks hide calls from the detector, so that we notice killer whales only when the clicking stops | Question 1 compares with moments after which the last hours let us expect the same. Even if clicks hide 60% of the calls, it errs in at most 8 of 400 made-up worlds. Question 2 has [its own check](#the-check-of-a-yes-to-question-2) |
| Boats or weather hide clicks | At most 3 dB of change, and the background is part of the forecast |
| The calls themselves or anything that comes with them hide clicks | The laid whales: what we expect is reduced by as much as they are missed. In the development months those no louder than the whales heard before were found in 31% of the minutes in the next hour and in 32% of the three hours before, at 3,387 moments far from any call |
| Any sound would do it | The same questions for dolphins |
| False alarms, among them humpback whales | They can only make the answer weaker, unless they come with something that silences sperm whales |
| Encounters follow each other closely, or whole seasons differ | The moved encounters keep their order and distance |

## The check of a yes to question 2

If clicks hide the calls, we notice the killer whales only after the sperm whales have stopped, and question 2 says yes although nobody reacted. An encounter needs three alarms within an hour. If clicks hide every second alarm, few encounters are left that begin over clicks.

So we lay each encounter's own alarms over the hours before it, once over windows of 5 s from whale minutes and once over windows from other minutes, and count how many are still found. From that follows the chance that the encounter would have been noticed, over clicks and elsewhere. **A yes to question 2 is reported as a yes only if this chance, over all encounters together, is at least 0.8 times as high over clicks as elsewhere.** If fewer than half of the encounters can be checked, the answer is undecided.

Why 0.8? The worst case are encounters with exactly three alarms. In made-up worlds of this kind, in which nobody reacts, question 2 without this check says yes in 6 of 400 if the chance is 0.87 times as high over clicks, in 10 at 0.73, in 19 at 0.62, in 41 at 0.35 and in 125 at 0.07. With many alarms it errs in at most 7 of 400, even if clicks hide 60% of them.

In the five encounters of the development months it was 0.87 times as high ([trial](hidden-trial.txt)). The steps are at the end.

## Limits

- **A no would not say that no whale reacts.** We hear whether any sperm whale clicks. If a whale near the killer whales falls silent and one far away clicks on, the minute still counts. Silences of a few minutes are missed too.
- **A no to question 1 would not say that killer whales do not matter.** If the sperm whales had already fallen silent before the call was certain, their last hours are changed, and so is what we expect. That is why there is a second question.
- **Silent or gone?** One hydrophone cannot tell a whale that stops clicking from one that leaves.
- **Killer whales are often silent when they hunt.** We only see the encounters in which they call, and the sperm whales may know of them earlier.
- **What kind of killer whale?** The detector cannot tell. Its makers have validated it only on those that eat mammals.
- **Who hears whom?** We do not know the distances. The two species may be heard here from different distances.
- **We have not seen the animals,** and we have not listened to the alarms of the test.
- **One place.**

## Every step

Exact enough to get the same numbers without our program. "Rounded" means to the nearest whole number, a half to the even one. A stretch from a to b holds the minutes a, a+1, ... b-1.

**Sound.** `s3://pacific-sound-16khz/YYYY/MM/MARS-YYYYMMDDT000000Z-16kHz.wav`: 332 bytes of header, then 16,000 samples a second, signed, 24 bits, little-endian, one channel, 86,400 s from midnight UTC. Samples are divided by 2^23. A day is read in stretches of ten minutes from midnight. Nothing is taken out, also not the constant offset.

**Killer whales, dolphins, ships.** Each stretch is cut into 120 windows of 5 s.

1. A window is resampled to 32 kHz (scipy `resample_poly(x, 2, 1)`). The result y becomes 0.25 y / max |y|.
2. Google's Perch V2 in the [port to PyTorch](https://github.com/duane-edgington/perch2-pytorch-port) by Duane Edgington (commit 761abac5d) gives 1,536 numbers. Weights from `justinchuby/Perch-onnx` by its `extract_weights.py`. The front end of the port stays as it is and works in 64 bits. The network and step 3 run in 32 bits, not in 16: some machines take 16 unless told not to, and then the results of step 3 differ by up to 0.4, and an alarm can come or go.
3. [orca_v10](https://github.com/mbari-org/perch-hoplite-orcas-MBNMS) (commit 7b4359070) multiplies them with its weights and adds its bias. Its file `orca_v10.pt` is JSON: `beta` is 1,536 rows of 5 numbers and `beta_bias` 5 numbers, both 32 bits, little-endian, in base64. The results are kept to 0.01. An **alarm** is a window with more than 2.31 for `orca_call`, 1.93 for `dolphin_call` or 1.81 for `ship_noise`. These limits are the authors'. For a killer whale `orca_call` must also be at least 2.00 above `humpback_song`. Windows are numbered from the first midnight of the scan, 12 a minute.

**Sperm whales.** The same ten minutes.

1. **Level.** The whole stretch is transformed at once, not minute by minute. Its mean is taken out, and it is filled up with zeros to the next length N' whose only prime factors are 2, 3 and 5 (9,600,000 samples need none). From its spectrum we take the lines from int(2500 N' / 16000) up to, not including, int(7500 N' / 16000), times a Tukey window with 0.1, at the start of a row of M values, the rest zero. M is the smallest power of two that is at least twice the number of lines and gives a value at least every 0.25 ms (8,388,608). The size of the back transform times 2 M / N' is a row of values 0.0715 ms apart. The root mean square of every w = 3 of them in turn is the level, a value each 0.2146 ms at the middle of its three. (w is the number of values in 0.25 ms, rounded, at least 1.) An incomplete last group is dropped.
2. **Minutes.** Minute i of the stretch holds the levels from i x 60 s on and before (i + 1) x 60 s. From here each minute stands on its own.
3. **Background.** 20 log10 of the median of these levels, in whole tenths of a dB.
4. **Peaks and chain** as in [T-2565](../air-gun-pause/plan.md#every-step) ("Clicks", "The whale", "Spelled out later" and what they link to). For the peaks the squared level is averaged over 1 ms, here 5 values, with zeros outside the minute. Peaks of 7 dB and more over the median of blocks of 2 s (round(2 / step) values, from the first level on), 30 ms apart, the 400 highest. What T-2184 does between 25 and 45 kHz is not used. Heights are those over the background, to 0.1 dB. A peak of h dB counts as 1.5 x (h - 5) dB. A chain needs 25 clicks over more than 20 s, and must be worth more than 1.5 times the best of five scrambled ones. The random numbers are `default_rng([20261223, c + i])`, with c the crc32 of "YYYY-MM-DD start" modulo 2^31, and start the first second of the stretch.
5. A minute with a chain is a **whale minute**.

**Minutes.** All minutes from the first day of the scan to the last are numbered from 0. A minute that is not in the files counts as not recorded.

**Calls.** An alarm is certain if the second alarm before it is at most 720 windows older. An encounter begins with a certain alarm that comes at least 8,640 windows after the certain alarm before it, or is the first. t is the first whole minute after its window: the number of the window over 12, rounded down, plus 1.

**A moment.** For question 1 the moment is t and the stretch after it lasts 60 minutes, for question 2 it is t - 60 and 120 minutes. A moment can count if

- all minutes from 720 minutes before it to the end of the stretch were recorded,
- the 180 minutes before it hold a whale minute, and
- the mean background of the stretch differs from that of the 180 minutes before it by at most 3 dB.

Its **class** is the number of minutes between the last whale minute and the moment (0 if the last whale minute is the one just before): 0, 1, 2, 3, 4, 5, 6-7, 8-10, 11-14, 15-19, 20-29, 30-44, 45-59, 60-89, 90-119, 120-179.

**Yardsticks.** The minutes 0, 5, 10 and so on that can count and, times 12, are more than 8,640 windows away from every certain alarm of a killer whale. A class with fewer than 200 of them is not used, and moments of this class do not count.

**Forecast.** For each class, by least squares over its yardsticks: the number of whale minutes in the stretch from a constant, the numbers of whale minutes in the last 5, 10, 30, 60, 90, 120, 150 and 180 minutes before the moment, the mean background of the 180 minutes before it and that of the stretch, in dB. (In some classes some of these numbers are always 0. Then many solutions fit equally well, and we take the one of numpy `lstsq`.) It is rounded to hundredths of a minute. For an encounter we take from its class all yardsticks whose forecast differs from its own by at most e, with the smallest e, in hundredths, that gives at least 200 of them.

**Expected and chance.** These yardsticks say how often 0, 1, 2 ... whale minutes follow. Expected is their mean. If laid whales are found less often in the stretch than before it, h is the one share over the other (see "The laid whale"), otherwise it is 1, also if the share before is 0. Every whale minute at the yardsticks is then kept only with the chance h, which gives each encounter a new, reduced distribution (binomial). Taking one yardstick for each encounter from the reduced distributions, all independent, gives the distribution of the sum (by convolution). The chance is the part of it at the sum of the real whale minutes or below.

**Moves.** All encounters, also those that do not count themselves, are moved by d = 4, 5, ... D - 4 days. D is the number of days from the first to the last of the scan, both included, also those without a recording. What is moved is the minute t, and who passes the end goes on at the beginning. A moved encounter counts only if t times 12 is more than 17,280 windows away from every certain alarm of a killer whale. Everything else stays the same, also the yardsticks. For each move z is the sum of the whale minutes less the sum of what was expected, over the square root of the sum of the variances of their yardsticks (divided by their number, not by one less). For the real encounters z is the same with the reduced distributions. A move without an encounter that counts, or with a variance of 0, is not used. The share is the number of moves with a z not above the real one (within 1e-9), plus one, over the number of moves plus one.

**Interval.** All of this without the reduction. The ratio is the sum of the whale minutes over the sum of what was expected. Its error is the square root of the sum of the variances over the sum of what was expected, times the root mean square of the z of all moves if there are any and it is above 1. The interval goes 1.96 errors to either side.

**Answer.** In this order: too few (fewer than 12 encounters count, or without the reduction nothing is expected or the variance is 0), yes (chance and share are both at most 0.0125), no (the lower end of the interval is above 0.7), undecided. A yes and a no both become undecided if laid whales are not found equally often in the stretch and before it (see "The laid whale"), and a yes to question 2 also if its check fails.

**The laid whale.** [library.json](library.json) holds 173 minutes with a whale from April 2018: the times of its clicks and their heights in dB of full scale. In minute i of a stretch we take the one with the number `default_rng([c, i]).integers(173)`. For each click we add 10^(height / 10) to the squared level over 5 values, the first one round((time - time of the first value) / step - 2.5) values from the beginning. The times in the library count from the beginning of the minute. Then peaks and chain are searched again, with the random numbers started anew from the same seed. The whale is found if there is a chain and at least half of the clicks of this chain lie within 5 ms of a laid one.

The **loudness** of a whale is the median height of its clicks, for a heard one plus the background of its minute, rounded to tenths of a dB. For each encounter that counts we take the median loudness of the whale minutes in the 180 minutes before the moment. Only laid whales that are not louder than that, and only in minutes without a chain of their own, are looked at. Over all encounters together: the share of them that is found, in the stretch and in the 180 minutes before the moment. In both, each laid whale counts with the weight of what is expected of its encounter (without the reduction), because it matters how we hear where whales are expected. The share is 0 if there are none. They are found equally often if the smaller of the two shares is at least 0.8 times the larger one, and above 0.

**The check of a yes to question 2.** The alarms of an encounter are those from 61 minutes before t to 60 minutes after t. For each encounter that counts for question 2: its alarms, at most 24, drawn with `default_rng(crc32("YYYY-MM-DD HH:MM"))` of the minute t by `permutation` of all of them in order of time, the first 24. The hosts are windows from t - 240 minutes to t - 60 minutes: those in whale minutes and those in other minutes, each kind permuted by the same generator, in this order, and cut to eight times the number of alarms. The mean is taken out of each alarm window. Alarm k modulo their number is added to host k, and the detector decides as above. An encounter with fewer than 10 hosts of either kind cannot be checked. That gives two shares of alarms that are found.

The chance that the encounter is noticed, for a share q: of all its alarms, n in number, we keep those with `default_rng(20261224).random((2000, n)) < q`, 2,000 times, and count how often a kept alarm is certain. We compare the sums of these chances over the encounters.
