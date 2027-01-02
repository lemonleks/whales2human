# Why are the Norway side delays missing?

T-5503 · [#5503](https://github.com/DenisSergeevitch/whales2human/pull/5503) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/8ca84c04f0b823de1d4a55545194aa61902a9a3d/experiments/side-loss/plan.md) · [All counts](../../experiments/side-loss/results.txt) · [Shared rhythm](shared-rhythm.md)

**Six weak local marks removed seven of the nine histories with contradictory arrival times.** Five of the six also failed the waveform check. Taking out the level requirement alone would bring back just one of those seven histories. Neither timing limit alone would bring back any.

[The preceding study](https://github.com/ivanbaluta/whales2human/blob/8aee1c0929588da01465d18cb532ef1e3db501f7/theories/current/side-jumps.md) found no large change between successive pulses in 83 complete histories. This audit asks which histories that comparison left out. We knew the loss counts before writing the plan. We kept every original threshold and recovered the same decision on every mark.

## Which checks failed together?

[The Top channels](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) supplied four successive peak times on each of four buoys. We grouped histories by whether the **last** times fit a direct path from one source within the earlier error budget. For each local peak we used the three side hydrophones on that buoy. Each history needs all 16 local marks. A mark reused in several histories has just one set of measurements.

Of **759** distinct marks, **741 passed**. All 18 failures had usable samples and defined correlation peaks. We ran all checks even after the first failure.

| Check on a mark | Failed | Failed this alone | In contradictory histories | In feasible histories |
| --- | ---: | ---: | ---: | ---: |
| L · Any channel below three times local background | 12 | 2 | 6 | 6 |
| C · Any pair's best correlation below 0.55 | 16 | 4 | 5 | 11 |
| D · Any best lag outside +/-28 samples | 4 | 0 | 0 | 4 |
| T · Three lags disagree by more than two samples | 6 | 0 | 1 | 5 |

Ten failed both L and C. Every D or T failure also failed C. The undecided history had one missing mark with both L and C. The group columns count distinct marks **within** each group. A mark can occur in more than one group. No maximum landed at the edge of the search (+/-45 samples at 100 kHz).

## Did two delays fit almost equally well?

A low correlation can mean nothing fits well. To look for competing fits we compared each winning correlation with the best score at least six samples away, following the separation in [#87](../../experiments/lead_local.py). A mark has a rival if on any sensor pair the gap is below 0.04. Nearby samples on the same broad peak could qualify as alternatives in #5502. The separation here asks a different question and does not prove distinct paths.

| Control on the same buoy in the same 29 s block | Pairs | Distinct controls | Rival only in failure | Only in control | Neither | Median minimum gap, failure vs control |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nearest in time | 18 | 18 | 6 | 0 | 12 | 0.088 vs 0.374 |
| Closest level within a factor of two | 12 | 10 | 2 | 0 | 10 | 0.119 vs 0.341 |

No pair had rivals on both marks. The differences were +33.33 and +16.67 percentage points. **None** of the six close rivals reached 0.55 on the competing edge. All six marks failed C. Even a near tie here gives no second strong timing estimate.

Matching on level loses six cases and reuses controls. As a balance check added after scoring, the median minimum level ratios were 2.71 vs 7.02 in the time pairs and 3.03 vs 3.68 in the level pairs. Controls had to pass. The smaller difference may reflect who could be matched. These comparisons cannot separate the effects of noise, pulse strength and shape.

## How the losses spread

| Final geometry | Complete | One gap | Multiple gaps | Distinct failed marks | Failed appearances | Additional histories clearing all other checks without L / without C |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Contradiction | 2/9 | 6 | 1 | 6 | 8 | 1 / 0 |
| Feasible | 81/89 | 5 | 3 | 12 | 14 | 0 / 3 |
| Undecided | 0/1 | 1 | 0 | 1 | 1 | 0 / 0 |

The 18 failures account for 23 of 1,584 appearances. No mark occurs more than four times. Buoy D contributes eight different failures and 12 appearances, including a single mark used three times. Positions one through four contribute 9, 4, 3 and 7 gaps. Thus an earlier gap can remove a history even when all four final measurements pass. Dropping either the lag check or the triangle check alone would restore zero histories across all groups. We did not impute a delay or rerun the jump test with weaker requirements.

In the 39 histories sharing no marks, **four of five** contradictions still had gaps, versus **five of 33** feasible histories and the one undecided case. Reuse alone cannot account for the imbalance. This subset belongs to the same encounter.

## How often would this happen by moving the gaps?

Keep the observed number of failures on each buoy in each 29 s block. Place them uniformly among its nominated marks without replacement. Use each mark's **own** time, including earlier positions. A second calculation also holds fixed how many histories use each failed mark. Both models propagate each failure to every history using it. They fix the number of missing marks, while the number of incomplete histories can change.

| Placement | Expected losses among 9 | Among 89 | Among 1 | Chance of losing at least 7 of 9 |
| --- | ---: | ---: | ---: | ---: |
| Observed | 7 | 8 | 1 | - |
| Buoy and block | 3.237 | 20.872 | 0.165 | 2.085% |
| Also preserve reuse | 3.326 | 15.299 | 0.230 | 2.481% |

The [scorer](../../experiments/side-loss/side_loss.py) calculates exact probabilities. For each subset of the nine histories, count each required mark once. In a stratum with N marks, m failures and q required marks, all q survive with probability C(N-q,m)/C(N,m). Multiply across strata, sum over subsets of each size and recover the distribution of the number complete from its binomial moments. In the first model 18 of 32 strata have no freedom (460 fixed marks, zero fixed failures). In the second 87 of 100 have no freedom (604 fixed marks, three fixed failures).

**Both tails clear the planned 5% criterion for unusual concentration.** This is a descriptive check chosen after seeing seven losses. It assumes failures are exchangeable within each stratum. Bursts of background noise, different received levels or array orientation could break that assumption. The percentages describe placements on this clip. They give no probability that an individual link is wrong.

A separate implementation normalized the correlation windows independently and reproduced all diagnostics and control choices. A second calculation tracked sets of lost histories directly. All 20 probability masses and six expected counts agreed exactly. After scoring we added the paired level balance check and printed the overall maximum reuse alongside the maximum for failures. All original counts were unchanged.

## What remains open?

The 83 complete histories underrepresent timing contradictions. The [original bounds](https://github.com/ivanbaluta/whales2human/blob/8aee1c0929588da01465d18cb532ef1e3db501f7/theories/current/side-jumps.md#how-much-can-missing-steps-change-the-answer) still apply. The side checks do not identify a direct arrival, caller, listener or response. [#5356](train-loss.md) also studied clustered misses, using synthetic trains on other recordings. Here even the nominated peaks depend on selection by the Top channels.

A useful next check would separate pulse-window pressure from background pressure at the weak marks and comparable nearby times on the same buoy. A higher background with similar central pressure would challenge an explanation based on faint arrivals alone. Keep the side decision fixed and include sites where no comparable control exists.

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
python3 -I experiments/side-loss/test_side_loss.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/side-loss/side_loss.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.

Expect six tests and `Unusual under both placements True`. Compare the full output with [results.txt](../../experiments/side-loss/results.txt). The [plan](../../experiments/side-loss/plan.md) gives the decoded pressure digest and the overlap with #87, #834, #1624, #2107 and #5500. This reuses a single encounter. No raw signals, positions or event lists are included.
