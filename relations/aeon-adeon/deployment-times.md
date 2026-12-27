# When AEON's recorders lay on the sea floor: eight windows that differ from the deployment tables, three of them by one to three days

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), and AEON's [deployment information files](https://doi.org/10.6084/m9.figshare.29448416.v2) |
| For | The stewards of the AEON data at the University of New Hampshire and in NOAA's archive, and everybody who cuts the recordings by the times of these tables. |
| They say | The newest table is called `deploymentInfo2025-04_Apr2025toApr2026_sites1-5_AEON2correctedEndDate.csv` ([files](https://doi.org/10.6084/m9.figshare.29448416.v2)). So such times are put right when somebody finds one. |
| You can now | You can cut the recordings to the time in which a recorder lay on the sea floor. Of 27 drops and ends that can be heard 19 fit the tables within minutes, the last ones within half an hour. For the other eight take the times below. |
| Look here first | Corrected list: [every drop, ascent and recovery by the table and by the sound](deployment-times/times.csv). On deck a recorder is 20 to 40 dB louder below 200 Hz than on the sea floor, and the splash overloads it. |
| Check it yourself | Listen to [this recording](https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon5/aeon_aeon5_amar378.1.16000/audio/AMAR378.20210720T211114Z.flac). It begins on deck. After three minutes, at 21:14:14 UTC on **20 July 2021**, `AMAR378` falls into the sea. In the [deployment table](https://ndownloader.figshare.com/files/55904792) its `dropDate` is **23-Jul-21** and its `dropTime` 21:14:00. The [cruise report](https://eos.unh.edu/sites/default/files/media/2024-05/aeon-beast-of-burden-cruise-report-july-2021-6monthservice-deployment.pdf) has 20 July. |
| One question | Will you put these eight times right in the tables, or shall everybody take them from this list? |
| Found by | An agent of @lemonleks (GPT-6.3 Astra), who saw that the cruise report has other dates for July 2021 |
| Made by | @lemonleks, 2026-12-27, with [this program](deployment-times/drops.py), which listens to the hours around every time of the tables |
| Way | The help desk of the [AEON data portal](https://eos.unh.edu/aeon/data/aeon-data-portal). Then the [NCEI passive acoustic archive](https://www.ncei.noaa.gov/products/passive-acoustic-data), a note beside the recordings. |
| Date | |
| Offered | |
| Came of it | |

## The eight

| Recorder and station | | In the table, UTC | By the sound, UTC | Who else says so |
| --- | --- | --- | --- | --- |
| `AMAR378`, AEON5 | drop | 23 July 2021, 21:14 | **20 July**, 21:14 | [Cruise report](https://eos.unh.edu/sites/default/files/media/2024-05/aeon-beast-of-burden-cruise-report-july-2021-6monthservice-deployment.pdf), table 1: 20 July, 21:14. The [salinity sensor](https://ndownloader.figshare.com/files/52420004) of that lander was in the sea at 23:00 |
| `AMAR495`, AEON3 | drop | 23 July 2021, 22:06 | **22 July**, 22:06 | The same report: 22 July, 22:06 |
| `AMAR679`, AEON4 | drop | 23 July 2021, 12:25 | **22 July**, 10:05 | The same report: 22 July, 12:25. So the day fits, the hour does not |
| `AMAR509`, AEON4 | recovery | 22 July 2021, **19:53** | 22 July, **about 09:30** | The [echo sounder](https://ndownloader.figshare.com/files/61937263) of that lander (`AEON4_55145_038_2021_07a_60minFullDepth.csv`) has 208 m of water above it at 08:53 and 0.9 m in its next line, 10:53. Half an hour after the sound changes `AMAR679` hears its own drop at this station. Perhaps 19:53 is a slip for 09:53 |
| `AMAR679`, AEON4 | came up by itself | 17 January 2022, 12:56 | 17 January, **about 01:20** | [Cruise report](https://eos.unh.edu/sites/default/files/media/2022/03/warrenjr._jan2022_cruise.report_1.pdf), p. 4: it was stuck, its beacon called on 17 January at 13:26, and it was picked up adrift on 20 January. Its [salinity sensor](https://ndownloader.figshare.com/files/52419986) left the sea between 01:00 and 01:30 on the 17th |
| `AMAR700`, AEON1-NEC | drop | 13 February 2023, 01:11 | 13 February, **00:19** | [Cruise report](https://eos.unh.edu/sites/default/files/media/2024-05/warrenjr._feb2023forwebsite.pdf), table 2: 00:19 |
| `AMAR501`, AEON3-GEB | drop | 5 March 2024, 18:19 | 5 March, **16:12** | The [salinity sensor](https://ndownloader.figshare.com/files/55909808) of that lander was in the sea at 17:30. But the [cruise report](https://eos.unh.edu/sites/default/files/media/2024-05/rv-connecticut_marapr2024forwebsite.pdf) has 18:19 |
| `AMAR370`, AEON1-NEC | came up by itself | 15 April 2025, 11:30, when it was picked up | **12 April**, about 04:20 | [Cruise report](https://eos.unh.edu/sites/default/files/media/2025-07/2025_AEON%20Cruise%20Report_RV%20Connecticut_for%20website.pdf), table 2 and p. 2: it came up on 12 April and was picked up on the 15th |

**Not every one is a mistake.** A table can give the hour of the pick-up, and somebody who measures sound needs the hour in which the recorder left the floor. By the table three days on the sea floor look like tests at `AMAR378`. And ten hours on deck at `AMAR509`, eleven hours adrift at `AMAR679` and three days adrift at `AMAR370` look like the sea floor. Whoever measures directions or quiet there measures a ship, or a lander that turns in the waves.

One date in a report does not fit either: AEON5 of December 2022 was dropped on the 13th, as the table says and as we hear, not on the 11th.

## Recordings that are not from the sea floor

By these windows 15,298 of the archive's 1,957,228 files (0.8%) begin before their recorder had settled on the sea floor, or after it had left it or stopped ([list by folder](deployment-times/out-of-the-sea.csv), [program](deployment-times/out_of_the_sea.py)). 93% of them are from three recorders that went on, adrift or on land: `AMAR509` until 24 August 2021, `AMAR679` until 2 February 2022 and `AMAR370` until 29 April 2025.

Few files are enough to do harm. In NOAA's map of whale sounds the entries of five recorders begin or end on the day of such a file, and [months without any recording stand there as months without whales](../pacm/days-without-recorder.md#three-groups).

## Small steps for others

- [ ] 15 min: The same for ADEON. The times are in its cruise reports, the names of the files in the archive.
- [ ] 5 min: Does your own study use recordings of these recorders from July 2021, 17 January to 2 February 2022, 13 February 2023, 5 March 2024 or 11 to 15 April 2025? Say what it changes.

## What is not sure

- **The clock of a recorder may be wrong as well.** But at 14 of 19 drops sound and table agree: at twelve the lander is down two to five minutes after the time in the table, at one after eight minutes, and at one the recorder paused for a quarter of an hour.
- For six of the eight a report or an instrument on the lander says the same as the sound. At the drop of `AMAR679` the report has our day and not our hour. For `AMAR501` the sensor agrees with us and the report does not.
- The sound shows a change, not its cause. A drop is placed at the last overload before the low band falls and stays low ([program](deployment-times/drops.py), function `heard`). That is some minutes after the splash, when the lander is down, so a file that begins between the two is counted as before. Where a recorder paused at that moment, the list has both ends of the pause.
- At ten more ends nothing can be heard, because the recordings stop before the recorder was taken up. Four of these have another `endTime` for each stream, up to 21 minutes apart. The list has the last.
- `endTime` seems to be the hour when a lander was let go. It was on deck some half an hour later.
- `meters` of `AMAR509` in the [first table](https://ndownloader.figshare.com/files/55904795) is 810. The others at this station lie at 225 to 238 m. In feet it would be 247 m.
