# What changes if the waveform is filtered?

T-5231 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Post hoc controls.** The [raw test](README.md) failed. I then specified
three more calculations locally on the same pinned clips and marks. They
have no vote. I stopped the full comparison when background subtraction
erased some earlier windows. I then specified a descriptive comparison
with bounds for the missing scores, and checked the raw peaks for a
constant offset after seeing their narrow range.

| Nonfocal, 277 pairs | Listed order, channels 1 / 2 | Gain over earlier sound, percentage points |
| --- | ---: | ---: |
| Raw, demeaned | 55.11% / 57.17% | +2.17 / +8.19 |
| Bandpassed, demeaned | 52.48% / 54.70% | +3.80 / +2.64 |
| Envelope, demeaned | 59.93% / 61.89% | +15.12 / +13.22 |
| Envelope above background | 62.13% / 63.98% | +9.26 to +16.82 / +6.73 to +14.30 |

**The order signal depends on the representation.** The centered
envelope gave a larger contrast than the filtered pressure trace.
On 158 isolated, unclipped pairs its listed score fell to 57.24%
and 57.37%. On the original 203 pairs with eligible donors it beat
the same positions from other lines by 11.17 and 11.46 points.

## Calculation and losses

Use [order.py](order.py)'s cues, printed lags, windows, weights and
controls. Follow [T-748's filtering](https://github.com/DenisSergeevitch/whales2human/blob/6cf836a0/experiments/audio_ipi.py)
at 120 kHz. For each current or earlier cue separately take [−30,30) ms.
Apply SciPy `butter(4, [2000,40000], btype="bandpass", fs=120000, output="sos")`
and `sosfiltfilt` with default padding. Take the filtered samples or
the magnitude of their Hilbert analytic signal. Crop to [−3,13) ms,
then demean. For the third version subtract the larger of 10⁻¹² and
the median envelope in [−14,−7) ms from the envelope, clip at zero
and omit demeaning. We keep the cue fixed throughout. T-748 also
searches for peaks, which this control does not do.

Only that last version lost windows. Among 468 nonfocal marks
including 109 low IPIs, 34 lost an earlier window on at least one
channel. All 60 erased windows had nonzero raw peaks. This affected
39 adjacent pairs and three low marks. The focal losses affected 113
pairs. Give each affected earlier score zero or one on both channels
for outer bounds. The current windows remain measurable. Direct
products and zero-padded FFT agree within 10⁻¹¹. Filtering uses
surrounding samples and the earlier windows can contain other sounds.
The contrast here is specific to the control 30 ms earlier. The
scored windows are disjoint but the two 60 ms contexts used for
filtering overlap by 30 ms. The offset could arise in recording
or export.

**Offset in the WAV samples.** On all 359 nonfocal positions in the main pairs
the window means were negative. In earlier windows their magnitudes
reached 90% of the uncentered peak at 316 and 318 positions. Median
peaks fell from 0.06116 and 0.06085 of full scale to 0.000575 and
0.000577 after centering. The original order score already centers
each window. Raw peaks are unsuitable as calibrated acoustic levels.

Run with [the same inputs](README.md#replay-and-credit), NumPy and
SciPy (tested with 1.16.2). Compare [filter.txt](filter.txt).

```sh
python3 -IB "$E/filter.py" "$E/order.py" "$TABLE" "$R" "$WAV" "$M"
```
