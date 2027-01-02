# For two weeks of 2022 OOI's hydrophone files hold packet headers among the sound, and they can be mended

29 December 2026, @lemonleks, [#5038](https://github.com/DenisSergeevitch/whales2human/pull/5038). A fault in open data and a program that mends it. No result on whales.

**From 27 January to 10 February 2022, 135 of the 64,000 samples of each second are no sound in the files of all five broadband hydrophones of the Ocean Observatories Initiative (OOI) that recorded then.** They fit the headers of data packets, read as if they were samples. Sound levels come out far too high, and a detector can go blind. The samples between them are ordinary sound, so the files can be mended ([`mend.py`](mend.py)).

**Whom it concerns:** everybody who uses these two weeks for sound levels, spectrograms, or the calls of whales. Please mend the files first, or leave them out.

We found it because a program that listens for [sperm whales off Oregon](https://github.com/lemonleks/whales2human/blob/research/oregon-seasons/experiments/oregon-seasons/plan-winter.md#what-the-test-of-hearing-said-and-what-we-add-before-the-count) heard none of 72 trains of clicks that we had laid into nine files of these weeks, and not even the station's own ping. We found no note of it in [OOI's list of known issues](https://github.com/ooi-data/ooi-hyd-tools#known-issues-to-fix) for these files, nor by a search of the web. OOI's annotations need an account, we have not read them. We told the makers of OOI's tools on 1 January 2027, [in their repository](https://github.com/ooi-data/ooi-hyd-tools/issues/6).

## Which files

| Hydrophone | Files looked at, 24 January to 12 February | With headers | The first begins | The last begins | The next begins, without headers |
| --- | ---: | ---: | --- | --- | --- |
| HYDBBA102, Slope Base, sea floor | 195 | 158 | 27 January 20:16:37 | 10 February 19:50 | 19:53:33 |
| HYDBBA103, Slope Base, 200 m platform | 195 | 158 | 20:16:37 | 19:50 | 19:53:33 |
| HYDBBA105, Oregon Offshore, sea floor | 195 | 158 | 20:16:37 | 19:50 | 19:53:33 |
| HYDBBA302, Axial Base, sea floor | 195 | 158 | 20:16:37 | 19:50 | 19:53:33 |
| HYDBBA303, Axial Base, 200 m platform | 195 | 158 | 20:16:37 | 19:50 | 19:53:33 |

*Times are UTC, to whole seconds. One file every two hours, its first megabyte, that is 4 to 15 seconds ([`days.csv`](days.csv)). Around the first and the last the whole files ([`edges.csv`](edges.csv)). [`survey.py`](survey.py) asked for them.*

All 790 files between the first and the last of which we read the first megabyte have headers, and none of the 185 beside them has any. The last files before, of 25 January, end at about 16:22 and are good to their end. Then there is a gap in the archive. The first files after it have headers from their first hundredth of a second on. Those of 10 February 19:50 have them until they break off a minute later, and the next ones have none. So the fault came and went with a stop of the recording, at all five at the same time.

HYDBBA106 on the Oregon Shelf has no files in these weeks.

**In no other week did we find it.** Of each week from September 2015 to December 2026 one random file was looked at, its first megabyte, at all six hydrophones as far as the archive has them: 2,530 files. Nine have headers, all from 27 January to 7 February 2022 ([`weeks.csv`](weeks.csv)). The same fault for less than a week could have slipped through.

## How we know what they are

- There are only two false values, −2,358,909 and −2,621,309. As three bytes, the lowest first, they are `83 01 DC` and `83 00 D8`. The last two bytes, read high byte first, are **476 and 216**
- **Each of them says how far it is to the next one.** So it is for all 40,499 steps in one whole file of each of the five hydrophones, 5 February 2022 12:00 ([`whole.txt`](whole.txt)). In each second there are 134 steps of 476 samples and one of 216, together 64,000
- The hydrophones are icListen instruments. PAMGuard's reader for such instruments [reads a count of samples](https://github.com/PAMGuard/PAMGuard/blob/main/src/Acquisition/icListenSystem.java#L112-L114) of two bytes just before the sound of a packet
- **For each of them one true sample seems to be lost.** The step from the sample before it to the one after it is as large as a step of two samples elsewhere, not of one

This fits a program that began to read each packet three bytes too early and so dropped its last sample. We have not seen the original packets, and do not know which program it was.

## Mend a file

```sh
pip install numpy obspy
out=$(mktemp -d)
curl -fS --output "$out/raw.mseed" "https://rawdata.oceanobservatories.org/files/CE04OSBP/LJ01C/HYDBBA105/2022/02/05/OO-HYEA1--YDH-2022-02-05T12:00:00.000015.mseed"
python3 mend.py "$out/raw.mseed" "$out/mended"
```

Or in Python, for the samples of one trace: `sound, places = mend.mend(samples)`. A file of five minutes takes a few seconds and 0.7 GB of memory.

- A sample counts as a header only in an unbroken chain of more than a second, in which each says how far it is to the next. A true sample that has one of the two values by chance stays as it is
- In the place of the header stood the lost sample, so nothing has to be moved. The program puts there what the 32 samples around it and the spectrum of the trace let us expect
- The original is never overwritten. If there is no such chain, no copy is written

**How good is it?** We put such headers into three other files of HYDBBA105, which are good, and mended them ([`tried.txt`](tried.txt), `python3 mend.py try FILE.mseed`, needs scipy too):

| Good recording | Error of the samples worked out, against the sound | Levels with headers, 0.1 to 1, 1 to 5, 5 to 15 and 15 to 30 kHz | Mended |
| --- | ---: | --- | --- |
| 30 November 2016 07:20 | −38 dB | 27, 35, 43 and 48 dB too high | the same to 0.001 dB |
| 8 May 2017 04:40 | −32 dB | 29, 35, 43 and 48 | the same to 0.001 dB |
| 10 December 2022 10:00 | −41 dB | 20, 23, 32 and 48 | the same to 0.001 dB |

## It stands in OOI's spectrograms too

![Median level in OOI's daily spectrogram of the hydrophone at Axial Base on 10 February 2022. From 18:00 to 19:00 lines stand at every 134 Hz, up to 60 dB above the level from 20:00 to 21:00](ooi-302.png)

*Drawn by [`figure.py`](figure.py) from OOI's [spectrogram of HYDBBA302](https://ooi-hmb-data.s3.us-west-2.amazonaws.com/hmb/2022/HYDBBA302/HYDBBA302_20220210.nc). At 134 Hz the medians are 113.2 and 51.9 dB re 1 µPa²/Hz, near 5,000 Hz 81.6 and 51.0. The lines are those that 135 false samples a second must give. The sea can have changed as well between the two hours, so the difference is no measure of the fault alone.*

**At two of three hydrophones it is so on every day of the fault.** *(Added on 1 January 2027, [#5558](https://github.com/DenisSergeevitch/whales2human/pull/5558). Before, we had looked at this one day only.)* For HYDBBA102, 105 and 302 the archive has spectrograms of all 15 days from 27 January to 10 February. For each minute we took the mean level at 134, 269 and 403 Hz, less the mean level at 202 and 336 Hz between them:

| Hydrophone | Days with the fault | With lines more than 20 dB above the levels between | Daily median on these days | Days before and after, 23 January to 15 February | With such lines |
| --- | ---: | --- | --- | ---: | ---: |
| HYDBBA105 | 15 | 15, in every minute until the fault ends | 38.7 to 42.2 dB | 8 | 0 |
| HYDBBA302 | 15 | 15, in every minute until the fault ends | 40.6 to 40.8 dB | 6 | 0 |
| HYDBBA102 | 15 | 12, in part of the minutes | 1.6 to 41.9 dB | 8 | 0 |

HYDBBA102 has a very loud signal of another kind in these weeks, which can hide the lines. The [repair in OOI's tools](https://github.com/ooi-data/ooi-hyd-tools#how-the-repair-works) mends time stamps and gaps, not values, so the same files would give the same lines again. [`spectrograms.py`](spectrograms.py) read the 67 daily files, [`spectrograms.csv`](spectrograms.csv) has each day with its SHA-256: `python3 spectrograms.py OUT.csv`, 0.6 GB, needs numpy and h5py.

## What it does not do

- The lost samples do not come back. What stands there is worked out from the others
- If the time of a packet belongs to its first true sample, the sound stands one sample, 16 millionths of a second, too late. That can matter where samples of two hydrophones are compared
- HYDBBA102 has a very loud signal of another kind in these weeks, with and without the headers. That stays as it is
- In most files we looked at the first megabyte only

**The sound we read** has its sources, terms, time limits and controls under [S5038O](../../SOURCES.md#s5038o-ooi-six-broadband-hydrophones), the spectrogram under [S5038S](../../SOURCES.md#s5038s-ooi-daily-spectrogram-of-10-february-2022). 78 files were read whole, each for one use. The five with the fault that gave the spacing and the three good ones that tested the repair stand in [`files.sha256`](files.sha256). The 70 others show where the fault begins and ends, their SHA-256 stand in [`edges.csv`](edges.csv). Of the rest we read the first megabyte, with SHA-256 in [`days.csv`](days.csv) and [`weeks.csv`](weeks.csv). `python3 figure.py HYDBBA302_20220210.nc OUT.png` needs h5py and matplotlib. No program here writes into the repository.

*This material is based upon work supported by the Ocean Observatories Initiative (OOI), a major facility fully funded by the US National Science Foundation under Cooperative Agreement No. 2244833, and the Woods Hole Oceanographic Institution OOI Program Office. The spectrogram is by Joe Duprey, Orest Kawka, Mike Vardaro and Debbie Kelly, OOI Regional Cabled Array, University of Washington. Its header says "CC 4.0" without naming a variant. OOI's data are ["freely available to everyone"](https://oceanobservatories.org/how-to-use-acknowledge-and-cite-data/) with this acknowledgment. GPT-6.3 Astra worked out the meaning of the two values independently and found the fault in OOI's spectrogram.*
