# Nine quiet edge pulses had two measured neighbours. None passed on all four buoys

T-5513 · [#5513](https://github.com/DenisSergeevitch/whales2human/pull/5513) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/cad7993811c863b19d535758fd329732583fd1c7/experiments/edge-neighbours/plan.md) · [Coverage and outcomes](../../experiments/edge-neighbours/results.txt) · [Shared rhythm](shared-rhythm.md)

**Of 17 selected pulses, nine had both neighbours and eight were unresolved.** None of the nine was quieter than both neighbours on every buoy. Even if all eight missing cases passed, that would be 8/17. **This majority decision depends on one link.** Treating one possible assignment conflict as unknown moves the upper bound to 9/17 and leaves a majority possible.

[The earlier check, #5511](https://github.com/ivanbaluta/whales2human/blob/64424a5adf6c64ac1ced8375fe1570c39434ff1e/theories/current/level-trend.md), fitted a line to the other three pulses in a window. Extrapolating that line can make an edge look unusually quiet. Here we asked whether the next measured level outside that window actually rises above the target, looking backwards at the first position and forwards at the fourth. The earlier check already used the inside neighbour.

## How much could we check?

We kept all 10 first and seven fourth dips selected by the adjusted contrast in #5511, before any neighbour check. These were 17 distinct four-buoy targets. Every comparison uses central levels from the same three side sensors per buoy. A target had to be strictly quieter than both linked neighbours on each of the four buoys. One tie or reversal is enough to fail.

| Selection | Unique targets | Both neighbours | Failed inside | Passed inside but failed outside | Quieter than both | Unknown | Possible lows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First | 10 | 6 | 1 | 5 | 0 | 4 | 0-4 |
| Fourth | 7 | 3 | 1 | 2 | 0 | 4 | 0-4 |
| Pooled | 17 | 9 | 2 | 7 | 0 | 8 | 0-8 |
| Passed inside already | 15 | 7 | 0 | 7 | 0 | 8 | 0-8 |
| Original mean comparison in [#5510](https://github.com/ivanbaluta/whales2human/blob/d4ca1310121398d786f03513cd08f1fb6aab9fd3/theories/current/four-positions.md) | 32 | 21 | 2 | 16 | 3 | 11 | 3-14 |

Only **seven** of the nine covered cases tested a new condition after passing the known inward check. All seven failed outside on at least one receiver. This does not imply that the level kept falling on every buoy. Among the 15 that passed inside, eight have no outside comparison. A majority in that subset remains possible. The panels overlap and cannot be added.

The original mean comparison had three clear counterexamples to any blanket statement about edge dips. Two first pulses and one fourth pulse were quieter than both neighbours on all four buoys. We used the same two-sided rule for every selection.

## Could a join introduce a false neighbour?

We transposed each of the 99 windows into four ordered keys. A key is the tuple of local peak ticks on B, C, D and A. Before loading side pressures the [scorer](../../experiments/edge-neighbours/edge_neighbours.py) looked for a window whose first three keys matched the last three of another window exactly. This checks **12 integer ticks** per join. We used the spare pulse from the other window. An alternative predecessor or successor for the same key anywhere in the panel would make the target ambiguous.

- There were 66 directed window pairs. They supply 66 of 99 left extensions and 66 of 99 right extensions. These are the same joins read from opposite sides. Matching just the three B ticks would add zero pairs. No edge had competing continuations. A more permissive search for an interior observation of the same target added no coverage for the 17.
- The 396 pulse positions reduced to 192 distinct four-buoy keys. Six keys shared at least one local mark with a different key. The [original search](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/receiver-sign/links.py) screened uniqueness at the fourth position. Exact reuse across windows can carry a mistaken association forward. It cannot independently verify the physical source.
- We marked a target unknown if it or either available neighbour used any of those six keys. That moved one outside failure to unknown. Eight confirmed failures and nine unknowns leave the majority question open. A shared local mark is a warning about assignment, without proof of an error.
- Across **all** 198 edge occurrences, 36 keys appeared at both ends in different windows. Counting them once gave 162 targets. Of 100 covered, six passed. Among the 62 without coverage, 28 already failed inside and 34 remained unknown. The result is bounded by 6-40 of 162. A missing window does not establish silence.

## How sensitive is the conclusion to reuse?

| Adjusted selection | Targets | Covered | Confirmed lows | Upper bound |
| --- | ---: | ---: | ---: | ---: |
| Primary | 17 | 9 | 0 | 8 |
| Any interior observation | 17 | 9 | 0 | 8 |
| Flag shared local marks | 17 | 8 | 0 | 9 |
| Disjoint including neighbour marks | 9 | 5 | 0 | 4 |
| Targets from the earlier 39 disjoint windows | 8 | 2 | 0 | 6 |

The new disjoint check kept targets in lexicographic tick order only when their selected source windows and immediate neighbours shared no marks with earlier retained targets. **All nine came from first positions.** It cannot establish what happens at the fourth. The earlier 39-window check restricts the originating windows before pooling but still looks for neighbours in all 99. Its outside marks need not be disjoint. The first calculation used the new disjoint rule. We added the separately planned 39-window output during review and verified that all earlier rows stayed unchanged.

Omitting each occupied target block (29 s by the target's B tick) gave upper bounds of 6/13, 7/14, 6/15, 6/12 and 7/14 in time order. None exceeds half. These are logical bounds conditional on the links. They do not measure sampling uncertainty across whales or recordings.

## What remains open?

This is a reused recording, with selection anchored on the fourth pulse. A neighbour is the adjacent selected pulse in this chain. Other sounds could intervene. A detected sequence could end because the next peak was weak, the link failed, or the search reached an eligibility limit. There is no evidence here of an identified caller, listener, response or natural sequence boundary.

A useful next distinction is whether the seven outside failures after an inward pass reflect a continued decline on all four receivers or disagreement on just one. Count receiver directions for each unique target and compare with the other covered inward passes, retaining the assignment warning.

An independent calculation reproduced all 198 sets of candidate joins under both rules, the partial collisions and 702 classifications across 24 overlapping summaries. These are verification counts. The [tests](../../experiments/edge-neighbours/test_edge_neighbours.py) include a one-tick error, duplicate and conflicting continuations, a tie and an unobserved outside neighbour.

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
python3 -I experiments/edge-neighbours/test_edge_neighbours.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/edge-neighbours/edge_neighbours.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.
