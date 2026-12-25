# Can a trigger at the start tell us which part set the direction?

**A later part of a click window can determine all three measured delays.** In 45 of 606 selected windows we could change the fitted direction by at least 24° between two edits while keeping the first 1.5 ms of filtered sound after the trigger identical. This angle is the effect of a deliberate intervention. It does not measure an error of 24° in the recording.

[Specification and prior knowledge](lock-plan.md) · [Calculation](lock.py) · [All counts and examples](lock.txt) · [Source S130](../../SOURCES.md#s130-mauritius-sparring) · [Main replay](README.md)

Berkenbaum et al. discuss a possible explanation for why their directions sit above a landmark on a whale's head. In [section IV.C.1](https://univ-tln.hal.science/hal-05724023v1), triggering on the first pulse might lock the arrival estimates to that pulse. The [replay](README.md) lets us ask a narrower question. Does keeping the onset fixed force the estimated delays to stay put?

## One example

The trigger comes from hydrophone 0. Leave its whole trace untouched. On the other two, delay one by eight samples (31.25 µs) and advance the other by eight. Repeat with the signs reversed. Do this separately for the whole window, only the samples after 1.5 ms, or only the beginning, with a 0.25 ms transition. The table shows **optical data row 94**, the first case in file 081356 that also passes all extra controls. Lags are in samples. Column 12 uses the two non-triggering receivers.

| Part moved | 01 | 02 | 12 |
| --- | ---: | ---: | ---: |
| None | −4.24 | −45.23 | −41.45 |
| Whole, + | 3.77 | −53.23 | −57.44 |
| Late, + | 3.00 | −53.16 | −57.06 |
| Early, + | −4.23 | −45.91 | −41.53 |
| Late, − | −12.22 | −37.90 | −25.54 |
| Early, − | −5.01 | −45.15 | −41.05 |

The late edit moved the lag between receivers 1 and 2 by about 16 samples in each direction. The early edit moved it by less than one sample. Keeping **only the unshifted tail** of all three signals gave −4.63, −45.33 and −41.41. Keeping only the beginning gave −0.70, −41.51 and −40.95.

## How often was the effect clear?

Of 637 named rows, all have a unique grouping link. Twelve links differ from the location time by more than 1 ms. Nineteen more have another validated mark within 10 ms. Exclude both groups. This limits known overlaps. Unmarked sounds remain possible.

We require all three estimated lags to follow the inserted delays to within one sample for both signs of the whole and late edits, yet stay within one sample of the original under both early edits. Reverse early and late to identify the opposite cases. Require the 10 cm loop screen and a fitted projection inside the unit disk for the original and **all six** edits. These conditions admit a unit direction for the fit. They do not guarantee a physically correct arrival.

| Recording | Eligible | All geometry checks | Follows late | Follows early | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| 081356 | 364 | 218 | 40 | 81 | 243 |
| 085452 | 242 | 123 | 5 | 7 | 230 |
| Total | 606 | 341 | 45 | 88 | 473 |

The 473 undecided windows include 265 that fail at least one geometry check. Without the exclusions, 47 of 637 follow the late edit and 94 the early one. Rows 14 and 1379 illustrate the opposite, early dependence. [The output](lock.txt) also shows rows 12 and 1343 where neither description works.

For two unit directions the straight-line distance between their projections on the array plane cannot exceed the length of the full chord. If the projected distance is L, the angle is at least 2 asin(L/2). For the two opposite late edits this lower bound ranges from 24.154° to 24.964° in the first file and 24.111° to 24.616° in the second. Both signs use the same array, so a common rotation to the camera cannot remove this change.

**Limits on recurrence.** Both files reach the planned three examples. The 45 examples come from five tracks in four scenes on a single day. Scene 3 alone supplies 36, including 31 on one track. Removing the best scene in each file leaves four and one. In scene 7 with one reported focal emitter, **zero of 66** follow either part by these rules. That part of the prediction failed. A separate implementation starting from the WAVs reproduced the counts and angular bounds.

| Last unchanged sample after trigger | Shift magnitude | Strong late in 081356 | Strong late in 085452 |
| --- | ---: | ---: | ---: |
| 1 ms | 8 samples | 47 | 8 |
| 1.5 ms | 8 samples | 40 | 5 |
| 2 ms | 8 samples | 21 | 3 |
| 3 ms | 8 samples | 1 | 0 |
| 1.5 ms | 4 samples | 71 | 8 |
| 1.5 ms | 12 samples | 20 | 4 |

## Could the editing procedure explain it?

These checks were specified **after** the primary counts. Among the 45 late cases, 39 also follow the late edit with the original spectral weights fixed. All 45 follow a different delay pattern that moves both non-triggering channels together. In 44 the lags stay fixed if we move the late part of all three channels together. In 44 the unshifted tail by itself reproduces the original triplet within a sample, with valid geometry. In all 45 the beginning by itself misses at least one lag by more than a sample.

**Thirty-nine pass all four extra checks together**, 35 and 4 in file order. All four in the second file are from scene 8. An independent implementation also reproduced the joint counts. Rows 94 and 1462 are worked examples in [the output](lock.txt). This limits explanations based solely on changing frequency weights or a common timing change. Edits can still introduce interference at the transition. Changes in a 3 kHz filtered window are a test of the estimator, not a physical simulation of an echo.

The strict detector sets the center of a window. Its first threshold crossing cannot by itself tell us which part of that window determined the direction. The later signal might be another part of the same pulse, an internal pulse, a reflected path or another animal. We did not independently identify P0 or P1, measure a source position or test the cause of the vertical offset. A decisive recording would separate the pulses on another synchronized receiver and independently locate the source. Keep both possibilities open when using this table to choose speakers.

## Reproduce

After [the source replay](README.md#repeat-from-source), stay in the same scratch directory with `E` still set. Use the same pinned Python packages. The script checks the WAV and table hashes again. Expect a silent comparison.

```sh
uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 --with soundfile==0.13.1 python -IBW error "$E/lock.py" >lock.txt
cmp lock.txt "$E/lock.txt"
```
