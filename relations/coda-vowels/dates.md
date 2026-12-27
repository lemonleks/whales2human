# The right day for 310 of the 1,097 vowel pairs in the coda vowel table

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S58B](../../SOURCES.md#s58b-spectral-labels), [S19A](../../SOURCES.md#s19a-retagged-deployment) |
| For | Researchers joining coda vowels to depth, movement or other recordings by day. |
| They say | `tagondt`: “The datetime of when the DTAG was placed on the whale for the recording pertaining to the second coda in a sequence.” ([README of the deposit](https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md)) |
| You can now | You can now tell a swapped calendar date from a correct one by matching the coda ID to the tag table. |
| Look here first | Function: [a small program](dates/join-dates.py) that writes the old and the right dates of each pair beside each other, for `focal-coarticulation-metadata.csv`. In 310 pairs on seven tags day and month have changed places, `2015-02-03` for 2 March 2015. It writes dates only and leaves both inputs untouched. |
| Check it yourself | In [your table](https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/focal-coarticulation-metadata.csv) the first pair is `prevcodanum` 4985, `codanum` 4986, with `tagondt` 2015-02-03. In the [retagged table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) the rows with `codaNUM2018` 4985 and 4986 have `Date` 02-03-2015, day first. For all pairs, with both files beside the program: `python3 -I join-dates.py focal-coarticulation-metadata.csv dswp-2014-2016-retagged-maor-2025.csv new-dates.csv` begins with `Changed 310/1097 rows on 7 tags`. |
| One question | Would you rather have the right dates as a second table beside the file, or as a new version of the file itself? |
| Found by | @antonakulov, [date audit](../../theories/current/coarticulation-depth-audit.md#4-data-integrity-findings-in-focal-coarticulation-metadatacsv). |
| Made by | @lemonleks, 2026-12-26, [the program](dates/join-dates.py). |
| Way | Archive: [OSF file revision](https://help.osf.io/article/387-files#File-Versions-on-OSF-Projects-Only-X6X7e). All our questions to this team go together [through #26](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038469100), and @vsem-azamat [collects them there](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7970625241). No second conversation. |
| Date | 2027-02-19: [OSF projects become read-only](https://help.osf.io/article/759-details-of-osf-projects-transition). |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 2 min: Does your own study read the dates of S19A? Compare the day of each of its 3,933 rows, as your program has it, with [encounters.csv](../../tools/encounters.csv). All should agree. A program that reads the month first gets 1,021 of them wrong. And 52 rows of `sw133a` have no time of day for the tag.

## Five-minute check

Save [`focal-coarticulation-metadata.csv` (S58B)](https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/focal-coarticulation-metadata.csv) and [`dswp-2014-2016-retagged-maor-2025.csv` (S19A)](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) in a working folder outside this repo. Save [the script](dates/join-dates.py) beside them. Run with Python 3.11 or newer:

```sh
python3 -I join-dates.py focal-coarticulation-metadata.csv dswp-2014-2016-retagged-maor-2025.csv date-sidecar.csv
```

In the first data row (`4985`, `4986`), all six date comparisons go from `2015-02-03` to `2015-03-02`. The two files match their [S58B](../../SOURCES.md#s58b-spectral-labels) and [S19A](../../SOURCES.md#s19a-retagged-deployment) ledger checksums. The join found all 1,139 distinct IDs once in S19A and reproduced the [published audit's](../../theories/current/coarticulation-depth-audit.md#4-data-integrity-findings-in-focal-coarticulation-metadatacsv) 310 changed pairs on seven tags. Keep the generated CSV local; the source tables have no separate dataset terms listed.

The script joins `prevcodanum` and `codanum` separately to `codaNUM2018`. It interprets S19A `Date` as day-month-year (including `מרץ` and `מאי`), then adds `TsTo` and `Duration` to tag-on to get the click dates, allowing for midnight. Missing or non-unique IDs, unknown date formats, clock-time mismatches over 1 ms, and dates inconsistent with the tag-on date or its month/day swap stop the run before writing the CSV.

## What is not sure

The tag table is not an independent clock. A calendar repair cannot prove time of day. [Table 2 uses elapsed seconds](https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/PhonologyCodaVowel.R), so this repair is for joins, not a change to that result.

S19A is missing the tag-on time of day for 52 coda references on `sw133a`; for those references the script uses S58B's time of day only to determine whether a click crosses midnight.
