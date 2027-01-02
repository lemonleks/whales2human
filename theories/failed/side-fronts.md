# Can opposite local directions flag timing conflicts?

T-5500 · [#5500](https://github.com/DenisSergeevitch/whales2human/pull/5500) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/4fbf483fe92ea28d831c67e9e47aeb305ec82acd/experiments/side-fronts/plan.md) · [All counts](../../experiments/side-fronts/results.txt) · [Shared rhythm guide](../current/shared-rhythm.md)

**The detector prediction failed. The reflection question remains open.** In 95 of 99 events, all four buoys had a local pulse supported by the three side sensors. Moving all windows 137 ms earlier or later gave zero complete events each way. Yet none of the 386 usable local measurements crossed the three-sample threshold for a vertical direction. There were no eligible searches for an earlier front.

## What the sides heard

[The preceding geometry audit](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) asked whether the last broadband peak on each of four buoys could come from one direct source. Nine links contradicted that model, 89 admitted a source and one was undecided. A strong but reflected peak on one buoy might disagree with direct peaks on others. A weak or misplaced detection might also break the timing.

Keep those labels fixed. For each Top mark read the three side hydrophones of that buoy. Require all three sides to reach three times local background, all three pair correlations to reach 0.55 within 28 samples, and the three pair lags to close within two samples. The side decision uses Top only for the centre. A complete event requires support on every buoy.

| Geometry group | Events | All four supported | Supported local marks | Usable with Top | Mixed signs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Excluded | 9 | 7 | 34/36 | 33 | 0 |
| Feasible | 89 | 88 | 352/356 | 350 | 0 |
| Undecided | 1 | 0 | 3/4 | 3 | 0 |
| All | 99 | 95 | 389/396 | 386 | 0 |

Seven of the nine contradictions still had local pulses on **every** buoy. Even perfect side support could come from different emissions or paths at different buoys. A failed side check can also reflect low signal level or overlapping arrivals.

| Buoy | Side support out of 99 | Usable with Top | Side support 137 ms earlier | Side support 137 ms later |
| --- | ---: | ---: | ---: | ---: |
| B | 98 | 98 | 3 | 3 |
| C | 97 | 96 | 4 | 2 |
| D | 96 | 95 | 1 | 2 |
| A | 98 | 97 | 4 | 4 |

The shifts move the local channels together and keep the long delays intact. They test whether comparably timed pulses are common nearby. They cannot measure the probability that four detections are the same click.

## Why the directional test failed

Use [#4581's local lag checks](../../experiments/layered-clock/direction-plan.md) after the side check. The three signed Top-to-side lags must agree with the side pairs within two samples and fit a plane wave within the planned tolerance. Average the side arrival times and subtract this average from the Top time. A wave reaching the lower sensors first gives a positive difference. Following [#2107](../../experiments/click-bandwidth/array-plan.md), require at least three ticks (30 microseconds) in either direction. Tilt in the water is unknown.

A mixed event needs a usable positive sign on at least one buoy and a usable negative sign on another. We counted events without two signs in the denominator. The side coverage gate passed (95 against a minimum of 20 and zero at either shift). The mixed counts were **0/9 against 0/89**. No event had even one sign, so the rate conditional on two signed buoys is undefined.

- The five comparable blocks contained 9 excluded and 74 feasible events. The other two had 15 feasible events. We weighted the five within-block differences equally. Every difference and every one-block deletion gave zero percentage points. The plan required at least +20 points overall, a positive difference after each deletion and a gain over both shifts. A nonpositive difference failed the prediction.
- Requiring all four local directions to be usable left zero mixed events. On 39 disjoint histories the side check held for 3/5 excluded, 32/33 feasible and 0/1 undecided. All four comparable blocks there also gave zero difference. The shifted windows yielded 10 and 9 usable measurements respectively, all neutral.
- **Coverage diagnostic added after scoring.** The 386 usable marks contained 190 different triples of lags. The largest absolute difference between Top and the side average was only two ticks (20 microseconds). The [histogram](../../experiments/side-fronts/results.txt) gives three times the difference as integers to retain thirds of a tick. The thresholds did not change.

Under the [upright array approximation](../../experiments/first-front-clock/plan.md), even assigning the largest absolute difference to the deepest buoy gives a nominal gap of at most `2 × 19.4 × 2 / (0.385 × sqrt(2/3))` ticks, about **2.47 ms**. This post-score bound on the model prediction falls below the planned 6-30 ms range. The earlier front and both time and direction controls had **zero opportunities**. There is no measured echo detection rate here.

## What remains open

The samples are from one recording of 19 December 2023. [#87](../current/close-lead.md#matching-the-recordings) aligned the four WAV channels to the native Top channels. At that fixed offset, the first-difference similarity of paired windows was at least 0.99188 to five decimal places, with medians 0.99990 to 0.99992. [#834](../../experiments/path-profile-audit.md#a-human-marked-exchange) and [#5493](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/theories/current/receiver-sign.md) supplied the broadband history selection. Of 121 unique histories, 112 passed the fourth-buoy screen. Ten fell outside the blocks, two reused final peaks and one lacked a block partner. All 99 remaining events were scored. Only task 1 on B contributed labels.

[#1624](../../experiments/norway-beat-plan.md) already used all four sensors on B and [#2107](../../experiments/click-bandwidth/array-plan.md) used C over the end of the clip. The last block alone contains 39 histories. [#68](s09-arrival-order.md) and [#5045](first-front-clock.md) studied other dates. This comparison tests a new question on used data. Repeated histories and one encounter do not support population uncertainty estimates. No source identity or response is known.

A different test could compare side-to-side delays over the four arrivals in each history. If a buoy switches to a different source or path on the last peak, its delay pattern may change while other buoys remain stable. The comparison would need to allow for buoy rotation and shared peaks. It would not require a vertical sign.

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
python3 -I experiments/side-fronts/test_side_fronts.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/side-fronts/side_fronts.py "$D" "$D/experiments" "$D/tracks.f64" "$D/frames.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. We checked the metadata, HDF5 chunk checksums and decoded input digests. We did not download or hash the entire 25 GB file.

The decoded pressure cache has SHA-256 `0f782c57f8ed0d2de7727bc034f75007946c2ad8743f70c27528e807f308c888`, 224,294,400 bytes, little-endian float32 in C order. Dimensions are 99 histories in increasing B endpoint order, four buoys B,C,D,A, four sensors Top,A,B,C and 35,400 samples per window. [Extraction and input checks](../../experiments/side-fronts/side_windows.py) use [#87's archive reader](../../experiments/lead_download.py) and the [#5498 track digest](https://github.com/ivanbaluta/whales2human/blob/2f6dd9a9c6cdb08ca3c3d9182fec9bcf6a56b7b9/experiments/top-arrivals/plan.md). Keep the inputs outside git.

Expect five tests and [this output](../../experiments/side-fronts/results.txt) ending in `Mixed direction prediction failed`. An independent implementation normalized the 91 candidate windows directly. It agreed on side support, usability and signs for all 1,188 local measurements across three offsets, all usable lag triples, the 297 event decisions and the main and disjoint contrasts. Synthetic delayed copies checked both arrival signs, the corrected earlier time and the direction control. After [the first run](https://github.com/ivanbaluta/whales2human/blob/35072f0c99768643e495f83211a9d63277074f9f/experiments/side-fronts/side_fronts.py) we added the histogram and explicit conditional-rate output. All original counts and the verdict reproduced.
