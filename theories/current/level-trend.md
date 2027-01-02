# A steady change in level explains part of the quiet edges

T-5511 · [#5511](https://github.com/DenisSergeevitch/whales2human/pull/5511) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/7ef23d2c3dece3285709cb1dfb352a107d30314e/experiments/level-trend/plan.md) · [All counts](../../experiments/level-trend/results.txt) · [Shared rhythm](shared-rhythm.md)

**Neither description accounts for a stable majority.** Of 32 shared dips at the edges of four-pulse windows, a steady change accounted for more than half of the dip on all four buoys in 15 cases. A local shortfall below the fitted line contributed more than half on all four in 11 cases. The remaining six were mixed. In windows without shared marks the split was 3, 3 and 4.

[The previous comparison, #5510](https://github.com/ivanbaluta/whales2human/blob/d4ca1310121398d786f03513cd08f1fb6aab9fd3/theories/current/four-positions.md), found 14 shared dips at the first position and 18 at the fourth. The search selected the fourth pulse and worked backwards. These are edges of analysis windows. We do not know where any whale's sequence starts or ends. This exploratory check uses the same Norwegian recording, including the known dips.

## What part of a dip follows the other three pulses?

On each buoy, the original drop is the mean level of the other three pulses minus the level of the target, in dB. A shared dip requires at least 10 log10(2) dB on each buoy. All pressure measurements were available. The [scorer](../../experiments/level-trend/level_trend.py) fits a line to the other three levels at their local arrival times. It leaves the target out. For example, if the other three average 6 dB above the target but the line predicts only 1 dB above it, the trend contributes 5 dB and the residual 1 dB. Either term can have the opposite sign.

| Original dips | Count | Trend larger on all four | Residual larger on all four | Mixed or tied |
| --- | ---: | ---: | ---: | ---: |
| First | 14 | 6 | 4 | 4 |
| Fourth | 18 | 9 | 7 | 2 |
| Both edges pooled | 32 | 15 | 11 | 6 |
| First, disjoint | 5 | 2 | 1 | 2 |
| Fourth, disjoint | 5 | 1 | 2 | 2 |
| Both edges, disjoint | 10 | 3 | 3 | 4 |

A strict majority had to survive the full panel, the disjoint panel and each of seven block omissions. The trend share was 15/32 overall and never exceeded half after omitting a block. Its highest share was 15/30 without the block starting at 179 s. The residual share reached at most 10/25 across omissions. The mixed cases stay in the denominator. This is a stability check in one encounter, with no population interval. A residual could reflect curvature, measurement error or propagation.

## What happens if we look for dips below the line everywhere?

We went back to all 99 windows, including the 39 disjoint ones. The four local ticks need not be equally spaced. Extrapolation amplifies errors at the edges. We multiplied each residual by the ratio of the original and fitted contrast norms, as specified in the plan. This matches their variance under independent equal-variance level errors. We have no guarantee of that noise model here. The multipliers were 0.589-0.674 at the edges and 0.956-0.976 inside, rounded outwards. The same numerical threshold on this scale has no fixed physical pressure ratio.

| Position | Original | Retained | Lost | Gained | Adjusted total | Expected under separate shifts | Expected shifting three together | Adjusted / 39 disjoint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 14 | 3 | 11 | 7 | 10 | 1.358 | 2.924 | 4 |
| 2 | 4 | 0 | 4 | 1 | 1 | 0.003 | 0.222 | 0 |
| 3 | 4 | 1 | 3 | 0 | 1 | 0.003 | 0.137 | 0 |
| 4 | 18 | 3 | 15 | 4 | 7 | 0.415 | 1.487 | 4 |

**Only six of the 32 original edge hits survived.** The 17 adjusted edge hits include 11 new ones. On the disjoint panel just one old hit on each edge survived. Removing the scale correction gives 14, 1, 1 and 20 hits. Only three first and five fourth hits then overlap the original ones. Even equal totals can describe different pulses. A loss under either rule cannot by itself identify a trend.

We used [#5510's exact shifts](https://github.com/ivanbaluta/whales2human/blob/d4ca1310121398d786f03513cd08f1fb6aab9fd3/experiments/four-positions/four_positions.py) within each 29 s block and timing group. B stays fixed. Each other buoy's four flags move as one vector across ordered windows. With separate shifts, the fractions reaching the observed counts were 1.62e-14, .00274, .00278 and 2.64e-8. Only the edges passed the full rule of a tail at most .05/4 and positive excess on disjoint windows and each block omission. Both interior counts fell to zero without the block starting at 92 s. The fourth minus first difference was -3 against -0.943 expected, and zero on disjoint windows. The replay also prints the other paired contrasts from #5510 for completeness. They do not decide either check.

These rotations can disrupt shared trends and repeated marks. There were 759 distinct measurements in 1,584 uses. The 39 windows without shared marks are still from this clip. Receiver agreement cannot identify a caller, a listener response or a single physical source.

## Can the fit create an apparent dip?

Yes. With equally spaced levels of -9, 0, 0 and 0 dB, the line fitted to the first three predicts +6 dB at the fourth. The fourth has the same level as its neighbour yet the adjusted shortfall is about 3.795, above threshold. The [tests](../../experiments/level-trend/test_level_trend.py) include this example, a pure line and an isolated dip at each position. Requiring each adjusted edge to be strictly quieter than its immediate neighbour on every buoy leaves nine first and six fourth hits. All six retained edge hits pass that check.

A useful next test is to look for overlapping windows that put a former edge between two measured neighbours on all four buoys. Count coverage before checking levels, use each linked pulse once and see whether the low level is bracketed by higher levels. Missing neighbours would leave the question open. This would avoid extrapolating past the end of a window.

An independent calculation using a line through all four points and the analytic leave-one-out identity agreed within 1.5e-14 dB for both components. All 1,584 decisions, transition counts, majority tables and 80 exact distributions matched. We replayed with fresh archives of the pinned scripts and the verified input caches.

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
python3 -I experiments/level-trend/test_level_trend.py
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/level-trend/level_trend.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.
