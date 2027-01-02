# Clock variation in Hawaii detector yield

Can the detector's alarm yield in the far-Hawaii minute table be compared across UTC clock periods after accounting for place, date, and NOAA's other-species-overlap flag? The alarm count is not a count of confirmed codas, and the species flag does not identify the source of any alarm.

The frozen test in [T-2031](../../experiments/within-place-clock-yield.md) is unresolved. After the planned exclusion, the full design has rank 43 of 67; without clock terms it has rank 41 of 64. The clock terms add only two of three required dimensions, so the planned omnibus test is not estimable. All 40 place × date cells cover one UTC half-day, with sessions that cross midnight split by date. The identifiable contrasts are 06:00–12:00 versus 00:00–06:00, found only at place 4 on 3 September 2017 (77 versus 360 minutes), and 18:00–24:00 versus 12:00–18:00. The comparison between half-days is aliased.

[#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764) produced the S08-derived HICEAS 2017 minute table using the detector from [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539). A new plan should keep sessions together across UTC midnight and include 06:00–12:00 minutes at several places with coverage connecting both half-days. The detector table lacks linked minute-level noise measurements and verified alarm sources.
