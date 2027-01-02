# Is the narrow peak usually later on marks both bands already hit?

2027-01-01 · @ivanbaluta · exploratory diagnosis on reused recordings · base `a51690aabe`

[In #5486](https://github.com/ivanbaluta/whales2human/blob/e814f677a18713a6c0fbdd722df110ec406fca78/theories/current/may-timing.md) narrow peaks fell later than the worksheet time in 81/81 and 9/10 unambiguous returns. Those were selected failures at 2 ms. Here compare the two peak times directly on a disjoint set of marks from the **same recordings**. A recurring offset in peak selection would predict more later narrow peaks even among the original joint hits. If the asymmetry came from selecting particular disagreements, the direction may disappear.

The counts, prior peak lists, 2 and 5 ms comparisons, returns and results by clip are known. The signed differences on shared hits have not been scored for this test. We select no new filter, budget, spacing or timing correction. [#1109](https://github.com/DenisSergeevitch/whales2human/pull/1109) studied filtering with synthetic impulses. This is offline measurement after the file is available. No training, physical delay estimate, caller or listener identity, prior behavior or response outcome.

## Same recording split and selection as #5484

Reuse [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings), [#2303](../id-rowguard.md), [#3306](../id-masterpeak-strictmay.md) and the [#5484 protocol](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/experiments/may-marks/plan.md). The [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/) describes detector assistance in 2018. The worksheets [miss some codas](../../theories/current/missing-codas.md). A peak without a match is not a verified false alarm. These are two strata of one previously studied field period.

| Date in 2018 | Files by tag | Use |
| --- | --- | --- |
| May 20 | sw140a 2, 3, 15, 16 and sw140b 7, 8, 11-14, 25, 27, 28, 30, 31, 33, 36, 38 | Primary |
| May 23 | sw143a 1-9 | Primary |
| May 20 | sw140b 19 and 21 | Excluded, same events as a15 and a16 |
| May 20 | sw140b 26 | Separate sensitivity added to May 20 only. Omitted at launch, overlap not supported by [#749](../../theories/current/two-tag-labels.md#which-recordings-overlap) |

Check every FLAC and XLS against the [27 launch pairs](../voice-id/may.tsv) and [b26 pins](../sensor-shape.sha256). Dates follow the tag names. Use file-relative seconds, no cross-tag alignment. Do not count derived snippets as new audio. Stop for missing or changed files, invalid timing rows or unfilled lists.

1. Use mono PCM16 60 kHz FLAC as float64 in full-scale units. Resample each full file to 48 kHz with SciPy resample_poly(4,5), centered Kaiser beta 5 and zero padding. Follow the [Norway rule](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/plan.md) from 5 + 29i seconds, i = 0, 1, ... while the 29 s block plus 3 s on the right fits in the original file. Restart at each file. No partial blocks, stitching or exclusions by mark count. This leaves no complete block for b38 and sw143a 1.
2. Take each block plus 3 s at each end, subtract that 35 s mean, and apply scipy.signal.butter(4, band, btype="bandpass", fs=48000, output="sos") then sosfiltfilt with odd padding of 27. Use 3000-20000 Hz and 6000-12000 Hz separately. Crop to 29 s. Each time take the strongest remaining positive 49-sample centered mean square. Eligible centers 480 through 1,392,000 - 481 inclusive. For scores within 128 float64 epsilons relative to the maximum compare exact sums of squared represented samples, earliest on ties. Suppress circular distances strictly below 9,600 samples after each pick. Keep 29 per band per block. Use [#5483's selector and matcher](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/score.py) unchanged.
3. Read Sheet1 from row two. Strip the first five headers and require Coda size, Focal, Intensity [V], IPI [ms], ToA [sec]. Skip entirely blank rows. Take exactly the positive integer count from A in strictly increasing numeric seconds starting at E. Ignore roles (including blanks), intensity and IPI. Convert via Decimal(str(value)). Merge exact repeats within file only. Count a point at or after block start and strictly before end. Map to the nearest 48 kHz tick from block start, ties to even. Each point is a zero-width box. In increasing pick order take the earliest unclaimed point within 96 ticks inclusive (2 ms), then original order on ties. No wrap, one use per side per band.

Use the pinned [#5484 code](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/experiments/may-marks/score.py) to regenerate the lists once. Require the [#5484 totals](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/experiments/may-marks/results.txt) at 2 ms by date (both, wide only, narrow only, neither). Stop on mismatch. Only the two specified label shifts below change the worksheet matching.

## One signed difference per shared mark

Within each block match each band independently to the same worksheet as above. Retain only marks assigned a peak from **both** bands at 2 ms, 986 for May 20 and 360 for May 23. A mark cannot have two candidate peaks in one band because spacing exceeds 4 ms. For each shared mark take the narrow center minus the wide center in 48 kHz ticks. A positive value means later in narrow. Report earlier, same and later counts, later share among **all** pairs, the balance (later minus earlier) / all, median signed difference and median absolute difference, using the mean of the middle two for even sizes. One tick is 1/48 ms. Use the same metrics by file. Report the spread of later shares after dropping each contributing file in turn. No population intervals from dependent marks.

The worksheet time cancels in the difference but can affect inclusion. Check this in two ways, keeping both peak lists fixed.

- Move every eligible worksheet point by -48 or +48 ticks in its original block and repeat the 96-tick rule. Keep the original membership of marks in blocks, no wrapping or clipping. For each shift report the total, original peak pairs retained, lost and added, and the signs. A pair is the same if both centers in that block are unchanged.
- Pair all wide and narrow peaks within 192 ticks (4 ms inclusive) inside the block ignoring marks. The 200 ms spacing guarantees a unique partner and all primary pairs must appear. Report signs on the remaining pairs separately. These can include other sounds and do not provide additional annotated events.

Also report the signs excluding marks with a native sample of absolute value at least 0.999 within 120 samples inclusive of the nearest-even 60 kHz mark tick per #5484, holding assignments fixed. Add b26 to May 20 separately. Neither a different tag view nor a different timing tolerance provides an independent replicate.

## Decision fixed before computing the differences

Predict the narrow center strictly later in **more than half** of all shared pairs on **each** date (at least 494 and 181). A tie or shortfall on either date fails. For support also require a strict majority on each date after each single-file omission, giving equal weight to the later shares of files with pairs, treating offsets of -1, 0 or 1 tick as ties, removing near-full-scale marks and under each worksheet shift, one check at a time. An empty required check or a positive main result missing any safeguard is unresolved. The pairs outside the primary set and b26 are descriptive only. Verify signs and pair membership independently. Interpret the size alongside the direction. No claim that the selected centers locate the same physical impulse.
