# Independent synthetic receiver-feature controls

**Purpose:** establish a reproducible bridge to the published T-2986 code before tracking; check sign, amplitude, null, source assignment and actual rejection. This is a technical fixture, not a population sample or independent biological observation. No waveform or real clicks. No finite-duration excursions were run in this standalone harness.

## Measurement path

Pinned code is https://github.com/DenisSergeevitch/whales2human/tree/9da3b0fdc72d731b9937a58a6850235c36b1ea31, the version named by #4922 for the #4566 cohort. The eleven imported source and calibration files, including two geometry CSVs, were retrieved from this pin and found byte-identical to checkout a355e81065eacbe2079f581d4552664d733478e7. Their SHA-256 digests are asserted in producer_controls.py before imports. Credits: T-2986 @lemonleks, lander/far tracker @abarsegov, T-4922 @SeiOkami. No source rows/audio collected or bundled.

1. lander.detect (bypassed) normally turns four waveforms and six channel-pair delays into a 10-element candidate row; columns 2:5 are three fitted uncalibrated slowness components times sound speed. *Not* three raw delays, and *not* synthetic waveforms.
2. The harness synthesizes only these per-click rows with externally stipulated bearings. For known up=[0,0,1] and exported compass bearing h, source unit vector is (cos(e)cos(h), cos(e)sin(h), sin(e)). It solves detector coordinates from inverse of the published 2022 geometry matrix T. Point directions round-trip before tracking. Arrival SNR, spectral centroid and correlation are synthetic constants, not independently measured features.
3. After checking lander.usable, only d, noise and background arrays are passed by an anonymous in-memory NPZ to unmodified tables.one. No truth IDs, condition, onset, magnitude, minute offset or per-track bearing enter that call.
4. listen.whales removes suspected echoes through lander.whales and projects remaining slownesses to spherical directions; it forms overlapping 60s windows every 30s. A 3-degree beam needs at least 12 clicks and 10 stable adjacent intervals. Componentwise directional medians are normalized. Groups link at less than 3 degrees with gaps up to 60s, at least five knots. Click membership is recomputed by interpolation. tables.alone then prunes delayed copies (25% criterion). Whole-track assignment is retrospective.
5. tables.one writes unwrapped directional bearings interpolated at 60m+30, shifted to the instrument's compass convention, wrapped and formatted to 0.1 degree; these are neither raw directions at that instant nor raw hearing/cue times. Eligibility and labels are checked on exported rows only. The first newcomer track timestamp (240s here) is a retrospective window center; the first generated newcomer click is 240.78125s. The independent geometrical ramp starts at 240s, not anchored to that click as a putative whale response.

## Checks and results

600s ideal record, two separated compass directions 20 and 80 degrees, both 10 degrees above horizon. Resident input: .25+n seconds, newcomer: 240.78125+n*17/16 seconds. Minimum interarrival separation >8ms; no collisions. All clicks generated bright (26dB), closure residual zero, minimum correlation .95, centroid 3.8kHz and low fraction .72; background constant. No jitter, dropout, variable elevation, ocean propagation or waveform detection modeled.

Paired null/positive/negative fixtures have identical arrival times and non-geometry columns, and before the plant have bit-identical rows. Only the resident's generated geometry differs. Offline tracking receives no source labels. Labels checked against independent scheduled times *after* export: both tracks, 600/600 and 339/339 exact; no swapped/missing/extra detections. Parent contrast is 2g0-g-1-g+1, separated is (g+1-g+2)-(g-2-g-1).

| Input | Parent aligned | Separated | Later slope |
| --- | ---: | ---: | ---: |
| Constant | 0.0 | 0.0 | 0.0 |
| Persistent +2 deg/min | +1.0 | +2.0 | +2.0 |
| Persistent -2 deg/min | -1.0 | -2.0 | -2.0 |

Lowering all SNRs to 5dB gives no final tracks. In an additional deliberately difficult identity control, both sources have identical 1s rhythm with a fixed 0.5s lag while both emit; two directional tracks exist and the final duplicate filter keeps only one. This initially surfaced while constructing the fixture; it is an engineering diagnostic, not preregistered evidence about false negatives in nature. Do not silently drop such missing outputs or represent them as zero motion.

## Reproduce

Using a local environment with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Numba 0.63.1 and llvmlite 0.46.0:

    OPENBLAS_NUM_THREADS=1 NUMBA_DISABLE_JIT=1 python -B producer_controls.py /path/to/whales2human > controls.json

No network used during measurement; an audit hook denies network connections/name resolution. A second run with JIT enabled, NUMBA_CACHE_DIR pointing to a private cache, produced byte-identical JSON. Full pin, dependency versions and checksums are recorded in the code and result.
