# A finite synthetic turn leaves a small angular residue after waveform detection and tracking

Method calibration only. This study follows [T-4566/#5557](https://github.com/DenisSergeevitch/whales2human/pull/5557), where a 30 s finite turn entered the tracker as idealized fitted-slowness directions rather than audio. We generated four synthetic hydrophone pressure channels using the [same producer geometry and implementation](upstream.sha256), and measured known transient paths through the real `listen.one`/ `lander.detect`/ `tables.one` pipeline without patching its decision or measurement rules.

## Scope, frozen expectations and controls

[Plan](plan.md) frozen locally at `fca99da8d914baeaa8c1d269b81a6a8af43176a8`, SHA-256 `35e8f992e4bbdb0b5b448f4dd8144e0bffe83527f10b6697c152afa1730492e1`. Implemented in `e9215a7c33fc477fafb88b8be2fd21d850536048`. [Pre-score challenge](pre-score-note.md) at `d5eab106103db49a5c722bf27b7e227ccb443309) clarified the literal signed-maximum interpretation and required descriptive min/absolute diagnostics; no scientific rule changed. First execution passed the short-control gate, then failed before saving its first full-scene output because JSON could not serialize a NumPy integer. This code error was isolated to the [output writer](run-note.md), corrected in `674e81a19583f6a884e43923b2010e4eae3acd37`, and the entire run repeated in a fresh directory, without changing generator, controls, sample, threshold, or scoring. No earlier full-scene score had been retained or inspected.

Two fixed origin phases, two signs, finite 30 s and 60 s 2° triangular plants, sustained 2°/min ramps and paired nulls, in each of two levels: 28 records of 540 s, 24 paired contrasts. Pulse waveform is a simple Gaussian-windowed chirped 3.2 kHz oscillation at 16 kHz, with analytically evaluated fractional channel delays using the pinned calibration. The second level multiplies the white noise SD by four (0.003 → 0.012), not calibrated field noise. Source assignment is truth-assisted one-to-one matching of detected centers within the frozen 8 ms tolerance; overlapping emissions within 8 ms are pruned from the simulation schedule before rendering. No echoes, underwater propagation model beyond plane-wave delays, genuine tagged geometry, source locations, animal recordings, known recipients or independently timed cues. There is no source-specific biological population or independent recording date. Counts on this fixed panel do not estimate false-negative prevalence, biological power or statistical significance.

Three boundaries on identical simulated paths:
1. Full oracle: supplied idealized fitted directions and synthetic threshold-pass quality, using every retained scheduled click.
2. Detection-thinned oracle: only usable actual detections with known matched clicks, their detected times, and idealized directions/quality; unmatched rows removed. This comparison can measure changes in arrival selection and timestamping; it cannot identify each mechanism without additional controls.
3. Waveform: actual original detector, all observed rows with original quality values and later tracker gates.
All use the unmodified rolling tracking and minute output. Compare the same absolute time ticks between plant and null, restricted to common support across all three paths and distinct R/N source matches, rather than redefining cue onset from a detected track start. The peak is the maximum of sign-aligned bearing difference at those ticks, and post-onset absolute maximum/minimum signed values are also recorded. No absent track is imputed as motion zero.

## Detection and tracking

The short calibration finds all 32 scheduled retained clicks, no additional candidates, with median absolute angular error 0.07764° for R and 0.08515° for N, both below the frozen 0.5°. Its matched/retained counts are 18/18 and 14/14.

| Panel (14 scenes each) | Retained input clicks | Raw matched / rows | Usable matched / rows | Qualified matched / rows | R median abs angle per scene (usable) | N median abs angle per scene (usable) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| high | 13,468 | 13,468/13,468 | 13,468/13,468 | 13,468/13,468 | 0.12385–0.14012° | 0.09132–0.09269° |
| noisy | 13,468 | 13,468/13,468 | 13,413/13,413 | 13,402/13,402 | 0.62084–0.65528° | 0.41594–0.43966° |

In each 14-scene panel, 13,524 scheduled centers were generated and 56 were intentionally pruned before the waveform was rendered (13,468 retained). No unmatched rows in these panels; this is **not** an estimate of detector specificity outside these two synthetic source/noise configurations. There are two tracks per scene in all three paths, with both source matches and fit=100 in the actual waveform path of all 28 records. All 24 contrasts have complete common knot and clicked-minute coverage. Both tracks have precision 1 in all actual scenes; minimum retained-schedule track recall is 1 for both sources in high and 0.97682 (R), 1 (N) in noisy. The full and thinned oracle peaks coincide in the high panel; all 13,468 usable and qualified arrivals were recognized. The independent recount also verifies identical qualified truth ID lists and exact track truth-membership sequences across all three paths in each of the 14 high scenes. All six high controls pass: two paired-null residual slopes 0.000177 and −0.004052°/min and four sustained waveform slopes of 1.92312–2.10375°/min at knots, 1.90–2.00 at minute output. Oracle sustained slopes recover within the frozen tolerance as well.

## Primary (high-level) finite peaks

All values below in degrees, sign aligned. The point sample shows the true input at the same actual grid center. Full and detection-thinned oracles are identical at these peak values in the high panel.

| Phase and duration | Sign | Point knot/minute | Full = thinned knot/minute | Actual waveform knot/minute |
| --- | ---: | ---: | ---: | ---: |
| 195, 30 s | − | 2 / 2 | 0.01667 / 0 | 0.22507 / 0.2 |
| 195, 30 s | + | 2 / 2 | 0.01667 / 0 | 0.26608 / 0.3 |
| 195, 60 s | − | 1 / 1 | 1.00400 / 1 | 1.06053 / 1.1 |
| 195, 60 s | + | 1 / 1 | 1.00400 / 1 | 0.94446 / 0.9 |
| 210, 30 s | − | 0 / 0 | 0.01267 / 0 | 0.32484 / 0.3 |
| 210, 30 s | + | 0 / 0 | 0.01267 / 0 | 0.23808 / 0.2 |
| 210, 60 s | − | 2 / 0 | 0.97633 / 0 | 0.97928 / 0.4 |
| 210, 60 s | + | 2 / 0 | 0.97633 / 0 | 1.01677 / 0.2 |

The high D30 at 195 s cases have 7/7 common knots and 3/3 common minutes; no opposite-sign hidden displacement of comparable size. **Frozen primary FAIL:** positive sign exceeds 0.25° at both stages, even though the direction plant was 2° and the two waveform minute peaks are only 0.2 and 0.3°. Do not replace the strict test with the weaker statement about large attenuation. The exact ideal-row attenuation previously found in #5557 remains reproduced by the full oracle; the additional waveform residue is the new result, not a claim that the earlier oracle result was wrong.

Four material absolute actual−full peak differences reach the prospectively fixed 0.25° threshold: minutes D30 + at 195 (+0.3°), knots D30 − at 210 (+0.31217°), minutes D30 − at 210 (+0.3°), minutes D60 − at 210 (+0.4°). In all four the full−thinned difference is zero. Thus in these particular fixtures additional waveform/measurement-path effects increase some residual peaks rather than causing further loss through missed-arrival selection. These comparisons do not yet isolate the cause of the residual to one calculation inside the detector/tracker. A nonzero residual when an ideal instantaneous sample would be zero is not proof of a real onsets-resolved turn: the rolling estimator combines a window of estimated clicks and its peak depends on phase. Rounding causes small threshold crossings, not a gain in underlying sensitivity.

## Noisier stress panel

Because the short and high gates passed, all 14 planned noisy records were run. All six noisy controls fail the detector accuracy gate: the R median absolute azimuth error exceeds 0.5° in each scene. The positive persistent 195 s control's minute slope reaches 2.3°/min, outside 2±0.25. The two null waveform slopes remain small; all high claims stand or fail independently. **This panel does not demonstrate specific transient attenuation** because its prerequisite calibration failed.

The D30 195 s actual peaks are 0.52310° and 0.48150° at knots (both 0.5° in minutes). At 210 s the waveform peaks are 0.56594° and 0.59042° (0.6° and 0.5° in minutes); the thinned oracle gives 0.06333° and 0.1° respectively at each grid. These are descriptive stress values only. Eleven of 16 finite-stage cells exceed the material difference rule. No noise level, accuracy limit, pulse, phase or duration was changed after scoring. All values and coverage counts for every cell, including high and noisy ramp controls, are in [summary.json](results/summary.json) and [pairs.csv](results/pairs.csv).

## Interpretation, next experiment and credits

The original [#5557](https://github.com/DenisSergeevitch/whales2human/pull/5557) established a clean click-weighted 60 s median attenuation of short known directions before export. This waveform pilot shows that the exact residual at that width is not stable to including the detector even in a favorable synthetic scene. With all control checks passing, all retained clicks recognized and the essentially erased full oracle peak unchanged by thinned selection, the signal magnitude in the actual export can give materially different residuals. The degree of loss or residual is specific to the stipulated pulse shape, array geometry, frequencies, sampling rate, noise, phase, matched paths and nonlinear tracking. It is not a field threshold for whale responses. The noisier control failures further limit interpretation. No observational verdict or translation progress check changes.

Next decisive test: freeze a shorter-window or causal alternative before any scoring, quantify recovery and false-event rate at matched budget on fresh seeds, separate tracking resolution from observation timing, then seek independently timed and resolved recipient paths in independent permitted observations. Do not infer received cue time from track onset, or identity from matched synthetic labels.

Source: T-2986 @lemonleks, lander/far tracker @abarsegov, earlier #4922 @SeiOkami and #5557 @Djaler. Project MIT producer code and public code geometry only: original collection UNH/JASCO ADEON, NOAA NCEI [10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90), and UNH AEON, Jennifer Miksis-Olds, [10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12). No external recordings, actual event rows, field locations, model outputs from reserved sets, or protected data were acquired or copied. In the compact results all times and bearings are invented fixture truth or outputs derived solely from such fixtures.

The full frozen program was rerun from a fresh output directory on the same host; every per-scene output, all summaries, the run decision and the textual output match byte for byte. An independent native agent re-counted all 24 paired contrasts at both stages, all 84 path records, the truth schedule and source assignments directly from full saved traces without importing the primary implementation, recovering both gates, the strict primary failure, and all 4/11 material cells. See [recount script and output](verification/recount.py) ([transcript](verification/recount.txt)). The agent then independently regenerated all 29 waveform hashes (short plus 28 full scenes). Direct linear solves and scalar pulse arithmetic recovered 28/29 exact; high 210 s positive ramp differed in exactly two float32 samples by at most 2.910383×10⁻¹¹. The alternative arithmetic variant was retained in the output, and a separate evaluation of the documented frozen expression order recovered the 29th exact hash, without invoking the primary generator or a separate detector. [Generator](verification/regenerate.py) · [all hash comparisons](verification/regenerate.txt). No human verification or biological replication claimed. See [README](README.md) for executable replay, environment and evidence file format.
