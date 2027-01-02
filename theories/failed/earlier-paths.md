# Earlier travel checks excluded none of the 42 windows

T-5523 · [#5523](https://github.com/DenisSergeevitch/whales2human/pull/5523) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/9203d672b11ab6019b23617f15e5b4c684427b96/experiments/earlier-paths/plan.md) · [Output](../../experiments/earlier-paths/results.txt) · [Shared rhythm](../current/shared-rhythm.md)

**The prediction failed.** Among 42 windows with a feasible final pulse, checking the first three pulses left all 42 in the sample. Every arrival had a feasible solution when considered separately. There were 39 previously untested combinations of arrival times across four buoys. None contradicted the model or remained unresolved.

The question was whether the last pulse alone had hidden contradictions in the earlier links. A pulse here means four candidate peaks, one per buoy. A quartet is their four integer times in B, C, D, A order. Windows can overlap, so the same quartet can occupy different positions in several windows.

## Selection on one recording

We reproduced the [#5498 geometry](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) and [#5519 endpoint comparison](https://github.com/ivanbaluta/whales2human/blob/7e86d9582ee31f5ba07b4ccc14ee16bf2b1070d5/theories/current/spectral-paths.md) on the same Norway encounter of 19 December 2023. The [#5517 search](https://github.com/ivanbaluta/whales2human/blob/316863b13e4da5e531a007d9374b79888f1ab9cb/theories/current/spectral-b.md) used the fixed spectral rule on B after the first minute. Its 54 windows included 34 exact matches to a previous selection and 20 additions.

- At the fourth pulse, eight windows had a contradiction and four were unresolved. We excluded those 12 from this question. No earlier check could change that selection.
- All 30 retained matches and 12 retained additions had a feasible fourth pulse by construction. Position 4 cannot serve as an unselected control.
- For each earlier pulse we used its own receiver times, interpolated tracks and the same limits as for position 4. A feasible case requires an explicit location, speed and emission time in the stated limits. A failed search alone cannot rule a case out.

## What each check added

| Position checked | Windows checked | Previously untested quartets here | Exclusions from this position alone | Additional exclusions in order 1, 2, 3 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 42 | 23 | 0 | 0 |
| 2 | 42 | 19 | 0 | 0 |
| 3 | 42 | 13 | 0 | 0 |

No position uniquely excluded a window. The bounds on windows containing a contradiction are 0 to 0 under this model, since no case was unresolved. This is an exact count on the selected windows. It gives no population error bound.

The reference for reuse includes **every** final quartet from the 99 original and 54 spectral windows, including exclusions and unresolved endpoints. Their union contains 118 distinct quartets. Only 25 of the 42 retained windows contained any earlier quartet outside that union. The other 17 repeated previously checked endpoints throughout.

| Earlier arrivals | Slots | Distinct quartets | Feasible | Excluded | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Previously checked endpoint | 71 | 36 | 36 | 0 | 0 |
| Previously untested quartet | 55 | 39 | 39 | 0 | 0 |
| Total | 126 | 75 | 75 | 0 | 0 |

Among the 39 new quartets, 28 occurred once, six twice and five three times. One shared some individual receiver peaks with previous endpoints. The other 38 shared none. All 39 survived in the 19 windows kept by the greedy check against reuse of any local peak. No quartet occurred in more than one time block. Dropping each represented block left 27 to 36 new quartets, all feasible.

As a check on what "feasible" means, 20 of the 39 had a nominal solution at 1469.1 m/s. The other 19 had no such solution but passed the original search with its speed range and error allowances. We did not widen the limits. For concrete counterexamples take windows 1 and 5 in chronological order among the 42 retained. One was an addition and the other a match. In both, all three earlier quartets used no old endpoint peaks and each admitted a solution.

## Scope

A separate calculation reproduced the selection, position counts, geometric results, overlap and block omissions. The output also lists nominal solutions and example indices for interpretation, added after scoring without altering the decision.

These trains were chosen for similar delays across consecutive pulses. Separate solutions are a weak test of that selection. The calculation allows a different point and propagation speed for every pulse. It establishes neither a common source nor a communicating pair. A stricter question is whether **one fixed point and one speed** can explain all four pulses in a window with four emission times and the same allowances. Failure of a stationary model could also reflect motion.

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
x=experiments/earlier-paths
python3 -I "$D/experiments/top-arrivals/test_top_arrivals.py"
python3 -I "$x/test_earlier_paths.py" "$D/experiments"
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I "$x/earlier_paths.py" "$D" "$D/experiments" "$D/tracks.f64" > "$D/check.txt"
diff -u "$x/results.txt" "$D/check.txt"
```

Expect six geometry tests, six [comparison tests](../../experiments/earlier-paths/test_earlier_paths.py) and an empty diff. The last output line is `incremental_check failed`. The track extractor reads ranges of the [19 December WhaleSonic archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). For a local archive append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to the extractor command. Use a fresh output path or skip extraction if the verified tracks already exist. This study verified the decoded tracks against [#5498's hash](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/experiments/top-arrivals/top_tracks.py). We did not download or hash the whole archive. The [scorer](../../experiments/earlier-paths/earlier_paths.py) reports counts, hashes and example window numbers, without positions or peak times.
