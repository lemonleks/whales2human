# Inverted returns on two Blake recorders

[T-5488](../../theories/current/blake-eleven.md) · @wargoblin with OpenAI Codex · exploratory · 1 January 2027 UTC · [Plan](plan.md) · [13 pairs](events.tsv)

The replay has two independent entry points. One remeasures the pressure
from two local files. The other checks proposed paths from fixed numbers
by forward integration. Neither downloads data or writes files. Run
from the repository root with assertions on. Tested on Python 3.12.16,
NumPy 2.3.5, SciPy 1.18.1 and SoundFile 0.14.0 with libsndfile.

## From the small tables

Only NumPy is needed for these commands.

```sh
python3 -IB experiments/blake-eleven/check.py
python3 -IB experiments/blake-eleven/check.py --details
```

Expect 13, 0, 13 and 1 joint successes in order, out of 13, 8, 13 and
8. The detailed output lists the absolute errors per event. The fixed A
centre alone gets 12 of 13 and 7 of 8 within 0.25 ms. No early arrival
or B gap is predicted by this comparator.

## From the recordings and cast

Save the original [A FLAC](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20191029T220618Z.flac)
and [B FLAC](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20191029T215958Z.flac)
under their original names in one directory. The [plan](plan.md) gives
both SHA-256 values. Optionally save the
[AR40 fileset](https://service.rvdata.us/data/cruise/AR40/fileset/609583)
as a local tar.gz. Substitute local paths below. The two commands can
run separately.

```sh
python3 -IB experiments/blake-eleven/pressure.py /data/FLACs
python3 -IB experiments/blake-eleven/check.py --cast /data/ctd.tar.gz
```

Expect 13/66 B hits in the target minute and 2/83 A hits in the first
minute. All 26 head frames, pass flags, native lags, refined spacings and
scores must agree with [events.tsv](events.tsv). The integer score and
gate are evaluated **before** refinement. Each score is the signed
correlation of the four concatenated, centred first-difference patches.
The 512-frame interpolation context is required for the selected pairs.
All selected pairs have it. The CTD check rebuilds the column from 880
distinct depths and compares all 869 values to 1e−9 m/s.

## What is fixed in the geometry replay?

[tracks.tsv](tracks.tsv) stores positions in metres and velocities in
m/s. The suffix gives the number of events used for the fit. Time zero
is B second 509 and A second 180 before the residual clock adjustment.
The 329 s alignment includes a −51 s epoch correction to the 380 s
difference between file labels. The station vector comes from an earlier
fit leaving out 29 October, the clock term from an earlier seven-event
two-station fit on that date, and the head projection from 43 previously
paired heads. These are assumptions, not independent surveys. Only
within-file spacings cancel a constant clock offset.

[paths.tsv](paths.tsv) supplies candidate common launch times in seconds
and reciprocal horizontal slownesses w in m/s for four paths per event.
They let a reader check each solution without repeating a non-convex
search. No late times or predicted gaps are inputs. For each row evaluate
the position at launch from the origin and velocity in tracks.tsv.
Check that B receives the early wave at the observed time and that all
four integrated horizontal ranges match the proposed points. This
constrains the launch time and the slownesses. The 2 mm and 0.002 ms
closure limits test numerical consistency only.

In a layer with speed c and vertical coordinate z, the horizontal
distance and time integrands are c/√(w²−c²) and w/(c√(w²−c²)).
[check.py](check.py) uses their exact linear-layer integrals. Branch
−2 descends directly. Branch 190 first rises to c = w between depths
190 and 191 m. It occurs on three early B paths in the five-event
surface fit. Add twice the leg between turn and source. For each
reflected path add twice the leg between surface and source instead.
No critical horizontal extensions are used. The result verifies
available paths without establishing first arrival, detectability or
the absence of other branches.

### Origin of the examples

This package verifies the fixed examples. It does not rerun parameter
optimization. For transparency, the original fit used these conventions.

* Origin at the median early B reception time of the training events.
  At each trial position and velocity solve launch time by subtracting
  the early B travel time from reception time. Use velocity
  3u/√(1+u·u), Cartesian position bounds ±18 km, depth 1–867 m.
  For both fits prefer the most training events with complete rays,
  then the least squared residual. The retained examples are complete.
* For one source, match B gap with a 0.25 ms scale and B early direction
  with unit-vector differences multiplied by 180/π. Starting positions
  came from individual B gap and bearing fits. Try the median at rest,
  linear regression and near or far solutions at rest, keeping at most
  three distinct starts. No A residual selected the trajectory.
* For two sources, match both gaps at 0.25 ms, early A minus B time at
  0.5 ms, and both early and late directions at both stations as above,
  with half weight on the late A direction residual. Use median positions
  at rest and linear regressions from separate direct-path point fits.
  Both sources launch at exactly the same instant throughout.
* The original search also explored other speed caps, launch offsets,
  bearing and phase objectives, profiles and ray choices. These examples
  use a common speed cap and profile. They answer an existence question.
  No fitted positions are offered as localizations of identified animals.

### Scope of the checks

The [initial plan](https://github.com/wargoblin/whales2human/blob/2669cb01ad6a3d9f64e43ac903c5d444449e35fb/experiments/blake-eleven/plan.md)
is retrospective. On 1 January we also replayed the already known
first-five two-source fit to show the same split next to the surface
fit. This additional comparison uses the same thresholds. We report
both the earlier 58 s A tally and the planned 60 s tally. No late
matches were dropped.

Codex implemented a separate pressure reader and direct local patch
comparison, compared every refined lag to the original analysis,
and checked the paths with a different algebraic form of the travel
integral. Across 208 paths the largest range discrepancy was below
0.002 mm. All 156 derived timing predictions agreed with the original
calculation to within 0.000002 ms. These are computational checks of
the same data, with no second analyst or independent date.

## Provenance

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team,
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI, accessed 1 January 2027.
[Metadata and use conditions](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
Both FLACs were downloaded again and hash checked. These recordings
overlap previous Blake work. See the [two-array calibration history](../blake-fronts/README.md#provenance),
including @abarsegov, @lemonleks, @alitsvin and @eugeneasib.
The same recordings underlie many derived tables. No audio or external
labels are included here.

[SAR40CTD](../../SOURCES.md#sar40ctd-two-processed-ar40-profiles).
Rolling Deck to Repository, Woods Hole Oceanographic Institution,
R/V Neil Armstrong, Jennifer Miksis-Olds, Joseph Warren and the ADEON
team, Laura Stolp (processing), Suzanne O’Hara (provider).
[AR40 SBE-911+ fileset 609583](https://doi.org/10.7284/609583),
2020, Public Domain Mark 1.0. Archive checked again on 1 January 2027, SHA-256
`84f1256f891c7c13e101ee2bbce232f37f6df3a5725171a8b87802d3db58f80c`.
The check pins the decompressed BLE member `ar40005_1db.cnv` by SHA-256
`df40adedf69b302c6f5dc541d5c6a1692ad0edf5d8b399ae99bed88aebae8acd`
so repacking is harmless. Use the 27 October 2019 12:30:41 UTC
downcast, two days earlier, through the first maximum depth.
Follow [T-3459 by @eugeneasib](../ble-profile/plan.md) for sensor 1
quality checks. Interpolate temperature and salinity at integer metres
0–868, holding the first values up to the surface. Compute [speed.txt](speed.txt)
using Kenneth V. Mackenzie's [nine-term equation](https://doi.org/10.1121/1.386920)
(1981, equation only). The check uses the derived speed column and
linearly interpolates speeds between metre boundaries.
