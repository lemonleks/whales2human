# Matching the initial drop leaves five pairs and no advantage for the selected pulses

T-5515 · [#5515](https://github.com/DenisSergeevitch/whales2human/pull/5515) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/091002bcfb4549da7dc29996979d87f6762abda6/experiments/inward-matches/plan.md) · [Coverage and paired outcomes](../../experiments/inward-matches/results.txt) · [Shared rhythm](shared-rhythm.md)

**The outside pulse was quieter on all four buoys for four of five selected targets and all five controls.** Only one pair differed. It involved the assignment warning from [#5513](https://github.com/ivanbaluta/whales2human/blob/a780918b7d618cac858148b38fe521a330342e0a/theories/current/edge-neighbours.md). Dropping that pair without replacing it left four of four on both sides. The selected pulses showed no stable advantage. The one discordant pair does not establish a control advantage either.

[The earlier comparison, #5514](https://github.com/ivanbaluta/whales2human/blob/fdd00d225c30beaf88442fba81e48e0e55e45174/theories/current/outer-levels.md), found five unanimous outward falls among seven known cases. Six had controls in the same orientation and time block. In those six the rate was 5/6 against a mean of 13/18 for the controls. A large initial drop from the inside neighbour to the edge could already anticipate a continued fall. We asked whether the adjusted score still picked out more continuations among edges with similar initial drops. This is an exploratory comparison on known levels and outcomes.

## Could we find controls close enough on every receiver?

Start with the same 39 possible pairs. The first pulse in a four-pulse window has its inside neighbour at position two and its outside neighbour earlier in time. The fourth has its inside neighbour at three and its outside neighbour later in time. The search uses [exact overlaps across four receivers](https://github.com/ivanbaluta/whales2human/blob/cad7993811c863b19d535758fd329732583fd1c7/experiments/edge-neighbours/plan.md). A shared direction outwards can thus correspond to different directions in chronological time.

Each target and control already had a lower level than its inward neighbour on every buoy. For each buoy subtract the edge level from the inside level in dB. Compare these four drops between target and control by the root mean square (RMS) of the four differences. Require RMS at most 1.505150 dB (half of 10 log10(2), using the unrounded value). No individual difference can then exceed 3.010300 dB. Comparing the two means alone would admit nine pairs. Comparing the four differences admits eight.

The seven targets had 46 possible control keys before matching on orientation, block and marks. One target had no eligible control. The nearest distances for the other six were **0.431, 1.112, 1.203, 1.477, 1.479 and 3.357 dB**. That last target lost coverage at the fixed tolerance.

| Check | Candidate pairs | Within tolerance | Targets / controls within tolerance | Maximum pairs at tolerance | Minimum RMS limit needed for the planned composition |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 39 | 8 | 5 / 6 | 5 | 1.479 dB |
| Remove triples with shared assignment warnings | 29 | 5 | 4 / 5 | 4 | 3.357 dB |
| No mark reuse between pairs | 39 | 8 | 5 / 6 | 3 | 3.357 dB |
| Nominate from the earlier 39 disjoint windows | 3 | 1 | 1 / 1 | 1 | Unavailable |

Each pair contains two triples, each with the edge and its neighbours. Even in the primary check the two triples in a pair may not share any local buoy and tick mark. The third row also prohibits sharing between pairs. The last column measures feasibility only. We did not use a wider tolerance for outcomes.

The [matching code](../../experiments/inward-matches/inward_matches.py) enumerates distinct controls without replacement. The rule requires at least five targets, both edges and three time blocks. Four assignments met all three requirements. We took the largest size and then the smallest sum of squared distances, with exact key order to break ties. The chosen set contains four first positions and one fourth position in three blocks. It clears the minimum exactly. The other checks did not qualify for separate outcome comparisons.

## Did the outside pulse keep getting quieter?

For each fixed pair count whether the outside neighbour has a strictly lower level on every buoy. Keep the assignment fixed when removing blocks. The difference is the selected rate minus the control rate in percentage points.

| Check | Both | Selected only | Control only | Neither | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| All five pairs | 4 | 0 | 1 | 0 | -20 |
| Omit block starting at 34 s | 3 | 0 | 1 | 0 | -25 |
| Omit 208 s | 2 | 0 | 1 | 0 | -33.33 |
| Omit 237 s | 3 | 0 | 0 | 0 | 0 |
| Remove flagged pairs | 4 | 0 | 0 | 0 | 0 |

The earlier positive difference and this negative difference concern different targets, control weights and restrictions on control reuse. We cannot attribute the change in sign to the size of the initial drop alone. The warning means a buoy and tick mark was assigned to more than one four-buoy tuple. It need not be a wrong link. Five pairs from one used recording do not identify a caller, a response or the end of a biological sequence.

## What would help next?

The coverage depends on two distances close to the cutoff and on shared marks. We would stop tuning this recording. The [four-buoy replay in #5045](../../experiments/first-front-clock/README.md#replay) lists 90 seconds on 29 December 2023 and 120 seconds on 11 January 2024, with [checksums](../../experiments/first-front-clock/samples.sha256). These are different dates already used in the project. The [S87M labels](../../SOURCES.md#s87m-norway-annotations) used here cover 19 December. Before transferring this comparison, check how well an automatic search recovers the windows selected using annotations on buoy B on 19 December. Other dates have not been scored here.

An independent calculation reproduced all 39 distances, all four coverage checks, the chosen assignment and the paired results. We also enumerated subsets of the eight close pairs to verify the assignment. The [tests](../../experiments/inward-matches/test_inward_matches.py) cover orientation, cancellation, exact boundaries, reuse, tie breaking and the stop rule.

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
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5514/head
git archive --format=tar --output="$D/outer.tar" fdd00d225c30beaf88442fba81e48e0e55e45174 experiments/outer-levels/outer_levels.py
tar -C "$D" -xf "$D/outer.tar"
python3 -I experiments/inward-matches/test_inward_matches.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/inward-matches/inward_matches.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.
