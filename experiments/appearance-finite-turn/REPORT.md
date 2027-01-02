# Short bearing excursions are suppressed before the appearance-minute table is written

**Methodological calibration, not evidence about real whale behaviour.** T-4566 / [#4922](https://github.com/DenisSergeevitch/whales2human/pull/4922) asks for a bearing plant before tracking. We put synthetic, known fitted-slowness directions into the actual T-2986 tracking code, and let the unmodified producer generate tracks and minute rows. The pre-specified comparison passed: all eight clean persistent ±2°/min controls recover the intended steady slope, while a finite 2° excursion can vanish *before* minute resampling, even when ideal instantaneous sampling at that same grid sees its full peak. No empirical finding is changed, and no translation progress check changes.

## Why this differs from the earlier calibration

[#4922](https://github.com/DenisSergeevitch/whales2human/pull/4922) planted a persistent change directly into published minute-midpoint bearings and showed separated slopes recovered 2°/min. It explicitly left transient movement and the earlier tracking stage unresolved. We use exactly the same parent and separated slope estimators, but now start **before** the production tracker. Earlier T-2986 `planted.py` tests the recovery of identities and click pace in synthetic mixtures; its data are not used here. No real acoustic recordings, prior encounter rows, or animal labels are reused. The two directions are stipulated fixtures, not identified animals. All comparisons are 440 deterministic synthetic records (40 nulls + 400 nonnull; 400 paired differences), not independent biological observations.

Pinned repository main `a355e81065eacbe2079f581d4552664d733478e7`. All 11 imported producer source files and calibration CSVs were independently verified byte-identical to [#4922's original pin `9da3b0fd`](https://github.com/DenisSergeevitch/whales2human/tree/9da3b0fdc72d731b9937a58a6850235c36b1ea31); see `upstream.sha256` and `verification/producer_controls.py`. The experiment reaches `tables.one()` -> `listen.whales()` -> echo filtering, `lander.directions`, overlapping 60 s directional-beam medians every 30 s, linking and `tables.alone`, writer interpolation and its 0.1° formatting. For this clean case, the 30 s knots are the output of the rolling tracker, not instantaneous bearings. The injection consists of the detector's *three fitted slowness components times sound speed* (invert calibrated geometry from a stipulated direction per synthetic click), not its six raw pair delays, and not sound. Raw waveform filtering/peak detection, true echo/propagation modelling, local array calibration uncertainty and field-measurement sensitivity **remain untested**. No actual acoustic click is generated or listened to; simulated row SNR, coherence and spectra are stipulated input fields. This is the lowest genuine input to the directional tracking algorithm, sufficient to isolate the proposed measurement mechanism.

## Fixed design and pass/fail

The full pre-score rule is in `tracking-plan.md` (SHA-256 `8e5bc31055d80e208bc1cb121634e20a372927443c7eb0d6b65514531ada9549`). Dependency-only pre-score amendment in `environment-amendment.md` changes incompatible Numba/LLVM versions, no scientific rule. The simulated resident starts at −70° compass bearing and newcomer at +20°; both have 8° elevation and distinct regular arrival clocks (0.83, 1.07 s). A common reference t0 takes four phases 180, 195, 210, 225 s. The synthetic bearing changes can begin at t0, **not** necessarily after the first newcomer arrival (generated N clock starts at t0+0.57 s). The onset is imposed, not a purported response to a heard cue. Plant the same 2° triangle with either sign, durations D=20,30,60,120 s, a persistent ±2°/min ramp, and zero comparator. Four fixed contexts: clean; direction/elevation jitter and 10% missing detections (three seeds); same plus 30 s imposed R detection gap during the plant; same plus a third source 6° from initial R direction. Retained arrival keys are kept by known trajectory and never given to the tracker. Fixed 8 ms collision pruning and `lander.usable` before producing output.

Use a unique best retained-click overlap with recall and precision both ≥0.5 to match given synthetic sources to resulting tracks (as prior identity plant). Missing or merged matches are not zero motion. Keep the paired null's time grid and use signed difference of R plant−R null at common actual output times. Report coverage separately. The comparison is **oracle-assisted transfer** under paired identical noise/detection schedules and known sign, not an operational classifier or measured real detection efficiency. For finite plant, compare peak of signed recovered displacement with peak of the ideal triangle at each actual common grid. The primary condition required clean persistent controls to pass and a clear point-sampling vs actual loss of ≥0.25° or loss below 1° at a common grid where ideal retained at least 1°. No threshold chosen after outcomes.

## Results

All 440 records and 400 nonnull pair comparisons completed. All 400 had full expected common track-knot/round-minute coverage in the specified window and matched distinct R/N under the stated mutual-half rule, and all 400 parent-contrast comparisons qualified. All retained clicks in both synthetic target tracks are correctly assigned in the clean/noisy/gap contexts; scheduled recall is lower where known detection misses/collisions were injected. Do not equate mutual-half with perfect assignment in close-source contexts: near the third source, R minimum best-candidate precision is 0.66845, recall 0.8681. Third source meets the half-match in 114/132 nearby records, fails in 18/132 (all nonnull positive-sign plants; 18/120 nonnull, 0/12 null), including 8 positive persistent, 8 positive D120, 2 positive D60. Of those failures, 8 scenes have three tracks and 10 have four; four-track output is not itself a failure. No R/N mutual-half failure. Full per-scene assignments and all metrics in `run1/scenes.jsonl` and `run1/pairs.csv`; `summary.txt` presents all panel ranges and counts.

### Primary clean comparison

| 2° plant duration | Ideal point-sampled peak at 30 s grid, min–max (°) | Recovered 30 s track peak, min–max (°) | Ideal minute-grid peak, min–max (°) | Recovered minute peak, min–max (°) |
|---:|---:|---:|---:|---:|
|20 s|0–1|0|0–1|0|
|30 s|0–2|0–0.02067|0–2|0|
|60 s|1–2|0.99533–1.00400|0–2|0–1|
|120 s|1.5–2|1.49833–1.50167|1–2|1–1.5|

Each duration has eight fixed cases (four phases × two signs). For t0=195 s, D30, ± sign, the exact triangular peak occurs at 210 s right on both the ideal 30 s and 60 s export grids. Both ideal values are 2°, but the **actual** track peak is only 0.016665645°, exported minute peak **exactly zero**, 7/7 common knots and 3/3 common clicked minute rows, with exact retained target labels. The null and plant differ in the synthetic source path, not in input arrivals. The 60 s tracker median already discards almost all of the short excursion; export rounding removes the small residue. For D20, all clean actual knots are zero even when ideal point sampling captures 1°. At D30 some clean knots reach 0.01267–0.02067° because finite cadence is near the half-window boundary; all eight export traces remain zero. These observations distinguish rolling-window attenuation from the previously described pure point-sampling confound.

All 8 clean persistent controls satisfy the positive condition. Fitted 30 s later slopes range 1.991999–2.000301°/min after sign alignment; exported later slopes 2°/min to numerical precision and separated contrast 2°/min in all eight. Original aligned score 1–2°/min as phase varies, exactly ideal. The finite approach/return parent O/S scores can be zero or opposite the peak's sign; those are slope-change scores, not peak estimators, so a return can properly produce an opposite sign. We do not call this a direction-sign bug. It specifies what a null slope change can and cannot measure.

### Fixed stress panel

Counts retaining at least 1° of **known** planted 2° peak, knot / rounded minute. This is a fixed fixture transfer criterion, not real detection efficiency. Clean n=8 per duration; other contexts n=24 per duration. No confidence intervals/p-values: stages are deterministic, records share time grids, nulls and seeds; the counts are descriptive only.

|Context|20 s|30 s|60 s|120 s|
|---|---:|---:|---:|---:|
|Clean (8)|0 / 0|0 / 0|4 / 6|8 / 8|
|Noisy (24)|0 / 0|0 / 0|8 / 9|24 / 23|
|Imposed gap (24)|0 / 0|0 / 0|0 / 0|24 / 24|
|Nearby third (24)|0 / 0|2 / 2|13 / 13|24 / 24|

At D60 the larger rounded-minute count in isolated setups is **formatting around a 1° reporting threshold**, not improved sensitivity or a new signal. Ranges, phase-specific rows and the exact ideal comparator are included in the CSV. The two nearby D30 rounded peaks 1.9° and 1.5° had R assignment precision/recall 1.0; adding the third source changes the output, but these examples cannot be attributed specifically to earlier beam selection or final source-ID contamination without a separate window audit. Stress contexts do not change the clean verdict: noisy separated persistent scores pass within .25 of ideal 24/24, imposed gap 22/24, nearby third 16/24. They show distinct limits, not a general claim that the tracker always erases responses. Imposed-gap 60s recovered median peak only 0.4387° at knots and 0.3° in minutes; 0/24 retain half of peak because the known missing-click interval removes part of the excursion. 120s peaks can be larger with the same gap than without because the median sees a different selection of retained click times. Look-ahead from rolling windows can create a non-zero recovered difference before t0: max 0.341° at knots and 0.4° at rounded minutes (no biological lead inferred). Observed N `s[0]` minus first retained N click ranges −15.57 to +14.43 s. Physical t0, first surviving N click and track first timestamp are distinct fields; none is a verified acoustic reception time.

## Independent geometric check (before outcomes)

For uniform scalar-bearing samples and symmetric triangular pulse of amplitude A, duration D, peak p, the 60 s median at center c in the continuous clean limit is:

`A*max(0, 1 - max(30, 2*abs(c-p))/D)`.

Reason: the superlevel interval of a triangle at threshold y has length `D*(1-y/A)` centered on p; it occupies at least half the 60 s window iff its length is at least `max(30, 2*abs(c-p))`. This predicts maximum A*max(0,1−30/D) at some 30 s knot. Actual production componentwise medians are normalized vectors, not exactly this scalar continuous limit; exact discrete scalar median of the given retained clean R samples provides an independent comparator. All clean finite knot traces agree with the continuous oracle to ≤0.02067° and the actual discrete scalar median to ≤2.871e−6°, establishing rolling-window median as the mechanism here, rather than a failed identity match. This exact relationship is for the clean ideal geometry, not a tuning rule or general model of noise/beam pruning.

## Verification

- Exact original producer replay at pinned main, no code patch, every minute interpolation checked to within 0.05° formatting and every output click label compared with the last matched production track containing that retained key. All original producer/calibration source hashes verified against #4922 pin by a separate agent.
- Full frozen 440-scene run repeated byte-for-byte (`cmp`): `scenes.jsonl` SHA-256 `7b2241b3f4eea71a87ccefb26ef6f634f447eac0483fd3f20ac103db9396928e`, `pairs.csv` SHA-256 `9e32959040c65ab32a56fd476026da64fdadef4895cc1335080004b52ede41f5` in both runs.
- Independent second agent generated the clean synthetic schedules independently (scalar indexed clocks, inverse solve, deadtime), ran the actual pinned producer, and verified all 44 clean records and all 40 paired scores. Retained source timestamp sets, every exported minute and count are exact; maximum knot discrepancy 2.84e−14°. Independent separate pre-score control recovered persistent ±2°/min, null 0 and rejected low-SNR inputs. These are engineering checks, not independent animals.
- Third agent independently recomputed 400 pair metrics directly from traces using its own code, no import of primary scorer: rebuilt match statuses, all parent scores, coverage, half-amplitude counts and clean oracle. It agreed. Independent review scripts and results are in `verification/`.

## Next decisive step and claim limit

Extend this calibration to a raw waveform-level synthetic injection before `lander.detect` with explicit pulse shape, array travel delays, background levels and detection errors; validate the raw detector, tracking and short dynamic path jointly. Then for a *biological* question, use novel independently timed, continuously localized observations in which the caller and recipient are separate and actual received cue onset and recipient history are known, with subminute track sampling and a calibration showing recovery of the smallest prespecified excursion. A 15 s instantaneous sampling interval alone cannot overcome a 60 s smoothing window; design for **both** tracker response and sample interval. The fixed panel provides no null false-alarm rate, effect prevalence, field response probability, independent encounters or verified causation. No detection/silence inference, no claim of actual whale motion, no claim that T-4566 is wrong. The historical empirical estimate and progress bar remain unchanged.

## Reproduction (local, no data download)

Use a checkout at `a355e81065eacbe2079f581d4552664d733478e7`; validate 11 pinned producer files with `(cd "$REPO" && sha256sum -c "$BUNDLE/upstream.sha256")`. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Numba 0.63.1, llvmlite 0.46.0. Install dependencies in isolated environment only. The experiment requires no audio, source files beyond the published code/calibration metadata, or network after dependency/source installation.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export NUMBA_CACHE_DIR="$PRIVATE_CACHE"
python -B "$BUNDLE/tracking.py" --repo "$REPO" --out "$OUT/replay"
python -B "$BUNDLE/summary.py" "$OUT/replay"
python -B "$BUNDLE/verification/independent-review.py" "$OUT/replay"
cmp "$OUT/replay/scenes.jsonl" "$BUNDLE/run1/scenes.jsonl"
cmp "$OUT/replay/pairs.csv" "$BUNDLE/run1/pairs.csv"
```

Run results, scripts and supporting checksums in this archive. Report/plan are local before any PR; no branch pushed, no reviewer contacted. Source credit T-2986 @lemonleks, lander/far tracker @abarsegov, T-4922 @SeiOkami. Original audio archive credit UNH and JASCO Applied Sciences/ADEON (NOAA NCEI DOI 10.25921/0ysj-0c90), and UNH AEON (Jennifer Miksis-Olds, NOAA DOI 10.25921/3xxc-dy12; source ledger details). No original audio or external source table transferred or redistributed; all trace rows are synthetic. Owner and PR number remain unassigned.

## Overlap check at preparation

Public GitHub issue/PR search at preparation used `repo:DenisSergeevitch/whales2human is:pr is:open` with exact terms. Complete results: `"appearance-minute"` 0, `"4922"` 0, `"4566"` one [#4579](https://github.com/DenisSergeevitch/whales2human/pull/4579) about faint-click detection and masking, `"transient" "bearing"` 0, `"median" "turn"` 16 (including #5054, distinct 30-s Kalman movement forecast around slow clicks), `"tracking" "plant"` 0. Earlier full open-title inventory enumerated 292 titles; related #2570 uses a separate empirical slow-click steering contrast with overlapping windows. Merged #5188/#5190 are synthetic acoustic peak-retention/grid/memory tests over 256 ms frames, not 60 s tracking movement estimation; merged [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270) plants quieter and fewer clicks into real recordings to assess how often the whale is found, not bearing-pattern amplitude. On later main `e9e8a31dae509783f2098477256f8723b94ba81a`, rechecked raw LOG for appearance/minute, finite-bearing or before-tracking turn plants: the same listed T-4566/#4922 and unrelated lines, no exact new match. Four key producer files (`listen`, `tables`, `far`, `lander`) at that later pin still have identical SHA-256. Full current/failed index and LOG examined at the experiment pin. GitHub API later returned 403 on compare and individual lookups; those incomplete checks were not treated as absence, and the merged PR bodies were checked via public GitHub pages. Recheck for fresh drafts at publication. Novelty is limited: fulfilling the explicitly open before-tracking calibration gap in #4922, not discovering the already acknowledged existence of temporal resolution limits. No original field experiment is duplicated.
