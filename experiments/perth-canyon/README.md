# Rows of clicks in the open sound of the Perth Canyon, 2008 to 2017: 758 recordings that nobody has checked

30 December 2026, @lemonleks, [#5097](https://github.com/DenisSergeevitch/whales2human/pull/5097). A table, and one count by [a plan](plan.md) that was public before.

**A program marks 758 of 56,315 recordings, on 269 of 2,289 days.** Each of the 56,315 is the first recording of an hour of an instrument. The rows look like the clicks of a hunting sperm whale, and the paper on the sounds of this place reports no toothed whales. One mark is a known fault of a recorder. Without it there are 757 marks on 268 days.

**These are recordings to check, not whales that we found.** No person has listened to them. And **our program failed the test against people:** off California it marked 78 of 105 recordings from encounters that analysts had marked as sperm whale, but also 12 of 500 with no such mark near by. At most five were allowed.

**Are there more marks from December to May than from June to November? That stays open.** People have seen sperm whales near Perth in summer and autumn. The planned test marks 1.44% of the recordings from December to May and 1.03% of those from June to November, p = 0.46.

![Share of the recordings with a marked row of clicks, in each month from March 2008 to August 2017](months.png)

*Per cent of the recordings of each month. Left of the line: December to May. White: fewer than 200 recordings. From 24 September 2016 on only the newer of two instruments is shown.*

## What it is good for

- **Whoever studies sperm whales off Western Australia** can begin with 758 recordings. We read one of about four in the archive, not all 227,224. [marks.csv](marks.csv) has them with the seconds and the address of the sound, the highest scores first. [`hours/`](hours) has every recording that was read, marked or not, with its noise
- **Whoever plans to listen there.** [Johnson and others 2016](https://doi.org/10.3389/fmars.2016.00167) heard sperm whales near Perth from a boat in 2001 and 2002, think that they use the canyon by season, and recommend a listening program for them with another sampling rate. If a person finds sperm whales in this list, the recordings of 2008 to 2017 can already be used for it
- **What it needs is a person** who knows the sounds of this place. [clearest.csv](clearest.csv) has the twenty highest scores, one for a day of an instrument at the most. [A command](#run-it-again) makes a sound file of each

**How to read the tables.** `begin` is the clock of the instrument in UTC. `start`, `end` and `interval` are seconds. `noise` is the middle loudness between 1 and 2.75 kHz in dB of recorder counts, 24 dB are about 16 counts. It is no sound pressure in micropascal, for that IMOS has a calibration file for each instrument. `over` is how far the clicks stand above the noise around them. The sound files have their lows taken out and their loudness changed.

## What the rows are like

![Left: 30 seconds with a row of clicks from 0.5 to 2.8 kHz. Right: a second signal behind many of the clicks, by 25 ms at first and by 135 ms four minutes later](row.png)

*Left: 15 March 2013, the highest score, clicks some 0.65 s apart. Right: a part of the 400 s of 1 January 2011, each line the mean of five neighbouring clicks. A second signal often follows, later and later. The echo from the surface would do that if an animal goes down. Other echoes could do it too, so it is no proof.*

- **A mark** needs a row of ten or more clicks between 1 and 2.75 kHz, 0.4 to 1.5 s from click to click in the middle, a score of 15 or more, and intervals that change by half a percent or more. We read the first 200 s of one recording for each hour. The middle one of the marked rows lasts 37 s, a third of them last a minute or more
- **They come in groups.** 203 with no pause of more than 24 hours at an instrument, 97 of them with a single mark. Seven of 71 months with 480 recordings or more have no mark at all
- **Two instruments, 2.4 km apart.** From 24 September to 30 December 2016 they mark 24 and 27 recordings, 14 of them in the same hour. After the count we laid the two recordings of each of these hours over each other ([two.csv](two.csv)). In 13 of the 14 the clicks fit 1.8 to 7.1 times better at one shift than at any other. In wrong pairs, from different hours or with one of them turned round in time, it is 1.4 times at the most. So in these hours both instruments heard some of the same clicks. They are not always those of the marked row, and it does not say what made them
- **The clocks of these two seem to drift apart.** The common clicks stand 78 s earlier in the file of 3445 on 22 October and 90 to 92 s earlier on 21 December. Sound needs 1.6 s at most from one to the other. We do not know how far each clock was from the true time
- **At least one mark is a fault of the recorder.** In 3444, 3 December 2016, 03:00, 99% of the samples of the marked seconds have one and the same value. Without it there are 757 marks on 268 days
- **Twelve of the 758 are probably something else.** We looked for this after the count ([each mark](later.csv), [`later.py`](later.py)). Under their clicks lies a low thump between 80 and 300 Hz, about as strong as the clicks or stronger. A sperm whale's clicks have little there. The calls of [minke whales in Massachusetts Bay](https://doi.org/10.3354/meps10426) have most of their sound there, and close by they look like rows of clicks to the same program. The twelve stay in our tables. The planned question stays open without them, too (p = 0.46)
- **A second check decides nothing, and we take its answer back.** It asks how many clicks of a row fall into one or two windows of 8 ms in the cycle of a steady beat. One window alone can give the whole share. The search ends at the first beat with 80%, so this is not the largest share there is. Five other marks reach 80%, with 11 to 26 clicks each ([click times, beats and SHA-256 of the five files](beats.csv)). We first called them clocks. But the same intervals in another order reach 80% in 53 to 98% of 1,000 trials: a short even row does it, too. What made the five is open
- **What else could make them?** We do not know of another sound here that goes on like this for minutes. But that is a reason and no test. The chorus near 2.2 kHz, probably of lanternfish, is made of [short pulses](https://doi.org/10.1121/1.4964108), and a program does not hear the difference as a person does

GPT-6.3 Astra drew 15 marks and 10 recordings without a mark by lot and looked at their pictures. It saw rows like clicks in all 15, one of them made of pairs, and no such row in the 10. It is no judge of species.

## What the paper on this place says

[Erbe and others 2015](https://doi.org/10.1016/j.pocean.2015.05.015) ([open copy](https://hdl.handle.net/20.500.11937/10794), section 4.2): "Odontocetes were not recorded at this site. Deep-diving odontocetes produce foraging clicks, which are beyond the Nyquist frequency of the IMOS recorders." It is about the whole sound of the place and about blue whales, it had a part of these recordings, and it does not say that anybody searched for sperm whales. Most toothed whales do click too high for these recorders. The click of a sperm whale is loudest far above 3 kHz too, but it reaches down to a few hundred hertz. [Mellinger, Stafford and Fox 2004](https://doi.org/10.1111/j.1748-7692.2004.tb01140.x) found them in recordings that end below 500 Hz and checked them by hand.

## The test against people

Analysts of the Scripps Institution of Oceanography marked encounters with toothed whales in 17 weeks of recordings off California, over the whole band. The begins and ends are approximate, and pauses of less than five minutes belong to an encounter. We brought 605 of these recordings down to the band of the instruments near Perth ([output](people-told.txt), [each recording](people.csv)):

| The 200 s that we read lie | Our program marks | Asked were | |
| --- | ---: | --- | --- |
| all inside an encounter with sperm whales | 78 of 105 | half or more | held |
| half an hour or more from any of them | **12 of 500** | at most 5 | **not held** |

Six encounters with suspect dates were left out before, four of them with sperm whales. Afterwards we looked at the twelve ([output](people-after.txt)). Four lie in or beside those suspect encounters. All twelve lie in weeks in which people marked sperm whales at other times. But that says little, because most weeks without a sperm whale come from two other places. At the two places with both kinds of weeks it is 1 of 55 against 0 of 39. Some of the twelve may be whales that the analysts did not mark. **We cannot tell, and the verdict stays.**

## The season

The planned test keeps 48,357 recordings of eight instruments: 391 of 27,147 are marked from December to May (1.44%) and 219 of 21,210 from June to November (1.03%). It compares recordings of the same instrument with the same noise, and turns the calendar round to see what chance does ([output](told.txt)). The first half has 0.26 points more, 1.24 times as much, p = 0.46. A verdict needed p < 0.05 and 1.5 times.

**One group of marks from the pilot is in the test.** The plan leaves out every 1st and 15th of a month, among them the 32 days of the pilot, and the eight days beside the four on which the pilot had marks. The days beside the other 28 pilot days are counted: 1,271 recordings, four of them marked, two on 31 May 2009, one on 16 September 2009 and one on 2 February 2011. And the group of 14 to 19 May 2009 at 2823 goes on, and 10 marks in 72 recordings of 17 to 19 May are counted. Without these three days it is 1.22 times, p = 0.50, and still open. We saw this after the count.

**The pilot in the tables.** The pilot read 731 recordings ([each one](pilot.csv)), the tables have 742 hours of the same 32 days with the instrument in the sea. The pilot has no recordings of 1 May 2011 from 08:00 on (16 hours), and five of its own are from hours in which the instrument was not in the sea by our limit, four on 15 February 2009 and one on 1 April 2011. It took every fourth recording of a day, the tables take the first of each hour. On 15 February, 1 May and 1 September 2009 these are not the same ones, so 33 of the 731 are not in the tables. None of these days is in the count.

The answer hangs on a few instruments. Without 2823 (2009) it is 1.05 times, without 3154 (2012 to 2013) 1.52. On made-up whales that come on 15 and on 8 of 100 days the test finds the season in 33 to 87% of the tries, depending on how long a visit lasts. **So the marks show no season, and they do not rule one out.**

**How well the ear hears** ([hearing.csv](hearing.csv), [the recordings](inputs.csv)): of rows of clicks that we laid in 6 dB over the noise it finds 400 of 519 from December to May (77.1%) and 288 of 371 from June to November (77.6%). At no height do the halves differ by the 10 points that would have stopped the count.

Seen beside it, with no test ([output](also.txt)): from July to September 0.3% of the recordings are marked, in every other month 1.0% or more. By a clock 8 hours ahead of UTC it is 2.0% from noon to 18:00 and 1.0 to 1.2% from 21:00 to 06:00. The early afternoon is also the quietest time and the late evening the loudest, when the fish chorus fills the same band.

## What it cannot tell

- **That there are no whales** in a recording without a mark. Whales that are silent, far away or under noise leave none
- **How many there are,** females or males, more or fewer over the years. The instruments lay at ten places up to 8.5 km apart

## Run it again

Seconds, but for the last four commands, which fetch sound. Nothing is written into the repository:

```sh
cd experiments/perth-canyon
export NUMBA_CACHE_DIR="$(mktemp -d)" work="$(mktemp -d)"
python3 -B read.py check hours             # the tables are those of hours/digests.csv
python3 -B season.py tell "$work/told"     # told.txt, the verdict
python3 -B also.py "$work/also"            # also.txt, months.csv, marks.csv, clearest.csv
python3 -B sample.py "$work/sample"        # 17 original recordings, 67 MB, held against their SHA-256, then the ear and the clocks
python3 -B two.py "$work/two"              # two.csv: 28 recordings, 100 MB, each held against its MD5
python3 -B later.py beats                  # five short rows and a steady beat, from beats.csv, without sound. `sound` in place of `beats` takes the five files, 26 MB
python3 -B later.py 12                     # later.csv for the first 12 marks, 29 MB. Without a number: all 758, 1.8 GB
python3 -B read.py wav 3154/20130315/raw/51428EA1.DAT "$work/row.wav"
```

**To check the ear and the clocks without the archive:** [sample.csv](sample.csv) has the address, size and SHA-256 of 17 original recordings. They are the two in the picture, eight without a mark by lot (two of them with a row below the limit), the fault of 3 December, and both instruments at 22 October 04:00, 8 November 12:00 and 21 December 07:00. `sample.py` stops at the first number that is not that of `hours/` or `two.csv`.

The other commands repeat the count from our tables. [The end of the plan](plan.md#run-it-again) has the commands that make the tables from the sound, 137 GB, and `cmp` holds the names and MD5 of all recordings against ours. We used Python 3.12, numpy 2.5, scipy 1.18, pandas 3.1, numba 0.68, matplotlib 3.11 and soundfile 0.14. We changed one thing after the plan was public and before the count: a recording that begins a second before the full hour counts to that hour.

**Source records,** with terms, hashes and what each recording was used for: [the sound of IMOS](../../SOURCES.md#s5097p-imos-perth-canyon), [the recordings off California](../../SOURCES.md#sdclde15-dclde-2015-california-harps) and [the papers](../../SOURCES.md#s5097r-papers-on-the-perth-canyon).

**Places and faults of the instruments:** [the list of IMOS](https://geoserver-123.aodn.org.au/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=imos:anmn_acoustics_map&outputFormat=csv) and [a published table](https://doi.org/10.1371/journal.pone.0208619.t001). They differ for 2802, and the published place seems to be right. IMOS notes faults of 2802 and 3318.

**Credit:** the recordings are from IMOS, made by the Centre for Marine Science and Technology, Curtin University. The finder of rows is that of [T-1778](../oregon-pair/README.md) by @yesetsissenov. IMOS (2026), IMOS - National Mooring Network - Passive Acoustic Observatory at Perth Canyon, WA (PAPCA), [catalogue](https://researchdata.edu.au/imos-national-mooring-wa-papca/476472), accessed 30 December 2026, CC BY 4.0. Data was sourced from Australia’s Integrated Marine Observing System (IMOS) – IMOS is enabled by the National Collaborative Research Infrastructure strategy (NCRIS). The recordings off California: Scripps Institution of Oceanography 2024. DCLDE 2015 Datasets. NOAA National Centers for Environmental Information. https://doi.org/10.25921/shcg-1p67, accessed 30 December 2026.
