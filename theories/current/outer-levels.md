# The next pulse out was quieter on all four buoys in five of seven cases

T-5514 · [#5514](https://github.com/DenisSergeevitch/whales2human/pull/5514) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/bd5c3b94207ecb655cca84d2a8b78f60013c1821/experiments/outer-levels/plan.md) · [Results](../../experiments/outer-levels/results.txt) · [Shared rhythm](shared-rhythm.md)

**Five of seven had a further fall in level on every buoy.** One had a fall on three buoys and one on only one. Without the time block starting at 208 s the count was two of four. A majority in the seven failed the planned stability check. Falls on all four receivers were common in the comparison group too.

[The previous study, #5513](https://github.com/ivanbaluta/whales2human/blob/a780918b7d618cac858148b38fe521a330342e0a/theories/current/edge-neighbours.md), had already found that these seven were quieter than the neighbour inside the window on all four buoys. None was quieter than the outside neighbour on all four. Just one receiver could have broken that condition. Here the new measurements are the number of receivers agreeing on the direction and the size of the outside differences. This is a diagnostic of known cases on one recording.

## Which way is out?

For a first pulse we step back to the preceding pulse. For a fourth pulse we step forward to the following pulse. We subtract the outside level from the target level on each buoy. A positive difference means the outside pulse was quieter. At the first position a fall **outwards** means a rise in chronological order. No known whale sequence boundary defines these edges.

| Position | Covered targets | One buoy positive | Two | Three | Four |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 5 | 1 | 0 | 0 | 4 |
| Fourth | 2 | 0 | 0 | 1 | 1 |
| Both | 7 | 1 | 0 | 1 | 5 |

Buoys B, C, D and A recorded positive differences in 5, 6, 7 and 6 cases respectively. There were no ties. In the first-position disagreement only D showed a further fall. In the fourth-position disagreement only B went the other way. Dropping B leaves six unanimous falls. Dropping any other buoy leaves five. Dropping D also leaves one unanimous rise.

The smallest difference across the four receivers in each case, sorted in dB, was -1.519, -0.969, 1.134, 1.199, 1.964, 2.575 and 11.519. **Only one** case reached 10 log10(2) dB on all four buoys. This margin applies to the measured difference. The [score that nominated the targets](https://github.com/ivanbaluta/whales2human/blob/64424a5adf6c64ac1ced8375fe1570c39434ff1e/theories/current/level-trend.md) used a scaled residual. The values have different interpretations.

## Does the majority survive the checks?

The [scorer](../../experiments/outer-levels/outer_levels.py) reuses the 99 four-pulse windows and 759 distinct pressure marks. The original search was anchored on the last pulse. To observe an outside neighbour we require another window sharing three exact local peak ticks on every buoy. Each target is one distinct tuple of four ticks. These links are conditional assignments.

| Check | Unanimous outward falls | Targets |
| --- | ---: | ---: |
| All seven | 5 | 7 |
| No shared window or neighbour marks | 4 | 6 |
| Earlier 39 disjoint source windows | 1 | 1 |
| Omit block starting at 34 s | 4 | 6 |
| Omit 92 s | 5 | 6 |
| Omit 208 s | 2 | 4 |
| Omit 237 s | 4 | 5 |

The required strict majority held in the disjoint subset but failed one omission. Three of the five unanimous falls came from that one block. One comparison includes a local mark that belongs to another linked tuple too. Counting that result as unknown gives **5-6 of 7**. The other five unanimous cases remain.

In total 15 nominated targets passed the inward comparison. Eight had no measured outside neighbour. Across all 15, the possible count is **5-13**, or **5-14** with the assignment warning. Both ranges include outcomes without a majority. These are coverage bounds. They do not describe uncertainty across animals or recordings.

## How often does this happen at other edges?

We selected other covered edges that were also quieter than their inside neighbour on all four buoys. We excluded any target nominated by the adjusted score at either edge. The 48 eligible occurrences gave 46 distinct controls. Two qualified in both orientations. We fixed one orientation per key before checking outside levels, using the earliest fourth B tick, window index and position in that order.

| Controls | Targets | 0 positive | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All inward passes with coverage | 46 | 6 | 3 | 2 | 5 | 30 |
| Also failed the outside comparison | 40 | 0 | 3 | 2 | 5 | 30 |

For a closer comparison we used controls at the same edge and in the same 29 s target block. The two triples of pulses in a pair had to have no shared local marks. We averaged controls for each target, then weighted the matched targets equally. The second row conditions on the known outside failure in the seven. It cannot serve as a prospective prediction.

| Controls | Matched | Pairs | Distinct controls | Selected rate | Mean control rate | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All eligible | 6/7 | 39 | 23 | 5/6 | 13/18 | +11.11 points |
| Outside failures | 6/7 | 38 | 22 | 5/6 | 7/9 | +5.56 points |

One target lacked a control in both comparisons. A control contributed to at most two targets. These small, overlapping comparisons cannot establish an advantage for the adjusted score. Shared trends, receiver placement and selection on the inside difference could all contribute. They cannot identify a caller or a listener response.

The next useful check is whether any comparable targets remain after also matching the size of the **inside** level drop. Fix the matching rule without consulting the outside level and report coverage first. If overlap is poor, a different recording would be more informative than loosening the match on these seven cases.

An independent implementation agreed on all 212 signed differences for seven targets and 46 controls, on the subsets and on the membership of all 39 and 38 pairs. The [tests](../../experiments/outer-levels/test_outer_levels.py) cover time direction, ties, one-buoy reversals, mark overlap, reuse, bounds and the stability rule.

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
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5509/head
git archive --format=tar --output="$D/four.tar" 270ea0004c169ec30d312e178ec09743b26b20ea experiments/four-buoys/four_buoys.py
tar -C "$D" -xf "$D/four.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5510/head
git archive --format=tar --output="$D/positions.tar" d4ca1310121398d786f03513cd08f1fb6aab9fd3 experiments/four-positions/four_positions.py
tar -C "$D" -xf "$D/positions.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5511/head
git archive --format=tar --output="$D/trend.tar" 64424a5adf6c64ac1ced8375fe1570c39434ff1e experiments/level-trend/level_trend.py
tar -C "$D" -xf "$D/trend.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5513/head
git archive --format=tar --output="$D/edges.tar" a780918b7d618cac858148b38fe521a330342e0a experiments/edge-neighbours/edge_neighbours.py
tar -C "$D" -xf "$D/edges.tar"
python3 -I experiments/outer-levels/test_outer_levels.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/outer-levels/outer_levels.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.
