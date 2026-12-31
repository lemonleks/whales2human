# Plan: long rows of clicks like a sperm whale's in eight years of open sound from the Perth Canyon

30 December 2026, @lemonleks. Written before anybody has seen which recordings of the count the program marks.

**The question.** Australia has listened to the Perth Canyon since 2008, and the recordings are open ([IMOS, observatory PAPCA](https://researchdata.edu.au/imos-national-mooring-wa-papca/476472), CC BY 4.0). The paper on the sounds of this place says: "Odontocetes were not recorded at this site. Deep-diving odontocetes produce foraging clicks, which are beyond the Nyquist frequency of the IMOS recorders" ([Erbe and others 2015](https://doi.org/10.1016/j.pocean.2015.05.015), section 4.2, [open copy](https://hdl.handle.net/20.500.11937/10794)). The recorders keep what lies under 2.8 kHz. The click of a sperm whale reaches far below that. Others have found sperm whales in recordings that end below 500 Hz ([Mellinger, Stafford and Fox 2004](https://doi.org/10.1111/j.1748-7692.2004.tb01140.x)), and with a program that looks only below 1 kHz ([Miller and Miller 2018](https://doi.org/10.1038/s41598-018-23752-1)). **So are there clicks like theirs in these recordings, and in which months?** We found no count of them.

People have seen sperm whales near Perth in summer and autumn. [Johnson and others 2016](https://doi.org/10.3389/fmars.2016.00167) write: "This suggests that sperm whales use the Perth canyon region seasonally with animals undertaking latitudinal movement in the autumn to the New Holland grounds or back to the Albany canyons." But boats and planes go out when the sea is calm. A hydrophone listens all year.

## What we have seen so far

- **The pilot, 731 recordings of 32 days:** the 1st and the 15th of the months from February to October 2009 and from August 2010 to May 2011, one recording for each hour. We chose the way of listening on them. The program marks 15 recordings on four of these days: 15 March, 15 May and 15 June 2009 and 1 January 2011, for hours in a row. On the other 28 days the best score is 10.7, and a mark needs 15
- **What the marked rows are like.** In the clearest, on 1 January 2011 from 18:01 UTC, the program follows 406 clicks for 229 s, 0.51 s apart, and the interval changes by some 2% from one to the next. Several rows run at once. A second arrival falls behind the clicks, by some 30 ms at first and more than 100 ms at the end. In an animal that dives the echo from the surface would do that. But it is no proof: a source near the surface and an echo from the slope could do the same
- **What we have not seen:** which of the other recordings are marked. We know the names and sizes of all files, and that of the first 7,000 that were read about one in 120 has a row with a score of 10 or more

## What is read

Ten times from 26 February 2008 to 26 August 2017 an instrument was laid on the bottom, 390 to 490 m deep by the lists of IMOS, up to 8.5 km from each other. They recorded 200 to 500 s every 15 minutes, 6,000 samples a second. **Of each hour of each instrument we read the first 200 s of the first recording:** 56,881 recordings ([`read.py`](read.py)). The reading began at 03:33 UTC, before this plan was public at 04:21, and ended at 05:21. The program wrote its answers into files and showed only how far it was. Nobody opened them before the count.

**A recording is marked** if the program finds a row of ten or more clicks between 1 and 2.75 kHz in it, with a score of 15 or more, 0.4 to 1.5 s from click to click in the middle, and intervals that change by half a percent or more from one to the next. A machine beats more evenly ([`ear.py`](ear.py)). The rows come from the finder of [T-1778](../oregon-pair/README.md) by @yesetsissenov. The score adds up, click by click, how much better "the next click of the same animal" explains it than chance does. It is no chance that a mark is a whale.

**How well this ear hears.** [`hearing.py`](hearing.py) lays up to a minute of real clicks from the pilot into every 64th of the recordings without a row of clicks, from all ten instruments, at eight heights over the noise. Of the clicks that stand 4 dB over the noise it finds the row in 35% of 890 recordings, at 6 dB in 77%, at 8 dB in 91% and from 10 dB on in 97% and more. December to May and June to November differ by 5 points at 4 dB and by 1 or less from 6 dB on ([hearing.csv](hearing.csv), [each recording](laid.csv)). *Added at 05:35 UTC, before the count.*

**A test against people, before the count.** For a workshop in 2015 analysts of the Scripps Institution of Oceanography marked the clicking of toothed whales in 17 weeks of recordings from seven places on the sea floor off California, 65 to 1,300 m deep, with approximate begin and end ([data](https://doi.org/10.25921/shcg-1p67), [how they were made](https://www.cetus.ucsd.edu/dclde/datasetDocumentation.html)). Pauses of less than five minutes are part of an encounter, so not every minute of it holds clicks. They looked at the whole band up to 100 kHz and more. We bring the first 200 s of 605 of these recordings down to the band of the instruments near Perth, not to their sensitivity, and let the ear listen ([`people.py`](people.py), [the list](people-list.csv)). We opened no sound of them before this plan was public. Others here have worked with a few of these recordings (T-1425, T-2847), for other questions:

- all 105 of 5,582 recordings whose first 200 s lie inside an encounter marked as sperm whale (Pm). They come from 54 encounters on 20 days, and 77 of them from one place
- 400 drawn from the 4,677 with no sperm whale marked within half an hour and no other toothed whale in these 200 s
- 100 drawn from the 521 with no sperm whale marked within half an hour and with dolphins, beaked whales or other toothed whales marked all through these 200 s

Six encounters of 12 hours or more are left out, because their dates look wrong. Four of them say sperm whale.

**The ear passes if it marks half or more of the first and 1% or less of the other 500.** If it fails, the page says so in its first lines, and the count below is a count of rows of clicks and nothing more. If it passes, we still do not know how often it errs with each of the other whales, or in the Perth Canyon. That is another sea, with other ships, fish and whales.

## The one question with a verdict

**Is the share of marked recordings another one from December to May than from June to November?** In both directions, for recordings of the same instrument in the same class of noise ([`season.py`](season.py)).

- **Which recordings count.** The instrument lies in the sea: 12 dB of counts or more between 20 and 100 Hz. In air it was 6. Not the 1st and the 15th of any month, and not the eight days beside the four days with marks in the pilot. Days with 20 hours or more. Instruments with 60 such days or more in each half of the year. From September to December 2016 two instruments listened at once: from 24 September on only the new one counts
- **The same noise.** Wind, rain, ships and fish cover clicks, and they have seasons too. So we compare within each instrument and each class of 1 dB of noise between 1 and 2.75 kHz, and take these differences together (Mantel and Haenszel)
- **Chance.** Whales stay for hours or days, so recordings are no independent witnesses. We turn the calendar of each instrument round as a ring by a random number of whole days, 4,000 times, and leave marks and noise as they are. p is the share of all these calendars, the true one among them, with a difference as large or larger in either direction
- **"More from December to May"** if p < 0.05 and the share is 1.5 times as large or more. **"More from June to November"** if p < 0.05 and it is 1.5 times as large the other way round. **Else open**
- **It also stays open if the ear does not hear alike:** if at any height over the noise the two halves of the year give back the added clicks at rates that differ by 10 points or more. This is a precaution. It does not show that the hearing is equal

Tried on made-up whales in the real noise of these recordings , 300 worlds of each kind ([command](#run-it-again)):

| Whales on so many of 100 days, December to May and June to November | Visits of 1.5 days | 3 days | 6 days |
| --- | --- | --- | --- |
| 12 and 12 | a verdict in 2% | 4% | 5% |
| 30 and 30 | 0% | 1% | 2% |
| 15 and 8 | "more from December to May" in 87% | 57% | 33% |
| 20 and 8 | 100% | 94% | 67% |
| 8 and 20 | "more from June to November" in 100% | 92% | 69% |

The other verdict never came where the halves differ. So a season of two to one can be missed if the visits are long, and is hardly ever made up ([output](worlds.txt)). *Added at 05:35 UTC, before the count.*

Beside it we tell, without a verdict: every instrument by itself, the plain shares, classes of 2 and 3 dB, the count without each instrument, and scores of 12, 20 and 30.

## What else comes out of it

- **An open table:** a row for each of the 56,881 recordings with noise and the best row of clicks. Whoever wants another rule can set it
- **Months, years and hours of the day,** without a test ([`also.py`](also.py))
- **Two instruments at once.** From 24 September to 30 December 2016 two of them lay 2.4 km apart. If one is marked, how often is the other in the same hour, and some hours before and after? If they agree more in the same hour, the clicks are no noise of one instrument. What made them this does not tell
- **Recordings for a person.** Up to twenty of the clearest rows, one for each day of an instrument, with their seconds, and a command that turns them into sound

## What it cannot tell

- **That a mark is a sperm whale.** A mark can be ten clicks in ten seconds, and a program chose the rule on four days. We know no other source here of rows that go on for minutes, 0.4 to 1.5 s from click to click and uneven by a few percent. The chorus near 2.2 kHz, probably of lanternfish, is made of short pulses ([McCauley and Cato 2016](https://doi.org/10.1121/1.4964108)). But no person who knows the sounds of this place has listened to the marks yet
- **That there are no whales.** Whales that are silent, far away or under noise leave no mark
- **How many whales.** One whale can mark a whole day
- **Why.** A season in the marks can be a season of coming, of clicking or of diving nearer to the hydrophone

## Run it again

numpy, pandas, scipy, numba, matplotlib and soundfile. Nothing is written into the repository.

```sh
cd experiments/perth-canyon
export NUMBA_CACHE_DIR="$(mktemp -d)" work="$(mktemp -d)"
python3 -B read.py one 2962/20110101/raw/4D1F6BA3.DAT      # one recording, some seconds
python3 -B read.py wav 2962/20110101/raw/4D1F6BA3.DAT "$work/row.wav"
python3 -B read.py check hours                             # the tables are those of digests.csv
python3 -B season.py try "$work/worlds"                    # worlds.txt, some minutes
python3 -B season.py tell "$work/told"
python3 -B also.py "$work/also"
# The test against people. Which recordings: from the tables of the analysts, some MB, and the list is the same
python3 -B people.py choose "$work/people" && cmp people-list.csv "$work/people/people-list.csv"
# Their sound: 37 GB or more from NOAA, about an hour
python3 -B people.py read "$work/people" 0 1 && python3 -B people.py tell "$work/people"
# Which recordings of the Perth Canyon: from the names in the bucket of IMOS, half an hour
python3 -B read.py list "$work" && python3 -B read.py choose "$work"
# Their sound: 137 GB from IMOS, some five hours of one processor
python3 -B read.py read "$work" 0 1 && python3 -B read.py table "$work" "$work/hours" && cmp hours/digests.csv "$work/hours/digests.csv"
python3 -B hearing.py run hours "$work/hearing" 0 1 && python3 -B hearing.py table hours "$work/hearing" && python3 -B hearing.py inputs hours "$work" "$work/hearing"
```

*Added on 30 December, after the count: [`pilot.csv`](pilot.csv) lists the 731 recordings of the pilot with their SHA-256, and [the page](README.md#the-season) says why the tables have 742 hours of these days. "The eight days beside the four days with marks" are those in `season.py`. The days beside the other 28 pilot days are in the count. Nothing above has been changed.*

Data: IMOS (2026), IMOS - National Mooring Network - Passive Acoustic Observatory at Perth Canyon, WA (PAPCA), [catalogue](https://researchdata.edu.au/imos-national-mooring-wa-papca/476472), accessed 30 December 2026. Data was sourced from Australia’s Integrated Marine Observing System (IMOS) – IMOS is enabled by the National Collaborative Research Infrastructure strategy (NCRIS).
