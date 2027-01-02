# Do the 20 extra windows conflict more often with four-buoy travel times?

T-5519 · [#5519](https://github.com/DenisSergeevitch/whales2human/pull/5519) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/6c2cfaa0480f4c4facb75418e959632c35690dbd/experiments/spectral-paths/plan.md) · [Counts and controls](../../experiments/spectral-paths/results.txt) · [Shared rhythm](shared-rhythm.md)

**Unresolved.** The direct path model ruled out four of the 20 extra windows and four of the 34 shared windows. All four undecided cases were in the extra group. Pooling the windows suggests more conflicts among the additions. Within comparable time blocks the difference ranges from **-4.40 to +16.43 percentage points**. Its sign depends on which block is left out.

## One recording, two selections

[#5517](https://github.com/ivanbaluta/whales2human/blob/316863b13e4da5e531a007d9374b79888f1ab9cb/theories/current/spectral-b.md) applied [#87's spectral rule](close-lead.md) on B after excluding its calibration minute. Of its 54 four-buoy histories, 34 shared all 16 peak times with the restricted [#5493 selection](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/theories/current/receiver-sign.md). The other 20 were additions. The reference used species annotations only on B. It did not establish that one physical source produced the four arrivals.

Both sets come from the same 19 December 2023 Norway recording. We reproduced the original 99 windows, the 84 retained for comparison and the 54 automatic windows, including the two searches' shift checks. [#5498](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) already tested all 99 original endpoints. Its 89 compatible, nine excluded and one unresolved outcomes reproduced. All 34 shared endpoints were therefore known. One addition had a different history ending on an old quartet. The other 19 shared no final peak with any of the 99 on the same receiver.

## What did the geometry rule out?

We used [the same solver and allowances](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/experiments/top-arrivals/top_arrivals.py) for every last pulse. We sampled receiver positions at their own arrival times, including the common 1325.14030 s clock offset. A compatible case has an explicit point and emission time within the model. A violation of a necessary travel inequality excludes the case. If neither check settles it, it remains unresolved. No failed numerical search counts as an exclusion.

| Last arrival on B, C, D and A | Added | Shared |
| --- | ---: | ---: |
| Windows | 20 | 34 |
| Exact solution at 1469.1 m/s, included in compatible | 9 | 16 |
| Compatible within allowances | 12 | 30 |
| Excluded by a receiver pair | 3 | 2 |
| Further exclusions from combined receivers | 1 | 2 |
| Unresolved | 4 | 0 |
| Incompatible fraction, possible range | 20-40% | 11.76% |

Each exact case had one nominal solution. A feasible example does not identify a source. There are only three independent time differences for three spatial coordinates. Conversely, multipath, motion or measurement errors outside the assumed allowances can violate a direct path constraint even for a real arrival.

## How time blocks change the answer

The pooled difference, added minus shared, was +8.24 to +28.24 points. For the planned primary comparison we gave each 29 s block containing both groups equal weight. The table counts confirmed exclusions over all windows. Its bounds let unresolved cases go either way.

| Block start in WAV | Added | Shared | Unresolved, added | Difference in points |
| ---: | ---: | ---: | ---: | ---: |
| 63 s | 0/5 | none | 1 | no comparison |
| 92 s | none | 0/3 | 0 | no comparison |
| 121 s | 0/1 | 2/2 | 0 | -100 |
| 179 s | 2/3 | 1/5 | 1 | +46.67 to +80.00 |
| 208 s | 2/4 | 1/7 | 2 | +35.71 to +85.71 |
| 237 s | 0/7 | 0/17 | 0 | 0 |

The four mixed blocks cover 15 additions and 31 shared windows. The 121 s block counters the prediction on just three windows. The last block, with 24 windows, gives a tie. No window ended in the 150 s block.

| Check | Difference in percentage points |
| --- | ---: |
| Four mixed blocks | -4.40 to +16.43 |
| Omit 121 s | +27.46 to +55.24 |
| Omit 179 s | -21.43 to -4.76 |
| Omit 208 s | -17.78 to -6.67 |
| Omit 237 s | -5.87 to +21.90 |
| Remove the addition with a previously used endpoint | -4.40 to +16.43 |
| No reuse of any local peak | 0 to +16.67 |

The last check retained 13 additions and 16 shared windows, of which 10 and 14 contributed in four mixed blocks. The predeclared positive lower bound did not hold. Even resolving every undecided case cannot reconcile the opposite signs under block deletion. These are bounds under unknown classifications on one clip, not confidence intervals across encounters.

## A timing control

We kept B, C and D fixed and substituted the A minus B delay from each other spectral window in the same block. A position was recomputed at the substituted time. This gave 244 substitutions for additions and 506 for shared windows. Averaging donors for each target first, the incompatible fractions were 36.93-45.50% and 13.53-19.92% respectively. Raw counts in the [output](../../experiments/spectral-paths/results.txt) give larger blocks more weight. A borrowed delay need not land on a peak, and many borrowed delays still admit a solution. These controls cannot label false detections.

A separate calculation verified group membership, the geometric classifications, endpoint reuse, block omissions and donor averages. No tolerances or thresholds changed. The next question is whether checking the first three pulses exposes contradictions in windows whose final pulse passed. Repeated quartets would need to be counted once. Even four separate feasible positions would not establish a shared moving source, a caller or a listener.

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
x=experiments/spectral-paths
python3 -I "$D/experiments/top-arrivals/test_top_arrivals.py"
python3 -I "$x/test_spectral_paths.py" "$D/experiments"
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I "$x/spectral_paths.py" "$D" "$D/experiments" "$D/tracks.f64" > "$D/check.txt"
diff -u "$x/results.txt" "$D/check.txt"
```

Expect six geometry tests, seven [comparison tests](../../experiments/spectral-paths/test_spectral_paths.py) and an empty diff. The track extractor reads ranges of the [19 December WhaleSonic archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). For a local archive append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to the extractor command. Use a fresh output path or skip extraction if the verified tracks already exist. This study verified the decoded tracks against [#5498's hash](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/experiments/top-arrivals/top_tracks.py). We did not download or hash the whole archive. The [scorer](../../experiments/spectral-paths/spectral_paths.py) reports aggregate counts only.
