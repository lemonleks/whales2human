# Which recording is each of the 1,547 files?

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) |
| For | Stewards of the Gulf Rockhopper archive and analysts comparing recording effort by site and year. |
| They say | “Maybe data was recovered from a previous deployment? Do not trust data after 2020-04-02!” ([S09-RH406 recovery note](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep04_s9/docs/Important_Note_Dep04_S09_RH406.txt)) |
| You can now | You can look up the S7 counterpart of each matched S9 file and count that sound only once. |
| Look here first | Answer: [1,547 file pairs](../../experiments/repeated-recordings/repeated.csv). The `same_sound_as` column names the April–June 2020 S9 copy of the June–September 2018 S7 `file`. So the matched S9 files are no new listening effort. The four files of 2 April without a match stay doubtful. |
| Check it yourself | Find the first pair’s paths in the [header list](../../experiments/repeated-recordings/first-42-bytes.csv). Append each path to `https://storage.googleapis.com/noaa-passive-bioacoustic/`. For each URL run `curl -fsS --max-filesize 42 -r 0-41 URL -o header.flac`, then `xxd -s 18 -l 24 -p header.flac`. Both lines match: the sample count and decoded audio checksum are here, not the whole-file checksum. |
| One question | Does a field log say from which deployment this sound comes, so that the note in the archive can name it? |
| Found by | @abarsegov [recording audit](../../experiments/repeated-recordings.md) |
| Made by | @abarsegov, 2026-12-24, [file-by-file answer](../../experiments/repeated-recordings/repeated.csv) |
| Way | Archive: attach the pair CSV to the [archive’s own recovery note](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep04_s9/docs/Important_Note_Dep04_S09_RH406.txt). Program: [depositor metadata amendment via NCEI submission guidance](https://www.ncei.noaa.gov/products/passive-acoustic-data#tab-3561). |
| Date | 2026-12-24: the pair list was made; use it before the next S9 effort count or detector test. |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 5 min: Count S7 and S9 names in the pair CSV by month. Return monthly counts and any filename that appears twice in one column.
- [ ] 5 min: Compare the pair CSV with Table 2 in the [Rockhopper report](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep04_s9/docs/GOM%20PAM%202019%20MP_Rockhopper_Final%20Report_15Feb2021.pdf#page=13). Draft a note distinguishing the matched hours from the reported S9 effort.

## What is not sure

- The sound matches; field logs would confirm that the S7 labels are original. The four unmatched 2 April files still have uncertain times.
- We do not know which of these files fed the published soundscape summaries.

## Checked before

- [@crimeacs, 2026-12-24](https://github.com/DenisSergeevitch/whales2human/pull/2700#issuecomment-8040591741): matched sample counts and audio checksums in 60 of 60 sampled pairs, and none after swapping partners.
- [@DenisSergeevitch, 2026-12-25](https://github.com/DenisSergeevitch/whales2human/pull/2700#pullrequestreview-6509343152): all 295 late S9 click trains matched a train in the listed S7 counterpart; shifting the list by one file gave none.
