# Spectral selection on B recovered 34 of 84 windows, up from 13

T-5517 · [#5517](https://github.com/DenisSergeevitch/whales2human/pull/5517) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/8c679d0f427fa4bfdf3dda5210cf218c3c68785b/experiments/spectral-b/plan.md) · [Full counts and shifts](../../experiments/spectral-b/results.txt) · [Shared rhythm](shared-rhythm.md)

**The filter helped, but it cannot replace the previous selection.** Using [#87's fixed spectral test](../../experiments/close-lead-plan.md#detection-decisions-before-scoring) on buoy B alone recovered 25 windows that the broadband search missed and lost four it previously matched. Nine matched both ways. Neither method recovered the other 46. Even perfect linking of the surviving peaks could recover only 66 of 84 windows (78.57%), short of the 80% target.

## Same recording, one change

[#5516](https://github.com/ivanbaluta/whales2human/blob/a97fd05e279fa98825e9bde5a986ba4a66878180/theories/failed/automatic-windows.md) found that a new peak on B could interrupt a chain before its rhythm was checked. Most of the old windows disappeared when every broadband peak on B was eligible. We tested whether the spectrum at B helps distinguish peaks needed in the old windows from the peaks that displaced them.

All comparisons use one known Norwegian encounter on 19 December 2023. The WAV and [S09](../../SOURCES.md#s09-whalesonic) cover the same recording. The [earlier forecast](close-lead.md) used first-minute annotations to choose a spectral rule. Here we reset the detector on all four channels at 60 s, ran through 270 s and kept the original seven remaining 29 s blocks for last B times in [63,266) s. The first minute could not rotate back into the controls.

| Input | Use |
| --- | --- |
| Automatic lists | 4,782 broadband peaks on B or their 1,119 spectral survivors. Identical C, D and A peaks. No annotation checks. |
| [#5493 reference](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/theories/current/receiver-sign.md) | Reproduce all 99 histories after locking the automatic searches. Keep the 84 ending in the retained blocks. All 84 still have all 16 peaks in the reset broadband lists and pass block support. |
| Reference without reused marks | Apply the same restriction to the original 39 disjoint histories. Seven fall outside the blocks, leaving 32. |

A match requires all 16 peak times to agree exactly. The reference used species annotations on B and algorithmic links across receivers. Agreement measures reproducibility of that selection. It cannot establish detection accuracy.

## Does thinning alone explain the gain?

| Measure | Broad B | Spectral B |
| --- | ---: | ---: |
| Automatic windows | 61 | 54 |
| Original windows recovered | 13/84 (15.48%) | 34/84 (40.48%) |
| Automatic windows shared with reference | 13/61 (21.31%) | 34/54 (62.96%) |
| Extra windows | 48 | 20 |
| Disjoint reference recovered | 3/32 (9.38%) | 12/32 (37.50%) |
| Recovery after dropping one block | 11.11-20.00% | 36.71-45.00% |
| Shared fraction after dropping one block | 10.87-24.07% | 56.67-69.39% |

For each second we also retained as many random B peaks as the spectral rule kept in that second. The 100 searches produced 0 to 10 windows (median 3) and 0 to 5 exact matches (median 0). The spectral rule beat the broadband list and all 100 controls, passing the planned improvement test. The random lists preserve counts but can break trains. They do not control for signal strength or regularity. The overlapping windows and block omissions cannot give uncertainty across encounters.

## Where did the old histories go?

The spectral rule preserved 146 of 156 distinct required B peaks. Ten rejected peaks cost 18 windows because the windows overlap. Eleven windows lost one required B and seven lost two. Three of the four matches lost from the broadband search lacked a required peak. The fourth shared a final peak with another candidate and was excluded.

In 70 of 71 broadband misses the backward walk met a newer B peak with compatible C and D delays before reaching the required predecessor. The rule removed 39 of 49 distinct first interruptions, covering 58 of 70 windows. Fifteen of the 70 lacked a required B after filtering. Among the **55** with all four B peaks left, the outcomes were as follows.

| Outcome | Windows |
| --- | ---: |
| Same first interruption | 9 |
| Another intervening B peak | 19 |
| No interruption, but two ambiguous histories and one endpoint collision | 3 |
| Recovered exactly | 24 |

Reinserting each recovered window's first interruption alone and rebuilding the entire search broke all 24 matches. This verifies how the latest-predecessor rule behaves. It does not show that the removed peak was noise. A genuine pulse from another train could also interrupt the walk.

## Wrong-time controls

Circular shifts used only the 210 s after calibration, from one to ten seconds in each direction. Each cell gives the mean and maximum window count across 20 shifts.

| Shifted receivers | Broad B | Spectral B |
| --- | ---: | ---: |
| C | 45.20 / 63 | 5.25 / 9 |
| D | 38.15 / 50 | 8.55 / 19 |
| A | 12.05 / 19 | 1.30 / 5 |
| C, D and A together | 27.55 / 42 | 1.90 / 6 |

The 54 spectral windows in six blocks beat every shift and reached five times each family mean. The 61 broadband windows in seven blocks failed both requirements. These controls can preserve repeated signals and create a seam. They do not estimate how many links are wrong.

**Decision.** The spectral rule passed the 50% shared fraction check and its block omissions. It failed the 80% recovery requirement overall, under every omission and on the disjoint subset. The 20 additions have unknown validity. A useful next check is whether their final arrivals violate [#5498's direct path bounds](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) more often than the 34 matches, allowing for common endpoints and time blocks. Compatibility alone cannot establish a common source. No other date, caller, listener or response was tested.

A separate calculation checked the spectral rule on all 4,782 B peaks with a full FFT and reproduced both automatic lists with the original backward search. It also matched the joint +1 s control, the reference counts, paired changes, block omissions and reinsertion outcomes. The same automatic hashes and shift counts returned with CSV reads disabled. We added breakdowns of the four lost matches and three residual exclusions after scoring. No selection or decision rule changed.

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
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5516/head
git archive --format=tar --output="$D/auto.tar" a97fd05e279fa98825e9bde5a986ba4a66878180 \
  experiments/automatic-windows/automatic_windows.py
tar -C "$D" -xf "$D/auto.tar"
x=experiments/spectral-b
python3 -I "$x/test_spectral_b.py" "$D/experiments"
python3 -I "$x/spectral_b.py" "$D" "$D/experiments" > "$D/check.txt"
diff -u "$x/results.txt" "$D/check.txt"
```

Expect six tests and an empty diff. For the automatic pass alone add `--automatic-only` and omit the CSV downloads. Compare through `thinned_sha256`. The [scorer](../../experiments/spectral-b/spectral_b.py) reuses [#5516's indexed search](https://github.com/ivanbaluta/whales2human/blob/a97fd05e279fa98825e9bde5a986ba4a66878180/experiments/automatic-windows/automatic_windows.py) and [#5493's matching rules](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/receiver-sign/links.py). The [tests](../../experiments/spectral-b/test_spectral_b.py) cover the wrap, count matching, boundary exclusions, disrupted histories, empty lists and decision thresholds. Only derived summaries are included.
