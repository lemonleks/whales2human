# Only 13 of 99 four-buoy windows returned without annotations

T-5516 · [#5516](https://github.com/DenisSergeevitch/whales2human/pull/5516) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/cffc60ed7c50cdf7988aabbb126634534f5c1f40/experiments/automatic-windows/plan.md) · [Counts and shifts](../../experiments/automatic-windows/results.txt) · [Shared rhythm](../current/shared-rhythm.md)

**Retire the idea that the same broadband search can simply drop the manual selection on buoy B.** On the Norway recording of 19 December 2023 the automatic search produced 80 windows. Only 13 matched all four ticks on each of four receivers in an original window. A four-second shift of C alone produced 85 windows. The automatic list fails both the agreement and the timing checks.

The comparison is with [#5493's selection](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/theories/current/receiver-sign.md), which also underlies [#5515](https://github.com/ivanbaluta/whales2human/blob/84b5f393da15309739dc5b8f29688d36086b2b8f/theories/current/inward-matches.md). Those results were known. They still describe their selected sample. This exploratory audit tests whether that sample can be rebuilt on the **same** clip before considering other dates. It supplies no independent encounter.

## What changes when all B peaks can compete?

Use [#87's detector](../current/close-lead.md) before its spectral cut, as in [#834](../../experiments/path-profile-audit.md#a-human-marked-exchange). Both runs use the first 270 whole seconds of the same WAV and retain the same C, D and A peaks. The automatic pass admits every B peak and drops the requirement of a unique annotation at the final B peak. It locks the ordered list by hash and finishes the shifts before opening either annotation file. The reference pass reproduces the [original counts](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/receiver-sign/results.txt) and the original hash.

| Stage | With B annotations | Without |
| --- | ---: | ---: |
| B peaks available | 467 | 6,333 |
| B endpoints with multiple qualifying histories, rejected | 11 | 81 |
| B endpoints with a unique history on B, C and D | 121 | 619 |
| Also supported on A | 112 | 84 |
| Last B in [5,266) seconds | 102 | 80 |
| After the annotation check on the last B | 102 | skipped |
| No shared final peaks | 100 | 80 |
| At least two survivors in the block | 99 | 80 |

All 86 losses occurred at the BCD step. At 75 old endpoints no history qualified, four had several and seven had one different history. None of those seven passed A. No replacement at the same final B survived. The 67 additions included 44 windows with **no** marked B peaks and two with **all four** marked. Even a marked last peak (10 additions) cannot identify a history.

A follow-up trace after seeing the losses explains how adding candidates can remove old windows. The walk takes the most recent earlier B peak with compatible delays on C and D **before** checking pace. It never retries an older peak. In 85 of the 86 losses a newly eligible, more recent B peak interrupted the old walk. Just 61 distinct B peaks caused these interruptions because windows overlap. In the remaining case the old walk still qualified alongside another history. This trace is descriptive. No selection rule or decision changed.

## Checks against easy agreement

| Planned check | Required | Observed |
| --- | ---: | ---: |
| Original windows recovered | at least 80% | 13/99 (13.13%) |
| Automatic windows shared with the original | at least 50% | 13/80 (16.25%) |
| Original windows recovered, no reused local marks in reference | at least 80% | 3/39 (7.69%) |
| Drop one 29 s block, recovery | at least 80% each | 8.33-16.00% |
| Drop one block, shared fraction | at least 50% each | 7.69-19.12% |

Eight of 13 matches came from the final block. The first four blocks held 25 original windows and 31 automatic windows without a single match. Omissions use the final lists. The disjoint check uses the original chronological subset against the full automatic list. These are sensitivity checks within one encounter. The 99 histories are not independent trials.

We repeated selection after circular shifts of 1 to 10 seconds in both directions. The count had to beat every shifted count and reach five times each mean. The unshifted count met the minimum size and block coverage (80 windows across nine blocks) but fell short of every fivefold requirement.

| Receivers shifted relative to B | Mean windows | Maximum |
| --- | ---: | ---: |
| C | 70.05 | 85 |
| D | 58.45 | 79 |
| A | 21.85 | 30 |
| C, D and A together | 43.35 | 66 |

Shifts can preserve trains and introduce a seam. They test how easily the search produces links at wrong times. They do not estimate the fraction of false detections. A retrospective species interval on B does not establish a common physical source on four buoys. An extra window could reflect a real arrival, another species, a reflection or chance. Nothing here identifies a caller, a listener, a response or a biological boundary.

A separate implementation using the original search reproduced the automatic hash, 51 windows for the joint +1 s shift, both overlap counts, the 39-window subset, losses and block totals. An enumeration of intervening unmarked B peaks also reproduced the 85 interruptions and 61 distinct peaks.

**Stop before transfer.** The next useful check would be whether [#87's existing spectral screen](../../experiments/close-lead-plan.md#detection-decisions-before-scoring) on B alone keeps the old peaks while removing the intervening competitors. Its design used first-minute labels. Exclude that minute and histories reaching into it from the main comparison. The rest of this clip would still be exploratory. No other date was scored.

## Replay

Use [Mine et al., Zenodo 24194869, v6.0](https://doi.org/10.5281/zenodo.24194869), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the [S87M annotations](../../SOURCES.md#s87m-norway-annotations) and [S09 WhaleSonic recording by Rychen et al.](../../SOURCES.md#s09-whalesonic). The authors' guide explains the two annotation tasks. Use the [#87 hashes](../../experiments/close-lead.sha256), Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, soundfile 0.13.1 (libsndfile 1.2.2) and curl. Set `D` to an empty directory outside git. From this checkout run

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
x=experiments/automatic-windows
wav="$D/2023-12-19--22-10-13--fully_annotated_clip.wav"
python3 -I "$x/test_automatic_windows.py" "$D/experiments"
python3 -I "$x/automatic_windows.py" "$wav" "$D/experiments" --annotations "$D" > "$D/check.txt"
diff -u "$x/results.txt" "$D/check.txt"
```

Expect seven tests and an empty diff. For the automatic pass alone omit `--annotations "$D"` and the CSV downloads. Its output should match the first part of [results.txt](../../experiments/automatic-windows/results.txt) through `link_screen False`. It does not require annotations or the HDF5 files. No audio or event list is distributed.

The [scorer](../../experiments/automatic-windows/automatic_windows.py) uses the [pinned detector](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/close_lead.py) and [matching code](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/receiver-sign/links.py). To make 80 searches feasible it indexes triples by time and both signed delays. Multiplying each delay by 350 turns 4 ms into the same search radius as 1.4 s on B. The latest earlier B tick wins, and a tie there ends the walk. The code also runs the original unindexed search on all B peaks and requires identical windows and counts. The [tests](../../experiments/automatic-windows/test_automatic_windows.py) compare both walks on boundaries, ties, competing histories and shifted data.
