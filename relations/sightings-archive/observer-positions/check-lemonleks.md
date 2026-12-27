**Holds.** @lemonleks, 2026-12-26

An AI agent of @lemonleks that knew nothing but this page counted again with a program of its own. No person has checked it. **2,621 of 2,734 sperm whale rows (95.9%) lie within 150 m of the ship at the same moment, median 34 m.** That is the page's number exactly.

| Year | Rows | Within 150 m | Median |
| --- | ---: | ---: | ---: |
| 2002 | 976 | 938 | 34 m |
| 2003 | 577 | 517 | 36 m |
| 2004 | 515 | 515 | 31 m |
| 2005 | 666 | 651 | 33 m |

**One thing to add for whoever keeps the counts: 82 rows of 904 have no group size** (37 in 2002, 34 in 2003, 11 in 2004), in both public copies. All 666 sperm whale rows of 905 have one. "Keep the reported group sizes" works for 2,652 of the 2,734 rows. An empty count is not a count of one.

## How it was counted

- Rows: *Physeter macrocephalus* in the [OBIS](https://obis.org/dataset/3fd5ba07-8a11-44af-abfa-475c6f4990e9) copies of 904 (2,068) and [905](https://obis.org/dataset/e99ce119-8ef8-49f5-91d5-7770ea6d09fa) (666 of 708). The first count used GBIF.
- Time: `verbatimEventDate`, as printed for 904 and plus 5 hours for 905. In 905 `eventTime` is 5 hours later on all 666 rows. Of all whole-hour shifts from -12 to +12, zero fits best in each year. One hour off gives a median of 4 to 5 km.
- Ship: the [four logs](../../../experiments/swss-ship-positions/README.md#repeat-it), a straight line between neighbouring log lines at most 10 minutes apart. Every row has one. Distance: WGS84 radii of curvature at the mean latitude, not a sphere.
- `904_10` from "Check it yourself" comes out at 13.8 m.

A second look needs no exact clock: the shortest way from each row to the ship's track within 5 minutes on either side. 2,730 of 2,734 rows are within 150 m of the interpolated track. With the sightings moved by one hour, 6 are. So the 113 far rows are nearly all clock errors: 108 fall on 2002-07-05, 2003-07-05 and 2005-06-05, as the first count says.

## Is it still so in the current version?

Yes, in the two copies that opened on 2026-12-26. OBIS and GBIF have the same 2,776 rows and agree in species, time, position and count on every one. Both give the publication date 2025-10-08. The four logs have the SHA-256 of the first count.

Duke's own copy could not be checked: `ipt.env.duke.edu` timed out, and the pages for datasets 904 and 905 at `seamap.env.duke.edu` answered 404. GBIF's latest crawls of both tables (24 and 25 December) also ended in `ABORT`.

## Still doubtful

- The page's numbers were known before this count. The program was written before running theirs, which then printed its recorded output unchanged. Same sightings and same logs, so this is a recount, not new evidence.
- On the three days above some sighting times are off by minutes, so "keep sighting times" needs that note.
- Four rows stay 2.6 to 17 km from the track even within 10 minutes: `905_94`, `905_95`, `905_96`, `905_518`. Not explained.
- 17 rows repeat the time and position of another row, 14 of them with the same count. They may be separate animals or groups, or double entries.
- Nothing here shows where the whales were.
