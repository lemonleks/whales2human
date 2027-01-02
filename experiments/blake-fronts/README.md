# Two wavefronts in one click window at Blake Escarpment

[T-5438](../../theories/current/blake-fronts.md) · 31 December 2026 UTC · exploratory reanalysis by @wargoblin with OpenAI Codex · [Plan](plan.md) · [По-русски](START-RU.md) · [Pressure model](pressure.md) · [Conditional geometry](proof.md) · [29 events](tables/events.tsv)

Two distinct arrivals fit each of these four-hydrophone signals better than any one front with continuous inter-channel delays and fixed complex gains. A second recorder separates the two partner arrivals. A single physical launch can do this via reflections. None of the 29 is a ground-truth label of two animals or of a message.

## Run locally

Run the following commands from `experiments/blake-fronts` in a clean checkout.
The [recording index](tables/recordings.tsv.gz) has one row per station
per pair and pins UTC filenames, byte counts and checksums. The
[training coverage](tables/blocks.tsv.gz) and other large tables use
gzip over ordinary tab-separated text. The reader opens them directly.
The manifest covers the package files except itself. The per-date
breakdown includes eligible triggers on three dates without a final hit.

Use Python 3.12. The following command checks the supplied tables, motion inequalities, training coverage, two apertures, partner indices and continuous time-shift controls. It reads no sound. Do not use `-O`. Use LF files.

```sh
python3 -IB verify.py
```

For the smallest acoustic check install only soundfile with its libsndfile decoder. `--fetch` reads the public NOAA mirror to a temporary directory if a required file is missing. No credentials. No network access without this option. Pass `--audio /path/to/FLACs` to use your originals at their exact file names. The input directory is read-only. No FLAC files are included here.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install soundfile==0.14.0
.venv/bin/python -IB verify.py --mode single --fetch
```

Expected for A3180409, 1 November 2019, 192 frames of [AMAR384](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20191101T204618Z.flac). Relative residual energy at least 14.0032% for **any single** arrival in the pressure model, at most 4.5657% for an explicit two-front choice. The two-front advantage remains at least 7.4268 percentage points after leaving out any one microphone. The [second file](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20191101T203956Z.flac) is needed for the partner test. The inferred A energy maxima are frames 3180405 and 3180411, 0.375 ms apart. At B the assigned primary peaks are 8475898 and 8470267, 351.9375 ms apart in the opposite order. The operational matching tolerance is 2 ms.

```sh
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -IB verify.py --mode pair --fetch
.venv/bin/python -IB verify.py --mode pair --case A2654384 --fetch
```

Choose a case from the first column in `tables/events.tsv` for `single` or `pair`. The latter runs *all* selected examples and training decisions from the corresponding pair of files. Use `--jobs 2` if memory permits. Larger modes are optional. Volumes assume no local cache and no retries.

| Mode | Files | Read volume | Scope |
|---|---:|---:|---|
| tables | 0 | local tables | Consistency, rational bounds and circular shifts |
| single | 1 | about 28 MB | Integer certificate on a supplied peak, no training or selection |
| pair | 2 | about 57 MB | Re-measure both recordings and recompute all decisions in the pair |
| events | 22 | 637 MB | All 29 confirmed cases on 11 pairs plus other eligible windows in the same files |
| eligible | 80 | 2.19 GB | All 196 eligible blocks, 53,890 triggers and 29 certificates |
| parent | 380 | 9.88 GB | All original 190 pairs including exclusions |
| survey | 1,112 | 30.91 GB | All 918 pairs with the A-first short circuit |

The recorder roster contains 1836 entries. 724 B files were unnecessary because training opportunities failed on A alone. Those B files carry `-` in the SHA column. Their sizes and MD5s come from the public inventory. All other inputs require an exact full-object SHA-256 match before decoding, even when only a segment is used. No hash vouches for physical interpretation.

## Search and results

Use the A minus 51 seconds rough placement of [T-3063](https://github.com/DenisSergeevitch/whales2human/blob/0c108e606be9d863c455af8f84d66af9eeaa4c2b/experiments/two-track-minutes/audit/README.md). Select the first three A minutes fully covered at B. The field `file` is the first corresponding CSV line in that study, counting the header as line one. The later IDs starting at 572 and 3002 are local keys for the complement and two irregular start seconds. From 28 October through the end of regular overlap on 16 November 2019, 918 pairs had at least 180 s. The regular A slots at minutes 06 and 46 were covered. Minute 26 slots were not. The expanded roster includes 726 pairs outside the earlier screen, of which 649 are absent from both whale-minute indices, and two additional off-pattern starts. Of the 726, 722 failed on A alone. In four we examined both files. None of 6534 primary or 18 supplemental calibration blocks admitted two sufficiently separated clocks. These periods provide no independent test of the split detector.

For the 190 parent pairs split each 60 s minute into three disjoint 20 s test blocks in alternation. Estimate directions and clock relationships from the other 40 s. After inspecting this sample we fixed a forward check on the next 26 s in each file, fitting only on [140,180) and scoring [180,206) on the A clock. Earlier studies of these recordings include a search for exterior clock anchors and one negative test on a tail with the first minute's template. The new test is a temporal transfer on the same recordings. Neither set is an independent deployment. The check of a nominated example at frame 251090 preceded the large search. Its native trigger is A251099.

| Data | Width | Blocks | Triggers | Strict local | Strict and two clocks | Both partners | Best shared time shift | Stronger arm fixed | Either arm fixed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Parent | 192 | 175 | 46,771 | 336 | 137 | 22 | 1 | 4 | 5 |
| Forward | 192 | 21 | 7,119 | 52 | 23 | 7 | 1 | 3 | 3 |
| Parent | 128 | 175 | 46,771 | 451 | 177 | 27 | 1 | 4 | 6 |
| Forward | 128 | 21 | 7,119 | 74 | 29 | 8 | 1 | 3 | 4 |

There are 29 triggers across 11 file pairs on six UTC dates. For all 29, the 128-frame method found the same triggers, direction-group identities and opposite native frames. All 87 pressure windows are distinct with minimum separation 352 frames within any recording. Repeated series, shared training and the use of scheduled files prevent a count of independent whales or independent trials.

## What can be falsified

1. **Pressure.** The exact comparison operates on 192 tapered samples in 63 frequency bins, 2–7.2 kHz at 16 kHz sample rate. Any one-front fit has arbitrary complex per-bin spectrum and any constant complex gains and delays for the four sensors. Two fixed delay patterns using the calibration and trained bearings, with arbitrary per-bin amplitudes, beat the continuous one-front lower bound on all 29. This persists dropping any one microphone. See [derivation](pressure.md). It concerns windowed spectra. A frequency-dependent transfer, surface or side reflection can make a single emission pass.
2. **Partner choice.** Every trigger is evaluated without the opposite station's held events in the split decision. Both inferred maxima must then have unique primary peaks in predicted groups at the opposite station. A time match is evidence for an association. In 16 of 23 strict forward cases with clocks a partner test failed, although the pressure advantage held on all 23. Treating the two-wave fit alone as truth would be misleading.
3. **Geometry.** At 28 cases either station alone rules out one launch via paths preserving horizontal bearing under the specified angle bounds. If the two instruments see the same pair of launches a single mover requires more than 133 m/s under the horizontal model. The remaining case A2654384 uses a separate vertical-order test and narrower water-speed and reflector restrictions. A late return of an earlier click could overlap another emission. Attribution remains open.
4. **Counterexample.** [Replay the reflection search](reflections.md) on 18 local files with the same dependencies. A synthetic single launch plus one plane image, fitted separately for each case, passed redetection in 19 of the original 22 contexts. Each scene is fitted after selection. No global scene or actual echo rate is inferred.

```sh
python3 -IB verify.py --mode eligible --audio /data/FLACs
python3 -IB reflections.py /data/FLACs
```

With those inputs expect `PASS raw replay eligible 80 196 53890 29`
and `Passing fitted reflections 19 of 22 contexts`. All 80 eligible
files were decoded again for publication. The 918-pair coverage outside
those files was checked against the supplied tables in this pass.
A separate floating-point check on every selected window compared a
fine-grid single-front relaxation and direct least squares for two
fronts, including each omitted channel. Only the integer replay gives
the stated outward bounds. Tolerances, cross-file controls and time
windows are specified in [methods](methods.md).

## Provenance

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). University of New Hampshire and JASCO Applied Sciences (2020), Jennifer Miksis-Olds and the ADEON team, [NOAA NCEI ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), accessed 31 December 2026, [metadata and conditions](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data). [Array calibration guide](https://adeon.unh.edu/sites/default/files/user-uploads/Calibration%20Deployment%20Guide_FINAL_submission.pdf#page=33). [Two-array identification](https://github.com/DenisSergeevitch/whales2human/blob/0c108e606be9d863c455af8f84d66af9eeaa4c2b/experiments/id-twoarrays.md), [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063), [T-3301](https://github.com/DenisSergeevitch/whales2human/pull/3301), [T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314) and contributions of @abarsegov, @lemonleks, @alitsvin, @eugeneasib and others. Baseline and clocks are uncertain. [Algorithm and field guide](methods.md).

Follow the dataset citation and use conditions on the NOAA page.
The public mirror and publisher metadata are linked here for access.
The repository distributes original code, file locators, input hashes,
fitted parameters and derived checks. No recordings, replacement pressure
samples, external notebooks or individual labels are bundled.
The earlier minutes come from @eugeneasib's T-3063. Array tilt and
relative timing work by @abarsegov and others informed the calibration.
Read [T-3512](../../discoveries/two-landers.md) for the separation issue.
We leave both devices' offsets free in the reflection control.
