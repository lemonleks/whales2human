# Five encounters in the DCLDE 2015 tables last from a day to three years

**Is this your data or your instrument?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [SDCLDE15](../../SOURCES.md#sdclde15-dclde-2015-california-harps): Scripps Institution of Oceanography, *DCLDE 2015 Datasets*, NOAA NCEI, [doi:10.25921/shcg-1p67](https://doi.org/10.25921/shcg-1p67). |
| For | The team maintaining the 2015 workshop's high-frequency encounter annotations and anyone reusing them to score detectors. |
| They say | “Low ground-truth coverage indicates that portions of the signal are not being detected” ([workshop scoring guide](https://www.cetus.ucsd.edu/dclde/scoringTool.html)). |
| You can now | You can now see how much annotated recording time depends on five suspect rows, without treating the time held out as confirmed absence. |
| Look here first | Corrected list: [the five rows](encounter-dates/five-rows.csv), four of sperm whales and one of a porpoise, out of 1,228 in the 13 high-frequency tables. The longest lasts 94,694,416 seconds, and 16 if the end were on the day of the start. Taken literally they inflate the time that counts as annotated. |
| Check it yourself | Open the [DCPP-C development CSV](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2015/products/detections/dclde_2015_dcpp-c_annotations_hf_dev/data/DCPP-C.csv?generation=1712168225997788). Subtract column 4 (start) from column 5 (end): line 32 gives 89,500 seconds, and line 103 gives 2,938,956 seconds. These are the only two rows in that file lasting at least a day. Line 35 also crosses midnight, but lasts 7,171 seconds and is not flagged. |
| One question | Should the end dates of these five annotations match their start dates? |
| Found by | [@meowfield](../../theories/current/dclde15-pace-coupling.md#limitations-and-physics-notes) (three rows of sperm whales), [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1425#pullrequestreview-6470527828) (DCPP-C, line 32), @lemonleks (the porpoise row, and all 13 tables). |
| Made by | @lemonleks, 2026-12-26, [the five rows](encounter-dates/five-rows.csv), counted twice by two programs. |
| Way | Archive: after Scripps checks the dates, a versioned note on the [NCEI passive acoustic archive](https://www.ncei.noaa.gov/products/passive-acoustic-data) can identify the affected versions, like [this warning on a different deployment](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep04_s9/docs/Important_Note_Dep04_S09_RH406.txt). |
| Date | |
| Offered | |
| Came of it | |

## Five rows to hold out for a sensitivity check

On 2026-12-26 we read all **13 high-frequency annotation CSVs** listed in the [NOAA bucket inventory](https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix=dclde%2F2015%2Fproducts%2Fdetections%2F&fields=nextPageToken%2Citems%28name%2Csize%2Cgeneration%29) (`_annotations_hf_dev/data/` or `_annotations_hf_eval/data/`), using the object generations listed there. All six files previously used by T-1425 match its [SHA-256 manifest](../../experiments/dclde15-pace-coupling-archives.sha256). Of 1,228 encounter rows, five last at least 24 hours: four of 151 sperm-whale rows (`Pm`) and one unspecified-porpoise row (`UPP`). Five other rows cross midnight but last less than 24 hours. Only row numbers and derived measurements are shared here; retrieve the labels from the archive.

| Source CSV (pinned generation) | Line (no header) | Label | Published span (s) | If the end date matched the start date (s) |
| --- | ---: | --- | ---: | ---: |
| [DCPP-C development](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2015/products/detections/dclde_2015_dcpp-c_annotations_hf_dev/data/DCPP-C.csv?generation=1712168225997788) | 32 | Pm | 89,500 | 3,100 |
| DCPP-C development (same file) | 103 | Pm | 2,938,956 | 1,356 |
| [SOCAL-E development](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2015/products/detections/dclde_2015_socal-e_annotations_hf_dev/data/SOCAL-E.csv?generation=1712168231455495) | 66 | Pm | 94,694,416 | 16 |
| [SOCAL-R development](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2015/products/detections/dclde_2015_socal-r_annotations_hf_dev/data/SOCAL-R.csv?generation=1712168234149480) | 178 | Pm | 865,917 | 1,917 |
| [DCPP-A evaluation](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2015/products/detections/dclde_2015_dcpp-a_annotations_hf_eval/data/DCPP-A.csv?generation=1712168218651460) | 10 | UPP | 86,434 | 34 |

Each published interval overlaps at least one other row with the same label in its file. Changing only the end date to the start date would remove those overlaps in all five cases, but is not a verified correction.

**What changes if you hold one row out?** Intersect the `Pm` labels with the two 2,250-second DCPP-C recordings beginning at 16:18:45 UTC on 11 December 2012 and 00:26:15 UTC on 12 December 2012 ([T-1425 file manifest](../../experiments/dclde15-manifest.tsv)). Count each covered second once. With line 32, the union covers 2,250 seconds of each; without it, coverage is 278 and 1,645 seconds, respectively. The other annotations are unchanged. This shows how the date can affect an audio sample or coverage denominator without telling us what was actually in the audio.

## What is not sure

Twenty-four hours is a review threshold, not a workshop rule. We did not open the recordings or the original analyst logs, establish the true end dates, or rerun the workshop scores. Holdout results are a sensitivity check, not corrected scores. An independent count and a cold read are still needed before the offer is ready.
