# Can a frequency band recover more of the archive's short excerpts?

2027-01-01 - @ivanbaluta - exploratory methods test. Base `a51690aabe`.

The closest result is [#1684](../watkins-table.md). We reuse its waveform links on the same [21 October 1991 tape as #4615](../caller-evidence/README.md#replay) and ask whether peaks at 6-12 kHz find more linked windows than simple broadband loudness peaks at the same review budget. The band is a fixed way to suppress low-frequency sound and lies above the 1.2-4.5 kHz used for these [waveform links](../watkins-table/pipeline/recuts.py). The alternative is that the archive already favors loud material. Broadband includes the alignment band. Even an apparent advantage could reflect editing, noise or the playback clock.

## What is available

Use [S63W](../../SOURCES.md#s63w-watkins-database), William A. Watkins and colleagues, WHOI and the New Bedford Whaling Museum, via the SoundWave repack. Personal and academic use only. Publish aggregate checks only. The source list, link structure, times, file checksums, headers and earlier results have been examined. No scores from this comparison have been seen.

One reused date, no fitting or held-out encounter. Different long cuts may overlap on the original tape. No independent field clock, caller, listener, source or echo assignments are available. This is offline retrieval after a whole file is available. No past behavior, prediction horizon or response is scored. Use header units throughout given the [time-base discrepancy](../w01-watkins-gap/README.md#time-base).

- Pin [recuts.csv](../watkins-table/recuts.csv) to SHA-256 `a7016ed64eacf1cc5649b5b7988407296a50e9c57d4671d8bfe31fff9197ec95` and the [input list](../w01-watkins-gap/inputs.sha256) to `e214b99364c8447061390c63b8207a26a3680bb2e5afea8c59ca1facb1c15635` after CRLF to LF conversion. Check original FLAC bytes against that list.
- Take rows with a starting with 91003. Parents are the four keys in a but never b, in lexical order A-D. All four must be distinct mono PCM16 files of N = 1,459,200 frames at F = 81,920 Hz. Use all direct links from these parents. Each must be a full wave match at speed 1 with shared_s equal to seconds_b. From #1684's time in b = speed times time in a plus start, the window in a is [-start, seconds_b - start) seconds. Compute both sample bounds by exact decimal multiplication by F and round up. Require 14, 17, 9, 30 windows respectively with 70 different children, in bounds, disjoint within each file and each shorter than 0.2 s. Stop on mismatch. The two other short catalogue cuts lack direct links and cannot be scored.
- Score two separate sensitivity checks with the same peaks. First trim 0.010 s at each end before rounding, to allow for the printed precision. Second use untrimmed bounds but omit all five children appearing on either side of the three additional links between children.

## Two shortlists

Read each file as float64 with SoundFile, subtract its full-file mean. Use this directly for broadband. For the band use SciPy butter of order 4, bandpass at 6000 and 12000 Hz, fs = F, second-order sections with sosfiltfilt, odd extension and padlen 27. Take the centered mean square across 81 samples (40 either side, about 1 ms), equivalent in rank to short RMS. Keep centers at least ceil(0.010 F) samples from both first and last sample.

Choose floor(N/F) = 17 centers per file per method, about one review per second regardless of how many excerpts are known. Repeatedly take the largest remaining value, earliest frame on ties, suppressing every center at circular distance strictly below 16,384 samples (0.2 s). This keeps detections separate even after rotating the windows. Stop if either list cannot be filled. No extra threshold, candidate tuning or information about window positions enters selection.

## Decision

Count a window once if a selected center falls inside. Report both, band only, broadband only and neither by parent. Each peak can hit at most one window and each window can take at most one peak. A peak outside the windows is unlabelled. Equal review counts cannot guarantee equal false alarm rates here.

The primary score is the arithmetic mean over the four parents of (band hits - broadband hits) divided by that parent's window count. Report pooled counts, all four means leaving one parent out and both sensitivity means. Use all N integer offsets 0 through N-1 as a descriptive timing control. Rotate every window forward circularly by the same offset in all four files against both fixed lists. Recompute both mean hit fractions and their paired difference on the primary windows. Count the fraction at least as large as observed for each, including ties and offset zero, with exact integer weights from the common denominator. This preserves spacing but assumes no privileged phase as a reference. These ranks do not give sampling uncertainty across tapes.

Support requires a positive primary difference, strictly positive differences in every omission and both sensitivities, and upper fractions at most 5% for both the band and the paired difference. A nonpositive primary difference fails the prediction here. Any other shortfall leaves a positive lead unresolved. No re-tuning on these clips. Check counts independently. The next decisive test needs separately annotated complete recordings with verified clocks, including unselected intervals and other dates.
