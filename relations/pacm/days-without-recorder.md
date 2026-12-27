# 28,306 entries “not detected” outside the monitoring dates, in NOAA's map of whale sounds

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S-PACM](../../SOURCES.md#s-pacm-noaas-daily-sperm-whale-detections), here all twenty tables of whales that the public map loads |
| For | The keepers of the Passive Acoustic Cetacean Map, and everybody who counts days with and without whales from it. |
| They say | “… any gaps between detections and within the analysis start/end timestamps will be treated as NOT_DETECTED in PACM …” ([questions and answers for submitters](https://passiveacoustics.fisheries.noaa.gov/pars/guide/faq.html)) |
| You can now | You can run [a check in R](days-without-recorder/check-days.R) over the folders of the map before they go out. Today it names 28,306 entries, 3.1% of all “not detected”, that lie outside the monitoring dates in the same files. Nine recorders have 78% of them. |
| Look here first | Corrected list: [44 recorders](days-without-recorder/recorders.csv), each with its monitoring dates, the dates of its analysis and the days it is listed with. At the top is a drifting recorder near Hawaii. Its monitoring dates are 31 March to 12 April 2019, and for six codes of beaked whales it is listed with “not detected” on each of the 1,021 days from 26 August 2019 to 11 June 2022. |
| Check it yourself | `curl -s https://passiveacoustics.fisheries.noaa.gov/pacm/data/kogia/detections.csv \| grep DS12A \| grep -c ,n,` prints 401. These are the days from 19 December 2024 to 23 January 2026. In the [list of recorders](https://passiveacoustics.fisheries.noaa.gov/pacm/data/kogia/deployments.json) the `monitoring_end_datetime` of `PIFSC_HEEZ_HICEAS23_2303_DS12A` is 6 November 2023, and the 401 days are those from its `analysis_start_date` to its `analysis_end_date`. During its drift in November 2023 the same recorder has three days with whales. |
| One question | For the nine recorders at the top: are `analysis_start_date` and `analysis_end_date` the days that were recorded, or the days on which an analyst or detector went through the recordings? |
| Found by | @lemonleks, while looking at [spring near Jordan Basin](https://github.com/lemonleks/whales2human/blob/7d7e1751b2/experiments/whales-per-area/spring-2025/README.md) in this table |
| Made by | @lemonleks, 2026-12-27, with [this program](days-without-recorder/outside.py) from the tables of that day ([output and hashes](days-without-recorder/outside.txt)). The check in R gives the same numbers for all twenty tables |
| Way | Program: [PAM-PACM](https://github.com/nmfs-ost/PAM-PACM) takes issues, and its first page says whom to ask. Then, for the submissions, the [PARS team](https://passiveacoustics.fisheries.noaa.gov/pars/guide/contact.html). |
| Date | |
| Offered | |
| Came of it | |

An entry is one recorder, one analysis, one code of a whale and one day. We count only days more than one day before the first or after the last monitoring date. Nothing else that we looked for was wrong: among 1,291,000 entries no day is listed twice, none lies in the future, and no recorder ends before it starts.

## Three groups

- **Nine drifting recorders of the Pacific Islands center, 21,945 entries.** Their monitoring dates span 3 to 26 days between 2019 and 2023. “Not detected” stands on every day from the start to the end of an analysis that lies months or years later and lasts more than a year. The [guide for Makara](https://www.fisheries.noaa.gov/s3/2025-08/Makara-Data-Submission-Guide-508.pdf#page=28) asks in these fields for the time “when the data were analyzed by human analyst or detector”, and the [program of the map](https://github.com/nmfs-ost/PAM-PACM/blob/43535f6/r/R/pacm.R#L272-L298) writes “not detected” on the days between them that have no entry. So the days at the desk may have become days at sea. The public tables do not show which step wrote them. Where an analysis of the center's 79 drifting recorders took up to a year, such days are marked `na`, also at these nine
- **Five recorders in the Gulf of Maine, one of them with two entries, 4,075 rows, handed in through PARS. Here months without a single recording became months without whales.** At all six the rows begin or end on the very day of one of a few recordings that lie far from all others: 26 and 27 October 2022, before the recorders went out, or 3 and 4 March and 9 April 2024, about when they were taken up. In the months between these and the others the [AEON archive](../../SOURCES.md#s-aeon-aeon-recordings) has no recording of them. At the entrance of the Gulf the recorder of 13 February 2023 is listed with “not detected” for fin whales on all 109 days from 26 October 2022 to 11 February 2023. The recorder that was there until 10 February 2023 has fin whales on 106 of 108 of these days. The rows are of seven codes, right whales among them, and at one recorder of sperm whales, porpoises and dolphins. **Without them fin whales are heard at the five on 65 to 87% of the days, with them on 50 to 67%**
- **29 others, 2,286 entries.** Five of them also have whales, certain or possible, outside their monitoring dates, most of all `WHOI_NJ_202007_NJATL`, `WHOI_CA_202202_CASF` and `NAVFAC_NC_201710_HATB`. There the dates of the recorder may be wrong and not the entries

[check-days.R](days-without-recorder/check-days.R) compares each day with the dates of its recorder and shows all three groups. It needs dplyr, readr and jsonlite, reads the two files of a folder and changes nothing ([its test](days-without-recorder/test-check-days.R)).

## Small steps for others

- [ ] 10 min: Compare the later and the earlier recorder at AEON2 and AEON3 on the days before 13 February 2023, as above for the entrance.
- [ ] 15 min: Run the check in R on a table that you load anew, and compare with [recorders.csv](days-without-recorder/recorders.csv). Has anything been put right since?

## What is not sure

- We go by `monitoring_start_datetime` and `monitoring_end_datetime` in the same tables. Where these are wrong, the entries may be right.
- Makara itself is not public.
- Inside the monitoring dates the 79 drifting recorders have an entry on 2,762 of 13,957 days (recorder, code and day). For 517 pairs of recorder and code only days with whales are listed, for 697 one single day without. So a day without an entry is no day without whales.

## Checked before

- An agent of @lemonleks (GPT-6.3 Astra) counted the public tables again with its own program. The totals held. It corrected the groups and the explanation, which said more than the tables show.
