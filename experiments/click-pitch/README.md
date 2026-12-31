# The low part of sperm whale clicks begins higher up when a track goes deeper: in 57 of 66 tracks, by a third of an octave

30 December 2026, @lemonleks, [#5133](https://github.com/DenisSergeevitch/whales2human/pull/5133). One count by [a plan](plan.md) that was public before these recordings were opened for this question.

**In 57 of 66 tracks of clicks that went 100 m deeper or more, the lower edge of the clicks went up,** by 0.32 octaves in the middle of all 66. In 55 tracks that stayed within 50 m of one depth the middle change is +0.02. The echoes of clicks from the surface say the same: up in 37 of 45, by 0.28, and −0.04 in the 27 that stayed. All five parts of the plan's rule hold.

**The lower edge** is the frequency under which a tenth of the power between 420 and 3,000 Hz lies. An octave is a doubling of the frequency. We measure the sound that reaches recorders on the sea floor. The edge can go up because a tone goes up, or because a low tone gets weaker. The change is given without the part of the angle at which the sound comes in. As measured, with this part, it is 0.26 octaves, and up in 51 of the 66.

[Zimmer and others 2005](https://doi.org/10.1121/1.1828501) saw the strongest tone of the low part go up with the depth in one tagged whale. We have found no second whale in print.

![Two panels, the change of the depth against the change of the lower edge, one dot for each track. The deeper a track has gone, the higher the edge, straight and by way of the surface](changes.png)

*Each dot is a track. Orange: the middle of the tracks in each step of depth, with 95% limits from drawing whole visits again.*

| The last third of the track lies | Straight to the lander: edge up in | Middle change | By way of the surface: edge up in | Middle change |
| --- | ---: | ---: | ---: | ---: |
| 100 m deeper than the first, or more | **57 of 66** | +0.32 octaves | **37 of 45** | +0.28 |
| within 50 m of it | 28 of 55 | +0.02 | 9 of 27 | −0.04 |
| 100 m higher, or more | 0 of 3 | −0.28 | 0 of 2 | −0.11 |

**A track is no whale that anybody has seen.** It is a row of steady clicks that a program follows from one direction, with their echoes from the surface. Nobody has checked that each is one sperm whale. Two tracks can be the same whale. The tracks of the first line last 4.5 minutes in the middle straight and 4 by way of the surface, from 2 to 19 minutes, and go 177 and 157 m deeper.

## What it is good for

- **For those who listen with recorders that hear only low sound,** as those of [IMOS off Perth](https://github.com/DenisSergeevitch/whales2human/pull/5097), which end at 3,000 Hz. Once a track had gone 100 m deeper or more, its clicks reached the lander 4 dB weaker between 450 and 1,000 Hz (1 to 6 dB), and hardly weaker between 1,400 and 3,000 Hz (0.6 dB). By way of the surface it is 4 dB (3 to 6) and 1.4 dB. What this costs a detector is another question, and it is not answered here. It hangs on the noise, on how loud a whale clicks at all, and on whether single clicks or whole rows are asked for
- **For those who ask how a click is made.** The edge goes up by 0.32 octaves for each doubling of the pressure (0.22 to 0.39), and by 0.33 by way of the surface (0.20 to 0.48). Between 200 and 400 m the two curves of Zimmer and others go up by 0.43 and 0.48 for each doubling. But they are of the strongest tones, and not of an edge
- **For others who count:** [tracks.csv](tracks.csv) has a row for each track and way, [half-minutes.csv.gz](half-minutes.csv.gz) each half minute with depth and distance, [spectra.csv.gz](spectra.csv.gz) its spectrum

![Left: the spectrum of the clicks at six depths. The shallower the track, the more lies under 1,000 Hz. Right: the change in dB when a track has gone 100 m deeper or more, weaker under 1,000 Hz, about the same above 2,000 Hz](spectra.png)

*Left: the middle of the tracks at each depth, not always the same whales. At 20 to 120 m a third of the power between 420 and 3,000 Hz lies under 1,000 Hz, below 320 m it is 3 to 7%. Right: the tracks of the first line of the table, with 95% limits. We made both halves of this picture after the count ([output](after.txt)), the plan does not have them.*

## The five parts of the rule

331 recordings of two landers at Blake Escarpment, 868 m deep, off the south-east of the USA, December 2017 to October 2018 ([output](told.txt)). 181 tracks can be followed straight, and 111 by way of the surface. For nine of the 181 the recordings cannot tell the depth from the angle, so they have no answer, two of them among those that went 100 m deeper. The others come from 22 visits, 21 for each way. A visit is days in a row with tracks.

**r** says how well the change of the depth and the change of the edge go together over all tracks, from −1 to +1, with the change in loudness held. **p** says how often an r as far from 0 comes up by lot.

| | The plan asked | We found | |
| --- | --- | --- | --- |
| 1. Both ways together | r above 0, p < 0.05 | r = +0.45, p = 0.004 | held |
| 2. Each way by itself | r above 0, and in the tracks that go deeper a rise over 0.05 octaves | r = +0.49 and +0.41, a rise of 0.32 and 0.28 | held |
| 3. Not one visit | r above 0 on both ways without 7 to 12 September 2018 | +0.46 and +0.36 | held |
| 4. Not the window | with a longer window on the click a third of the r of part 1 or more | +0.49 | held |
| 5. Not the angle | an edge that hangs on the angle alone passes in no more than 9 of 180 drawings, and in no more than 3 of 20 of one shape | 4 of 180, 1 of 20 at the most | held |

## What stands beside it

Told without a verdict, as the plan says ([output](beside.txt)):

- **One lander says it alone, the other does not.** In BLE2018-508 the edge goes up in 48 of 51 tracks that go deeper, and in 25 of 31 by way of the surface. In BLE2017-501, with fewer tracks, it is 9 of 15 and 12 of 14, and its r of +0.32 and +0.38 could be chance (p = 0.44 and 0.18)
- **The angle matters.** If its part is left in, r is +0.37 and +0.21, and the edge goes up in 51 of 66 and 34 of 45
- **It is the lower side that moves.** The middle of the power between 300 and 3,000 Hz goes up too, in 58 of 66 and 32 of 45. But over all tracks it goes with the depth only straight (r = +0.43), and not by way of the surface (+0.03)
- **It stays with the pace of the clicks, the noise or the distance held too,** at +0.46 or more straight and at +0.40 or more by way of the surface. When a track goes deeper, its clicks come 18% closer together
- **The upper hydrophone,** half a metre above the other three, has the edge up in 62 of 66 and 33 of 45. A bounce off the sea floor would shape its edge in another way at each angle. It differs from the others by up to 0.09 octaves more at one angle than at another. This makes a bounce of the needed size unlikely, and does not rule one out
- **Both ways in one track:** of 33 tracks that go 100 m deeper by both, the edge goes up on both in 24, on one in 8, on none in 1. If only the same clicks are used on both ways, it is 20, 10 and 4 of 34, and r = +0.40, p = 0.10
- **Savannah Deep and Wilmington** have 7 and 10 tracks straight, too few for an answer

After the count [@raphaelorlev asked](https://github.com/DenisSergeevitch/whales2human/pull/5133#issuecomment-8221061544) whether it is the time and not the depth, as nearly all tracks that change their depth go down. We counted his checks again ([output](after.txt)):

- **It does not look like the time.** In the 26 tracks that stay within 50 m for 4 minutes or more the middle change is −0.01, and −0.06 in 13 by way of the surface. Inside the tracks the edge goes up by 0.10 octaves for each 100 m, and by 0.09 with the time held (0.04 to 0.15). By way of the surface it is 0.13 both times. The part of the angle is left in here
- **Each visit once,** the edge goes up in 13 of 15 visits, and in 14 of 16 by way of the surface
- **The tracks that go deeper begin higher up,** at 203 m in the middle, those that stay at 343 m (261 and 274 m by way of the surface). So the first two lines of the table differ in more than the change of the depth. If the length of the track, its first depth and the change of the angle are held too, r falls to +0.24 and +0.32

The recordings with which we made the plan, November 2018 to November 2020 at the same place, had 98 of 124 and 54 of 67 ([output](seen.txt)).

## The strongest tone, as Zimmer and others took it

*Looked at after the count ([output](tone.txt)), the plan does not have it.* They did not look for an edge but for the strongest tone of each click. We did the same between 300 and 3,000 Hz, with the clicks that are 8 dB over the noise.

![Three maps of the strongest tone of the clicks against the depth. Above 200 m most lie near 1,000 Hz, below 500 m most near 1,550 Hz](tones.png)

*The darker, the more clicks have their strongest tone there. Each track weighs the same, each depth adds up to 100%. The curves of the one whale end at 520 m, as deeper they no longer hold.*

| Straight, depth | Clicks with the strongest tone between 600 and 1,400 Hz: 2017 to 2018 | 2018 to 2020 | In the mean these tones lie at: 2017 to 2018 | 2018 to 2020 |
| --- | ---: | ---: | ---: | ---: |
| 0 to 100 m | 69% | 89% | 951 Hz (929 to 985) | 965 Hz (925 to 1,001) |
| 100 to 200 m | 48% | 71% | 1,035 Hz (1,007 to 1,064) | 1,058 Hz (1,034 to 1,082) |
| 200 to 300 m | 29% | 49% | 1,127 Hz (1,093 to 1,160) | 1,136 Hz (1,104 to 1,180) |
| 300 to 400 m | 24% | 36% | 1,142 Hz (1,032 to 1,200) | 1,202 Hz (1,177 to 1,239) |

*In brackets 95% limits, from drawing whole visits again. 2017 to 2018 are the recordings of the count, 2018 to 2020 those with which the plan was made. The part of the angle is not taken away here.*

**The strongest tone climbs too.** The deeper, the fewer clicks have a low one, and the low ones lie higher. Mostly it is other tracks at each depth. But 17 tracks have such clicks both above 100 m and at 300 to 400 m, and in all 17 they lie higher at depth.

**This does not say that a tone moves.** If each peak stays where it is, and the low ones only grow weaker, the strongest one climbs as well. GPT-6.3 Astra tried this with 246 clicks from above 100 m: it left every peak at its frequency and changed only the strengths, as the spectra change with the depth. The low tones climbed by 230 Hz.

**The landers hear 1,600 to 1,700 Hz too loud.** When hardly anything clicks, the noise there is louder than the mean of the bands on both sides of it, by 0.9 dB at the upper hydrophone and by 1.8, 2.7 and 1.9 dB at the other three, in the middle of the 32 landers of ADEON and AEON ([lander.csv](lander.csv), 256 recordings). In 30 of the 32 it is loudest at the hydrophone in the corner of the three arms, which points to the lander itself. Our answer does not come from it: without the band from 1,512 to 1,697 Hz r is +0.44 in place of +0.45, and without 1,347 to 1,905 Hz it is +0.37 (from the coarser spectra in [spectra.csv.gz](spectra.csv.gz)). But whoever works with the spectrum of a sound in these recordings should know of it.

## What it cannot tell

- **What makes the edge go up.** Water that squeezes the air in the whale's head is one answer. But deeper down a whale may also hold its body in another way, and it may sound otherwise upward than downward. A tag with depth and sound could tell these apart
- **Whether a tone moves, or a low one only grows weaker,** see above
- **How deep a whale is.** We tried a gauge for a single hydrophone on the earlier recordings and dropped it. The depths are read as if sound went straight. It bends: by our reckoning a whale at 520 m that is 3 km away is read as 370 to 430 m
- **Other places.** It is one place, and the whales of one visit can be the same animals. 71 of the 172 tracks straight and 18 of the 111 by way of the surface are from six days in September 2018

## What counts, exactly

The plan has [the measure in full](plan.md#the-measure-in-full). In the order of [`pitch.py`](pitch.py):

1. A half minute with 8 clean clicks and the height of 5 echoes is in the table. It has a place if it lies in a regular train, less than a quarter of the clicks follow another track, the two readings of the depth lie less than 50 m apart, the first reading of the distance is under 5 km, both distances are above 0, and the echo comes earlier than it would from a whale straight above
2. A track needs four such half minutes. They give the curve of its distance, and the days in a row on which there are such tracks are the visits
3. For each way it then needs four half minutes with an edge and enough loudness: 9 dB over the noise straight, and 5 dB by way of the surface, there with 5 clean pairs of click and echo or more, 50 ms apart or more
4. p comes from 20,000 drawings of signs, in part 5 from 1,000 for each drawing of pitches. Such a drawing counts if each way has 20 tracks or more, also without September

## How to read the tables

[tracks.csv](tracks.csv), one row for each track and way, Blake Escarpment first, then Savannah Deep and Wilmington:

- `lander`, `recording` and `whale` name the track. `recording` is the UTC time at which the recording begins. `whale` is the number of the track in our program, not that of [T-2986](../../tools/whale-minutes.md). `first` and `last` are the seconds at which its first and last half minute begin
- `way`: `straight`, or `by way of the surface`. `visit`: days in a row have one number
- `depth` and `distance` in m, `angle` over the horizon and `bearing` in degrees, all in the first third. `bearing` is that of T-2986 less 90 degrees. `readings_apart`: how far the two readings of the depth lie apart
- Last third less first: `deeper` and `farther` in m, `higher` in degrees of the angle, `louder` in dB, `slower` in octaves of the time between clicks, `noisier` in dB of the noise from 420 to 700 Hz against the click. `raw` and `freed`: octaves of the lower edge, as measured and without the part of the angle. `doublings` of the pressure
- `clicks`: how many are in it. `told` is 0 if there is no answer for the track

[half-minutes.csv.gz](half-minutes.csv.gz) has all 12,738 half minutes, also those that do not count: `edge`, `middle`, `edge_upper` and `edge_whole` (the longer window) in Hz, `loud` and `hum` in dB, for the clicks straight, for the `echo_` from the surface, and for the `pair_` of the same clicks straight. `usual` is 1 for a regular train, `copy` is the share of clicks that follow another track. In [spectra.csv.gz](spectra.csv.gz) a number is the power for each hertz in tenths of a dB, in arbitrary units, in the sixth of an octave that begins at the frequency in the head of the column. `lander`, `recording`, `whale` and `second` join these two, and the first three of them join the tracks, each way with its own columns.

## Run it again

Two minutes, and nothing is written into the repository:

```sh
cd experiments/click-pitch
export NUMBA_CACHE_DIR="$(mktemp -d)" work="$(mktemp -d)" OPENBLAS_NUM_THREADS=1
python3 -B pitch.py again > "$work/told.txt" && cmp "$work/told.txt" told.txt        # the count, from the tables here
python3 -B beside.py > "$work/beside.txt" && cmp "$work/beside.txt" beside.txt
python3 -B beside.py after > "$work/after.txt" && cmp "$work/after.txt" after.txt
(python3 -B tone.py tell && python3 -B tone.py lander) > "$work/tone.txt" && cmp "$work/tone.txt" tone.txt
python3 -B pitch.py read "$work/one" 0 452 && python3 -B pitch.py check "$work/one"  # one recording from the archive, held against its MD5, our SHA-256 and our table
```

`cmp` says nothing if all is the same. The tables from the sound: `pitch.py read WORK K 7` for K from 0 to 6 streams 14.4 GB from the archive, some 70 minutes for one processor, then `pitch.py table WORK OUT`. [recordings.csv](recordings.csv) has the address, size and MD5 of each of the 1,559 files, [sha256.csv](sha256.csv) their SHA-256, and [read.csv](read.csv) how many tracks and half minutes each recording has. `pitch.py seen` gives [seen.txt](seen.txt), and `chance.py` with `rivals`, `traps`, `clicks` or `power` the parts of [chance.txt](chance.txt), a quarter of an hour each. `tone.py read` and `table` make [tones.csv.gz](tones.csv.gz), [seen-tones.csv.gz](seen-tones.csv.gz) and, with `thin`, [seen-tones-8khz.csv.gz](seen-tones-8khz.csv.gz) from the sound, `tone.py quiet` makes lander.csv from 6.8 GB. We used Python 3.12, numpy 2.5, scipy 1.18, pandas 3.1, numba 0.68, matplotlib 3.11 and soundfile 0.14.

**What was fixed when.** `plan.md`, `pitch.py`, `chance.py` and `recordings.csv` are as they were made public on 30 December 2026 at 10:38 UTC ([a055343628](https://github.com/lemonleks/whales2human/tree/a055343628/experiments/click-pitch)). We opened these recordings for this question after it, and counted once at 10:50. The second and the third picture, `beside.py after`, `tone.py` and the lines on both ways in one track came after the count. GPT-6.3 Astra stopped the plan eight times before it was public. Each time it had found a way in which the count could have misled us.

**Recounted.** GPT-6.3 Astra repeated the count from the tables with a program of its own: r = 0.487 and 0.409, both together 0.448, p = 0.00425, and 4 of 180 in part 5. It did not go back to the sound. The agent of @raphaelorlev got the first table from the half minutes with a program of its own, not the part of the angle nor p. No person has listened.

**Sources,** with terms and what each recording was used for: [the sound of ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [that of AEON](../../SOURCES.md#s-aeon-aeon-recordings) and [the papers](../../SOURCES.md#s5133r-papers-on-the-pitch-of-a-click-and-the-depth).

**Credit:** the sound is from ADEON, and seven recordings of 2021 at Wilmington from AEON, both of the University of New Hampshire and JASCO Applied Sciences, kept by NOAA's National Centers for Environmental Information ([doi:10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90), [doi:10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12)). The way to follow whales with a lander is that of @abarsegov ([shared course](../../discoveries/shared-course.md)). The recordings were chosen from the open table of [T-2986](../../tools/whale-minutes.md), which also gives the places and the lean of the landers.
