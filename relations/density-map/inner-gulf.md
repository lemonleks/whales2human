# Near Jordan Basin sperm whales were heard mostly in spring in 2024 and 2025, and Duke's map 8.1 has most of them in September

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S-PACM](../../SOURCES.md#s-pacm-noaas-daily-sperm-whale-detections), [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) |
| For | Modellers of whale density on the U.S. East Coast who look for data outside summer, and those who read [Duke's sperm whale map 8.1](https://seamap.env.duke.edu/models/Duke/EC/) by month for the Gulf of Maine. |
| They say | “The survey effort available to us covered the entire study area primarily in summer, making it difficult to model seasonal dynamics with high confidence.” ([report 8.1, p. 65](https://seamap.env.duke.edu/seamap-models-files/Duke/EC/Sperm_whale/v8.1/SPWH_v8.1_report.pdf#page=65)) |
| You can now | You can set the map of each month beside the days on which sperm whales were heard at four fixed places of the Gulf, 2022 to 2026, and at three of them beside whales followed within 5 km. |
| Look here first | Picture: [five places by month, the days with whales and the map](https://github.com/lemonleks/whales2human/blob/f5a411b948/experiments/whales-per-area/spring-2025/five-places.png). Bars are days on which sperm whales were heard at any distance, the line is the density on the map. At the entrance of the Gulf and 85 km inside, both are high in summer. In Jordan Basin most days with whales are from April to June, because of 2024 and 2025, and the map has most whales in September. The bars of the fourth place, the western end of Georges Basin, are [not confirmed by the sound](https://github.com/lemonleks/whales2human/blob/f5a411b948/experiments/whales-per-area/georges/README.md): leave them out. |
| Check it yourself | In NOAA's [table of days](https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv) (6 MB) keep `species` SPWH and `deployment_id` UNH:UNH_GOM_202504_HF_AEON4. `presence` is y on 28 of 31 days in May 2025 and on 0 of 30 in September 2025. At this place version 8.1 has 0.0035 whales per 100 km² in May and 0.0223 in September ([cut-out](https://github.com/lemonleks/whales2human/blob/f5a411b948/experiments/whales-per-area/map.csv), Jordan Basin, months 5 and 9). |
| One question | Would a series like this be useful to check the months of the inner Gulf in the next version, as you did with recorders for baleen whales? |
| Found by | @lemonleks, first in [whales per area](https://github.com/lemonleks/whales2human/blob/f5a411b948/experiments/whales-per-area/README.md), then [tested on days that we had not opened](https://github.com/lemonleks/whales2human/blob/f5a411b948/experiments/whales-per-area/spring-2025/README.md). @yesetsissenov worked out the season at the [entrance of the Gulf](../../experiments/aeon-season/README.md) before. |
| Made by | @lemonleks, 2026-12-27, [days by place, year and month](https://github.com/lemonleks/whales2human/blob/f5a411b948/experiments/whales-per-area/spring-2025/five-places.txt) and [minutes of whales followed by month](https://github.com/lemonleks/whales2human/blob/f5a411b948/experiments/whales-per-area/counted/months.csv) |
| Way | Program: the report of the map invites questions and feedback to its first two authors on [page 1](https://seamap.env.duke.edu/seamap-models-files/Duke/EC/Sperm_whale/v8.1/SPWH_v8.1_report.pdf#page=1). |
| Date | 2027-03-31: Duke's [grant for whale density in the Atlantic](https://scholars.duke.edu/grant/294754) ends. |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 15 min: Do the check above for Jordan Basin in 2024, `deployment_id` UNH:UNH_GOM_202403_HF_AEON4-JOB. On how many days of April and May are there whales, on how many of August and September?
- [ ] 60 min: The same months of 2022 to 2024 for fin or humpback whales, where the table has the low frequencies (`fin`, `humpback` instead of `sperm`). Does their map have the months right?

## What is not sure

- **Not every year is like that.** On the same dates of each year, 15 April to 30 June and 1 July to 15 September, 77 days each, the table has whales near Jordan Basin on 8 and 6 days in 2022, on 6 and 14 in 2023, on 28 and 7 in 2024 and on 49 and 3 in 2025. Our own programs followed whales there on 31 and 17 days in 2022 and on 13 and 20 in 2023. So 2023 is the other way round.
- **One place.** We had named a second one, the western end of Georges Basin, from this table alone. Then we listened to that recorder: on 43 days with whales in the table we follow none. In the same months of 2023 we follow one on 11 of 19 such days at the entrance and in Jordan Basin, with equal listening on 4 of 19 ([comparison](https://github.com/lemonleks/whales2human/blob/f5a411b948/experiments/whales-per-area/georges/confirmed.txt)). Farther east in Georges Basin the map seems right: [Nolan and others](https://doi.org/10.1121/10.0037993) found sperm whales "with a mean percent presence of 87%" from June to November 2023, and the map has 3 to 5 times as many whales in these months as in the others.
- **2024 and 2025 rest on this table alone,** their sound is not open yet. For 2025 we had written down what we expected before we opened the days, but we had seen the first eight days of that recorder. A day with whales in the table can mean whales too faint for us: at the entrance in spring 2024 we follow one on 4 of 54 such days, in Jordan Basin in the springs of 2022 and 2023 on 6 of 11.
- A day with whales is not a number of whales. A whale far away counts like one beside the recorder. Recorders and analyses changed between the years.
- The map is a mean of 1998 to 2019. The whales may have changed since.
- Whales may click more in one season than in another. No distance of ours was checked with a whale whose place was known.
