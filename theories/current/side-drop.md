# Does pressure fall specifically at the fourth Norway pulse?

T-5507 · [#5507](https://github.com/DenisSergeevitch/whales2human/pull/5507) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/57cc66b7748b987a00f5697aa7869c672ebf91e9/experiments/side-drop/plan.md) · [All results](../../experiments/side-drop/results.txt) · [Shared rhythm](shared-rhythm.md)

**The fourth pulse fell 1.642 dB below the first three in histories with a timing conflict.** In the feasible histories it rose 0.271 dB. The difference in these changes was **1.913 dB**. Both the fall and the extra fall were smaller than the planned 3.010 dB margin. The size of the proposed effect remains unresolved.

## Where the gap came from

[The fourth-position comparison in #5506](https://github.com/ivanbaluta/whales2human/blob/47c19d4a60e57d660e22705b5636828c39ffa4d3/theories/current/side-blocks.md) found a gap of 3.438 dB. Its all-position comparison had different marks and weights. Here we follow the same 276 fourth-position pairs back three pulses on the **same buoy**, holding every weight fixed. This is an exploratory check on one recording with known endpoint results.

| Central pressure, dB relative to 1 Pa | First | Second | Third | Mean of first three | Fourth | Fall from earlier mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Timing conflict (X) | -7.315 | -5.212 | -5.547 | -6.025 | -7.667 | +1.642 |
| Feasible (F) | -5.161 | -4.648 | -3.692 | -4.500 | -4.229 | -0.271 |

The gap F minus X was already **1.525 dB** on the first three positions. The additional **1.913 dB** accounts for the rest of the 3.438 dB final gap. The control fourth pulse was stronger than its earlier mean but weaker than its third pulse. These baselines answer different questions.

The [geometry labels](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) refer to the last Top arrival times under a direct path model. Both endpoints in a pair belong to the same buoy and local 29 s block and are at least 80 ms apart. We kept only endpoints used exclusively by their respective group across all positions. The previous three marks kept their original order even if they fell in an earlier block. There was no screen for level or local agreement.

We used [the same three side sensors](https://github.com/ivanbaluta/whales2human/blob/0e017288b851afbe22b3f55f44637933aa617129/theories/current/side-level.md) at every position. Take the highest 0.5 ms RMS pressure in the central 3 ms, convert to dB and average across sensors. For the background use the median RMS across two 35 ms flanks. All differences are signed. Subtracting the background in dB gives a log ratio, which still includes noise in the central measurement.

## Five blocks give different answers

Positive falls mean the fourth pulse was weaker than the mean of the first three. The extra fall E is the X fall minus the F fall. Each block gets equal weight after averaging F partners per X endpoint, X endpoints per buoy and matched buoys within the block. A block starts at the indicated number of seconds into the clip.

| Block | Pairs | Buoys | X fall | F fall | E | Earlier gap | Fourth gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 92 | 36 | 4 | +0.345 | +2.038 | -1.694 | -8.658 | -10.352 |
| 121 | 20 | 4 | -1.086 | -7.959 | +6.874 | +0.136 | +7.010 |
| 179 | 16 | 4 | +5.579 | +4.000 | +1.579 | -1.722 | -0.143 |
| 208 | 166 | 4 | -1.377 | +0.972 | -2.349 | +4.307 | +1.958 |
| 237 | 38 | 1 | +4.749 | -0.406 | +5.155 | +13.561 | +18.715 |

The largest extra fall occurred in block 121, where **both groups grew louder**. The controls gained almost 8 dB. Conversely, block 179 had a large X fall but most of it was also present in F. In block 237, one X endpoint on buoy C supplied all 38 pairs. Most of its final gap was already present earlier.

## Reuse and sensitivity

Nine X histories and 74 F histories contributed 33 and 178 distinct local endpoints respectively. Their four-position sequences use 454 distinct marks in 844 positions. Within X, 132 positions use 96 marks, each at most three times. Within F, 712 use 358 marks, each at most four times. No exact mark occurred in both groups of matched sequences. Eight pairs had overlapping windows at different ticks.

| Comparison | Pairs | X fall | Extra fall E | Extra fall in log ratio Q |
| --- | ---: | ---: | ---: | ---: |
| All | 276 | 1.642 | 1.913 | 1.961 |
| Exclude overlapping cuts | 268 | 1.642 | 1.970 | 2.016 |
| Both histories in the disjoint panel | 46 | 2.452 | 4.045 | 4.346 |
| Remove the X mark on C in block 237 | 238 | 0.865 | 1.103 | 1.120 |
| Remove buoy C | 179 | 0.533 | 0.506 | 0.522 |

In the disjoint panel only five X and 18 F histories contributed across four blocks. Even there the X fall itself missed the size requirement. Disjoint histories can still enter several pairs.

Removing each of the 454 marks in turn removed all pairs using it in either sequence. Recomputing the weights left X falls from 0.865 to 1.918 dB, E from 1.103 to 2.255 dB and Q from 1.120 to 2.266 dB. No deletion emptied the comparison or reversed any of these three signs. They also stayed positive under every block or buoy omission. Removing the influential mark gave the same result as omitting its entire block. These ranges describe dependence on particular observations in this recording.

## Was the last step unusual?

Subtract the mean of the first two stepwise falls from the third-to-fourth fall. This checks the sequence of positions without adjusting for elapsed time. The result was +3.004 dB in X and **1.732 dB larger** than in F. This last contrast became -0.301 dB without block 237 and -0.821 dB without buoy C. The extra fall from the three-pulse baseline was more stable than this check against gradual fading.

The [plan](../../experiments/side-drop/plan.md) required both the X fall and E to reach 10 log10(2) dB, corresponding to a factor of two in geometric mean squared RMS. It also required positive Q and both step contrasts on the full panel, with positive X fall, E and Q under every single omission. The two size requirements failed. A smaller change remains possible. The result cannot identify an arrival path, caller, listener or behavior.

A next check could compare the last change on each buoy with the changes at the other three in the same history. A fall shared by the array would weaken an explanation specific to one receiver. That check would need to address missing or shared endpoints explicitly.

A separate calculation agreed on eight measures for 471 comparisons including all 454 mark omissions within 1e-10 dB. We verified the gap identity on every pair and aggregate. Adding the per-pair assertion during review left the output unchanged.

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
python3 -I experiments/side-drop/test_side_drop.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/side-drop/side_drop.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.

Expect seven tests and `Specific fourth fall unresolved`. Compare the output with [results.txt](../../experiments/side-drop/results.txt). The plan records the digests, alignment and prior uses of the same December 19 encounter. No raw signals, lists of events or positions are included.
