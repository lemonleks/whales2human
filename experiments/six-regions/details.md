# Details of the test in four more regions

1 January 2027 · @Tenischev with Claude Code · [Page](../../discoveries/four-regions.md) · [Plan](plan.md) · [The look before it](look.md) · [The count](new/count.txt) · [Taking out](new/count_clean.txt) · [Waves and dates](waves_clean.txt)

Old is version 3, new is the newest version. Ranges hold 95 of 100 in 10,000 draws of weeks of a recorder. A line is confirmed if the loudness follows (.15 or more) and at most half as much stands at twice the delay ([louder_too.py](../california-four/louder_too.py)). Half-minutes with a row of equal steps of strength 4.41 or more are out as a ship's ([ship_rows.py](../california-four/ship_rows.py)).

## Recorders

| Region | Deployment | Depth, m | With whales | Quiet | The former from ... to |
| --- | --- | ---: | ---: | ---: | --- |
| American Samoa | amsam_a_01 | 750 | 30 | 5 | 21 Jul 2023 to 3 May 2024 |
| Blake Plateau | wat_bp_02 | 961 | 30 | 5 | 12 Jul 2017 to 8 Jun 2018 |
| Onslow Bay | uswtr06e | 952 | 17 | 3 | 19 Aug 2011 to 1 Dec 2011 |
| Onslow Bay | uswtr07e | 914 | 13 | 2 | 15 Jul 2012 to 17 Sep 2012 |
| Point Sur | ps02 | 1,390 | 4 | 0 | 1 Feb 2007 to 6 Mar 2007 |
| Point Sur | ps05 | 833 | 3 | 1 | 8 Aug 2008 to 27 Nov 2008 |
| Point Sur | ps06 | 1,386 | 2 | 0 | 19 Apr 2009 to 27 Apr 2009 |
| Point Sur | ps07 | 847 | 1 | 0 | 10 Jun 2009 to 10 Jun 2009 |
| Point Sur | ps08 | 843 | 2 | 0 | 30 Oct 2009 to 14 Nov 2009 |
| Point Sur | ps09 | 837 | 7 | 1 | 16 Mar 2010 to 4 Oct 2010 |
| Point Sur | ps11 | 850 | 4 | 2 | 1 Feb 2012 to 28 Mar 2012 |
| Point Sur | ps12 | 1,412 | 7 | 1 | 13 Dec 2011 to 5 Mar 2012 |

At Blake Plateau the ground is taken 20 m under the microphone (941 m). All 140 recordings could be read, and all have the MD5 of the archive. Names, sizes and SHA-256: [table](new/islands-recordings.csv.gz).

## Finding, each cut

"Less" gives the half-minutes that the judge confirms at a delay 73 ms later, where the line claims nothing.

| Recordings | Half-minutes, old | New | More, less those, of 100 | Lines confirmed, old | New | More, equally reliable |
| --- | ---: | ---: | --- | --- | --- | --- |
| **the test** | 995 less 18 | 1,624 less 24 | +63.8 (+42.2 to +93.2) | 1112 of 1983 = 56.1 | 2143 of 3011 = 71.2 | +63.2 (+42.0 to +91.0) |
| American Samoa | 279 less 1 | 521 less 3 | +86.3 (+57.1 to +136.9) | 282 of 554 = 50.9 | 579 of 913 = 63.4 | +86.7 (+57.7 to +136.7) |
| Blake Plateau | 226 less 14 | 332 less 6 | +53.8 (+7.3 to +150.5) | 264 of 601 = 43.9 | 482 of 613 = 78.6 | +46.9 (+3.4 to +125.3) |
| Onslow Bay | 145 less 0 | 302 less 3 | +106.2 (+45.1 to +236.1) | 152 of 297 = 51.2 | 361 of 530 = 68.1 | +108.3 (+33.9 to +236.8) |
| Point Sur | 345 less 3 | 469 less 12 | +33.6 (+12.0 to +81.4) | 414 of 531 = 78.0 | 721 of 955 = 75.5 | +31.0 (−2.7 to +83.1) |
| with the half-minutes of ships | 1,081 less 18 | 1,753 less 32 | +61.9 (+40.8 to +90.5) | 1225 of 2313 = 53.0 | 2486 of 3580 = 69.4 | +62.2 (+41.4 to +89.8) |
| a line may have as much at twice the delay | 1,397 less 20 | 1,679 less 31 | +19.7 (−1.7 to +46.0) | 1672 of 1983 = 84.3 | 2257 of 3011 = 75.0 | −13.4 (−35.7 to +34.6) |

| Without one region | More, of 100 |
| --- | --- |
| American Samoa | +54.8 (+29.2 to +94.0) |
| Blake Plateau | +66.5 (+43.4 to +99.3) |
| Onslow Bay | +56.4 (+33.9 to +86.6) |
| Point Sur | +80.0 (+51.1 to +121.6) |

**Ships.** 3,621 half-minutes have a line of either version, 257 are out as a ship's, 58 would be by lot. 20 have under 30 sounds and cannot be asked. They stay in.

**Only the best line of each half-minute** (asked for by @vivogf on T-5021):

| | Old | New |
| --- | --- | --- |
| all regions | 964 of 1667 confirmed = 57.8 | 1560 of 2033 confirmed = 76.7 |
| American Samoa | 273 of 524 confirmed = 52.1 | 501 of 720 confirmed = 69.6 |
| Blake Plateau | 207 of 445 confirmed = 46.5 | 314 of 377 confirmed = 83.3 |
| Onslow Bay | 142 of 258 confirmed = 55.0 | 294 of 392 confirmed = 75.0 |
| Point Sur | 342 of 440 confirmed = 77.7 | 451 of 544 confirmed = 82.9 |

**Quiet recordings:** 20 recordings. Version 3 has no line, the newest version 3 in two half-minutes, none confirmed.

## Taking out, each cut

Clicks of 18 dB or more in one piece of each recording, without the half-minutes of ships. Of the 120 recordings 89 were cleaned: those where version 3 or the newest version has five lines or more, ships' lines included (`LINES` in [read4.py](../echo-version-4/read4.py)), and the piece is the one with the most lines. In two of them every line of this piece is in a half-minute of a ship: American Samoa, 21 July 2023, 22:00, and Onslow Bay, 1 December 2011, 00:20. They have nothing to say here, so 87 recordings are left, in 75 weeks of a recorder. Step 1 uses all 120, in 96 weeks. "Net" is the gain at a confirmed line less the gain 40 ms later, which is the mark.

| Recordings | Clicks at confirmed lines | Gone, old | New | Net | Lost at no line, old | New | By chance at a line |
| --- | ---: | --- | --- | --- | --- | --- | ---: |
| **the test** | 12,207 | 31.3 (21.5 to 45.0) | 37.4 (27.8 to 51.0) | +5.2 (+2.6 to +9.3) | 0.8 (0.2 to 1.5) | 1.0 (0.4 to 2.0) | 35 of 100 |
| American Samoa | 6,322 | 13.7 (3.6 to 18.1) | 21.6 (12.9 to 29.2) | +6.3 (+3.3 to +16.3) | 1.1 (0.1 to 2.5) | 1.5 (0.1 to 3.2) | 39 of 100 |
| Blake Plateau | 1,768 | 45.2 (17.2 to 66.9) | 53.7 (20.7 to 76.4) | +7.4 (−2.3 to +16.4) | 0.5 (0.1 to 1.4) | 0.6 (0.1 to 1.6) | 38 of 100 |
| Onslow Bay | 1,131 | 48.6 (4.5 to 63.0) | 50.5 (13.8 to 70.5) | +5.6 (+1.9 to +13.6) | 0.3 (0.0 to 0.8) | 0.3 (0.0 to 0.7) | 21 of 100 |
| Point Sur | 2,986 | 54.0 (38.8 to 65.3) | 56.0 (42.0 to 66.7) | +2.8 (−1.7 to +11.7) | 0.5 (0.2 to 1.0) | 1.0 (0.3 to 1.8) | 31 of 100 |
| without `p_amsam_a_01_20240313_042000` | 10,480 | 35.5 (25.0 to 46.0) | 42.4 (32.2 to 52.2) | +6.7 (+3.3 to +10.5) | 0.7 (0.2 to 1.5) | 1.0 (0.4 to 2.0) | 34 of 100 |
| without American Samoa | 5,885 | 50.3 (37.6 to 59.9) | 54.3 (41.3 to 64.5) | +4.6 (+1.2 to +9.1) | 0.5 (0.2 to 0.8) | 0.7 (0.3 to 1.1) | 31 of 100 |
| without Blake Plateau | 10,439 | 29.0 (19.0 to 43.5) | 34.6 (25.6 to 48.3) | +4.8 (+2.2 to +9.6) | 0.8 (0.2 to 1.7) | 1.1 (0.3 to 2.2) | 35 of 100 |
| without Onslow Bay | 11,076 | 29.6 (19.3 to 44.3) | 36.0 (26.2 to 50.6) | +5.3 (+2.5 to +10.2) | 0.9 (0.2 to 1.7) | 1.2 (0.4 to 2.3) | 37 of 100 |
| without Point Sur | 9,221 | 24.0 (14.6 to 38.4) | 31.3 (21.8 to 46.9) | +6.2 (+3.5 to +11.6) | 0.8 (0.2 to 1.8) | 1.1 (0.2 to 2.3) | 37 of 100 |

The recording that is left out by name has the most such clicks. "By chance" counts how many other clicks stand at a line when it is moved aside by eight delays.

**Strange clicks** that we laid into the sound were counted in the first count only, with the half-minutes of ships still in. Of faint ones in the places of echoes 28.7 of 100 were lost with the old version and 16.6 with the new one (−12.2, −15.8 to −8.7), of loud ones 2.5 and 2.8 (+.3, −.4 to +1.1).

## Waves

Days of one recorder are compared with each other. The plan gives one number a vote: all lines, newest version, steepness, without the half-minutes of ships. A [second program](recount_waves.txt) gives the same for all lines. The rows with ships still in are the first public count and stand here only as history.

| Lines | Version | Recorder-days | Steepness | Chance | Height | Chance |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| all lines, without ships | old | 49 | +0.24 | 0.065 | +0.15 | 0.173 |
| all lines, without ships | new | 48 | +0.26 | 0.050 | +0.22 | 0.089 |
| confirmed lines only, without ships | old | 42 | +0.31 | 0.039 | +0.32 | 0.031 |
| confirmed lines only, without ships | new | 45 | +0.25 | 0.066 | +0.21 | 0.101 |
| all lines, as first counted, ships still in | old | 53 | +0.17 | 0.127 | +0.14 | 0.181 |
| all lines, as first counted, ships still in | new | 50 | +0.32 | 0.020 | +0.16 | 0.151 |
| confirmed lines only, as first counted, ships still in | old | 46 | +0.24 | 0.073 | +0.28 | 0.048 |
| confirmed lines only, as first counted, ships still in | new | 48 | +0.26 | 0.054 | +0.18 | 0.139 |

## Distance and ground, without a vote

| Region | Middle distance, old | New | Over 3 km, old | New | Whales that can be used for the ground, version 1 | Newest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| American Samoa | 2.4 km | 3.8 km | 41 of 100 | 57 of 100 | 3 of 5 followed | 2 of 6 |
| Blake Plateau | 2.5 km | 2.6 km | 29 of 100 | 38 of 100 | 3 of 14 followed | 0 of 5 |
| Onslow Bay | 2.4 km | 2.9 km | 33 of 100 | 47 of 100 | 0 of 0 followed | 1 of 2 |
| Point Sur | 3.2 km | 3.5 km | 62 of 100 | 64 of 100 | 8 of 13 followed | 8 of 13 |

Beyond 3 km our distance was never borne out ([T-2975](../../discoveries/distil-echoes.md)). The ground was read with ships still in, because whales are followed over whole recordings.
