# Independent replay of the complete clean panel

The independent fitted-slowness generator in clean_recount.py uses the frozen main plan, not the main experiment's Python module. It produces click timestamps using indexed scalar arithmetic, generates vectors in the upright array frame from bearing/elevation, solves the calibrated matrix rather than multiplying a precomputed inverse, and independently resolves collisions before invoking unmodified T-2986 tables.one and the original intermediate tracker. It checks the truth only on output using exact retained timestamp sets and never gives source IDs/labels to the producer; all truth, collision, and non-geometry columns remain paired. Only producer_controls.py's hash/import/network guard is reused. No audio or real click data.

Given the primary run's canonical scenes.jsonl and pairs.csv directory, and exact dependency bytes described in CONTROLS.md, run:

    OPENBLAS_NUM_THREADS=1 NUMBA_DISABLE_JIT=1 python -B clean_recount.py /path/to/whales2human /path/to/primary-run

Canonical main run1 checksums (required exact input for this recount):
- scenes.jsonl 7b2241b3f4eea71a87ccefb26ef6f634f447eac0483fd3f20ac103db9396928e
- pairs.csv 9e32959040c65ab32a56fd476026da64fdadef4895cc1335080004b52ede41f5

All 44 clean scenes replayed, including 4 nulls and 40 planted cases. Every retained source click belonging to its uniquely matched track was checked using output label assignments; every scenario has exactly two tracks with correct identities and all retained clicks. Dropped collision counts, exact click counts per minute, every exported minute bearing, full registered common support, first/last timestamps, and all 40 paired metric rows agree. The largest knot disagreement is 2.84e-14 degrees (independent atan2 calculations), rounded 0.1-degree midpoint disagreement is zero. Only clean scenes were re-generated here: other contexts are not independently validated by this proof.

## Quantities and caveats

| Case (8 sign/phase pairs per row) | Recovered 30s knot peak, deg | Recovered exported midpoint peak, deg |
| --- | ---: | ---: |
| 20s triangle | 0 | 0 |
| 30s triangle | 0–0.020666 | 0 |
| 60s triangle | 0.995330–1.004002 | 0–1.0 |
| 120s triangle | 1.498332–1.501667 | 1.0–1.5 |

The 30s triangle imposed from 195 to 225s, both signs, has its full 2-degree peak exactly at 210s, a registered knot *and* minute midpoint. Yet the actual peak at the unrounded stage is ~0.016666 degrees and the exported minute peak is exactly 0.0, with 7/7 common knots and 3/3 common clicked minute midpoints. The two track identities remain intact. This is the clean decisive discrimination from a point-sampling-only explanation, not evidence that biological turns have this shape or amplitude.

Persistent positive controls: all eight signed separated parent contrasts exactly +2 deg/min; fitted late slopes 1.991998–2.000302 deg/min at knots and exactly +2 at exported minute rows. Both plant signs checked separately.

The 60s cases center almost exactly on the half-peak cutoff; their knot half-hit count of 4/8 and exported 6/8 is sensitive to the 0.1-degree export rounding and phase. Report the magnitudes, not a purported discontinuity at 60s. The 120s minute peak of 1.0 can be entirely attributable to where point sampling fell; claim additional attenuation only on matched grids with ideal comparisons. The ideal point-sampled separated contrast can itself be zero (or negative for a return excursion) even with substantial instantaneous displacement, so it is inappropriate as a general finite-turn peak detector. The experiment measures synthetic receiver bearing after the signal-feature boundary. It is not a calibrated end-to-end waveform detector, speed, heading, hearing or animal movement test.
