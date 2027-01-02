# Four buoys agree about quiet pulses at all four positions

T-5510 · [#5510](https://github.com/DenisSergeevitch/whales2human/pull/5510) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/0ec93afa3a38bf6fae7ccded73172e21c1266494/experiments/four-positions/plan.md) · [Full counts and controls](../../experiments/four-positions/results.txt) · [Shared rhythm](shared-rhythm.md)

**The fourth position failed the planned test for a lead.** In 99 four-pulse windows all four buoys registered a dip together 14 times at position one, four times at two, four at three and 18 at four. The first and fourth positions tied at five each in the 39 windows with no shared marks. Those five were different windows in each case.

[The earlier comparison, #5509](https://github.com/ivanbaluta/whales2human/blob/270ea0004c169ec30d312e178ec09743b26b20ea/theories/current/four-buoys.md), asked whether 18 fourth-position dips exceeded what local dip rates would predict if receivers were out of alignment. That count and the disjoint count of five were known. Here we ask whether the same rule also works earlier. This is an exploratory check on the same Norwegian recording. No threshold, window or receiver changed.

## How a pulse qualified

On each buoy take the highest 0.5 ms RMS in the central 3 ms on each of three side sensors. Average their levels in dB relative to 1 Pa. Require the target pulse to fall at least 10 log10(2) dB (about 3.010 dB) below the **mean of the other three levels** on that buoy. Count a shared dip when all four buoys meet this rule for the same position. More than one pulse can qualify. Across 99 windows, 63 had none, 32 had one and four had two.

| Position | Shared dips / 99 | Expected, separate shifts | Expected, three together | Shared dips / 39 disjoint | Expected, disjoint |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 14 | 1.652 | 4.855 | 5 | 0.717 |
| 2 | 4 | 0.006 | 0.417 | 3 | 0.055 |
| 3 | 4 | 0.022 | 0.461 | 1 | 0.125 |
| 4 | 18 | 1.042 | 6.891 | 5 | 0.183 |

We kept all 759 distinct buoy and tick measurements. Of these 446 recur across windows and 12 cross time blocks. The disjoint subset uses 624 measurements once each. Both panels include all nominated pressures, even where an earlier delay estimate was missing. The [timing groups](https://github.com/ivanbaluta/whales2human/blob/b343be53fe4b29c0d99ef99520ce39ab67d23b57/theories/current/top-arrivals.md) stay fixed. Of the 40 hits across positions, 39 came from 89 windows compatible with the direct path model. One third-position hit came from the nine timing conflicts. The unresolved window had none.

## Which comparison failed?

Within each 29 s block and timing group we kept B fixed and rotated the ordered windows on C, D and A independently. Each buoy's four positions moved together. The [scorer](../../experiments/four-positions/four_positions.py) counted differences under each **same set of shifts**, then combined cell distributions by integer convolution. We also rotated C, D and A together against B, retaining their mutual alignment. Tails include ties and the unchanged alignment.

| Fourth vs | Fourth only | Earlier only | Both | Neither | Gap | Expected gap, separate | Upper tail, separate | Upper tail, three together |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First | 18 | 14 | 0 | 67 | +4 | -0.610 | 0.00127 | 0.253 |
| Second | 18 | 4 | 0 | 77 | +14 | 1.036 | 1.11e-12 | 0.000571 |
| Third | 16 | 2 | 2 | 79 | +14 | 1.020 | 4.48e-12 | 0.00113 |

The fourth beat the average of the first three by 10.667 windows (shift expectation 0.482). That average hides the much closer first position. Under the common shift the expected fourth minus first gap was already +2.036. A gap of four or more occurred in 25.34% of those alignments.

On the full panel all three raw gaps and all three excesses over the separate shifts were positive, with upper tails below .05. After dropping each time block in turn, the fourth minus first gap ranged from +1 to +7. Removing the block starting at 237 s left 14 fourth and seven first hits. Every gap and excess stayed positive on all seven omissions.

**The disjoint panel broke the rule.** Its three gaps were 0, +2 and +4. A positive excess for fourth versus first (+0.534 relative to an expectation of -0.534) cannot turn a raw tie into the required strict lead. This does not establish equal rates either.

All four positions separately met the planned alignment check. Their full-panel tails were below .05/4 and their excesses stayed positive on each omission and on disjoint windows. The rule required only a positive excess in that subset. In particular, position three had just one disjoint hit and an upper tail of .125 there. This is weak evidence by itself.

## What could produce this pattern?

The [original search](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/receiver-sign/links.py) works backwards from a selected fourth B peak and checks endpoint uniqueness. The fourth pulse also fixes the timing group and block. It ends the analysis window. We do not know whether it ends a whale's sequence. We never shuffled position names. The shift distributions condition on circular order and local rates. They break shared trends and can disrupt repeated marks across cells. Their tails describe these alignments and do not test equal biological effects at the four positions.

A steady rise in received level can make the first pulse look unusually quiet against the other three. A steady decline can do the same to the fourth. A useful next check would ask how much of the agreement at the two ends survives accounting for a linear trend on each buoy, allowing for the greater uncertainty at the ends. This recording alone cannot identify an individual, distinguish a change at emission from propagation or establish a response.

An independent implementation using direct array shifts reproduced all 1,584 local decisions and all 80 exact count and difference distributions. The [tests](../../experiments/four-positions/test_four_positions.py) cover inclusive thresholds, multiple hits, coupled shifts, group boundaries and the strict decision rules.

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
python3 -I experiments/four-positions/test_four_positions.py "$D/experiments"
python3 -I "$D/experiments/top-arrivals/top_tracks.py" "$D/tracks.f64"
python3 -I experiments/four-positions/four_positions.py "$D" "$D/experiments" "$D/tracks.f64" "$D/windows.f32"
```

The last two commands read byte ranges from [the original archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-19--21-55-13--01-42-19.hdf5). With a local copy append `--local "$D/2023-12-19--21-55-13--01-42-19.hdf5"` to each. Use a new path for the tracks. The last command reuses a verified pressure cache if present. The original extraction checked metadata and HDF5 chunk checksums. We verified the decoded track and pressure digests again for this audit. We did not download or hash the entire 25 GB file.
