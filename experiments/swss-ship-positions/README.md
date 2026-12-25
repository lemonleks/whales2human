# T-2744 · These sperm whale positions are the ship's

24 December 2026 · @NikitaZhidkov with Claude Code (Opus 5.6) · [#2744](https://github.com/DenisSergeevitch/whales2human/pull/2744) · a source note. An agent did this work. No person has checked it.

**In short.** Two open tables from the Gulf of Mexico list 2,734 sightings of sperm whales, often several within minutes, with six decimals of a degree. They look perfect for asking how far apart whales are. But 2,621 of the 2,734 positions (96%) lie within 150 m of the ship the observers stood on, at that very moment. Nearly all the others do too, once a wrong clock on three days is allowed for. **Do not use them for the distance between whales, for who is beside whom, or for the path of a whale.** They can still serve for when whales were seen and how many.

The animals' own positions were worked out by the team, and the archive's field list names columns for them. They are not in the open copy.

## The tables

The Sperm Whale Seismic Study (SWSS) watched whales from the 60 m research ship *Gyre*. Two of its tables are on OBIS-SEAMAP and GBIF, CC BY 4.0: [trackings 2002 to 2004](https://doi.org/10.82144/5775aa7d) (number 904) and [sightings 2005](https://doi.org/10.82144/5ffaa682) (number 905). The ship's own log, one position a minute, is [NCEI accession 0045995](https://www.ncei.noaa.gov/archive/accession/0045995). Full credits: [S2744W](../../SOURCES.md#s2744w-swss-notes-made-from-the-ship).

## What we measured

[ship.py](ship.py) puts each sighting beside the ship's position at the same moment.

| Year | Sperm whale rows | Within 150 m of the ship | Median distance |
| --- | ---: | ---: | ---: |
| 2002 | 976 | 938 (96.1%) | 34 m |
| 2003 | 577 | 517 (89.6%) | 36 m |
| 2004 | 515 | 515 (100%) | 31 m |
| 2005 | 666 | 651 (97.7%) | 33 m |
| All | 2,734 | 2,621 (95.9%) | 34 m |

- **34 m is as close as this test can see.** The log has three decimals of a degree. That rounding alone can move a point by up to 74 m.
- **It is not chance.** Move the clock of the sightings by one hour and the median is 4 to 5 km. Move it by 5 or 6 hours and it is 9.5 to 22 km. At most 0.6% of rows are then within 150 m.
- **Most exceptions are a slow or fast clock.** 108 of the 113 rows farther than 150 m fall on 5 July 2002, 5 July 2003 and 5 June 2005. One shift for each of those days (−280, −170 and +110 seconds) puts them on the ship's track. The clock was wrong for only part of a day: 24 rows of the first two days fit without the shift and not with it, so the program counts 2,705 rows after the shift. Five rows fit neither way, all of June 2005: one is 177 m from the ship, four are 3 to 18 km away. We do not know why.
- **What a distance between two rows really is.** Take two rows that follow each other within two minutes (770 pairs). The median distance between them is 93 m. In the same time the ship sailed 96 m.

GBIF gives an uncertainty of 0.11 m for each of these positions. That describes the decimals, not the distance to a whale.

## The whales' positions did exist

- In 2002 the observers read distance and bearing from their binoculars. With the ship's position this "produced a latitude and longitude fix for each animal" ([Year 1 report](https://espis.boem.gov/final%20reports/3041.pdf#page=48), page 37).
- In 2003 range and bearing were taken for each sighting ([Year 2 report](https://espis.boem.gov/final%20reports/3005.pdf#page=76), page 65). The report counts 579 sightings of sperm whales on that cruise. The open table has 577 rows for 2003.
- Duke University's field lists for [904](https://web.archive.org/web/20260306054831/https://seamap.env.duke.edu/dataset/904/html) and [905](https://web.archive.org/web/20250721184828/https://seamap.env.duke.edu/dataset/905/html) name bearing and also `lat_animal` and `lon_animal`, "Latitude of animals" and "Longitude of animals". They say that the public gets only time, position, species and counts, and that other fields should be asked of the data provider.

## What we do not know

- **Whether those columns are filled in, and for which rows.** We have seen their names, not their contents. The same page says a "Complete Set of Dataset" file holds all fields. We did not get it: Duke's pages did not open for our program on 24 December 2026.
- **Whose position the small-boat table gives.** [Trackings 2004 to 2005](https://doi.org/10.82144/636c368f) (number 912) came from a sailing boat. Its [field list](https://web.archive.org/web/20260313015528/https://seamap.env.duke.edu/dataset/912/html) has a bearing but no animal position, and its places are rounded to about 1 km. We found no log of the boat to compare with. Treat it as the boat's position until somebody shows otherwise.
- **How far off the whales were.** Observers could see to about 12 km.

The table of [photographed whales](https://doi.org/10.82144/1ff88c37) (number 910: 749 photographs, 275 labels, 103 days) was not tested here. The [final report](https://espis.boem.gov/final%20reports/4444.pdf) says that each photograph got its position from a handheld GPS or the ship's GPS (page 175), so it is where the photographer was.

## What would make the tables useful

Range and bearing, or the two animal columns, for the rows of 904 and 905. A first check is then easy: they should lie kilometres from the ship's track, not on it. We contacted nobody. Requests are kept together in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). Expect many rows of the same whale: the archive warns that ships often followed the whales they had seen.

## Earlier work here

@zelibobi4's open [#1991](https://github.com/DenisSergeevitch/whales2human/pull/1991) already lists tables 904, 910 and 912 and compares their dates and labels. @loglapa's [Gulf search](../paired-minimum-archive.md) links the photo table. Neither looks at whose position is given. The [satellite tags](../../SOURCES.md#s2418g-satellite-tagged-whales-of-the-gulf-of-mexico) of the same study (T-2418, T-2496, T-2551, T-2593) are positions of whales, and nothing here touches them.

## Two leads found on the way

The [Mariana satellite tags](../../SOURCES.md#s2744m-satellite-tags-of-the-mariana-islands) include two sperm whales followed for the same ten days of 2016, but far apart and without depth or sound. The photo table above is the other.

## How this was done

There was no plan before the count. An agent met the pattern while looking for data, and this is a clean recount by a second program.

## Repeat it

Python 3.11 or later, nothing to install, about 35 MB. Keep the files outside the repository.

```sh
D="$(mktemp -d)"
N=https://www.ncei.noaa.gov/data/oceans/archive/arc0062/0045995/1.1/data/0-data/NOAA_PROJECT_0440
for f in 01_STAG02/01_Habitat_Char/01_Flow_thru_TS/s2s 05_STAG03/05_Habitat_Char/05_Flow_thru_TS/s3s \
         06_STAG04/06_Habitat_Char/06_Flow_Thru_TS/s4s 08_STAG05/08_Habitat_Char/08_Flow_thru_TS/s5s; do
  curl -fsS --retry 3 "$N/${f}_underway.txt" -o "$D/${f##*/}_underway.txt"
done
G='https://api.gbif.org/v1/occurrence/search?limit=300'
for o in 0 300 600 900 1200 1500 1800; do
  curl -fsS --retry 3 "$G&offset=$o&datasetKey=aa0272db-f7cc-401f-8573-25cc4fc8ac65" -o "$D/904-$o.json"
done
for o in 0 300 600; do
  curl -fsS --retry 3 "$G&offset=$o&datasetKey=c1d556df-be28-49c0-8c56-fb78ff2ce986" -o "$D/905-$o.json"
done
python3 -I experiments/swss-ship-positions/ship.py "$D"
```

The program prints [output.txt](output.txt) exactly. It checks the SHA-256 of the four logs. GBIF pages change with every request, so for them it hashes only the fields used, and says `DIFFERS` if GBIF has changed the tables.

Method: rows of *Physeter macrocephalus*. Time is UTC: as printed in 904, from `eventTime` in 905 (5 hours after the local time given there). The ship's position is a straight line between two log lines at most 10 minutes apart. Distance is along a sphere. The shift for a day is the one within 10 minutes, in steps of 10 s, with the smallest median distance; shifts under 60 s are left out. The program prints no position.
