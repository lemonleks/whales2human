# Recover the three Mauritius delays with a different high-pass cutoff

**For this release, keep a 5 kHz high-pass for the grouping time keys and use a 3 kHz high-pass for localization.** Matching on the stored time keys recovers all 1,672 selected rows among the 3 kHz detections. All 5,016 inter-sensor delays, 1,672 energy values and 3,344 camera angles agree with the table. With the released 5 kHz setting, 416 location times match and no triplet matches to 1e−6 sample, even when given the supplied times. This is a replay recipe for one release. It does not establish how the archive was made.

The recovered delays also expose a limitation of the geometry check. In the released calculation the second 10 cm test is mathematically implied by the first. A consistent set of delays can still be physically impossible for a single wave. See [the geometry](#what-the-two-geometry-checks-measure).

**Which part of the sound sets the direction?** In [a separate check of the recovered delays](direction.md), changing only the later part of an arrival can move the fitted direction while the start stays identical. [Code](lock.py) · [Counts](lock.txt).

**[What do the camera angles measure?](bearing.md)** On the same three files, field coverage changes from 15/839 to 822/839 under a change of bearing convention with fixed camera assumptions. Acoustic display coordinates also use two distinct scale factors. [Plan](bearing-plan.md) · [Code](bearing.py) · [Counts](bearing.txt).

[Full plan, changes and prior knowledge](plan.md) · [Program](audit.py) · [All counters](audit.txt) · [Source ledger](../../SOURCES.md#s130-mauritius-sparring)

## Repeat from source

Linux with Bash, curl, sha256sum, cmp and uv. Run from the repository root. Allow about 742 MB of audio and space for the Python environment. The script fetches eleven files, verifying the [four tables](../sparring-raw.sha256) and [seven further files](inputs.sha256). It treats the archived notebooks and utility as inert inputs for version checks. Only this repository's Python program runs. The paper is context, no PDF reader is required.

```sh
E="$PWD/experiments/optical-times"
scratch=$(mktemp -d)
cd "$scratch"
bash "$E/replay.sh"
uv run --no-project --python 3.12 python -I "$E/range.py" >range.txt
cmp range.txt "$E/range.txt"
uv run --no-project --python 3.12 python -IBW error "$E/bearing.py" >bearing.txt
cmp bearing.txt "$E/bearing.txt"
```

Expect `clocks and delays match the audit` after comparison against the supplied **audit output**, followed by silent comparisons of the [range check](range.txt) and [bearing check](bearing.txt). To run only [that check](range.py), place the optical CSV in `inputs/01_data/ground_truth_optical/` under its original filename and use the last two commands. Use a separate empty folder for a fresh run. No manual event selection.

## Which change worked?

On file 081356 a search over 1,340 filter and window combinations found a match to all 471 triplets using a fourth-order 3 kHz high-pass, with no change to the 2,048-sample window. This **exploratory** choice also matched the remaining 870 and 331 triplets. The [plan](plan.md) describes the search and what was already known. A direct check on whole files then kept the released method fixed except for the cutoff. The public script compares the two fixed settings. It needs no search or GPU.

| File | 5 kHz exact strict keys | 3 kHz exact strict keys | Joint time, triplet and energy at 3 kHz | Grouping keys at 3 kHz vs 5 kHz |
| --- | ---: | ---: | ---: | ---: |
| 081356 | 114 | 471 | 471/471 | 84 vs 471 |
| 085315 | 249 | 870 | 870/870 | 173 vs 870 |
| 085452 | 53 | 331 | 331/331 | 63 vs 331 |
| Total | 416 | 1,672 | 1,672/1,672 | 320 vs 1,672 |

Use the 3 kHz filter for **both** the strict trigger and the signal used to measure the three delays. With the full-file median all supplied location times require a common trigger threshold on the normalized signal in [79.998396, 80.014900), rounded. The published integer threshold of 80 works. Switching the permissive path to 3 kHz instead recovers just 581/2,554 validated times, compared to 2,553 with 5 kHz.

## What went wrong at 5 kHz?

[Berkenbaum et al.](https://univ-tln.hal.science/hal-05724023v1) used one detector setting to keep faint clicks for grouping into trains and a stricter one to locate arrivals across three sensors. The released optical table links the two times. [Module 04 in the dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) says to match the strict output on session and `T_H0_loc`. All three recordings come from one encounter on 4 May 2023. The middle file has no resolved pair. We keep all its rows.

| File | Permissive edges vs Table S1 | Validated times recovered | Optical grouping times recovered | Optical location times recovered | Within 0.5 ms | Best possible exact with a file-specific cutoff |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 081356 | 1,158 / 1,158 | 835/835 | 471/471 | 114/471 | 461 | 119 |
| 085315 | 1,445 / 1,445 | 1,261/1,261 | 870/870 | 249/870 | 857 | 256 |
| 085452 | 558 / 558 | 457/458 | 331/331 | 53/331 | 293 | 66 |
| Total | 3,161 / 3,161 | 2,553/2,554 | 1,672/1,672 | 416/1,672 | 1,611 | ≤441 |

Exact means the same 256 kHz sample. All times are on that grid with no rounding residue, and there are no duplicate keys within either tested list in a file. At ±2 samples we recover 819 strict keys. At ±128 samples the count rises to 1,611, so in many cases we can find a nearby event. That weaker join need not return the same wave. Among the two primary scene pairs we recover exactly 32/145 and 13/113 strict keys. No fixed shift through ±512 samples improves on zero in any file. Keeping the detector's first omitted edge adds nothing.

Table S1 has 2,553 detected true positives, exactly the number of matches to the validated tables. The one extra listed mark is index 378 in 085452. Its required threshold is simultaneously at least 10.225 and below 6.937. We cannot tell how it entered the file. Table IV counts strict **true positives** before geometric screening. Our strict counts of 834, 1,305 and 466 are raw candidates and should not be equated with those positives.

At a requested trigger the preceding 565 normalized values must all be at or below the threshold and the current value above it. This gives one interval per key. For example optical data row 2 requires at least 78.403 and below 69.127. **322 rows have no possible interval** even with a separate threshold for each. With a common threshold, at most **424** intervals overlap. Both bounds give the detector back its omitted first edge. Fitting 82 instead of 80 on 081356 gets 117 there and 254/870 and 50/331 on the other files. The planned 99% transfer fails.

## Why the filter matters even with the original times

At 5 kHz, even using the supplied timing keys changes a required check for 360 rows, including 165 of the 637 named ones. If the three measured differences all describe one front, the difference from 0 to 1 plus that from 1 to 4 should equal that from 0 to 4. Multiply the absolute discrepancy by sound speed to express it as a distance. The paper requires at most 10 cm (section II.E). Here we test that condition alone. Below we also check the second residual and the camera angles.

| File | Stored loops within 10 cm | Rebuilt within 10 cm | Named rows lost | Largest lag error ≤0.1 sample | Largest lag error >1 sample | >1 despite both loops passing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 081356 | 471 | 396 | 64/381 | 87 | 114 | 39 |
| 085315 | 870 | 700 | no named rows | 250 | 262 | 93 |
| 085452 | 331 | 216 | 101/256 | 8 | 171 | 59 |
| Total | 1,672 | 1,312 | 165/637 | 345 | 547 | 191 |

At 5 kHz the number of matching triplets within 1e−6 sample is zero, as is the number of energies matching within 1e−6 dB. The conclusion does not require this precision. In optical data row 24 the stored delays miss closure by 0.515 cm and the reconstruction by 39.650 cm. Both the stored loop field and the loop computed from the supplied delays pass for every row. Even leaving out the largest file, 190 of 802 rows lose that pass.

**The two mismatches are separable.** Among 709 rows with a regenerated strict trigger within 0.5 ms and both reconstructed loops within one sample, replacing the supplied time with that trigger changed **zero** triplets by more than a sample. The timing mismatch alone cannot explain a replay error that remains at the exact supplied times. The analysis never chooses which arrival was a direct click or an echo.

**Allowing every nearby start time still fails at 5 kHz.** For each row take the best of all 257 offsets through ±128 samples, an oracle that can even pick times the detector never produced. In file order, 408, 719 and 226 rows can pass the loop test. That leaves 319 failures. No row can recover all three stored delays within 1e−6 sample. At a tolerance of one whole sample 371, 626 and 178 can match, with 371, 625 and 175 also passing the loop at the matching offset. For the named rows, 57/381 and 93/256 still fail closure for every offset. Tightening and loosening all decision tolerances by 1e−8 in their own units leaves these counts unchanged.

## What the two geometry checks measure

Let b be the three measured differences converted to cm. The rows of D are the sensor separations projected into the array plane, in order 01, 02, 12 using the article’s labels. The first plus the third equals the second. Because the sensors are noncollinear, these two independent columns of D span the plane perpendicular to (1,−1,1). Therefore the distance from b to its unconstrained least-squares fit is

```text
min_g ||b − Dg|| = |b01 − b02 + b12| / √3
                  = loop error / √3.
```

Thus if the loop error passes 10 cm, the unconstrained residual is at most 5.774 cm. The calculation in [Module 04](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/04_spatial_localization.ipynb) uses that fit, with no unit-disk constraint in the residual. The formula used to compute camera angles cannot change that residual. When the squared length s of the fitted tangential vector exceeds one, adding a normal component √|1−s| gives squared length 2s−1. This angle convention leaves the original timing fit unconstrained.

The stored fields obey this identity to 1e−6 cm in all 1,672 rows. The recovered delays reproduce both error fields and both camera angles to 1e−6 cm or degree. Of the 846, 1,309 and 471 strict candidates, 554, 931 and 345 pass the loop limit. The second condition removes none. Those 1,830 candidates cover all 1,672 table rows, with 158 others. The table still supplies selection and identity.

A physical plane wave also needs the length of g to be at most one. We find 156 projections outside the unit disk, including **2 of 637** named rows. The [HAL manuscript, section III.C](https://univ-tln.hal.science/hal-05724023v1) describes ten marginal cases in 637. The optical subset flag alone, the two final names alone and their intersection each give the same 637 rows and two cases here. We cannot reconcile the count of ten with this release. Projection outside the disk can be a very small error. We therefore minimized the residual **over the disk**. Four rows require more than 10 cm (2, 1 and 1 in file order), two of them named.

In optical row 144 the closest physical plane wave needs a 15.07 cm residual. On one baseline alone the measured path difference exceeds the receiver separation by 13.16 cm. No source distance or array tilt can repair that particular difference under straight propagation at 1,541 m/s. A point and its image in a plane reflector each obey the same triangle inequality when the same wave is picked at both receivers. Mixing paths, selecting different internal pulses or other measurement errors could account for it. These data do not establish a second caller.

## Could a nearby source explain those rows?

The plane-wave test can be too strict for a source close to the array. Here is a weaker bound valid at **any** range under straight propagation at the given speed. True delays lie in the plane normal to n = (1,−1,1) by timing alone. Every true range difference is bounded by the corresponding sensor separation by the triangle inequality. Project b onto that plane as p = b − n(n·b)/3. Write e for the largest amount by which any |pᵢ| exceeds its sensor separation, or zero if none does. The first correction, perpendicular to the plane, costs |n·b|/√3. A unit step within the plane can reduce a single coordinate by at most √(2/3), the length of a projected coordinate axis. So the total correction in Euclidean norm must be at least

```text
sqrt((n·b)²/3 + 3e²/2).
```

At 1,541 m/s this bound alone exceeds 10 cm in optical rows **144, 301 and 1565**, requiring at least 15.07, 11.70 and 12.53 cm respectively (rounded). The first two have names. At 1,500 m/s rows 144 and 1565 still exceed 10 cm, and at 1,450 m/s only row 144 does. The 10 cm here is a joint error budget on the three path differences. It differs from an allowance of 10 cm per pair. The true error is unknown. A smaller lower bound leaves the question open.

**The fourth case is different.** In row 1023 the best plane wave misses by 10.261 cm. In array-plane coordinates in cm take sensors (0,0), (51.3,0), (25.65,√(21.5²+30.29²)). A hypothetical point at (0,1037) is 10.002 m from its nearest receiver. Its actual spherical path differences miss by only 9.814 cm. So rejection under the plane approximation alone would be too strong even at this distance. This construction demonstrates feasibility within the budget, with no claim about the source's actual location.

## Reading the output

* `permissive` and `strict` give exact, two-sample and 128-sample matches cumulatively. `gaps` gives the number of adjacent gaps, minimum in samples and counts at ≤565, ≤1,024, ≤1,661, <2,048 and ≤2,560 samples. `adjacent retained` requires both adjacent detector edges in the corresponding table. The detector can separate two isolated crossings 566 samples apart. The 8 ms measurement window itself does not impose an 8 ms gap.
* `ceiling` gives empty intervals, maximum overlap, number of disjoint optimum regions and first optimum rounded for display. `empty interval` identifies the first counterexample by validated index or one-based optical data row, ignoring the header.
* `delays` gives row count, count more than 128 samples from the supplied key, three nested or disjoint lag counters (≤1e−6, ≤0.1, >1), and exact energy count. `loc` uses the supplied time, `strict` and `fit` use nearest regenerated times, `clust` uses the grouping key, `minus` and `plus` move the supplied key one sample. `stable screen` compares two reconstructions. `loop` compares the archive and the replay at the supplied time.
* `near` varies both tolerances by the stated slack. The three match columns use the same thresholds as above except the final one counts successes **within** one sample. `both` also requires a loop pass at the same offset.

## What remains open

The [released program](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/01_click_detection.ipynb) uses **whole-file** normalization. The manuscript describes a **sliding** median. A 24-bit acquisition system is described, while the downloaded WAVs have 16-bit samples. The exact processing history, intermediate strict output, any changes before export and full recording precision are unknown. No discrepancy tells us which version or step differs.

Separate code independently reproduced the detector, the threshold bound and recovery at 3 kHz. A separate CUDA calculation checked the 257-window comparison with the CPU replay. The first raw-window search halted on a zero Fourier product. Its continuous limit is zero, used only in that exploratory search. The whole-file direct replay needs no such exception. Earlier spacing-based identity attempts on the same encounter are disclosed in the plan.

These are finite counts on one encounter with overlapping analyses. Another implementation on the same files checks reproducibility only. Do not infer missing calls, misidentified whales, a second source, aborted communication or listener motion. A decisive check would use the exact preprocessing and intermediate arrival table that generated the video-linked rows, with versioned inputs. The existing [data request](https://github.com/DenisSergeevitch/whales2human/issues/1062) covers the field team.
