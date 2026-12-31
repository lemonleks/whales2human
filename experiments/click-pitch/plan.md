# Plan: when a sperm whale goes deeper, does the low part of its click go up in pitch?

30 December 2026, @lemonleks. Public before the sound of these recordings was opened for this question.

**Why.** Below 3,000 Hz a click of a sperm whale has a part of its own, which goes out to all sides. [Zimmer and others 2005](https://doi.org/10.1121/1.1828501) measured it on one tagged whale: the deeper the whale, the higher the strongest tone of this part, down to about 520 m. They think of air in the head that the water squeezes. Higher up in the click, between 10 and 15 kHz, [Thode and others 2002](https://doi.org/10.1121/1.1482077) saw a rise with depth in three whales. For the low part we have found no second whale in print. If it is so in others too, it tells something about how a click is made, and about what a recorder that hears only low sounds can hear of a whale near the surface and of one far down.

Four hydrophones on the sea floor follow a whale without a tag. They give the direction of each click, and the echo from the surface gives the depth. So a whale can be compared with itself some minutes later.

## What we saw in recordings that we had opened

493 recordings of two landers at Blake Escarpment, November 2018 to November 2020 ([list](seen-recordings.csv), [each half minute](seen-half-minutes.csv.gz), [output](seen.txt) of `python3 pitch.py seen`). For each track the last third of its half minutes is held against the first:

| The whale is at the end | Straight to the lander: pitch up in | Middle change | By way of the surface: pitch up in | Middle change |
| --- | ---: | ---: | ---: | ---: |
| 100 m deeper or more | 98 of 124 tracks in 23 visits | +0.32 octaves | 54 of 67 in 16 | +0.32 |
| at the same depth, within 50 m | 93 of 191 in 28 | −0.01 | 59 of 121 in 22 | −0.01 |
| 100 m higher or more | 1 of 14 in 7 | −0.19 | 3 of 8 in 4 | −0.12 |

Over all tracks the two changes go together with r = +0.50 straight and +0.43 by way of the surface. Brought down to 8,000 samples a second, as the new recordings of Blake Escarpment have, it is +0.55 and +0.54 ([each half minute](seen-half-minutes-8khz.csv.gz)). A visit is days in a row with whales. All choices below were made with these recordings, also that of the measure.

## The question

**In recordings of an earlier year and of other instruments, which we have not opened for this: does the pitch of the low part, as the lander hears it, go up when a whale goes deeper, within one track?**

## Which recordings

[`recordings.csv`](recordings.csv) has all of them, with address, size and MD5: 452 recordings in 1,559 files, 14.4 GB. They are those in which the [open table](../../tools/whale-minutes.md) of T-2986 gives a whale a depth in three minutes or more, nearer than 5 km and at 12 dB or more, on days that it does not mark as those of other animals.

| Place | Landers | Recordings | Use |
| --- | --- | ---: | --- |
| Blake Escarpment, 868 m deep, December 2017 to October 2018 | BLE2017-501, BLE2018-508, at 8,000 samples a second | 331 | the count |
| Savannah Deep, 790 m, December 2017 to August 2020 | SAV2017-510, SAV2018-505, SAV2018-509, SAV2019-679 | 60 | told beside it |
| Wilmington, 460 m, January 2018 to August 2021 | WIL2017-511, WIL2018-379, WIL2018-504, WIL2019-532, WIL2020-371 | 61 | told beside it |

T-2986 and others have used this sound for the times, directions, depths and pulses of clicks. The pitch of the low part we have measured in none of it, and we know of nobody else who has.

## The measure, as [`pitch.py`](pitch.py) does it

- **Tracks:** found and followed by the program of @abarsegov ([`lander.py`](../adeon/lander.py)): steady clicks from one direction with their echoes from the surface. A track is mostly one whale, but nobody has checked that
- **Place:** each half minute the whale's depth and distance are read twice, from the height over the horizon of the clicks and from that of their echoes, each with the delay between the two. Only half minutes in which the two depths agree within 50 m count, nearer than 5 km. A delay is good to a fraction of a millisecond, an angle only to about a degree. So one smooth curve goes through both distances of all half minutes of a track, and the depth and both angles come from this curve and the delay
- **Pitch:** the median spectrum of 8 clicks or more of a half minute, less the spectrum of the sound just before them. The pitch is **the lower edge of the low part:** the frequency under which a tenth of the power between 420 and 3,000 Hz lies. It can go up because a tone goes up, or because the lower one of two tones grows weaker
- **By way of the surface:** the same for 5 echoes or more. The two ways share many tracks, but not all half minutes
- **Without what the angle does:** what a lander makes of a sound can hang on the angle at which it arrives, for one because it also comes back from the sea floor. So for each lander, and for each of the two ways by itself, the pitch inside a track may hang on the angle and on the depth, each by a smooth function. Both are found together from the changes inside the tracks, and what hangs on the angle is taken away. This does not take all of it away, because the angles have an error. Part 5 of the rule is for that
- **The change of a track:** it needs four half minutes or more. The middle of the last third less the middle of the first third, for the depth in metres and for the pitch in octaves
- **Visits:** days in a row on which whales count are one visit

## The rule

**The pitch goes up with the depth** if all five parts hold at Blake Escarpment, both landers together. If one of the first four does not, it is **open:**

1. **Both ways together:** the changes of depth and of pitch go together. The mean of the two rank correlations, straight and by way of the surface, over all tracks with an answer and with the change in loudness held, is above 0 with p < 0.05
2. **Each way by itself:** the correlation is above 0, and in the tracks that go 100 m deeper or more the middle change of the pitch is above 0.05 octaves
3. **Not one visit:** without 7 to 12 September 2018, which hold 540 of the 901 tracks of the open table, both correlations are still above 0
4. **Not the window:** the clicks are cut out by the time that the detector gives them. If that time moved with the depth, the pitch would seem to move too. With a longer window, which holds the whole click wherever the detector has set the time, the mean of the two correlations is still a third of that of part 1 or more
5. **Not the angle:** the program gives the whales of these very recordings pitches that hang on nothing but the angle, in [nine shapes](#the-measure-in-full), and puts an error of a degree on each angle. Of 20 drawings of each shape, the first three parts may hold in no more than 3 of any shape and in no more than 9 of all 180. Only drawings with 20 tracks or more for each way count. If 100 tries do not give 20 of them, this part does not hold

If the first four parts hold and the fifth does not, the answer is: **the pitch goes up when whales go deeper, but the angle alone could do it.**

Each correlation needs 20 tracks or more that have an answer, also in part 3, or it is open. A visit weighs as the root of its tracks.

**p** comes from 20,000 drawings. In each, some visits by lot get the other sign: the changes of pitch in their tracks that the angle alone does not explain are turned round. Then the angle is taken away anew. So p counts that the part of the angle is only estimated, and that whales of one visit can be alike. It says how often the correlation is as far from 0 or farther, in either direction. With so few visits p cannot be very small. A limit of 0.01, or one of 0.05 for each way by itself, would have made a yes unlikely even if all is as in the opened recordings.

**The whales are not all at one distance,** where depth and angle would be the same thing: in the open table half of the tracks to be counted lie 2.5 to 3.6 km from the lander, and nine in ten 1.2 to 4.2 km.

We count once: `python3 pitch.py tell OUT`. The program stops if a recording is missing or a half minute is there twice.

**Would it hold if there were nothing?** [`chance.py`](chance.py) gives the opened recordings other pitches, and makes whales and clicks up ([what it printed](chance.txt)):

- **Nothing but the angle,** nine shapes, an error of a degree: in the places of the opened recordings the first three parts hold in 1 of 180 drawings at 16,000 samples a second and in 2 of 180 at 8,000
- **Nothing but** the time in the recording, the loudness, the noise under 700 Hz, the distance, or a pitch of its own for each track: in 0 of 200
- **Clicks that never change,** read by the program itself, while the detector sets the time by 0.6 ms earlier or later as a whale goes deeper, or while the noise grows weaker: the first four parts hold in 0 of 350
- **Made-up whales without a rise:** in 0 to 5 of 100, but for one case. If all whales were at one distance, a bounce off the sea floor of 0.4 octaves would pass the first three parts in 51 of 100, and part 5 would not see it. That is why the distances above matter
- **A true rise** of half an octave for each doubling of the pressure is found in 99 of 100, under such a bounce too

**Would it hold if it is as in the opened recordings?** Parts 1 to 4 hold in 78 of 100 draws of whole opened recordings, laid out by visits as in the open table, and in 0 of 100 if the pitches are dealt anew among the tracks. The fifth part needs the places of the new whales. In nine such draws we tried it too, and it held in all nine.

## Told beside it, without a verdict

By `pitch.py`: the three groups of the table above. The answer with the angle left in. The answer with the change in the pace of the clicks held too, in the noise under 700 Hz, in the distance. Each lander, Savannah Deep and Wilmington. When whales go deeper their clicks mostly come closer together, in the opened recordings by 19%.

By [`beside.py`](beside.py): what drops out at each step, how many octaves for each doubling of the pressure, the middle of the low part in place of its lower edge, the same clicks both ways, the upper hydrophone and how it differs from the lower ones at each angle, the longer window, the answer without the rules for regular trains and copies, and without each visit in turn.

For others there will be a row for each track and way: where and when it is in the sound, depth, distance, angle and direction, how far apart the two readings of the depth lie, how many clicks, the noise, and the change of the pitch with the angle left in and without it.

## What it cannot tell

- **What makes the pitch go up.** Pressure is one answer. But when a whale goes deeper, it may also hold its body in another way, click at another pace or louder. We hear only what reaches the lander after some hundred metres to 5 km of water. A tag with depth and sound on the same whale could tell these apart
- **That the angle has no part in it.** When a whale goes deeper, its straight clicks come in lower over the horizon, and their echoes from the surface come in higher. A trough between the two angles can raise the pitch on both ways. We take the angle away only as well as we know it. And the whale itself may sound otherwise upward than downward
- **How deep a whale is, or whether it goes down.** We tried a gauge for a single hydrophone on the opened recordings and dropped it. Saying "deeper" each time was right more often. The depths are read as if sound went straight. It bends: by our own reckoning with round temperatures a whale at 520 m that is 3 km away is read as 370 to 430 m
- Which whale it is. Two tracks of a day can be the same whale

## The measure in full

- **A regular train** has 60 clicks or more, a middle interval over 0.4 s, and more than 4 in 10 of its intervals within 12% of the running median of seven ([`neighbours.py`](../adeon/neighbours.py)). It is no copy of another track: in no minute do a quarter of its clicks or more follow or lead those of another track of the recording at one steady delay, up to 2.6 s and within 8 ms
- **A clean click** has no other sound that all four hydrophones hear from 45 ms before to 15 ms after it. Sounds within 1.5 ms of it are taken as the click itself. A half minute needs 8 of them, and 5 clicks with the height of their echo. Half minutes begin at 0, 30, 60 s and so on of the recording
- **An echo** is the sound nearest to the click's time and the delay, within 3 ms. The way by the surface uses only clicks that are clean and whose echo is clean too and comes 50 ms later or more
- **The window** is that of Zimmer and others 2005, from 2 ms before to 10 ms after the time of the detector. It opens in 2 ms and closes in 4. The longer one goes from 9 ms before to 15 ms after and opens and closes in 1 ms. The loudness is that of the first window for both
- **The spectrum** has steps of 15.6 Hz, is smoothed over 40 Hz, and is the median over the clicks, for each hydrophone by itself. The noise is the median spectrum of the same window 30 ms earlier. The difference may fall below 0 where there is only noise. So noise adds nothing on average. The edge is where the running sum of this difference first reaches a tenth of its total. If the total is not above 0 at one of the three lower hydrophones, the half minute has no pitch
- **Loudness** is the power between 1,000 and 1,900 Hz over that of the noise: 9 dB or more straight, 5 dB or more by way of the surface. Pitch and loudness are means of the three lower hydrophones, the pitch on a scale of octaves
- **The curve of the distance:** 1 / distance as a square function of the time. All paths are straight, at 1,500 m/s. Half minutes in which one of the two distances is not above 0, or the echo comes later than it could from a whale straight above, do not count
- **The smooth functions** of angle and depth are cubic splines with a knot every 5 degrees and every 100 m. Directions weaker than a fiftieth of the strongest are not used. A track has an answer only if no more than a twentieth of its change of angle lies outside of what the recordings can tell
- **The nine shapes of part 5,** as changes of the pitch in octaves over the angle x in degrees: 0.03 x, −0.03 x, a dip −0.5 exp(−((x − a) / 6)²) with a = 10, 20, 30 or 40, and what a bounce off the sea floor 0.75, 1.25 or 2 m below would do, 0.1 cos(2π · 1000 · 2h sin x / 1500) with h for these metres. Why 0.1: the upper hydrophone stands half a metre above the other three, so a bounce would shape its edge in another way at each angle. In the opened recordings the edge there against that at the others moves by 0.11 octaves at most from one step of five degrees to another (`beside.py`). This makes 0.1 octaves a trial of a likely size, and no upper bound for what other landers and other bounces can do. The angles then get errors drawn by lot from a normal distribution with 1 degree, the pitches with 0.25 octaves. Depth and distance are worked out anew. Here p comes from 1,000 drawings of the signs
- **Thirds** are rounded down: of four or five half minutes the first is held against the last

*GPT-6.3 Astra stopped six drafts of this plan. Among other things it found that an earlier way to take the angle away made a rise out of tracks whose pitch never changes, that an error in the angles can do the same, and that days in a row were counted as if each were a visit of its own.*
