# A stationary fit can accept the wrong peaks

T-5527 · [#5527](https://github.com/DenisSergeevitch/whales2human/pull/5527) · @ivanbaluta · 1 January 2027 · exploratory timing control

**Of 340 deliberately mistimed windows, 45 had separate solutions for all four pulses. Of those 45, 42 also fit one position and speed.** Requiring a stationary point eliminated three additional windows. The geometry screen can reject many bad links at the first step, but even a joint solution cannot establish that we matched the same pulses across receivers.

[Plan before testing shifted geometry](https://github.com/ivanbaluta/whales2human/blob/729b692a89f349c38ab7193d0fa39d920ab372e7/experiments/shifted-point/plan.md) · [All 80 runs and 45 joint checks](../../experiments/shifted-point/results.txt) · [Scorer](../../experiments/shifted-point/shifted_point.py)

## What the control breaks

In [#5525](https://github.com/ivanbaluta/whales2human/blob/9f447749328d44da52805036ba9d0d2bc49cc991/theories/failed/fixed-arrival.md), all 42 qualifying windows on 19 December 2023 passed the joint check. The detector already preferred stable delays. Could it select similarly consistent windows with a deliberately incorrect time alignment?

We reused [Mine et al.'s S87M clip](../../SOURCES.md#s87m-norway-annotations) and [Rychen et al.'s S09 navigation](../../SOURCES.md#s09-whalesonic) from this single Norway encounter. We reproduced [#5517](https://github.com/ivanbaluta/whales2human/blob/316863b13e4da5e531a007d9374b79888f1ab9cb/theories/current/spectral-b.md), including its 80 known counts. After the calibration minute we moved C, D, A or C+D+A together by each whole second from -10 to -1 and +1 to +10, wrapping within 60-270 s. B stayed fixed. We reran selection, collision removal and block support within each shift. Twenty-one runs produced no candidate windows. We kept them in the results.

We shifted only peak times. The detector and navigation both see the altered timestamps, as if the peak table had the wrong alignment. We inverted the shift for each selected mark and checked membership in the original peak lists. In all 340 windows every moved peak on the original clock was farther from B than the corresponding [#87](close-lead.md) limit of 202, 133 or 110 ms for C, D or A. Real clicks can be present in these windows. The particular links to B are wrong under these timing bounds.

## What each step removed

F means an explicit solution, X a certified contradiction and U unresolved. Only F advances to the next column. We first test the fourth pulse, next require separate solutions at all four positions and finally fit a common point and speed with four emission times. We kept the [#5498 allowances](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/experiments/top-arrivals/plan.md#receiver-positions-and-clocks). The last column is conditional on four separate solutions.

| Moved | Candidates | Fourth F/X/U | All separately F/X/U | Joint F/X/U | Joint acceptance |
| --- | ---: | ---: | ---: | ---: | ---: |
| None, reference | 54 | 42/8/4 | 42/0/0 | 42/0/0 | 42/42 |
| C | 105 | 23/66/16 | 21/0/2 | 20/1/0 | 20/21 |
| D | 171 | 22/102/47 | 20/0/2 | 19/1/0 | 19/20 |
| A | 26 | 0/13/13 | No eligible windows | No eligible windows | Undefined |
| C+D+A | 38 | 4/23/11 | 4/0/0 | 3/1/0 | 3/4 |
| All shifted | 340 | 49/204/87 | 45/0/4 | 42/3/0 | 42/45 |

There were 204 contradictions and 87 unresolved cases at the fourth pulse. Four more were unresolved at earlier positions. We made no joint decision for these 295 windows. With zero unresolved among the 45 that qualified, both bounds on conditional acceptance are 42/45 (93.3%). Both bounds on additional exclusion are 3/45 (6.7%). Across all selected candidates, 42/340 (12.4%) had a verified joint fit. These are descriptive counts from dependent shifts.

## Examples and sensitivity

Window numbers start at one within each run ordered by last B. In C -9 s, window 1 had the same four B peaks as a qualifying unshifted window. Despite moving C by nine seconds it passed all checks. Other passes include D -9 s window 8 and C+D+A -1 s window 1. In contrast, C +5 s window 7 had an impossible change in delay between two pulses. D +7 s window 14 and C+D+A +10 s window 3 failed over the whole allowed volume. In the output, `point` and `cover` give subdivision depth, and `cycle` gives the length of the contradictory loop.

- The 45 windows covered 25 combinations of family and shift, 15 distinct signed shifts, five time blocks, 42 B trains and 523 distinct original receiver marks. None wrapped. All seven with the same B train as a qualifying reference passed.
- Greedy removal of repeated raw peaks across the pool left 19/20 passes. Applying that rule within each family instead gave 11/12 on C, 11/11 on D, no qualifying A and 2/2 on C+D+A.
- Omitting the blocks starting at 63, 92, 121, 208 and 237 seconds in turn left 39/42, 39/42, 41/44, 15/16 and 34/36 passes. The 208 s block supplied 29 of 45. At least one counterexample survived every planned pooled check.
- **Broad coverage failed.** No A-only window qualified and all four C+D+A windows came from one block. We cannot generalize the fractions to other offsets, recordings or the error rate of unshifted links.

## Verification and open question

An independent calculation rebuilt the shifts and inverse lookup, reusing #5517's search and #5498's separate tests. SciPy SLSQP found all 42 joint solutions again with the emission intervals checked directly. A second cycle calculation verified one exclusion. A second spatial search using range differences bounded via differences of squared distances and curvature verified the other two. This checks the calculation on the same data.

The first input check stopped before scoring because the two script hashes included Windows line endings. We used the Git contents of the same pinned revision with LF normalization. A separate transcription error in the independent count check was corrected against the plan before completing that run. After scoring we added the method column. The repeat preserved all outcomes. No acoustic rule or threshold changed.

This is a control for the [shared rhythm](shared-rhythm.md#when-to-revisit-a-timing-question) source problem. It cannot assign a caller or recipient. Can waveform similarity distinguish the shifted and original partners for the seven identical B trains? Compare the same receiver pairs at their original sample locations, with one score per train and no peak reselection. A tie or loss against the mistimed partners would count against that cue. The original links themselves lack independent source labels.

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
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5525/head
git archive --format=tar --output="$D/point.tar" 9f447749328d44da52805036ba9d0d2bc49cc991 \
  experiments/fixed-arrival/geometry.py experiments/fixed-arrival/fixed_arrival.py experiments/fixed-arrival/test_fixed_arrival.py
tar -C "$D" -xf "$D/point.tar"
x=experiments/shifted-point
python3 -I "$D/experiments/top-arrivals/test_top_arrivals.py"
python3 -I "$D/experiments/fixed-arrival/test_fixed_arrival.py"
python3 -I "$x/test_shifted_point.py"
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I "$x/shifted_point.py" "$D" "$D/experiments" "$D/tracks.f64" > "$D/check.txt"
diff -u "$x/results.txt" "$D/check.txt"
```

Expect six inherited geometry tests, eight [joint checks](https://github.com/ivanbaluta/whales2human/blob/9f447749328d44da52805036ba9d0d2bc49cc991/experiments/fixed-arrival/test_fixed_arrival.py), six [control tests](../../experiments/shifted-point/test_shifted_point.py) and an empty diff. The last output line is `prediction robust bypass`. The track extractor reads ranges of the [19 December WhaleSonic archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). For a local archive append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to the extractor command. Use a fresh output path or skip extraction if the verified tracks already exist. This study verified the decoded tracks against [#5498's hash](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/experiments/top-arrivals/top_tracks.py). We did not download or hash the whole archive. The [scorer](../../experiments/shifted-point/shifted_point.py) reports counts, hashes, shifts and candidate numbers, without positions or peak times.
