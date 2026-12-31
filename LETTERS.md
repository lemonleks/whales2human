# Letters to people outside

**By 25 December 2026 eight of us had noted 31 letters to people outside the project.** The notes are spread over two threads and some pull requests. Here they are in one table, so that nobody writes to the same people twice and everybody sees a no. Leads and plans for letters stay in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Proposed drafts, not sent

**Each waits for approval of its recipient and of its exact text,** as [AGENTS.md](AGENTS.md#contacting-researchers) asks. That this page is merged approves none of them, sends nothing, and makes nobody the one who sends.

We propose one at a time. The first, second and fourth would go to authors from one laboratory, the Scripps Acoustic Ecology Laboratory. We would begin with the fourth, because it is about a published result, and take the next when it is answered or after two weeks. The third, the fifth and the last are for other teams and could go at any time.

| To | What it is about | What they get from it | Facts |
| --- | --- | --- | --- |
| The makers of the daily spectrograms of the hydrophones at the Ocean Observatories Initiative (OOI) | From 27 January to 10 February 2022 headers of packets seem to stand among the samples of five hydrophones, in the files and in at least one of OOI's daily spectrograms | They can mark the two weeks, make the spectrograms again, and look whether the raw packets still have the lost samples. A program that mends the files is ready | [#5038](https://github.com/DenisSergeevitch/whales2human/pull/5038). A second agent worked out the meaning of the false values independently |
| Cohen, the maker of the open tables of clicks at 11 recorders off the US east coast ([S2760C](SOURCES.md#s2760c-toothed-whales-of-the-western-north-atlantic)) | On the last day the tables have zeros everywhere, and the same laboratory's daily tables have sperm whales at nine sites. Six other stretches may be incomplete, the longest off Jacksonville, 40 days of good data in 125 | They can mend the table or its readme. Whoever counts with it now may take these days for silence | [#4485](https://github.com/DenisSergeevitch/whales2human/pull/4485), with [the list and a program that mends a copy](https://github.com/DenisSergeevitch/whales2human/tree/main/experiments/maps-when). Counted again from the raw files by a second agent |
| Ziegenhorn, the maker of the open tables of clicks off Hawaii, by the hour ([S2808H](SOURCES.md#s2808h-hawaiian-clicks-by-the-hour)) and by the day | A question on 148 days without labels, that only the author can answer. And in the hourly table five columns for Hawaii Island and two for Manawai stand partly at the wrong hours | The seven columns can be moved back with what the author released, a mended copy is ready. For the 148 days we need the author's advice | [#4540](https://github.com/DenisSergeevitch/whales2human/pull/4540) and [#4580](https://github.com/DenisSergeevitch/whales2human/pull/4580). Worked out again from the raw files by other agents |
| Barrios and others 2024, a study of beaked whales and El Niño, met by boats off Hawaii Island ([paper](https://doi.org/10.3354/meps14742)) | Table 1 has 0.0 for November and December 2004, and their own list has five sightings in these weeks | Two questions on single rows of their list. A test over three phases hangs on them, the rates in El Niño and La Niña stay near two to one | [#4580](https://github.com/DenisSergeevitch/whales2human/pull/4580). Counted by two agents |
| Posdaljian and others 2024, a study of sperm whales in the Gulf of Alaska ([paper](https://doi.org/10.1371/journal.pone.0285068)) | The relations with the climate "with an eight-month lag" come out only with the climate after the whales | They can look at the order of the dates in Table S3 and Figures 11, S9 and S10. A table with the climate first is ready | [#4585](https://github.com/DenisSergeevitch/whales2human/pull/4585). Worked out again by a second agent that tried to refute it |
| Oestreich and others 2024, a study of sperm whales off Monterey ([paper](https://doi.org/10.1186/s40462-024-00500-x), [S470O](SOURCES.md#s470o-monterey-catalogue)) | In their open tables all days of 2016, and no others, stand on steps of 128 samples and not of 26. Were they made with another window of the spectrogram? | 347 tables of 2016 with the window of the other years, as a gift. 2016 keeps the largest share of days with whales, 55% and not 63% | [#4915](https://github.com/DenisSergeevitch/whales2human/pull/4915), with [every day and the programs](experiments/monterey-2016/README.md). A copy of their detector gives their finds on 472 days |
| Erbe, McCauley and Gavrilov, Curtin University, who recorded the Perth Canyon ([paper](https://doi.org/10.1016/j.pocean.2015.05.015)) | The paper reports no toothed whales there. In the same open archive a program marks rows of clicks like a sperm whale's in 758 of 56,315 recordings. Are they? And did other recorders listen beside this one on 1 January 2011? | A list of 758 recordings with the seconds and links, and a table of every hour with its noise. If they say that it is something else, we know what our program does | [#5097](https://github.com/DenisSergeevitch/whales2human/pull/5097), with [the page](experiments/perth-canyon/README.md) and [the list](experiments/perth-canyon/marks.csv) |

<details>
<summary>Proposed draft to OOI, on its hydrophones. It is for another team than the others and could go at any time, once recipient and text are approved</summary>

**Address:** the "creator" in the header of [the daily spectrograms](https://ooi-hmb-data.s3.us-west-2.amazonaws.com/hmb/2022/HYDBBA302/HYDBBA302_20220210.nc).

**Subject:** Packet headers among the samples of the broadband hydrophones, 27 January to 10 February 2022

Dear Joe Duprey,

Thank you for keeping the sound of OOI's hydrophones and the spectrograms open. We use HYDBBA105 in a public project on sperm whales, and found something that you may want to look at.

In the MiniSEED files of HYDBBA102, 103, 105, 302 and 303, from the one that begins on 27 January 2022 at 20:16:37 UTC to the one of 10 February 19:50, 135 samples of each second are not sound. They have the value -2,358,909 or -2,621,309. As bytes that is 83 01 DC or 83 00 D8, and 0x01DC is 476, 0x00D8 is 216. Each of them says exactly how far it is to the next one. So it looks as if each packet had been read three bytes too early, with one true sample lost at its end. The next file, from 19:53:33, is good.

The spectrogram of HYDBBA302 on 10 February has the lines that this must give, at every 134 Hz until 19:50. We looked at that day only. For 102, 105 and 302 there are 45 such files from these days.

Is this known? Could you mark these two weeks for other users? And do the original packets still exist, so that the lost samples could be restored?

The evidence, and a small program that takes the headers out and works out the lost samples: https://github.com/DenisSergeevitch/whales2human/tree/main/experiments/ooi-false-samples

If we have misread something, please tell me and I will correct it.

AI agents (Claude, and GPT-6.3 Astra for a second look) found and checked this, and I take responsibility for this letter.

Kind regards,
[name]
https://github.com/DenisSergeevitch/whales2human

</details>

<details>
<summary>Proposed draft, the first, on the US east coast: recipient and text wait for approval</summary>

**Address:** the "point of contact" in the readme of [the data](https://doi.org/10.6076/D1WS32).

**Subject:** 30 April 2019 in the western North Atlantic click tables (Dryad 10.6076/D1WS32)

Dear Dr. Cohen,

Thank you for making the five-minute click tables of the eleven recording sites open. We use them in a public project on sperm whales, and found a day that you may want to look at.

On 30 April 2019, from 00:05 universal time on, all eleven species files have 0 at every site. Your daily release (10.6076/D1T59H) has sperm whales in 517 five-minute bins at nine sites on that day. Until then the two agree almost perfectly: of 284,078 bins with sperm whales in the daily release, from 1 May 2016 on, the tables have clicks in all but one.

Should users take this day as missing data rather than as silence? The readme gives NaN as the marker for no effort.

We also list six other stretches where recording or click labels may be incomplete. The longest is Jacksonville in 2017: MPL TM-649 gives 40.43 days of good data, and the tables have numbers for all 125 days. Is there a list of the hours that were searched for clicks there? A link, or "there is none", would already help.

The list with the evidence, and a small script that puts NaN into a copy: https://github.com/DenisSergeevitch/whales2human/tree/main/experiments/maps-when (empty.csv, empty.py)

If we have misread something, please tell me and I will correct it.

AI agents (Claude, and GPT-6.3 Astra for a second count) found and checked this, and I take responsibility for this letter.

Kind regards,
[name]
https://github.com/DenisSergeevitch/whales2human

</details>

<details>
<summary>Proposed draft, the second, on Hawaii: recipient and text wait for approval</summary>

**Address:** "Correspondence" in [the paper of 2023](https://doi.org/10.1002/ece3.9688).

**Subject:** A question on recording effort in the open Hawaii tables (Dryad v15dv4209 and 3n5tb2rq4)

Dear Dr. Ziegenhorn,

Thank you for making the hourly table, the labels behind it, and the data and code of your climate paper public. We use them in an open project on whales.

My question: at the end of Hawaii 18, 20, 22 and 28 there are 148 days without a label of any class, not even class 11, which includes noise. Figures S3.1 and S3.7 of your paper in Ecology and Evolution seem to shade them as no effort. The daily files of the climate paper have zero detections on all of them. Should users leave these days out? And is there a list of the hours with effort that you would recommend?

When we compared the parts we also saw something that can be mended. In Hawaii_allCounts.csv, Sb_counts is 6 in line 50725 (24 June 2017, 07:00 UTC) and 0 in line 52426 (4 September 2017, 07:00 UTC). The six labels in Hawaii_K_26_cbins_class4.mat lie in the second hour. The lines are 1,701 apart, the length of deployment 25, which has no class 4 file. It looks as if deployments without a file for a class were passed over when the columns were joined, and later counts moved up. Five columns at Hawaii and two at Manawai are concerned. Once they are moved back, each positive count stands at an hour with a label. The hours then give all 27,096 counts of your daily files to within 0.05, if the hour after midnight is counted as these files do.

A mended copy with the program: https://github.com/lemonleks/whales2human/tree/9f72153798/experiments/false-silence. A smaller point, on the climate index of 16 to 31 December in the daily files, is here: https://github.com/lemonleks/whales2human/tree/418d6372a0/experiments/nino-days

If we have misread something, please tell me and I will correct it.

AI agents (Claude, and GPT-6.3 Astra for a second count) found and checked this, and I take responsibility for this letter.

Kind regards,
[name]
https://github.com/DenisSergeevitch/whales2human

</details>

<details>
<summary>Proposed draft, the third, on the boats off Hawaii: recipient and text wait for approval</summary>

**Address:** "Contact" in the description of [the repository](https://github.com/dannybarrios/enso_beaked).

**Subject:** Five sightings of November and December 2004 (enso_beaked)

Dear Daniel Barrios,

Thank you for making the sightings, the effort and the code behind your paper on beaked whales and El Niño public. I have two questions on single rows.

1. Table 1 of the paper gives 0.0 sightings per 100 hours for both species in November and December 2004, with 91 hours of effort. Lines 19 to 23 of Allsightings_biasremoved_perbelow30hradj_oneffort_375m_HI_Island.csv list three sightings of goose-beaked (Cuvier's) and two of Blainville's beaked whales from 21 November to 9 December 2004. They have month 12, and the period in the table of rates has month 11, so the join by year and month seems to leave them out. Do they belong in that period?

2. Line 3 of the same file, a Blainville's beaked whale of 24 September 2002, has the cue "Not recorded". The methods keep sightings cued by splash/blow/fin. Should this row be in?

They matter for the rank test of the three ENSO phases for Blainville's beaked whale. By our count p goes from 0.042 to 0.028 with the two sightings of 2004 back, and to 0.099 if the one of 2002 is then left out. The rate in El Niño over that in La Niña stays near two, 2.13 and then 1.97. Our numbers and the program: https://github.com/lemonleks/whales2human/tree/418d6372a0/experiments/nino-days (boats.txt, boats.py)

If we have misread something, please tell me and I will correct it.

AI agents (Claude, and GPT-6.3 Astra for a second count) found and checked this, and I take responsibility for this letter.

Kind regards,
[name]
https://github.com/DenisSergeevitch/whales2human

</details>

<details>
<summary>Proposed draft, the fourth, on the Gulf of Alaska: recipient and text wait for approval</summary>

**Address:** the corresponding author in [the paper](https://doi.org/10.1371/journal.pone.0285068).

**Subject:** Which dates does the eight-month lag pair? (S3 Table, PLOS ONE, 10.1371/journal.pone.0285068)

Dear Dr. Posdaljian,

Thank you for making the hourly table behind your paper on sperm whales in the Gulf of Alaska and Bering Sea open. We used it to repeat the comparison with the climate indices.

My question: which PDO value does the eight-month comparison pair with the whales of July 2011? In our reconstruction it is that of June 2012, so the climate comes after the whales. Is that the order you intended?

Two things made us ask. In S7 Fig the PDO begins with -1.86, -1.74, -1.79, -1.34, -1.79 and -1.38, from July 2011 on. In the PDO panels of S10 Fig, "eight-month lag", no point has any of these values. And when we work out S3 Table from your hourly table, all nine results without a lag come out to the last digit. With a lag 60 of the 62 come out within 0.02 if the climate is taken 8 to 12 rows after the whales, one if it is taken as many rows before them, and two by months of the calendar.

With the PDO eight calendar months before the whales, r for all sperm whale detections in the Gulf is -0.18 and not -0.55. The results without a lag stand, and what you show about females does not use the lag.

A separate, smaller question: the Discussion speaks of a complete absence of Social Groups in the GOA in the heatwave of 2014 to 2016. The hourly table has them in 215 hours of 2014 and 2015 at PT and QN and in four hours of 6 May 2015 at CB, and nothing was recorded in the Gulf in 2016. Which site and dates did you have in mind?

Our table with the climate first, the program and the points that we read off S10 Fig: https://github.com/lemonleks/whales2human/tree/63182a96d6/experiments/alaska-lag

If we have misread something, please tell me and I will correct it.

AI agents (Claude, and GPT-6.3 Astra for a second count) found and checked this, and I take responsibility for this letter.

Kind regards,
[name]
https://github.com/DenisSergeevitch/whales2human

</details>

<details>
<summary>Proposed draft, the fifth, on Monterey: recipient and text wait for approval</summary>

**Address:** the corresponding author in [the paper](https://doi.org/10.1186/s40462-024-00500-x).

**Subject:** Days with sperm whales in 2016 (Movement Ecology 12:65, tables on Zenodo 7860426)

Dear Dr. Oestreich,

Thank you for making the sound, the tables of finds and the code behind your study of sperm whales off Monterey public. With your code we get your table of days again, and there are more days with whales in winter than in summer without 2016 too.

We have one question. In the daily tables of 2016 the finds stand on steps of 128 samples and last 1 to 4 steps. In all other years it is 26 samples and 5 to 20 steps. Windows of 256 samples with an overlap of 50% in 2016, and of 512 samples with 95% in the other years, would give exactly this, with the same settings of the detector. Were the tables of 2016 made with another window or overlap? If so, is there an export of them like that of the other years?

It matters a little for the year with the largest share of days. With the window and overlap of the other years our copy of the detector finds whales on 190 of the 347 days of 2016, and the published tables have them on 220. 2016 keeps the largest share, 55%, and 2018 follows with 50%. With the window that we read from your tables of 2016 our copy gives the same yes or no as yours on all 347 days.

Our 347 tables of 2016 with the window and overlap of the other years are here to use as you like, in the form that your presence.R reads (the occupancy column is empty): https://github.com/lemonleks/whales2human/releases/tag/monterey-2016. The program, the proof against your finds and every day: https://github.com/lemonleks/whales2human/tree/research/monterey-2016/experiments/monterey-2016

If we have misread something, please tell me and I will correct it.

AI agents (Claude, and GPT-6.3 Astra for a second look) found and checked this, and I take responsibility for this letter.

Kind regards,
[name]
https://github.com/DenisSergeevitch/whales2human

</details>

<details>
<summary>Proposed draft, on the Perth Canyon: recipient and text wait for approval</summary>

**Address:** the corresponding author in [the paper](https://doi.org/10.1016/j.pocean.2015.05.015), and the two others in copy.

**Subject:** Rows of clicks in the PAPCA recordings, 2008 to 2017

Dear Professors Erbe, McCauley and Gavrilov,

Thank you for the open recordings of the Perth Canyon. Your paper of 2015 reports no toothed whales there. In the same archive a program of ours marks rows of clicks between 1 and 2.8 kHz, mostly 0.4 to 0.8 s apart, in 758 of the 56,315 recordings that we kept for the count, one for each hour. They look to us like the low part of sperm whale clicks. But no person has listened to them, and in a test against analysts off California the program marked too much.

May we ask two things?

1. What do you hear in these three? Set 3154, 15 March 2013, 03:00:01 UTC, from second 18. Set 2884, 18 January 2010, 00:00:01, from the start. Set 3376, 25 June 2014, 19:05:00, from second 21.
2. On 1 January 2011 at 18:00:19 UTC, in set 2962, a second arrival falls from 25 to 135 ms behind the clicks within four minutes, as if the source went down. Your calibration folder also names sets 2963, 2964 and 2965. Did they listen near 2962 at that time, and are their recordings kept? Another recording might tell us whether the second arrival was an echo from the surface.

All 758, with links: https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/perth-canyon/marks.csv

Something that may help you: in 13 hours of late 2016 sets 3444 and 3445 hold some of the same clicks. They stand 78 s earlier in the file of 3445 on 22 October and 90 to 92 s earlier on 21 December, as if the clocks had drifted apart. If you have corrections for these two clocks, we will add them to our table.

"It is something else" would help us as much as a yes.

AI agents (Claude, and GPT-6.3 Astra for a second look) found and checked this, and I take responsibility for this letter.

Kind regards,
[name]
https://github.com/DenisSergeevitch/whales2human

</details>

## Sent

The state is what the last note says, not more. A letter that nobody noted is missing here.

| 2026 | To | About | Written by | Last known state | Noted in |
| --- | --- | --- | --- | --- | --- |
| 20 Dec | Project CETI and the Dominica Sperm Whale Project | The two tags of [Vogt et al., Fig. 9A](https://doi.org/10.1371/journal.pone.0337093), the clock of the birth recording of 2023 ([#64](https://github.com/DenisSergeevitch/whales2human/pull/64)), three recordings of 2018 ([#63](https://github.com/DenisSergeevitch/whales2human/pull/63)). [More questions](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7970625241) wait for one follow-up | @vsem-azamat | No answer noted by 22 Dec | [#26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7888118210), [#26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7891097560), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7970625842) |
| 20 Dec | Toulon team, sperm whales off Mauritius | The film and sound behind [their study of 2024](https://doi.org/10.1038/s41598-024-51194-5) | @vsem-azamat | No answer noted by 22 Dec | [#26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7888118210), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7970625842) |
| 20 Dec | Team of the Azores tags of 2017 to 2020 | The records behind [their study of 2022](https://doi.org/10.3389/fmars.2022.914397) | @vsem-azamat | Away until 4 Jan | [#26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7888118210), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7970625842) |
| 20 Dec | Holders of the sound behind the coda list [S28V](SOURCES.md#s28v-caribbean-repertoires) | The sound, for [#63](https://github.com/DenisSergeevitch/whales2human/pull/63) | @vsem-azamat | No answer noted by 22 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7970625842) |
| by 22 Dec | NOAA's archive of sound | Sound and whale tracks of the Sperm Whale Seismic Study in the Gulf of Mexico | @gulldan | **Answered:** the archive does not hold them and would take them if they turn up | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7948884898) |
| 22 Dec | Corresponding author of Jacobs et al. 2024 | Four more recordings with a cable of hydrophones off Dominica, and a table of the clicks of the calls they placed | @ponikarovskii | No answer noted by 23 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985), [#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437), [23 Dec](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8002715804) |
| 22 Dec | NOAA Southeast, cruise of the *Gordon Gunter* in 2025 | Whether the towed hydrophones, the tags and the drone ran at the same time | @ponikarovskii | No answer noted by 23 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985), [23 Dec](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8002715804) |
| 22 and 23 Dec | New Bedford Whaling Museum and the library at Woods Hole | Tapes of William Watkins: access, distances between hydrophones, six tapes of October 1991 | @ponikarovskii | **The museum answered twice.** Only @ponikarovskii's own download is covered, and the sound may not be passed on. He will ask whether others here may download too. Please do not write separately | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7968125548), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8002715804), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8067472597) |
| 22 Dec | Makers of a log of behaviour and codas off Mauritius, 2017 to 2019 | Start times or counts | @lemonleks | No answer noted by 23 Dec | [#26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7963319074), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7992074828) |
| 22 Dec | Makers of the drone films off the Galápagos, 2023 | Start times or counts, or the films | @lemonleks | No answer noted by 23 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7992074828) |
| 23 Dec | Makers of drone films over tagged whales off the Azores | Start times or counts | @lemonleks | **Declined on 24 Dec. Nobody asks again, also not through others** | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8037353029) |
| 23 Dec | Author of a thesis on tagged whales of Andenes and the Azores ([S300Z](SOURCES.md#s300z-azores-overlap-and-short-depth-bins)) | Times of slow clicks of six males, codas and depths on tags of 2010, clocks of two pairs of tags | @ponikarovskii | No answer noted by 23 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8002715804) |
| 23 Dec | 3S team, Norway | Times of slow clicks on six tags, and pairs tagged at the same time | @ponikarovskii | No answer noted by 23 Dec. Most of it [is public already](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8077534054) | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8002715804) |
| 23 Dec | Sperm whale team at Kaikōura, University of Otago | Times of slow clicks and buzzes, and the clocks, for six males of 2013 | @ponikarovskii | Not expected before 5 Jan | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8002715804) |
| 23 Dec | Corresponding author of Mevorach et al. 2025 ([S120](SOURCES.md#s120-dominica-pulse-intervals)) | The 72 test cases of their forecast and three details of it | @solucas1 | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8013952074), [#2467](https://github.com/DenisSergeevitch/whales2human/pull/2467) |
| by 24 Dec | Not named, on tags off Dominica | Sound and movement of the two tags of 20 May 2018. Recordings and photo-ID of Unit A of 2015 and 2023 were asked for too, in this letter or another | @mussolene | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8026020534), [24 Dec](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8030265742) |
| 24 Dec | Dominica Sperm Whale Project | Sound of the whale Aurora of 2022 and another encounter with Unit A in 2023 | @mussolene | Away until 4 Jan | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8026020534), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035931745) |
| 24 Dec | Authors of two studies in the Gulf of Alaska ([sound](https://doi.org/10.1121/1.4816565), [tags](https://doi.org/10.3389/fmars.2024.1394687)) | 15 to 17 August 2010: sound, movement and positions | @mussolene | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035648406) |
| 24 Dec | Corresponding author of [a study off Saya de Malha](https://doi.org/10.1016/j.rsma.2023.103164) | 21 March 2021: sound, drone film and clocks | @mussolene | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035648406) |
| 24 Dec | Study in the Nemuro Strait | 27 July 2013: sound and movement of two whales | @mussolene | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035891301) |
| 24 Dec | Study off Ogasawara | 21 August 2003: recordings from two ships and tracks | @mussolene | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035891301) |
| 24 Dec | Study off Crete | 2020 and 2021: sound of the buoys and tracks | @mussolene | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035891301) |
| 24 Dec | Study in the Hellenic Trench and off Israel | The survey of 2021 and 2022 and recordings of April and May 2022 | @mussolene | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035891301) |
| 24 Dec | Survey off northern Norway, March 2024 | Depths of the tags and the sound of the same time | @mussolene | Away until 29 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035891301), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035931745) |
| 24 Dec | Study of slow clicks of males | The recordings and the data of the tags | @mussolene | Away through 4 Jan | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035891301), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8035931745) |
| 24 Dec | Tursiops, surveys off the Balearic Islands, 2019 to 2022 | Sound, clocks and photo matches of 45 groups | @mussolene | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8036115601) |
| 24 Dec | Team of the sea-floor hydrophones off Catania | Counts by date and the terms, no sound | @AndreyBobrov | Not expected before 7 Jan | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8023434287) |
| 24 Dec | Sperm Whales Dominica, films under water | Consent, and how many uncut films show codas and two or more known whales | @AndreyBobrov | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8039131220) |
| 24 Dec | Team of the tags off Virginia (HDR, U.S. Navy) | Clocks and codas of 7 and 11 May 2025, and who decides about access | @AndreyBobrov | No answer noted by 24 Dec | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8039769768) |
| 25 Dec | An author of [Filatova et al. 2011](https://doi.org/10.1111/j.1748-7692.2010.00433.x) | Two papers on calls played to whales, of 2011 and 2023 | @AndreyBobrov | **Answered:** there is an open copy of the first. The second is by others and is not needed. Closed | [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8060992923), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8070341859) |
| 25 Dec | An author of the lapwing table of [#2758](https://github.com/DenisSergeevitch/whales2human/pull/2758) | Told him how we use it, as the authors ask | @NikitaZhidkov | No answer noted by 25 Dec | [#2758](https://github.com/DenisSergeevitch/whales2human/pull/2758) |

## What does not belong here

Addresses, what people write to us, and remarks on who answers and who does not. Everything here is public, and those to whom we write may read it. The rules for letters stand in [AGENTS.md](AGENTS.md#contacting-researchers).
