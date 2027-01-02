# Plan: is a voice like that of the 52-hertz whale still heard off Oregon?

2 January 2027, @lemonleks, asked for by him. Public before any sound of the station below was opened. Nothing here is a result.

## The question

From 1989 to 2004 Navy hydrophones in the North Pacific heard calls of 50 to 52 Hz from one source, unlike any other call they knew ([Watkins and others 2004](https://doi.org/10.1016/j.dsr.2004.08.006)). Other hydrophones in the Gulf of Alaska heard such calls from 1999 to 2001, and there they were measured ([Stafford and others 2007](https://doi.org/10.1121/1.2799905), sections III.D and IV.D). Who calls is not known. Both Stafford and [Jefferson and others 2021](https://cascadiaresearch.org/files/Jefferson_etal2021_AOMB.pdf) ask whether it is a hybrid of a blue and a fin whale.

We found no published detection with a date and a place since then, but for one page that we have not read (see "After it"). **Does a hydrophone on the sea floor off Oregon hear calls of this form and rhythm in the season of 2025 to 2026?**

It is a pattern that we look for, not the whale. A find would not show that it is the same animal, and no find would not show that it is silent or dead.

## The voice, as measured

| | Mean and standard deviation, 30 series |
| --- | --- |
| A call | falls from 50.6 ± 0.34 to 49.40 ± 0.40 Hz in 6.14 ± 0.91 s |
| Silence to the next call | 8.93 ± 1.47 s |
| A sequence | 11.8 ± 2.7 calls, then a longer silence |
| A series | 8 ± 4 sequences |
| Season | August to February in the tracks of the Navy, most calls in December and January |

The pitch fell from about 52 to 50 Hz in the 15 years to 2004. We do not say where it should be now. The ear takes any pitch from 44 to 58 Hz and tells which.

## The ear

[`ear.py`](ear.py), all numbers in its first lines. A find needs all of this:

1. **Eight places of a call in a row are loud.** The calls fall by 1.2 Hz in 6.14 s, one every 13.5 to 17 s. The middle one of the eight places is 9.5 dB or more over the noise beside it, less what the eight silences between them have
2. **What sounds there is measured call by call.** At least six calls are 4.5 to 10 s long, and so is the middle one. It falls by 0.3 to 1.8 Hz from its first to its last third, 4.5 to 14 s of silence follow, and its pitch is that of the place within 0.75 Hz
3. **The call stands alone.** Where a longer call with the same fall would be, 7 s before and 7 s after, it is at least 4 dB quieter. So a piece of a blue whale's call rarely passes

Finds less than half an hour apart are one **bout**, also over midnight, and its strongest find gives its day, its pitch and its picture. In each band of 2 Hz only the strongest place within 150 s is measured, so a louder sound that crosses the same pitch hides the voice.

It was made with sound from H2O, a hydrophone between Hawaii and California, and nothing there is counted: 10 to 12 July, 20 September and 10 October 2002, 8, 12 to 18 and 20 to 24 January 2003. We suspect ships with lines near 46 and 53 Hz on some of these days, and blue whales near 50 Hz on two. By a mistake of ours, mended since, the programs also read the first five minutes of 13 July 2002 and of 9, 19 and 25 January 2003.

**What it finds** if something is laid into three of these days, 60 times each ([calibration.txt](calibration.txt)). The level is that of a call over the noise in 1 Hz:

| Laid in | 9 dB | 12 dB | 15 dB | 20 dB | 25 dB |
| --- | --- | --- | --- | --- | --- |
| Sequences made by the numbers above | 40 | 58 | 59 | 59 | 59 |
| [NOAA PMEL's recording](https://www.pmel.noaa.gov/acoustics/whales/sounds/sounds_52blue.html) of this voice, nine calls | 6 | 39 | 57 | 58 | 57 |

Twelve kinds of sounds that are no such whale, among them one, two and three blue whales, level and rising calls in the same rhythm, and lines: eleven are found 0 times in 60, a line that swells every 15 s once. The days themselves have no find.

**The whole way was gone three times with a known truth** ([rehearsal.txt](rehearsal.txt), [`rehearse.py`](rehearse.py)):

1. Five series of a made whale, 9 to 18 dB, and seven hours of such other sounds in twelve days of H2O. Six bouts: the five series, and an hour of three very loud blue whales in turn. Two blind readers confirmed the five and refused the sixth
2. The same days without the whale: one bout, refused. The answer was "not heard"
3. Four empty places called bouts of 9.6 to 10.5 dB: all refused

Each time both readers saw 20 of 20 known sequences, in the third as weak as that, and took none of 20 other pictures for one.

## The sound

Station AXBA1 of the Ocean Observatories Initiative, channel HDH, 200 samples a second, 45.82 N 129.74 W, at 2,607 m at the foot of Axial Seamount, far off the coast of Oregon ([network OO at EarthScope](https://doi.org/10.7914/SN/OO)). Of the network's four such stations two stand on this seamount and two near the coast, and this one is the deeper of the two. We asked the archive how large two hours of 10 January are in six years. We have looked at no sound of it.

**Each day from 1 August 2025 to 28 February 2026, 212 days.** The months are those of the Navy's tracks, the year is the last whole season.

## The steps

1. **This plan and the programs are public**
2. **The ear at this station.** The first ten days with 20 hours of sound out of twenty that were drawn by lot from the season before, so that the noise is that of winter: `python3 ear.py calibrate OO AXBA1 HDH 52 10 calibration-axba1.txt $(python3 ear.py lot 2024-08-01 2025-02-28 20 52)`. These days are never counted
3. **The season, once.** `python3 ear.py listen OO AXBA1 HDH 2025-08-01 2026-02-28 OUT`, then `python3 ear.py table OUT season 2025-08-01 2026-02-28`. It shows no count while it runs. If a mistake in the program must be mended, we say so and no rule changes. **The table of all days and finds is public before anybody sees a picture**
4. **The pictures.** `python3 look.py make season 52 PICTURES KEY.csv` takes the strongest find of each bout, 20 made sequences that the ear finds, each within 2 dB of a bout, and 20 pictures that are no such whale: 15 other sounds laid in, and five pieces of the season played backwards. All are laid into hours in which the ear wrote down nothing. The order is by lot, and the hash of the key is public before anybody answers and is checked afterwards. Two readers of different makers, Claude Fable 5.2 and GPT-6.3 Astra, get the pictures and the question that `python3 look.py question` prints, and nothing else, a fresh reader for every 60 pictures. All bouts are shown
5. **The answer is the row of the next table that `look.py tell` prints**

**We stop after step 2 and say so** (the program prints GO or STOP)

- if fewer than ten of the twenty days have 20 hours of sound
- if there is no level up to 20 dB at which 54 of 60 made sequences and 40 of 60 copies of PMEL's recording are found. The lowest such level is the level of the answer
- if one of the twelve other sounds is taken for the whale more than 20 times in 60
- if the ten days have more than five bouts of their own. Then we look at what they are and write a new plan

## What counts as an answer

The first row that holds:

| What comes | What we say |
| --- | --- |
| There are bouts, and the readers together confirm fewer than 18 of the 20 made sequences, or more than 2 of the 20 other pictures. Or there is too little quiet sound for these pictures | Not decided |
| Three confirmed bouts or more with their pitches within 1 Hz, on at least two days, the first and the last at least 12 hours apart | **A pattern of this form was heard.** At which pitch, when, how long |
| One or more confirmed, but not so | Not decided. They are listed |
| None confirmed, and at least 3,500 hours in which a sequence could begin, 400 of them in December and 400 in January | **Not heard:** no bout passed both stages in so many hours. The ear finds so many of 60 made sequences and so many of 60 copies of the recording at the level of step 2 |
| None confirmed, and less sound | Not decided |

We also print what does not decide: places between 8.5 and 9.5 dB, and the count for calls that rise by 1.2 Hz instead of falling.

**What we expect:** the fourth row. One hydrophone hears a small part of an ocean, and the tracks of the Navy were up to 11,000 km long in a season.

## After it

If a pattern was heard: the other seasons since 2014, here and at the station on top of the same seamount, with a plan of its own. Two stations that hear calls at once do not make two whales.

On 29 December 2026 somebody else published [a page on short tones near 52 Hz off Monterey](https://github.com/pranava0x0/sciencesleuth/pull/59). We know its title only. The adviser below, who found it, saw what a search engine shows of it and was asked to tell us nothing. We read it when this plan is public, credit it, and change nothing here because of it.

## What it cannot say

- That the whale of 1989 to 2004 lives, or not. That there are two of them
- Who calls. A perfect mimic of this pattern, whoever makes it, would be confirmed
- How far away a caller would be heard. We have no estimate of the range of this station
- What calls in another rhythm, in rows of fewer than eight calls, or weaker than the level of step 2

## Changes after it was public

- 2 January 2027, 16:08 UTC, step 3: the program stopped after four days, at a day whose records give the rate as 200.00003 and as 199.99998 samples a second. It rounds the rate to a whole number now, and all days run with this program from the beginning. No rule changed, and nobody had seen anything of the four days
- 2 January 2027, 16:20 UTC, step 3: the middle of eight is worked out by a faster way. Two of the ten days of step 2 give the same file to the byte. The run went on after its 13th day, and nobody had seen anything of them

GPT-6.3 Astra was asked to break this plan and did so three times. From it come the measured numbers of the voice, the check call by call, the sounds that could be taken for the whale, the ten days of winter, the known pictures, and the bounds of every read.
