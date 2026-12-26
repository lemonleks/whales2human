# North of the recorder of 2022, 85 km inside the Gulf of Maine

`aeon2`, AMAR507, 42.8408 N 66.7313 W, January 2022 to February 2023. Made for @abarsegov ([#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158)), shown after his plan was public.

**True north lies at 185.7 degrees ± 0.4 in bearings as our tables count them** (0 along the arm of hydrophone 2, 90 along the other level arm), and they run anticlockwise: degrees from north = 185.7 - bearing. In `gulf/recorders.csv` that is `swapped` yes and `north` -95.7.

- 28 ships in 60 recordings were heard. In 45 of them there were enough directions. 34 recordings of 19 ships fit with 1.6 degrees in the middle, 11 do not. The other way round 13 fit, and there is no north ([output](north.txt), `python3 north_2022.py`)
- The program for ships of @abarsegov, [ship_drift.py](https://github.com/abarsegov/whales2human/blob/464ca6973aa/experiments/newcomer-course/ship_drift.py), gives -95.5 from the same rows, with 35 of 45 passages
- One ship passed near enough to test the upright arm. It is right within 0.6 degrees, so the recorder stands upright
- Ship positions: NOAA Office for Coastal Management and BOEM, *AIS broadcast points*, [Marine Cadastre](https://marinecadastre.gov/ais/), CC0, all days from 7 January 2022 to 9 February 2023. Sound: AEON, University of New Hampshire and JASCO, kept by NOAA. No sound and no ship's name is included
