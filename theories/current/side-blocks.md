# Do timing conflicts have weaker centres within the same blocks?

T-5506 · [#5506](https://github.com/DenisSergeevitch/whales2human/pull/5506) · @ivanbaluta · [Plan before the comparison](https://github.com/ivanbaluta/whales2human/blob/068c977b3f8b4ee5053baf585379b2dce048cb61/experiments/side-blocks/plan.md) · [Full counts](../../experiments/side-blocks/results.txt) · [Shared rhythm](shared-rhythm.md)

**The predicted pressure deficit did not hold.** Across five matched time blocks, the centres of the conflict marks were **1.038 dB stronger** on average than those of the feasible marks. Their background was 0.190 dB lower. Removing just the first matched block reversed the central comparison. Neither a weaker centre nor a higher background consistently distinguished these groups.

[The earlier pressure audit](https://github.com/ivanbaluta/whales2human/blob/0e017288b851afbe22b3f55f44637933aa617129/theories/current/side-level.md) examined only 12 weak marks. The six associated with timing conflicts and the other six never occupied the same 29 s block. Here we start from all 759 nominations and compare the groups on the same buoy in the same block. We used the same recording and knew the earlier findings. There is no new encounter or independent test of a whale's behavior.

## How many marks could be compared?

[The geometry study](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) used the last arrival on each of four buoys. Nine histories contradicted the direct path model (X), 89 admitted at least one solution (F) and one remained open (O). Each history has four successive marks on each buoy. The group label describes the **history**, including when we examine its earlier marks. It does not establish which local mark caused a timing conflict.

| Histories using the mark | Distinct buoy and tick keys | Appearances | Below the previous level gate | Matched keys |
| --- | ---: | ---: | ---: | ---: |
| X only | 87 | 115 | 5 | 87 |
| F only | 647 | 1,412 | 6 | 507 |
| X and F | 9 | 21 | 0 | - |
| X and O | 12 | 32 | 1 | - |
| O only | 4 | 4 | 0 | - |
| Total | 759 | 1,584 | 12 | 594 |

We set aside 25 marks with shared or open labels and kept the full label sets in all subsets. Of the remaining 734 marks, 140 F marks had no partner. This includes **all six** low F marks. Five low X marks entered the comparison. Thus we can compare the broader groups but still cannot make a direct comparison between the two sets of low marks.

Within each buoy and local 29 s block, pair each X with every F at least 80 ms away, keeping their pressure windows separate. Twenty of 32 occupied cells contributed. They cover all four buoys, five blocks, all nine X histories and 74 of 89 F histories. We required three buoys, three blocks and five X histories. The 1,474 pairs are dependent. One X appears in 54 pairs and one F in ten. First average across partners of each X, then across X marks in each cell, across buoys within a block and finally across blocks. Each block gets one fifth of the weight.

## How to read the differences

On each of three side hydrophones use the maximum 0.5 ms RMS in the central 3 ms and the median RMS over two 35 ms flanks. Convert each pressure to dB relative to 1 Pa and average over sensors. Central pressure includes noise. The flanks may contain other pulses. No measurement had to pass a side filter to qualify.

- **Centre deficit** is feasible minus conflict central pressure in dB. Positive means a weaker centre in X.
- **Background excess** is conflict minus feasible background in dB. Positive means higher background in X.
- Their sum is the deficit in the log centre to background ratio. A negative value means a higher ratio in X.

| Block start, seconds into clip | X marks | F marks | Centre deficit, dB | Background excess, dB | Ratio deficit, dB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 92 | 16 | 72 | -9.273 | +0.889 | -8.384 |
| 121 | 37 | 17 | +1.922 | -1.936 | -0.014 |
| 179 | 16 | 44 | -1.201 | +1.426 | +0.225 |
| 208 | 8 | 163 | +2.216 | -0.490 | +1.725 |
| 237 | 10 | 211 | +1.146 | -0.837 | +0.310 |
| Equal blocks | 87 | 507 | **-1.038** | **-0.190** | **-1.228** |

The central deficit was positive in three blocks. The 92 s block went strongly the other way. Omitting it gave **+1.021 dB** for centre and +0.561 dB for the ratio. Single-buoy omissions gave central deficits from -1.807 to -0.354 dB. These are sensitivity checks on one clip.

We required the proposed component to reach 10 log10(2) dB (about 3.010 dB), to exceed the other component and to accompany a positive ratio deficit. Its direction, its lead and the positive ratio deficit also had to survive each block and buoy omission. Neither component met those conditions. The plan leaves the explanation unresolved.

## Why the last position looks different

| Comparison | Matched X / F | Pairs | Blocks | Centre deficit, dB | Background excess, dB | Ratio deficit, dB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nearest without reuse | 67 / 67 | 67 | 5 | -0.381 | -0.524 | -0.905 |
| Fourth positions only | 33 / 178 | 276 | 5 | +3.438 | -0.298 | +3.139 |
| 39 disjoint histories | 71 / 277 | 923 | 4 | -1.622 | -0.088 | -1.710 |

In the fourth-position comparison the block starting at 237 s has only **one** eligible X mark, on buoy C, compared with 38 F marks. Its +18.715 dB centre deficit receives 20% of the total weight. Remove that block and the fourth-position estimate becomes **-0.382 dB**. Remove buoy C and it becomes **-0.749 dB**. The reversal limits what we can say about the last pulse. We retained the original weighting. After seeing this contrast we expanded the printed block counts and omissions for the sensitivity panels.

We also repeated the two substitution orders from [#5504](https://github.com/ivanbaluta/whales2human/blob/9c9c2ecf063fc5d5b009046104fb5223cc8e69ab/experiments/side-level/plan.md) on the primary pairs. Allowing the limiting sensor to change gave centre and background contributions of -0.862 and -0.101 dB to a -0.964 dB ratio deficit. Small discrepancies in sums reflect rounding.

## What would separate the explanations?

One history can be loud throughout, while another has a sharp change at its final pulse. A next check would compare the fourth pressure with the first three on the **same buoy and history**, then compare these changes across groups in shared blocks. Show the result with and without the influential block. Keep repeated and ambiguous marks visible. No pressure comparison here verifies a direct arrival, caller or listener.

An independent implementation used explicit weights for each pair and substituted pressure summaries in both orders. It reproduced coverage and all four pressure measures for 131 cell, block, omission and overall comparisons within 1e-10 dB. This checks the calculation on the same data.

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
python3 -I experiments/side-blocks/test_side_blocks.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/side-blocks/side_blocks.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.

Expect six tests and `Within-block prediction unresolved`. Compare the output with [results.txt](../../experiments/side-blocks/results.txt). The [plan](../../experiments/side-blocks/plan.md) gives the pressure digest, time alignment, prior exposures and exclusions. No raw signals, event lists or positions are included.
