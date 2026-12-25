# Plan: is a stretch of recordings stored again under another date?

Owner @NikitaZhidkov, with a Claude Code agent. 25 December 2026. Written before any two files of the archives below were compared.

## Question

[T-2700](https://github.com/DenisSergeevitch/whales2human/pull/2700) by @abarsegov found 1,547 recordings of summer 2018 stored again as spring 2020 in one collection of NOAA's open sound archive. Such a copy can put the same whales into both halves of a test. T-2700 has read three collections (the Gulf's Rockhopper recorders, ADEON and AEON). **Do the other collections on which our pages rest hold such copies?**

**Closest result:** T-2700. We share none of its recordings, except for the tests of the method. Its program compares the checksum of the decoded sound, 42 bytes a file. It says itself that a copy at another sampling rate or cut elsewhere would escape.

## Changed before the start: no sound and no headers are read

We meant to read those 42 bytes here too. **We cannot, by our own fault.** This study had a limit of 500 MB from the archive. Our lists of files alone took more than that, about 0.7 GB by our estimate (with the ADEON and Gulf lists for the tests), because we had not counted them and one list was fetched twice. We stopped all downloads. So this plan uses only the lists: name, size and MD5 of each file. It asks nothing more of the server.

This is a weaker look than T-2700's. **It finds stretches of files, not a single copied file that was packed anew.**

## Data

Lists of files in the bucket `noaa-passive-bioacoustic`, fetched on 25 December 2026 between 02:22 and 02:40 UTC. SHA-256 of our lists: [lists.txt](lists.txt).

**Rule for the archives:** each collection of recordings in this bucket that `SOURCES.md` names, that a page in `discoveries/` or `theories/` names or links to, and that T-2700 has not read. FLAC files only.

| Collection | FLAC files | Pages that name it or link to a file that does |
| --- | ---: | ---: |
| PASCAL, drifting recorders, 2016 | 53,827 | 11 |
| CCES, drifting recorders, 2018 | 56,414 | 15 |
| PIPAN, Pacific Islands, copies at 10 kHz | 53,492 | 4 |
| PIPAN, the same recorders at 200 kHz | 278,911 | 4 |
| ESRF, eastern Canada, 8 kHz and 250 kHz | 850,551 | 2 |
| DCLDE 2015, California | 5,611 | 7 |
| DCLDE 2018, Atlantic and Gulf | 2,861 | 1 |
| DCLDE 2022, ship's array off Hawaii, 2017 | 26,332 | 46 |
| DCLDE 2027, killer whales and Cape Cod Bay | 20,766 | 2 |
| FLIP, California | 16,067 | 10 |
| SHRU, Gulf of Mexico | 3,113 | 5 |

[pages.py](pages.py) makes the list of pages. A name is no proof that a page used the sound.

**Left out, openly:**

- **ESRF station 19, stations 2 to 9 and 18 and 20, and part of 17.** The list was cut off when we stopped. The finding on air guns uses stations 13 to 17 and 19, so one of its six stations is not looked at.
- **WAV files** (3,574 in DCLDE 2027). Their size tells only their length.
- **Sound outside this bucket** with ten or more pages: the WhAM clips (no dates), the Watkins cuts (excerpts of tapes) and WhaleSonic in Norway. None gives a list with sizes that follow each other by the clock.

## Already seen

File names, counts, smallest, middle and largest size in some folders, and which recordings of PIPAN exist at both 10 and 200 kHz (46,810 with the same start). For those pairs we also compared sizes, to test the method. No comparison between different dates or places was made in any collection of the table.

## Three looks

FLAC packs loud sound into larger files. So the sizes of files that follow each other are a trace of how loud the sea was, and a copy keeps that trace.

Files are put in the order of the clock in their names, folder by folder.

1. **Same bytes.** Two files with the same MD5 and size. Files smaller than a tenth of the middle size of their folder are counted apart: they hold hardly any sound, and empty files are alike.
2. **Same sizes.** The same sound packed anew has nearly the same size: in T-2700's 1,547 pairs the difference is 1 to 4,094 bytes, in files of 1.2 GB. We look for files that follow each other in two places, forward or backward, with each pair of sizes within 4,096 bytes. **A row of such files counts only if its sizes are rare enough.** For each file we take itself and the 50 files before and after it, and the share of them with a size within 4,096 bytes. Its evidence is minus the log10 of that share. The evidence of a row is the sum over its files, taken at each of the two places, and the smaller sum counts. Needed: log10(number of files in the collection, squared) + 3, and on average at least 1 a file. Rows shorter than 4 are not looked for. If there are too many short chance rows, the shortest is 8, then 12.
3. **Same trace.** This look is for a copy at another sampling rate or cut elsewhere. Take the change of log(size) from file to file, in pieces of 192 changes, one piece after the other, and replace them by the normal scores of their ranks. Compare each piece, forward and turned round, with every place in the collection. An alarm is a correlation of 0.68 or more. If a recorder changes between long and short files, sizes repeat after p files (correlation of the changes over 0.6 at the smallest such p from 2 to 48). Then every p-th file makes a list of its own, here and in look 2.

**A copy under another date** needs starts more than a day apart, or a name without a clock. Pairs within a day are counted apart: neighbours hear the same ship, and PIPAN is stored at two rates.

## Decision

For each collection:

- **Yes, copies found:** at least one alarm by same bytes or same sizes. The files are listed by name.
- **Suspicion:** alarms by the trace only. We look at the sizes of both stretches, side by side, and say what we see.
- **No stretch found:** no alarm in any look. This excludes copies only of the lengths and kinds that the tests below show to be found.
- **Cannot be told:** too many chance rows (over 200,000 alarms or a search that breaks off), or a look that could not have found a copy: fewer than half of drawn stretches of 50 files would give enough evidence.

Beside each verdict stands how good the look was in that collection: the share of 300 stretches of 10, 20 and 50 files, drawn at random, that carry enough evidence to be found if they lay there twice.

**If one is found:** name the pages that use one of the files, and rerun their published command without the copies if it is short. Dated notes only on this contributor's own merged pages, others are named in the result. A copy cannot be proved here without the checksum in both files. The page then says "likely" and gives the command.

## Tests before the score

[tests.txt](tests.txt), from `search.py test`. Lists that T-2700 has cleared, pairs that are known to be the same recording, and made-up lists.

| Test | Found or alarmed |
| --- | --- |
| T-2700's own copies, S7 of 2018 as S9 of 2020: sizes only, mixed order | 1,135 of 1,547 pairs, and no pair that is not on its list |
| **False alarms:** 69,371 other files of the Gulf and 330,282 files of ADEON at SAV, where no checksum repeats | 0 and 0 |
| **False alarms:** made-up lists without a copy, with slow loudness, a tide and ships | 0 of 300 |
| Made-up, same sound packed anew, 6, 10 and 20 files in a row | 28, 100 and 100 of 100 |
| Made-up, packed in another way, 200, 400 and 1,000 files in a row | 32, 79 and 90 of 100 |
| Real pairs at **another sampling rate**: PIPAN at 10 and at 200 kHz | 79% of 66 pieces, at 8 of 9 deployments |
| Real files **cut half a file later** (Gulf hours joined in pairs) | 6% of 172 pieces |

**So a copy cut elsewhere is mostly missed,** and a "no" does not speak about it. The limits (4,096 bytes, 192 changes, 0.68, 1 a file) were chosen on these same cleared lists and pairs, so the zeros on cleared lists are partly by choice. The made-up lists were not used to choose them, except for a few trial runs.

**Planted artefacts:** quiet recorders at 512 kHz give files of nearly one size, and recorders that change between long and short files give a repeated pattern. Both made thousands of false alarms in ADEON until the evidence rule and the split into every p-th file were added.

## What it cannot show

- A single file, or a few, copied and packed anew. T-2700's program on these folders would settle that.
- Copies cut into pieces of another length, or put in mixed order in stretches shorter than the needed row.
- Whether the date in a name is right when the sound is stored once.
