# Does the last pulse break one buoy's delay pattern?

T-5502 · [#5502](https://github.com/DenisSergeevitch/whales2human/pull/5502) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/ed7ca366b1b5542827d0eece20b32932d6a50a7a/experiments/side-jumps/plan.md) · [All counts](../../experiments/side-jumps/results.txt) · [Shared rhythm guide](shared-rhythm.md)

**Unresolved.** The largest isolated change in 83 complete histories was one 10-microsecond sample. The planned margin was 13 samples. Only **two of nine** histories with a timing contradiction had complete measurements, compared with **81 of 89** feasible histories. The missing steps leave room for a substantial group difference.

## A change on one buoy

[The geometry test](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) found nine sets of final arrivals that contradict a direct path model. [The side check](https://github.com/ivanbaluta/whales2human/blob/d6a6f7c09f00a700514f85965bae14cf7db83e99/theories/failed/side-fronts.md) found local pulses on all four buoys for seven of these nine, but the delays along the vertical axis were too small to tell the sign. A mismatched final pulse might instead show up as a change in the delays **between the three side sensors** on just one buoy.

Keep the same four pulses at each buoy. Use the local AB, AC and BC lags from 2-20 kHz pressure on the three side channels. The Top times nominate the windows and determine the earlier group assignments. The side lags use no Top signal. Require each side to reach three times its local background, all three correlation peaks to reach 0.55 within 28 samples and the three lags to agree around the triangle within two samples.

For each step, take the median of the three absolute lag changes on that buoy. Call this J. A large change on one sensor pair alone cannot make J large. The three pairs share sensors.

| Group | First to second | Second to third | Third to fourth | Largest J at each step, ticks |
| --- | ---: | ---: | ---: | --- |
| Excluded | 31/36 | 33/36 | 33/36 | 1, 1, 1 |
| Feasible | 348/356 | 352/356 | 350/356 | 3, 3, 3 |
| Open | 4/4 | 4/4 | 3/4 | 0, 1, 1 |

Fractions count measured buoy steps out of opportunities. The median J was zero in every cell. No measured J reached seven ticks, the first integer beyond the assumed error for a single change. The 1,188 step uses contain 645 distinct buoy transitions, 622 measured. Shared pulses make the histories dependent.

Compare each buoy's last J with the largest of its two preceding values and the three simultaneous last values on the other buoys. Subtract that competitor and keep the greatest excess E over the four buoys. Each history gets one vote. Tied largest final values cannot give a positive E.

## What could we resolve?

One tick is 10 microseconds. With the [#4581 spacing and error scenarios](../../experiments/layered-clock/direction-plan.md), a 0.385 m edge spans at most 26.56 ticks at 1450 m/s. Two ticks of error at each end and a rotation chord of 0.09 over one step allow 6.3904 ticks in J. Comparing two changes doubles the budget to 12.7808. Hence the first qualifying E is **13 ticks**. Actual buoy rotation and errors are unknown. This is a conditional resolution test.

| Group | Histories | Complete | E on complete histories | Guaranteed jumps | Upper count allowing gaps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Excluded | 9 | 2 | 0 | 0 | 3 |
| Feasible | 89 | 81 | 0 to 1 | 0 | 3 |
| Open | 1 | 0 | unavailable | 0 | 1 |

A missing lag makes the affected J unknown between 0 and 56. For the smallest possible excess use the smallest final value and largest competitors. Reverse those endpoints for the upper bound. These are conservative limits, since the unknown values may depend on one another. All seven possible jumps require missing measurements. An incomplete series need not admit a jump. For example, in the block starting at 179 s the only excluded history was incomplete but could not reach 13 ticks even at the upper bound.

Of 759 distinct marks, 741 passed and 18 were unavailable. On 708 of the 741 supported marks at least one pair had another admissible lag within 0.05 of the highest correlation, including nearby samples of the same peak. Requiring an admissible triangle and allowing all such choices gave the same jump bounds. So did changing the margin to nine ticks without rotation or 22 with larger timing and rotation allowances. None of these diagnostics replaces the primary rule.

## How much can missing steps change the answer?

In each of five blocks with both groups, subtract the feasible jump fraction from the excluded fraction using opposite ends of their bounds. Average equally over blocks. This compares all nine exclusions with 74 feasible histories. Two other blocks contain 15 feasible histories. The one undecided history has no group assignment.

- The **full comparison** ranges from -3.17 to +35.00 percentage points. These bounds describe missing information on one clip. They have no sampling confidence level.
- For **block sensitivity**, omitting the last block gives -3.97 to +18.75 points. It contains one incomplete exclusion whose possible jump alone supplies 20 points of the full upper bound.
- Among **disjoint histories**, 29 of 39 were complete, including one of five exclusions. Rebuilding the comparison over four blocks gives -6.25 to +37.50 points.

The plan required a guaranteed jump in either group in at least two comparable blocks before deciding between groups. There were none. Support also required a lower gain of at least 20 points, a positive lower gain after every block deletion and a positive lower gain with alternative lags. Without resolution the absence of large recorded changes cannot settle the comparison.

A useful next check would trace the 18 unavailable marks back to the level, correlation, lag and closure checks. Count a recurring mark once and measure how many histories depend on it. This can distinguish a concentrated measurement problem from broadly missing evidence without relaxing the cutoffs.

## Reuse and limits

The [#87 alignment](close-lead.md#matching-the-recordings), [#834 broadband histories](../../experiments/path-profile-audit.md#a-human-marked-exchange) and [#5493 selection](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/theories/current/receiver-sign.md) use the same Norwegian recording of 19 December 2023. The first annotation task on B supplies labels. Of 121 unique histories, 112 passed the fourth buoy screen, ten of those fell outside the blocks, two shared final peaks and one lacked a partner. All 99 remained here. Side checks reproduced 389 of 396 supported final marks and 95 fully supported final events.

[#1624](../../experiments/norway-beat-plan.md) used B throughout and [#2107](../../experiments/click-bandwidth/array-plan.md) used C at the end. [#4710](../../experiments/buoy-votes/plan.md) used another interval. [#5046](../../experiments/pulse-paths/plan.md) measured local delays on different dates. These are repeated observations of selected signals, with no independent replication, identified source, known direct path or listener behavior.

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
python3 -I experiments/side-jumps/test_side_jumps.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/side-jumps/side_jumps.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. We checked the metadata, HDF5 chunk checksums and decoded input digests. We did not download or hash the entire 25 GB file.

The [input reader](../../experiments/side-jumps/jump_windows.py) verifies the history and track pins. The pressure cache is 72,864,000 bytes with SHA-256 `1b0d2665423915014fbf69f38756bfec3135eaa783eea161cecffd8d6228a5f2`. It stores 759 marks in B,C,D,A buoy order and increasing local time, then Tetra-A,B,C and 8,000 samples, little-endian float32 in C order. The final 396 cuts matched the corresponding samples in #5500 byte for byte. Keep all raw inputs outside git.

Expect four tests and [these counts](../../experiments/side-jumps/results.txt) ending in `Resolved excess prediction unresolved`. Independent calculations matched every winning and alternative lag set, 1,188 step intervals, 99 excess intervals and eight comparisons including block omissions. After [the initial calculation](https://github.com/ivanbaluta/whales2human/blob/ef66861de835dd743cfeeadfa98d055cebe6d5aa/experiments/side-jumps/side_jumps.py) we added the measured count among distinct transitions and reproduced the previous counts. No rule changed.
