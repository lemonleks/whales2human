# Will the wider band recover more human marks on one annotated Norway recording?

2027-01-01 · @ivanbaluta · exploratory measurement · base `a51690aabe`

The wider band won on **agreement between recorders** in [#5478](https://github.com/ivanbaluta/whales2human/blob/7a658861ff57b79c045bdf0d419dd8d3e7ed5bc9/theories/failed/hydro-width.md). Shared noise or echoes could win that comparison. Do more of those picks coincide with the Norway team's sperm whale marks at the same budget? Keep 200 ms spacing from [#5482](https://github.com/ivanbaluta/whales2human/blob/90289603a316c9623f2a78eb41109da3b4efa9e4/theories/failed/hydro-spacing.md). No search over bands or gaps here.

The closest study on this clip is [#87](../../theories/current/close-lead.md). It found peaks in 404 of 527 boxes with its own screen informed by early labels. [#834](../path-profile-audit.md) also examined this audio. Those counts, catalogue, header, guide, label counts and coverage are known before this comparison. The new comparison uses no annotation to choose peaks. It tests offline retrieval after the recording is available. No training, fresh biological replicate, known caller, listener, earlier behavior or response.

## One encounter and two label views

[Mine et al., v6.0](https://doi.org/10.5281/zenodo.24194869), [S87M](../../SOURCES.md#s87m-norway-annotations), CC BY 4.0. Check the three [SHA-256 pins](../close-lead.sha256) before scoring. All views share 19 December 2023 and the [S09](../../SOURCES.md#s09-whalesonic) recording by Rychen et al. This is a different encounter from HydroMoth. Use seconds from the WAV start, with no offset from the filename. As in #87, use the 100 kHz header despite the guide's 102.4 kHz. No alignment to other instruments.

| View | Coverage | Role |
| --- | --- | --- |
| `2023-12-19--22-10-13--fully_annotated_clip.wav` | 270.90629 s, channel B (zero-based 1) | Only audio |
| `annotated_no_orca_clicks.csv` | Whole clip reviewed except orca clicks, 527 sperm whale boxes | Primary, 506 fully in [5,266) before checking block edges |
| `annotated_with_orca_clicks.csv` | Two short sections in the first block, 14 sperm whale boxes | Report separately with the same picks. No extra vote |

Use every exact `sperm whale` row for that channel and file fully inside one 29 s block (onset at or after start, offset strictly before end). Count exclusions. No other species, confidence, loudness, regularity or isolation screen. Keep nearby boxes distinct. Report other picks as unmatched. A fully reviewed spectrogram does not certify all faint clicks or verify negative intervals. The authors used regular timing among their species cues.

## Two equal lists

1. Read channel B as float64, resample once from 100 to 48 kHz with SciPy resample_poly(12,25), centered default Kaiser beta 5, zero padding. Use nine consecutive half-open 29 s blocks starting at 5 + 29i seconds for i = 0 through 8. This leaves at least three seconds of filter context on both sides. Do not score the two tails.
2. Follow [#5476](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/experiments/hydro-peaks/score.py) for each block and band. Take the block plus 3 s at each end, subtract its 35 s mean and filter with scipy.signal.butter(4, band, btype="bandpass", fs=48000, output="sos") and sosfiltfilt with odd padding of 27. Compare 3000-20000 Hz against 6000-12000 Hz. Crop back to 29 seconds.
3. In each list take the strongest remaining positive 49-sample centered mean square 29 times. Eligible centers 480 through 1,392,000 - 481 inclusive. For scores within 128 float64 epsilons relative to the maximum compare exact sums of squared represented samples, earliest on ties. After each pick suppress circular distances strictly below 9,600 samples in that block. Stop on input mismatch or unfilled list.
4. Map each onset and offset to 48 kHz ticks with nearest-even rounding of the decimal seconds times 48,000. Within each block allow a pick inside the box expanded by 96 ticks (2 ms, as in #87) inclusive at each end. No wrap. In increasing pick time order take the unclaimed eligible box ending first, breaking ties by onset then CSV order. One pick and one box per match. Count both, wide only, narrow only and neither by row. Repeat at zero and 240 ticks (5 ms). For a wrong-time check at 2 ms, use the picks from the **next** block at their within-block positions against the current marks, last to first. No repicking.

## Decision before scoring

Predict strictly more primary boxes hit with 3-20 kHz than with 6-12 kHz. A tie or loss fails. For support require a positive difference after deleting each one of the nine blocks, positive differences at both other tolerances, both bands above their own wrong-time counts and a larger difference than at wrong time. Otherwise leave a positive result unresolved. Report the paired difference over all eligible primary boxes and the leave-one-block-out range in percentage points. Inspect individual blocks for reversals, verify hits independently and report the second task descriptively. Blocks and repeated labels are dependent. No population interval or inference about false alarms.
