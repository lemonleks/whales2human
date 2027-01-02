# Four pulses at one fixed point

T-5525 · [#5525](https://github.com/DenisSergeevitch/whales2human/pull/5525) · @ivanbaluta · 1 January 2027 · exploratory, prediction failed

**All 42 windows admitted one stationary point and one sound speed per window.** I expected at least one contradiction when the four pulses had to agree. The stricter model removed zero windows. This leaves open who or what produced the peaks. The search already favored similar delays.

[Plan before fitting](https://github.com/ivanbaluta/whales2human/blob/e61c7a000b50186af856e985d73501282ec88aec/experiments/fixed-arrival/plan.md) · [Per-window results](../../experiments/fixed-arrival/results.txt) · [Geometry](../../experiments/fixed-arrival/geometry.py)

## What changed

[#5523](https://github.com/ivanbaluta/whales2human/blob/2d769cd2e1dc085ec7599b7cdce294a1aaa02005/theories/failed/earlier-paths.md) tested each pulse separately. Here the same point and speed must account for all 16 peaks, one per pulse at each of four receivers. Each pulse still has its own emission time. The buoys move. We interpolate each position at its own arrival time as in [#5498](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md).

We used the same [S87M clip](../../SOURCES.md#s87m-norway-annotations) and [S09 tracks](../../SOURCES.md#s09-whalesonic) from one Norway encounter on 19 December 2023. [#5517](https://github.com/ivanbaluta/whales2human/blob/316863b13e4da5e531a007d9374b79888f1ab9cb/theories/current/spectral-b.md) found 54 windows after leaving out the calibration minute. [#5519](https://github.com/ivanbaluta/whales2human/blob/7e86d9582ee31f5ba07b4ccc14ee16bf2b1070d5/theories/current/spectral-paths.md) excluded eight on their last pulse and left four unresolved. Those 12 stay outside this comparison. Of the remaining 42, 30 matched the earlier annotation-assisted search on all 16 peaks, 12 were additions. Both groups passed all four separate checks.

## How the stricter test could fail

For any receiver, a stationary point limits the change in travel distance between pulses to how far the receiver moved. Summing the resulting upper bounds on emission time differences around a closed loop of pulses can expose a contradiction without knowing the point. The [synthetic controls](../../experiments/fixed-arrival/test_fixed_arrival.py) include four separately possible pulses that fail this check when the last source position changes by 40 m.

We then subdivide the allowed volume. For each box center we intersect the speed intervals from all four pulses and check the individual emission intervals at one speed. Only a verified point counts as feasible. To discard a whole box we allow every distance difference its most favorable change under the [bounds in the plan](../../experiments/fixed-arrival/plan.md#joint-test-fixed-before-scoring). If the search runs out of boxes to test because every region is impossible, that is an exclusion. A depth or memory limit leaves an unresolved window.

We kept the direct paths, 1-600 m depth, horizontal bounds of 25 km per axis from each pulse's receiver centroid, speeds of 1450-1500 m/s and a separate allowance of 2 m plus 1.001 ms times speed for each peak. These are assumptions. In particular the model allows position errors to vary between successive pulses on the same receiver.

## Results

| Windows | Separate positions and speeds | One point and speed per window | Excluded | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| All | 42/42 | 42/42 | 0 | 0 |
| Previously selected | 30/30 | 30/30 | 0 | 0 |
| Added | 12/12 | 12/12 | 0 | 0 |
| No shared receiver peaks | 19/19 | 19/19 | 0 | 0 |

The 168 pulse slots used 91 distinct quartets of peaks. Of those, 44 appeared more than once. The six blocks starting at 63, 92, 121, 179, 208 and 237 seconds contributed 4, 3, 1, 4, 6 and 24 windows. Removing each block in turn left 38, 39, 41, 38, 36 and 18 feasible windows respectively, with no losses. Even the 19 disjoint windows come from one recording. The observed loss is bounded at zero here. There is no estimate of a population failure rate.

In the results, `pointN` means a box center at subdivision depth N supplied a solution. Window 4 needed depth 26. Stopping at depth 7 would have left it unresolved. Windows 28 and 33 both passed at depth 7. Their solutions left 2.873329 m and 0.015645 m respectively of the allowance at the tightest of the 16 peaks. These two cases show why a pass alone says little about the remaining margin.

After scoring, we added `slack_m` to check the returned solutions. For each pulse take the midpoint of the extreme values of speed times arrival time minus distance, capped at speed times the earliest arrival. Subtract the largest absolute residual from the allowance. This measures the margin of that particular solution. It is neither a location error nor an optimized margin. The smallest of the 42 margins was 0.015645 m, above the 0.000001 m numerical guard. The repeat preserved all 42 statuses and depths.

A second calculation reused the pinned selection and separate fits, interpolated navigation from integer ticks independently and searched with SciPy SLSQP for a point and speed minimizing an upper bound on the within-pulse range discrepancy. Direct checks of the four emission intervals found 42 feasible windows again. This checks the calculation on the same input.

## Limit and next test

The [#87](../current/close-lead.md) and [#834](../../experiments/path-profile-audit.md) rules favor stable delays. Multiple paths, an incorrect match or a moving source can fit this envelope. Even exact timing can leave [multiple geometric solutions](../current/s09-tdoa-branches.md). An incompatibility would have challenged the stationary model without establishing different sources. This audit does not change the [shared rhythm question](../current/shared-rhythm.md#when-to-revisit-a-timing-question) or identify a caller or listener.

A useful control is to apply both tests to the deliberately mistimed channel links from #5517. Among those that pass separately, how many also pass together? Report the number available at each step and preserve the shift families. Too few qualifying controls would leave the selectivity of the joint test open.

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
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5516/head
git archive --format=tar --output="$D/auto.tar" a97fd05e279fa98825e9bde5a986ba4a66878180 \
  experiments/automatic-windows/automatic_windows.py
tar -C "$D" -xf "$D/auto.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5517/head
git archive --format=tar --output="$D/spectral.tar" 316863b13e4da5e531a007d9374b79888f1ab9cb experiments/spectral-b/spectral_b.py
tar -C "$D" -xf "$D/spectral.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5498/head
git archive --format=tar --output="$D/geometry.tar" b343be53fe4b29c0d99ef99520ce39ab67d23b57 \
  experiments/top-arrivals experiments/s09-tdoa-branches/score.py experiments/lead_download.py
tar -C "$D" -xf "$D/geometry.tar"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5519/head
git archive --format=tar --output="$D/paths.tar" 7e86d9582ee31f5ba07b4ccc14ee16bf2b1070d5 experiments/spectral-paths/spectral_paths.py
tar -C "$D" -xf "$D/paths.tar"
x=experiments/fixed-arrival
python3 -I "$D/experiments/top-arrivals/test_top_arrivals.py"
python3 -I "$x/test_fixed_arrival.py"
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I "$x/fixed_arrival.py" "$D" "$D/experiments" "$D/tracks.f64" > "$D/check.txt"
diff -u "$x/results.txt" "$D/check.txt"
```

Expect six inherited geometry tests, eight [joint checks](../../experiments/fixed-arrival/test_fixed_arrival.py) and an empty diff. The last output line is `common_point_exclusion failed`. The track extractor reads ranges of the [19 December WhaleSonic archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). For a local archive append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to the extractor command. Use a fresh output path or skip extraction if the verified tracks already exist. This study verified the decoded tracks against [#5498's hash](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/experiments/top-arrivals/top_tracks.py). We did not download or hash the whole archive. The [scorer](../../experiments/fixed-arrival/fixed_arrival.py) reports counts, hashes and a residual check per window, without positions or peak times.
