# Do all four buoys register the same fall on the fourth pulse?

T-5509 · [#5509](https://github.com/DenisSergeevitch/whales2human/pull/5509) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/a365fbc9328af20bdcfcfde46b33b98346a1d05f/experiments/four-buoys/plan.md) · [Counts and controls](../../experiments/four-buoys/results.txt) · [Shared rhythm](shared-rhythm.md)

**All four buoys recorded a fall of at least 3.010 dB in 18 of 99 histories.** Independently shifting three buoys within the same time and timing groups gives an expectation of 1.042 such histories. Shifting the three together gives 6.891. All 18 were in the 89 histories whose arrival times fit the earlier model. This comparison tells us little about the nine timing conflicts.

## What changed from the previous comparison?

[The pressure study](https://github.com/ivanbaluta/whales2human/blob/3de59a479d853fe0db5950030980ed694113daaf/theories/current/side-drop.md) found a 1.913 dB extra fall in timing conflicts relative to controls on the same buoy. That was below the planned 3.010 dB margin. Different buoys could have different comparison partners. Here each original four-buoy history gets one vote. We ask how often a large fall occurs on every receiver in the same aligned sequence. A change in a group mean can occur without any four-way falls.

On each buoy take the greatest 0.5 ms RMS pressure in the central 3 ms on each of three side sensors. Convert to dB relative to 1 Pa and average across sensors. Subtract the fourth level from the mean of the first three. Count a fall when this difference reaches 10 log10(2) dB, a factor of two in geometric mean squared RMS. This measures received pressure including background. It does not require the fourth pulse to be quieter than **each** of the preceding three.

| Final Top timing group | Histories | No buoy | One | Two | Three | All four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Feasible (F) | 89 | 58 | 7 | 5 | 1 | 18 |
| Contradiction (X) | 9 | 6 | 2 | 0 | 1 | 0 |
| Undecided (O) | 1 | 0 | 1 | 0 | 0 | 0 |
| All | 99 | 64 | 10 | 5 | 2 | 18 |

The [geometry groups](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) describe compatibility with a direct path model. They cannot certify a source or identify the wrong mark. Ten histories crossed the threshold on just one buoy. Two reached three buoys but missed the fourth. Either outcome could reflect receiver conditions, signal direction or the threshold itself.

## How many coincidences would local fall rates produce?

Buoys B, C, D and A registered 29, 23, 25 and 21 falls. We preserved each buoy's counts within every combination of geometry group and 29 s block, using the fourth B time. Within a cell of n histories sort by fourth B time and hold B fixed. Circularly rotate the ordered sequences of C, D and A independently. Count all n cubed combinations, including the original order. A rotation moves a complete local four-pulse measurement.

If the four counts in one cell are b, c, d and a, the expected number of four-way hits is b c d a divided by n cubed. The [scorer](../../experiments/four-buoys/four_buoys.py) counts hits under each alignment and combines the cell distributions by exact integer convolution. Only **five of 13** cells allow the total to vary, all in F. In every X cell at least one buoy has no qualifying fall. **Zero is the only possible X result under these rotations.** The 18 vs zero split is no test of a difference between groups.

| Block start in clip, s | Histories | All four | Expected | Observed minus expected after omitting this block |
| --- | ---: | ---: | ---: | ---: |
| 5 | 5 | 0 | 0.000 | +16.958 |
| 34 | 10 | 4 | 0.256 | +13.214 |
| 92 | 10 | 3 | 0.198 | +14.156 |
| 121 | 6 | 0 | 0.000 | +16.958 |
| 179 | 5 | 2 | 0.375 | +15.333 |
| 208 | 24 | 5 | 0.181 | +12.140 |
| 237 | 39 | 4 | 0.032 | +12.990 |

The observed count was the maximum attainable under the separate shifts. In this reference model the exact fraction of alignments reaching 18 is 1 / 1,481,822,530,272,000. This very small fraction depends on assigning equal weight to rotations and independent phases to cells. It is **not** the probability of a shared source or of an incorrect link. Nomination by [aligned broadband Top peaks](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/receiver-sign/plan.md) already selects a particular set of histories. Shifts can disrupt shared trends and the alignment of repeated pulses.

## Does one sequence or one buoy explain the result?

The 1,584 mark uses involve 759 distinct buoy and tick combinations. Of those, 446 recur, at most four times each. Twelve span multiple blocks. We therefore checked 39 histories that share no marks. We also shifted C, D and A together against B, preserving their alignment with each other.

| Comparison | Histories | All four | Expected | Inclusive upper tail under shifts |
| --- | ---: | ---: | ---: | ---: |
| Separate shifts | 99 | 18 | 1.042 | 6.75e-16 |
| Three shifted together | 99 | 18 | 6.891 | 1.39e-5 |
| Disjoint histories | 39 | 5 | 0.183 | 1.07e-8 |
| Any strictly positive fall | 99 | 34 | 10.542 | 8.41e-12 |
| Fall in centre to background ratio of at least 3.010 dB | 99 | 13 | 0.693 | 1.09e-9 |

**The planned within-clip criterion held.** The primary upper tail was below .05, the excess stayed positive after each block omission and it remained positive on disjoint histories. The last two readings use different measurements and cannot replace the primary result. The ratio comparison uses the flank medians from [#5504](https://github.com/ivanbaluta/whales2human/blob/0e017288b851afbe22b3f55f44637933aa617129/theories/current/side-level.md). No row represents a separate encounter.

## What could the narrower screens have shown?

All 396 local four-pulse pressure measurements were available. Some were absent from the earlier studies because of delay quality or lack of a comparison partner. We applied each earlier mask to the same pressure decisions. The lower count requires four observed falls. The upper count allows every unobserved buoy to fall unless an observed buoy already failed. A history with no measurements contributes only to the upper bound.

| Screen | Histories with 0 / 1 / 2 / 3 / 4 buoys available | Four-way bounds | With all pressure data |
| --- | --- | ---: | ---: |
| [Local delays, #5502](https://github.com/ivanbaluta/whales2human/blob/8aee1c0929588da01465d18cb532ef1e3db501f7/theories/current/side-jumps.md) | 1 / 1 / 1 / 13 / 83 | 17-20 | 18 |
| [Paired endpoints, #5507](https://github.com/ivanbaluta/whales2human/blob/3de59a479d853fe0db5950030980ed694113daaf/theories/current/side-drop.md) | 16 / 40 / 0 / 1 / 42 | 10-34 | 18 |

Neither narrower screen could characterize four-way falls in X beyond a bound of zero to one. Missing coverage does not establish absence.

## What is still open?

This is an alignment result on a reused recording. A common level change at multiple receivers, propagation, detection choices or an unusual earlier pulse could all contribute. It does not establish a particular whale, a listener response or a special role for position four. The next check could take each of the four positions in turn as the target against the other three, holding the roster fixed. Similar excesses at earlier positions would challenge a fourth-position explanation. The original history search also treats the endpoint differently.

Independent calculations with direct array rotations matched all 62 reported distributions and inclusive tails exactly. A separate reconstruction matched every threshold decision and both coverage masks on all 396 buoy histories.

## Replay

Use [Mine et al., Zenodo 24194869, v6.0](https://doi.org/10.5281/zenodo.24194869), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the [S87M annotations](../../SOURCES.md#s87m-norway-annotations) and [S09 WhaleSonic recording by Rychen et al.](../../SOURCES.md#s09-whalesonic). The authors' guide explains the two annotation tasks. Use the [#87 hashes](../../experiments/close-lead.sha256), Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, soundfile 0.13.1 (libsndfile 1.2.2), h5py 3.16.0 and curl. Set `D` to an empty directory outside git. From this checkout run

```sh
url=https://zenodo.org/api/records/24194869/files
for f in 2023-12-19--22-10-13--fully_annotated_clip.wav annotated_no_orca_clicks.csv annotated_with_orca_clicks.csv
do
  curl -fLsS --retry 3 "$url/$f/content" -o "$D/$f" || exit 1
done
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5493/head
git archive --format=tar --output="$D/ref.tar" bbf7503e8396326605091be528f01817e91914d0 \
  experiments/receiver-sign experiments/close-lead.sha256 experiments/close_lead.py
tar -C "$D" -xf "$D/ref.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5498/head
git archive --format=tar --output="$D/geometry.tar" b343be53fe4b29c0d99ef99520ce39ab67d23b57 \
  experiments/top-arrivals experiments/s09-tdoa-branches/score.py experiments/lead_download.py
tar -C "$D" -xf "$D/geometry.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5502/head
git archive --format=tar --output="$D/side.tar" 8aee1c0929588da01465d18cb532ef1e3db501f7 experiments/side-jumps
tar -C "$D" -xf "$D/side.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5503/head
git archive --format=tar --output="$D/level.tar" c46a5380bb5909713dcaf5a72d2eb34fe291f3c8 experiments/side-loss/side_loss.py
tar -C "$D" -xf "$D/level.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5504/head
git archive --format=tar --output="$D/blocks.tar" 0e017288b851afbe22b3f55f44637933aa617129 experiments/side-level/side_level.py
tar -C "$D" -xf "$D/blocks.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5506/head
git archive --format=tar --output="$D/drop.tar" 47c19d4a60e57d660e22705b5636828c39ffa4d3 experiments/side-blocks/side_blocks.py
tar -C "$D" -xf "$D/drop.tar"
python3 -I experiments/four-buoys/test_four_buoys.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/four-buoys/four_buoys.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.

Expect six tests and `Four-way falls enriched here`. Compare the output with [results.txt](../../experiments/four-buoys/results.txt). The [plan](../../experiments/four-buoys/plan.md) records the decoded pressure digest, timing and prior exposures. No signals, event lists or positions are included.
