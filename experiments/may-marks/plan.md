# Will the Norway band advantage carry to May coda worksheets?

2027-01-01 · @ivanbaluta · exploratory on previously used recordings · base `a51690aabe`

[In Norway](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/theories/failed/norway-marks.md) the 6-12 kHz band hit 35 more human marks than 3-20 kHz with equal budgets. [HydroMoth](https://github.com/ivanbaluta/whales2human/blob/7a658861ff57b79c045bdf0d419dd8d3e7ed5bc9/theories/failed/hydro-width.md) favored wide for a different target, agreement between devices. Does narrow recover more **listed click arrivals** on both May dates? This tests offline retrieval after a file is available. No identified caller, listener, prior behavior or response. No training or tuning.

The [2018 annotations](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/) were detector assisted. Detection settings, clipping and differences between regular clicks and coda clicks could change the ranking. One detector configuration considered resonance below 12 kHz. We do not know which constraints affected individual entries. [#1647](../../theories/current/missing-codas.md) found evidence of missing codas. Never label an unmatched peak a false alarm.

## Recordings and prior use

Reuse [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings). The Norwegian encounter is separate. The May files and previous detector results, [#2303](../id-rowguard.md) and [#3306](../id-masterpeak-strictmay.md), were known. Before this comparison we verified downloads, headers, worksheet structure, counts, duplicates and block eligibility. Earlier studies changed spacing, suppression or grouping. Here only the band differs within each comparison. Both dates are spent. Treat them as two descriptive strata of one short field period, with no independent date or tag inference.

| Date in 2018 | Files by tag | Use |
| --- | --- | --- |
| May 20 | sw140a 2, 3, 15, 16 and sw140b 7, 8, 11-14, 25, 27, 28, 30, 31, 33, 36, 38 | Primary |
| May 23 | sw143a 1-9 | Primary |
| May 20 | sw140b 19 and 21 | Excluded, same events as a15 and a16 |
| May 20 | sw140b 26 | Separate sensitivity added to May 20 only. Omitted at launch, overlap not supported by [#749](../../theories/current/two-tag-labels.md#which-recordings-overlap) |

Check every FLAC and XLS against the [27 launch pairs](../voice-id/may.tsv) and [b26 pins](../sensor-shape.sha256). Dates follow the tag names. Use file-relative seconds, no cross-tag alignment. Do not count derived snippets as new audio. Stop for missing or changed files, invalid timing rows or unfilled lists.

## Fixed measurement

1. Use mono PCM16 60 kHz FLAC as float64 in full-scale units. Resample each full file to 48 kHz with SciPy resample_poly(4,5), centered Kaiser beta 5 and zero padding. Follow the [Norway rule](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/plan.md) from 5 + 29i seconds, i = 0, 1, ... while the 29 s block plus 3 s on the right fits in the original file. Restart at each file. No partial blocks, stitching or exclusions by mark count. This leaves no complete block for b38 and sw143a 1.
2. Take each block plus 3 s at each end, subtract that 35 s mean, and apply scipy.signal.butter(4, band, btype="bandpass", fs=48000, output="sos") then sosfiltfilt with odd padding of 27. Use 3000-20000 Hz and 6000-12000 Hz separately. Crop to 29 s. Each time take the strongest remaining positive 49-sample centered mean square. Eligible centers 480 through 1,392,000 - 481 inclusive. For scores within 128 float64 epsilons relative to the maximum compare exact sums of squared represented samples, earliest on ties. Suppress circular distances strictly below 9,600 samples after each pick. Keep 29 per band per block. Use [#5483's selector and matcher](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/score.py) unchanged.
3. Read Sheet1 from row two. Strip the first five headers and require Coda size, Focal, Intensity [V], IPI [ms], ToA [sec]. Skip entirely blank rows. Take exactly the positive integer count from A in strictly increasing numeric seconds starting at E. Ignore roles (including blanks), intensity and IPI. Convert via Decimal(str(value)). Merge exact repeats within file only. Count a point at or after block start and strictly before end. Map to the nearest 48 kHz tick from block start, ties to even. Each point is a zero-width box. In increasing pick order take the earliest unclaimed point within 96 ticks inclusive (2 ms), then original order on ties. No wrap, one use per side per band.
4. Keep the Norway checks at zero and 240 ticks (5 ms). Zero now requires the same tick. For the 2 ms wrong-time control pair marks with the next block's picks at within-block times, cyclically within date in lexicographic filename order then increasing block start. This prevents self-pairing for single-block files.
5. At 2 ms show the effect of dropping points near full scale. Flag a point if any native sample within 120 samples inclusive of its nearest-even 60 kHz tick reaches 0.999 in absolute value, following the level cutoff in [#748](../../theories/current/caller-audio.md). Keep all picks and assignments fixed. Also check [pooling](../id-masterpeak-strictmay-plan.md) by discarding times strictly less than 0.5 ms from the last retained time in the sorted file before splitting and rematching. Report adding b26 at 2 ms separately. These checks cannot rescue the main test.

## Decision

For each date separately count both, wide only, narrow only and neither across all eligible points. Report (narrow hits minus wide hits) / eligible points. A tie or loss for narrow on **either** date fails. For support require on each date a positive difference after dropping each scored block and each contributing file in turn, positive differences at both other tolerances, both bands above their own wrong-time counts and a larger difference than at wrong time. Otherwise leave a positive result unresolved. Report paired deletion ranges in percentage points, reversals and clipping sensitivity. Do not infer population precision from neighboring blocks. Verify the main counts independently.
