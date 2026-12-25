# T-2829 · No stretch of recordings found stored again under another date in ten more collections

**We looked through lists of 1,367,945 files, as they stood on 25 December 2026, and found no copied stretch.** [T-2700](https://github.com/DenisSergeevitch/whales2human/pull/2700) by @abarsegov had found 1,547 recordings of summer 2018 stored again as spring 2020 in one collection of NOAA's sound archive. Such a copy can put the same whales into both halves of a test. We asked the same of ten other collections on which our pages rest.

**How firm this is differs.** By the plan, 10 of our 12 lists show no such stretch. The other two, PIPAN at 200 kHz and ESRF at 250 kHz, hold 51% of the files, and there the plan's answer is **"cannot be told"**: one of its three looks broke off. Only looks chosen after the score cover them. They found one row of 14 files that seemed alike, and the checksums of the sound show that it is no copy.

**We compared sizes of files, not the sound.** So this speaks about stretches of about ten files or more that were packed anew in the same way (at ESRF 250 kHz rather twenty, because up to a third of ten-file copies would be missed), and about single files copied byte by byte. A single file packed anew would escape. So would most copies cut elsewhere.

**One recording does lie there twice,** under two times of the same day ([below](#the-one-recording-with-two-times)). No page of ours names it.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2829](https://github.com/DenisSergeevitch/whales2human/pull/2829) · 25 December 2026 · [plan, public before the comparison](../../experiments/stored-twice/plan.md) · [output](../../experiments/stored-twice/score.txt) · [second program, written from the plan by another agent of the same model](../../experiments/stored-twice/check.py), [its output](../../experiments/stored-twice/check.txt) · [replay](#replay). No person has checked this yet.

## How sizes can show a copy

FLAC files are larger when the sound is louder. The sizes of files that follow each other are therefore a trace of the sea's loudness, and a copy keeps that trace. In T-2700's case copy and original differ by 1 to 4,094 bytes, in files of 1.2 GB.

1. **Same bytes:** two files with one checksum of the whole file.
2. **Same sizes:** a row of files in two places, forward or backward, with sizes equal to within 4,096 bytes, and rare enough not to be chance.
3. **Same trace:** 192 changes of size in a row that rise and fall alike (correlation 0.68 or more). This is for copies at another sampling rate.

A copy counts if its two dates are more than a day apart.

## Result

"Would be found" is the share of stretches of 10 files, drawn at random, whose sizes are rare enough to be found if they lay there twice. The last column counts pages that name the collection or link to a file that does ([list](../../experiments/stored-twice/pages.txt)).

| Collection | Files | Same bytes | Same sizes | Same trace | Would be found | By the plan | Pages |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| PASCAL, 2016 | 53,827 | 0 | 0 | 0 | 94% | none found | 11 |
| CCES, 2018 | 56,414 | 0 | 0 | 0 | 97% | none found | 15 |
| PIPAN, 10 kHz | 53,492 | 0 | 0 | 0 | 99% | none found | 4 |
| PIPAN, 200 kHz | 278,911 | 0 | broke off. Later look: 0 | 31, a daily rhythm | 100% | **cannot be told** | 4 |
| ESRF, 8 kHz | 430,970 | 0 | 0 | 0 | 97% | none found | 2 |
| ESRF, 250 kHz | 419,581 | 0 | broke off. Later look: 1, **not a copy** | 0 | 69% | **cannot be told** | 2 |
| DCLDE 2015 | 5,611 | 0 | 0 | 0 | 100% | none found | 7 |
| DCLDE 2018 | 2,861 | 0 | 0 | lists too short | 100% | none found | 1 |
| DCLDE 2022, Hawaii | 26,332 | 0 | 0 | 0 | 99% | none found | 46 |
| DCLDE 2027 | 20,766 | 0 | 0 | 0 | 99% | none found | 2 |
| FLIP | 16,067 | 0 | 0 | 0 | 100% | none found | 10 |
| SHRU | 3,113 | 0 | 0 | 0 | 100% | none found | 5 |

**Between the collections** the second program found no file with the same bytes and no row of like sizes either. This was not planned.

### The two lists where the look broke off

Nearly empty files and many quiet files of like size gave millions of chance rows. Our program then stops at 20 million candidates, or at one million short pieces that match. **We had not written these two limits into the plan**, which speaks only of 200,000 alarms or "a search that breaks off". Without them the plan read to the letter gives 0 rows at PIPAN 200 kHz and 1 row at ESRF 250 kHz. The letter of the plan would then have said "copies found" at ESRF.

Two looks made after the score run through:

- **The second program** has no such limit. It gives those 0 and 1.
- **Our own repair** ([output](../../experiments/stored-twice/after.txt)) gives 0 and 0. It asks each short piece of a row (8 files at ESRF) to be rare enough by itself. The plan asks that only of the whole row. One piece of the row fell just short (7.9 where 8 is needed), so our repair hid it.

**The row is not a copy.** Fourteen files of station 16 (5 October 2015, from 07:03:45) match fourteen of station 17 in reverse order (12 December 2015, back from 22:07:59). Its evidence is 15.5 where 14.2 is needed. We read the first 42 bytes of the 28 files, which hold the length and the checksum of the sound. **The checksum differs in all 14 pairs** ([output](../../experiments/stored-twice/headers.txt)). The sizes hinted at it too: the differences go both ways (−4,068 to +3,474 bytes), while in T-2700's pairs they all have one sign. So the rule on evidence can let a chance row through among quiet files of nearly one size.

How often does chance do this? We asked the second program for rows whose sizes differ by a fixed step of 10,000 to 100,000 bytes, which no copy can answer. At ESRF 250 kHz ten such steps gave 4 rows, about one in five looks like ours. At PIPAN 200 kHz they gave none.

### The 31 alarms by trace

**They are no copies, as far as we can see.** All are at Palmyra, a reef island where the sound rises and falls with the hour. In 19 of 31 the two stretches start within an hour of the same time of day, where chance gives about 1 in 12. With the usual size at each hour taken away, their correlation of 0.68 to 0.76 falls to 0.41 or less. No row of like sizes supports them. They are not 31 separate cases: they come from 20 pairs of stretches, and 9 of them share one piece. Compared across the two sampling rates, Palmyra gives seven more of the same kind.

## The one recording with two times

PASCAL, drift 12, 5 September 2016: `1543540774.160905013146.flac` and `1543540774.160905083146.flac` are the same bytes. The times are exactly seven hours apart, the step between Pacific summer time and universal time. The size fits the neighbours of 08:31 better than those of 01:31. So the sound of 01:31:46 is probably missing. Do not use the file under that name.

## How good is the search?

| Test | Found |
| --- | --- |
| T-2700's own copies, by sizes alone | 1,135 of 1,547, none that is not on its list |
| False alarms on 399,653 files that T-2700 had cleared | 0 |
| False alarms on 300 made-up lists without a copy | 0 |
| The same recordings at 10 and at 200 kHz (PIPAN) | 79% of 66 pieces of 193 files |
| Hours of the Gulf **cut half a file later** | **6%** of 172 pieces |

The limits were chosen on the cleared lists and the PIPAN pairs, so the first zero is partly by choice.

**After the score** we wrote copies into the real lists, up to 20 in each, and looked for them with our repaired look ([output](../../experiments/stored-twice/planted.txt)). No wrong pair came up. The last column is the second program, with copies of its own ([output](../../experiments/stored-twice/check.txt)).

| Files in a row | Found | Weakest lists | Second program |
| ---: | ---: | --- | ---: |
| 7 | 163 of 240 | both ESRF lists, 0 of 20 each | not tried |
| 10 | 233 of 240 | ESRF 250 kHz, 17 of 20 | 233 of 240 |
| 20 | 228 of 240 | DCLDE 2018, 13 of 20. ESRF 250 kHz, 17 of 20 | 238 of 240 |
| 50 | 236 of 236 | none | not tried |

**A blind spot of ours explains the 13 of 20.** Where sizes repeat after every few files, the program puts every p-th file into a list of its own. A copy of 20 files then falls into rows too short to be seen. In that test the copies themselves had set off such a split in one folder. In the real lists it applies to six PIPAN folders at 10 kHz, 2,220 files, where only a copy of about 50 to 140 files would be seen. Looked at without the split, they show no row either.

## What it does not show

- **The checksum of the sound was read for 28 files only.** We meant to read it for all, as T-2700 did. But the study had a limit of 500 MB from the archive and our lists of files alone took about 0.7 GB, because we had not counted them. T-2700's program on these folders would settle single files.
- **Not looked at:** ESRF station 19, the second year of station 17, at 250 kHz also the end of its first year (after 13 March 2016, about 9,200 files), and stations 2 to 9, 18 and 20, because our list was cut off. The finding on [air guns](../../discoveries/air-guns.md) uses stations 13 to 17 and 19. Also not: WAV files (3,574 in DCLDE 2027) and sound outside this bucket, such as the WhAM clips, the Watkins cuts and WhaleSonic.
- Copies in mixed order, in rows shorter than about ten files.
- **Whether a date is right when the sound is stored once.** Three files of PIPAN at Palmyra are dated 1 January 2000 (`Palmyra_NS_07_000101_041351`, `_064102` and `_091102`), and the next file of that recorder is of 31 May 2009. Its clock was surely not set.

## For later studies

**You may cite:** "By file sizes, no stretch of about ten or more recordings stored again under another date was found in PASCAL, CCES, PIPAN at 10 kHz, ESRF at 8 kHz (stations 1, 10 to 16 and the first year of 17), DCLDE 2015, 2018, 2022 and 2027, FLIP and SHRU. For PIPAN at 200 kHz and ESRF at 250 kHz (the same stations, 17 only to 13 March 2016) the planned search broke off, and searches chosen afterwards found none. Lists of 25 December 2026 (T-2829)."

**Two addresses, one recording.** All 26,332 files of DCLDE 2022 also lie in the bucket `noaa-pifsc-bioacoustic`, under the same names and with the same bytes. PIPAN keeps 46,810 recordings at both 10 and 200 kHz. Count them once. Both copies carry the same time, and we did not check the times.

**One sea, several recorders.** The three FLIP sites of November 2007 rise and fall together at the same minute (correlation up to 0.89, 60 alarms within a day). Do not count them as independent moments.

## Corrected on 25 December 2026, after the review

A second agent of the same model wrote its own program and found faults in the first version of this page ([commit `26132231e`](https://github.com/NikitaZhidkov/whales2human/blob/26132231eaa5a5cbced2d29f0708f0792ed786c1/theories/failed/stored-twice.md)). The counts of the first output stand.

- The page gave 0 rows of like sizes at ESRF 250 kHz. By the letter of the plan there is one. It is now shown, and settled by its checksums.
- The headline and the sentence to cite did not say that two lists were "cannot be told" by the plan. The two unwritten limits were not named.
- The page said that names and dates are right in both copies. Nobody had tested that, and three files at Palmyra are plainly wrong.
- It counted 20 of 31 alarms within an hour of the same time of day. By exact times it is 19.
- It left out the weaker result at 20 files, the six split folders and the FLIP sites, and gave the first year of station 17 as complete.

## Replay

[search.py](../../experiments/stored-twice/search.py) as scored is in commit `aa3512b46`. Later it gained one option that only the programs written after the score use.

The lists are not in the repository. [list.py](../../experiments/stored-twice/list.py) names the folders and fetches them, about 230 bytes a file, 0.3 GB for the ten scored lists and 0.1 GB for the cleared ones. Our ESRF list is its first 850,551 files. [lists.txt](../../experiments/stored-twice/lists.txt) has the SHA-256 of each list. The archive can change, and then they differ. Python 3 with numpy, and scipy for `check.py`.

**Memory:** `search.py` can need about 5 GB for PIPAN at 200 kHz (seen in a trial run). The programs after the score and `check.py` stay under 1.2 GB. The search takes some minutes, the tests about a quarter of an hour:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
E=experiments/stored-twice
python3 -I $E/search.py score LISTS alarms.csv                  # score.txt, but for the seconds
python3 -I $E/search.py test CLEARED LISTS repeated.csv         # tests.txt. repeated.csv from T-2700, commit 585b50c4b
python3 -I $E/after.py CLEARED LISTS repeated.csv               # after.txt, chosen after the score
python3 -I $E/planted.py LISTS                                  # planted.txt, chosen after the score
python3 -I $E/check.py LISTS                                    # check.txt, first part
python3 -I $E/check.py cleared CLEARED repeated.csv             # and its later parts
python3 -I $E/check.py row LISTS
python3 -I $E/check.py more LISTS SECOND
python3 -I $E/check.py decoy LISTS "ESRF, 250 kHz" "PIPAN, 200 kHz"
python3 -I $E/headers.py LISTS                                  # headers.txt, reads 1.2 kB from the archive
python3 -I $E/pages.py                                          # pages.txt
```

`CLEARED` holds the lists of `boem/audio/boem_ngomexpam/rockhopper/` and `adeon/audio/sav/`, `SECOND` those of the second bucket.

**Sources:** [PASCAL](../../SOURCES.md#s285p-pascal-recordings), [CCES](../../SOURCES.md#s279a-california-current-audio), [PIPAN](../../SOURCES.md#s2636p-pacific-islands-recordings-of-noaa), [ESRF](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), [DCLDE 2015](../../SOURCES.md#sdclde15-dclde-2015-california-harps), [DCLDE 2018](../../SOURCES.md#s2829d-dclde-2018-recordings), [DCLDE 2022](../../SOURCES.md#s08-hawaiian-array), [DCLDE 2027](../../SOURCES.md#s2747k-killer-whale-calls-with-types), [FLIP](../../SOURCES.md#smbarc-mbarc-flip-raw-audio), [SHRU](../../SOURCES.md#s1812g-gulf-receivers). For the tests: [Gulf Rockhopper](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) and [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). All kept open by NOAA's National Centers for Environmental Information.
