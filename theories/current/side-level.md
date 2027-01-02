# Did low central pressure or high background remove the Norway marks?

T-5504 · [#5504](https://github.com/DenisSergeevitch/whales2human/pull/5504) · @ivanbaluta · [Plan before comparing pressures](https://github.com/ivanbaluta/whales2human/blob/9c9c2ecf063fc5d5b009046104fb5223cc8e69ab/experiments/side-level/plan.md) · [Full results](../../experiments/side-level/results.txt) · [Shared rhythm](shared-rhythm.md)

**Neither component won the planned majority.** Of 12 weak marks, four cleared the level gate only when we substituted the central pressure, two only when we substituted the background, five with either substitution and one with neither alone. Seven exclusive successes were required. The centre made a larger contribution on average, by 2.74 dB. The count and the average answer different questions.

## One comparison per local mark

[The preceding audit](https://github.com/ivanbaluta/whales2human/blob/c46a5380bb5909713dcaf5a72d2eb34fe291f3c8/theories/current/side-loss.md) found that missing measurements concentrated in histories with contradictory arrival times. This audit uses all **12 marks that failed the level gate**, including ten that also failed another check. These are selected by a low ratio of two measured pressures. That selection alone cannot tell us which part of the ratio changed more. We knew the earlier ratios and failure counts.

The [four-pulse histories](https://github.com/ivanbaluta/whales2human/blob/8aee1c0929588da01465d18cb532ef1e3db501f7/theories/current/side-jumps.md) contain 759 distinct marks on four buoys. Each mark is one time on one buoy, measured with three side hydrophones. The 12 low ratios appear 15 times, one as many as three times. We count each once. All 12 remain in the 39 histories that share no marks, so restricting cases to those histories with the original comparison pool gives exactly the same result.

For each case take the nearest nominated mark on the same buoy in the same 29 s block at least 80 ms away. The windows cannot overlap. This choice uses neither the level nor any pass decision. All 12 had different controls, all of which happened to clear the level gate.

- **Centre P** is the greatest 0.5 ms RMS pressure in the central 3 ms on each channel. This pressure includes noise.
- **Background N** is the median of 140 such bins across the flanks from 40 to 5 ms before and 5 to 40 ms after the centre. It may include other pulses or echoes.
- **Pass** requires P at least three times N on all three channels. Substitute just the three P values or just the three N values from the control, keeping each sensor paired with itself. This changes an arithmetic check. It supplies no new waveform, delay or arrival assignment.

## How much did each component contribute?

For each combination of centre and background take the smallest of the three channel ratios expressed as 20 log10(P/N). Measure the change from replacing P, once before replacing N and once after. Average those two changes. Apply the same procedure to N. The two contributions add to the control minus case difference for every pair, including negative contributions.

| Comparison | Pairs | Mean centre contribution, dB | Mean background contribution, dB | Centre minus background, dB |
| --- | ---: | ---: | ---: | ---: |
| Nearest nonoverlapping | 12 | 6.44 | 3.70 | +2.74 |
| Earlier only | 10 | 7.73 | 3.92 | +3.80 |
| Later only | 11 | 7.28 | 4.93 | +2.36 |
| Nearest passing, as in #5503 | 12 | 6.57 | 3.56 | +3.02 |
| Background before centre only | 12 | 6.26 | 5.29 | +0.97 |
| Background after centre only | 12 | 6.43 | 2.87 | +3.56 |

The mean ratio deficit was 10.14 dB. Eight pairs changed which channel had the smallest ratio. Holding the channel fixed to the case minimum gave +3.15 dB for the difference in contributions. Omitting one buoy at a time gave +0.90 to +4.23 dB. Omitting one of the six occupied blocks at a time gave +0.44 to +7.64 dB. These are sensitivities on one recording. The sign was stable, but the centre won exclusively in only four pairs.

| Reading | Already clear | Centre only | Background only | Either | Neither alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 0 | 4 | 2 | 5 | 1 |
| Earlier | 0 | 5 | 2 | 2 | 1 |
| Later | 0 | 4 | 2 | 5 | 0 |
| Passing | 0 | 4 | 2 | 5 | 1 |
| Before | 1 | 4 | 3 | 4 | 0 |
| After | 0 | 4 | 2 | 4 | 2 |

The earlier and later comparisons lack two and one controls respectively. The passing comparison includes one overlapping pair. The flank readings keep the primary matches. Eleven cases still fail using the earlier background and all 12 fail using the later background. Two controls also fail using the later background. In one primary pair neither substitution alone clears the gate even though the control itself passes. That case requires both changes.

## The two subsets occupy different times

Six cases occur in at least one of the nine histories whose final Top times contradict [the direct path model](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md). Count these six once each, including any shared with other histories. The remaining six never occur in those nine.

| Cases | Appearances in all histories | Centre, dB | Background, dB | Centre only | Background only | Either | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ever in a contradiction | 9 | 9.87 | 0.08 | 4 | 0 | 2 | 0 |
| Other | 6 | 3.01 | 7.32 | 0 | 2 | 3 | 1 |

The contributions reverse order across the two subsets. **No 29 s block contains weak cases from both.** We checked this overlap after scoring. The first six come from two buoys in four blocks. The other six come from four buoys in two different blocks. Each case has a local time control, but changes across blocks could still explain the difference between subsets. These rows cannot attribute the contrast to geometry.

A useful next test would start with **all** nominated marks before screening by level. Compare central and background pressures within the same buoy and time block wherever both types of history contribute distinct marks. Keep shared marks separate and report how much overlap remains. If those comparisons are unavailable, the recording cannot answer that question locally.

## Limits and checks

This exploratory audit reuses the same December 19 encounter and threshold. The original 741 passes and 18 failures were reproduced, with no winner at the edge of the lag search. A separate calculation using channel-wise filter calls and a log-ratio identity reproduced all 759 decisions and all 69 pair comparisons across the six readings. The disjoint count and boundary count were added to the output on review. No scores or decisions changed.

The observed contrast concerns a pressure threshold. It cannot distinguish a faint source from propagation, orientation, masking or sampling a different peak. No caller, listener, path or behavioral response is established. No missing delay was filled in.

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
python3 -I experiments/side-level/test_side_level.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/side-level/side_level.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.

Expect five tests and `Dominant component unresolved`. Compare the output with [results.txt](../../experiments/side-level/results.txt). The [plan](../../experiments/side-level/plan.md) records the pressure digest, time alignment and overlap with #87, #834, #1624, #2107, #5500, #5502 and #5503. No audio, event lists or positions are included.
