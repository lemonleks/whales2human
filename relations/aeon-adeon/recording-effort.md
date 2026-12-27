# 447 files without sound in the 512 kHz recordings of ADEON and AEON

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) |
| For | ADEON and AEON data stewards and analysts counting listening time from the 512 kHz stream. |
| They say | For the whole deployment at Wilmington, 10 November 2018 to 24 October 2019, all frequencies and all channels: `"Quality": "Good"` ([metadata in the archive](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/wil/adeon_wil_amar504.1.512/metadata/adeon_ar040_wil.amar504.1.512-metadata.json), `DATA_QUALITY`) |
| You can now | You can take these files out of the listening time of the 512 kHz stream. They are no times without whales. |
| Look here first | Corrected list: [447 files that hold one value from beginning to end](recording-effort/files-without-sound.csv), 440 times zero and seven times 192, together 24,200.5 seconds (6.7 hours). 430 of them are from ADEON at Wilmington (AMAR504). At the end stand 22 more files in which 35 to 100% of the tenths of a second hold one value only. |
| Check it yourself | Save the [zero example](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/wil/adeon_wil_amar504.1.512/audio/AMAR504.20181113T025359Z.flac) and [nonzero example](https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon5/aeon_aeon5_amar501.1.512000/audio/AMAR501.20210715T124140Z.flac). Run `ffmpeg -hide_banner -i FILE -af astats -f null -` on each. `Min level` and `Max level` both print `0.000000` for the first file and `49152.000000` for the second. FFmpeg shifts the stored 24-bit value 192 left by 8 bits in its 32-bit samples. |
| One question | Can the archive mark these 447 files as unusable for listening effort? |
| Found by | @abarsegov [archive audit](../../experiments/repeated-recordings.md#the-landers-off-the-east-coast). @DenisSergeevitch [saw five checksums that are not those of silence](https://github.com/DenisSergeevitch/whales2human/pull/2700#pullrequestreview-6501143672), @abarsegov [decoded them](https://github.com/DenisSergeevitch/whales2human/pull/2700#issuecomment-8056123915): the value 192 throughout. |
| Made by | @abarsegov, 2026-12-25, the first 444. @lemonleks, 2026-12-26, [the full list](recording-effort/files-without-sound.csv) with three more and the 22. |
| Way | Archive: [NCEI passive acoustic archive](https://www.ncei.noaa.gov/products/passive-acoustic-data), a note beside the recordings. Then the help desk of the [AEON data portal](https://eos.unh.edu/aeon/data/aeon-data-portal). |
| Date |  |
| Offered | |
| Came of it | |

**At Wilmington it is always the last file of the hour.** All 430 begin at 53 minutes and 59 seconds. That is 5% of the 8,352 files of this slot. They come in every month and at every hour of the day, mostly alone. The 41,765 files of the other five slots all have sound: each is 20 MB or larger, a silent one is 0.1 MB.

## Small steps for others

- [ ] 15 min: We searched files under 1 MB in the folders at 512 kHz. Decode a random hundred of the larger ones and count the tenths of a second in which every sample is the same.

## What is not sure

- The public copies cannot show whether the loss occurred during recording or export. The timetable alone does not explain it, because 7,922 files of the same slot have sound.
- This list does not tell whether another sample-rate stream was usable at the same time.

## Checked before

- [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/2700#pullrequestreview-6509343152): the checksums of the 444 files of the first list.
- An agent of @lemonleks that knew only this page counted anew and found three more. The [first audit](../../experiments/repeated-recordings.md#the-landers-off-the-east-coast) asked for one value only among sounds that occur twice.
