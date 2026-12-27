# 340 of the 345 days with killer whales in NOAA's map of whale sounds are days with pilot whales at the same recorder

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S-PACM](../../SOURCES.md#s-pacm-noaas-daily-sperm-whale-detections), here the tables of killer whales and pilot whales |
| For | The keepers of the Passive Acoustic Cetacean Map, and everybody who wants to know where killer whales are heard in and near the Gulf of Maine. |
| They say | “Killer whale vocalizations cannot be reliably distinguished from pilot whale vocalizations that are detected by the same detector” ([JASCO for Canada's east coast, 2018](https://publications.gc.ca/collections/collection_2021/rec-cer/NE22-4-215-eng.pdf#page=64), which therefore counted only calls that a person had checked) |
| You can now | You can look at five entries of the map before somebody counts them as places of killer whales: the recorders of the University of New Hampshire in the Gulf of Maine from December 2022 to February 2024. |
| Look here first | Corrected list: [counts for each recorder](killer-whale-days/same-days.txt). The five have 339 of the 345 days, and on every one of them pilot whales are listed too. At the entrance of the Gulf killer whales stand on 210 of 373 days, and the columns of the two whales are the same on each day. |
| Check it yourself | In bash: `S=https://passiveacoustics.fisheries.noaa.gov/pacm/data; diff <(curl -s $S/kiwh/detections.csv \| grep AEON1-NEC-LF \| cut -d, -f5,6) <(curl -s $S/pilot/detections.csv \| grep AEON1-NEC-LF \| cut -d, -f5,6) && echo the same` prints `the same`. |
| One question | Do the notes behind these days (time and type of each call, what a person checked) name two whales, or one class “pilot or killer whale”? |
| Found by | @lemonleks, while counting [entries outside the monitoring dates](days-without-recorder.md) |
| Made by | @lemonleks, 2026-12-27, with [this program](killer-whale-days/same_days.py). An agent with GPT-6.3 Astra counted again and corrected it |
| Way | Submission: the [PARS team](https://passiveacoustics.fisheries.noaa.gov/pars/guide/contact.html) handles [corrections by the submitter](https://passiveacoustics.fisheries.noaa.gov/pars/guide/instructions.html#data-corrections). After the answer about [days without a recorder](days-without-recorder.md), not together with it. |
| Date | |
| Offered | |
| Came of it | |

## Is that unusual?

- **For killer whales, yes.** NOAA's [assessment](https://media.fisheries.noaa.gov/dam-migration/71-killerwhale-f2014july-508-1-.pdf) calls them “uncommon or rare” in the U.S. Atlantic and says that the same may be true for eastern Canada. The two recorders with 239 of the 339 days lie in Canadian waters
- **For the map, yes.** We compared every pair of whales in its twenty tables ([end of the output](killer-whale-days/same-days.txt)). Of whales with at least 20 days only one more never comes alone: True's beaked whales, 33 days, all of them with goose-beaked whales too

## Small steps for others

- [ ] 15 min: Do you know the calls of killer whales? Listen to a day of summer 2023 at the entrance of the Gulf. The recordings are in [this folder](https://console.cloud.google.com/storage/browser/noaa-passive-bioacoustic/aeon/audio/aeon1-nec/aeon_aeon1-nec_amar700.1.16000/audio) of the archive, ten minutes each, with day and hour in the name. Say which day, which minute and what you hear.

## What is not sure

- **Two whales on the same days are no proof of a mistake.** The table has one entry for a day, not the time of a call. Nobody of us has listened to these days, and killer whales may well have been there on some.
- The report of JASCO is about other recorders. The five here were analysed by detector and by hand, as the table says, and we do not know which class the detector had.
- The map gives out copies of its days on request. So here are counts and a program, no list of days.
