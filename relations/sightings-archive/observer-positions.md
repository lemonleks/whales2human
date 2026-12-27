# The public coordinates of sighting tables 904 and 905, at GBIF and OBIS, are those of the ship and not of the whales

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S2744W](../../SOURCES.md#s2744w-swss-notes-made-from-the-ship) |
| For | People who curate or model Gulf of Mexico sperm whale sightings from the Sperm Whale Seismic Study. |
| They say | “OBIS-SEAMAP restricts the attributes available to the public to date/time, lat/lon and species names/counts only.” ([904 field list](https://web.archive.org/web/20260306054831/https://seamap.env.duke.edu/dataset/904/html)) |
| You can now | You can now keep the reported group sizes from 904 and 905 without treating the ship's positions as whale locations. |
| Look here first | Answer: [the public tables beside the ship's log](../../experiments/swss-ship-positions/README.md#what-we-measured), Gulf of Mexico, 2002 to 2005. Of 2,734 rows of sperm whales 2,621 lie within 150 m of the ship at the same moment. Use the group sizes where they are given, not as a count of different whales. Use the places as those of the ship. |
| Check it yourself | Find [`904_10`](https://api.gbif.org/v1/occurrence/3090125956/verbatim) in your export. In the [ship log](https://www.ncei.noaa.gov/data/oceans/archive/arc0062/0045995/1.1/data/0-data/NOAA_PROJECT_0440/06_STAG04/06_Habitat_Char/06_Flow_Thru_TS/s4s_underway.txt), interpolate between 12:28:03 and 12:29:04 UTC on 2004-05-28. At 12:28:39 the public point is about 14 m from the ship. |
| One question | Should the public coordinates of 904 and 905 be described as places of the observing ship rather than of the animals? |
| Found by | [@NikitaZhidkov](../../experiments/swss-ship-positions/README.md) |
| Made by | [@NikitaZhidkov](../../experiments/swss-ship-positions/README.md#repeat-it), 2026-12-24, [replay and counts](../../experiments/swss-ship-positions/output.txt). |
| Way | Archive: [OBIS-SEAMAP metadata update with the provider](https://web.archive.org/web/20260318051056/https://seamap.env.duke.edu/content/provider_faq); Archive: [OBIS data-quality report if the public mirror still differs](https://manual.obis.org/gethelp.html). |
| Date | 2026-12-24: the replay records the public copies it used. |
| Offered | |
| Came of it | |

Suggested catalog note: Public coordinates in 904 and 905 generally locate the observation vessel. Keep sighting times and group sizes. 82 of the 2,734 rows have no group size, and an empty one is not a count of one. On 2002-07-05, 2003-07-05 and 2005-06-05 some times are off by minutes. The date of `905_518` is probably one day early. It has 8 June 2005, 19:02:54 local time, which is 9 June, 00:02:54 UTC, and the ship was 18 km away then. A day later, 10 June, 00:02:54 UTC, the ship was 48 m away. `905_94`, `905_95` and `905_96` stay 2.6 to 4 km away and are not explained. Do not use the coordinates as individual tracks, distances between whales, or whale locations for habitat models.

## What is not sure

Some rows do not match at the printed time. The animal fields are listed but may not be filled. Repeated sightings can count the same whale more than once.
