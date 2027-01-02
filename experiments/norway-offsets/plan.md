# Does the earlier narrow peak carry over to shared Norway marks?

2027-01-01 · @ivanbaluta · exploratory timing check · base `a51690aabe`

[On two May dates](https://github.com/ivanbaluta/whales2human/blob/dd5c49dff00fb2ba0147faadcf499aa65c767d2b/theories/failed/may-offsets.md) the narrow peak came earlier on 649 of 986 and 260 of 360 shared point marks. Median narrow minus wide was -2 and -3 ticks at 48 kHz. Here we reuse exactly the [Norway encounter and lists from #5483](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/theories/failed/norway-marks.md), separate from May. A tendency of the peak rule that carries across these recordings predicts a strict earlier majority in Norway too. The May result could instead depend on the recording or on selection by detector-assisted points. A majority only with extended human boxes would warn against generalizing across mark types.

The previous band totals, block counts and 139 joint hits are known. Signed pair differences have not been scored for this comparison. Keep both bands and the 2 ms tolerance fixed. This is offline measurement after the full recording, without training, caller or recipient assignment, earlier behavior, listener outcome or physical delay estimate. Reusing this clip cannot advance a discovery check. Generalization would need previously unused encounters with comparable annotations.

## One encounter

[Mine et al., v6.0](https://doi.org/10.5281/zenodo.24194869), [S87M](../../SOURCES.md#s87m-norway-annotations), CC BY 4.0. [#87](../../theories/current/close-lead.md) and [#834](../path-profile-audit.md) used this audio. Verify the WAV and both CSVs with [#87's hashes](../close-lead.sha256). Stop on any mismatch. No new recordings or contact.

| 19 December 2023 | Coverage | Use |
| --- | --- | --- |
| [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) by Rychen et al. and S87M | Same audio, 270.90629 s WAV on channel B | Use only `2023-12-19--22-10-13--fully_annotated_clip.wav`, zero-based channel 1 |
| `annotated_no_orca_clicks.csv` | Channel B, whole clip reviewed except orca clicks | Primary, all 527 human sperm whale intervals before block exclusions |
| `annotated_with_orca_clicks.csv` | Two sections in the first block | Verify only. Repeated view excluded, no independent vote |

## Recover the same 139 pairs

Use the [#5483 code](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/score.py) and [protocol](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/plan.md).

1. Use file-relative seconds and the 100 kHz WAV header despite the guide's 102.4 kHz. No other alignment. Cast channel B to float64 and resample the whole file once to 48 kHz with SciPy resample_poly(12,25), default centered Kaiser beta 5 and zero padding. Use nine consecutive half-open 29 s blocks starting at 5 + 29i seconds, i = 0 through 8. Ignore tails for scoring.
2. For each block take 3 s extra at each end. Subtract the 35 s mean and filter with scipy.signal.butter(4, band, btype="bandpass", fs=48000, output="sos") then sosfiltfilt with odd padding of 27. Crop back to 29 s. Use 3000-20000 Hz (wide) and 6000-12000 Hz (narrow). Separately take the strongest remaining positive 49-sample centered mean square 29 times. Centers 480 through 1,392,000 - 481 inclusive. For scores within 128 float64 epsilons relative to the maximum compare exact sums of squared represented samples, earliest on ties. After each pick suppress circular distances strictly below 9,600 samples in the block. Stop on any unfilled list.
3. Keep every exact `sperm whale` row for this file and channel fully inside a single block (onset at or after start, offset strictly before end). No other screening. Convert each endpoint to 48 kHz ticks from block start, decimal seconds times 48,000 rounded to nearest even. In each block and band, in increasing pick time order take the unclaimed interval containing that pick after expansion by 96 ticks inclusive on each side. Break competition by earliest end, then earliest start, then CSV order. No wrapping. One use per pick and per row in each band. Verify the original hit IDs and [block counts](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/results.txt). Require 506 eligible rows, 139 both, 19 wide only, 54 narrow only and 294 neither. Stop on mismatch.
4. For each shared row subtract the wide center from the narrow center. Negative means earlier in narrow. Include exact ties in the denominator. Report earlier, tied, later, earlier share, median signed difference and median absolute difference in ticks (1/48 ms each, average middle two for even sizes). Report by block and overall. Compare with May descriptively, without pooling. Verify picks and assignments independently.

## Could interval width select the sign?

Keep both peak lists fixed. A shared row bounds the separation by its width plus 192 ticks, while a point permits at most 192. Report the width range and median for joint hits. Show signs separately within and beyond 192 ticks of separation. Count any bound violations and stop if nonzero.

Collapse each eligible interval to its midpoint, preserving row and block. Test membership by `abs(2 * pick - start - end) <= 192` with no midpoint rounding. First keep only original pairs meeting this condition for both peaks on their original row, with no rematching. Then rerun the full one-to-one match on all midpoints, earliest midpoint then CSV order. Report signs for each. Compare original with rematched pairs by block and both peak positions. Count retained pairs on the same or different rows, lost and added pairs and retained rows with different pairs. These are sensitivities to annotation geometry. A midpoint is not a measured onset.

## Decision before scoring

Require a strict earlier majority among the 139 primary pairs (at least 70). A shortfall fails. For support here require a strict earlier majority after each single block omission, counting differences of one tick either way as ties, within 192 ticks, and in both midpoint checks, one check at a time. Otherwise a primary majority is unresolved. An empty required sensitivity is unresolved for a primary majority. Report the range after dropping one block. Size is descriptive. No thresholds will be fitted. The nine blocks share one recording, so no population interval or interpretation of unmatched picks as false alarms.
