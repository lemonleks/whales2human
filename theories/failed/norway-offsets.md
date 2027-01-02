# Earlier narrow peaks did not carry over to the shared Norway marks

T-5489 · [#5489](https://github.com/DenisSergeevitch/whales2human/pull/5489) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/a555e3969d6616f6cf3c10e5fcd8e42c5dfa743b/experiments/norway-offsets/plan.md) · [Counts by block](../../experiments/norway-offsets/results.txt) · [Shared rhythm guide](../current/shared-rhythm.md)

**The prediction failed.** The 6-12 kHz peak preceded the 3-20 kHz peak on 43 of 139 shared Norway marks (30.94%). We required at least 70. On 24 marks the centers coincided. On 72 the narrow peak fell later. The median difference was just **one sample**, about 21 microseconds.

## Same peak rule, different recording and marks

[In #5483](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/theories/failed/norway-marks.md), narrow hit 35 more human marks than wide. Here we compare times only on the 139 marks both bands hit within the original 2 ms tolerance. We held fixed all 29 picks per band per 29 s block and their 200 ms minimum spacing. The difference is the narrow center minus the wide center, in ticks at 48 kHz. A negative value means earlier in narrow. Ties stay in the denominator.

| Recording | Shared | Earlier | Same | Later | Earlier share | Median offset | Median absolute offset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Dominica, 20 May 2018](https://github.com/ivanbaluta/whales2human/blob/dd5c49dff00fb2ba0147faadcf499aa65c767d2b/theories/failed/may-offsets.md) | 986 | 649 | 95 | 242 | 65.82% | -2 | 3 |
| [Dominica, 23 May 2018](https://github.com/ivanbaluta/whales2human/blob/dd5c49dff00fb2ba0147faadcf499aa65c767d2b/theories/failed/may-offsets.md) | 360 | 260 | 38 | 62 | 72.22% | -3 | 4 |
| Norway, 19 December 2023 | 139 | 43 | 24 | 72 | 30.94% | +1 | 2 |

May used detector-assisted coda times. Norway used human intervals on channel B. The audio, recording conditions and annotation procedures all changed. The two results give no basis for a common timing correction. Even on the same mark two 49-sample energy windows can pick different parts of a sound. A difference between their centers cannot establish a physical lag, source identity or listener response.

## Could the interval widths explain the difference?

A point with 2 ms of tolerance on each side permits at most 4 ms between peaks. An interval also allows its own width. The 139 shared intervals ranged from 2 to 1,020 ticks wide with a median of 247 (5.15 ms). All separations respected the corresponding bound.

| Same two lists | Pairs | Earlier | Same | Later | Earlier share | Median offset in ticks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Separation at most 4 ms | 136 | 43 | 24 | 69 | 31.62% | +1 |
| Separation over 4 ms | 3 | 0 | 0 | 3 | 0.00% | +395 |
| Both peaks within 2 ms of their original midpoint | 110 | 36 | 18 | 56 | 32.73% | +1 |
| Match again to all eligible midpoints | 110 | 36 | 18 | 56 | 32.73% | +1 |

Collapsing each interval to its midpoint removed 29 pairs. All 110 remaining pairs kept both peaks and the same annotation row. No pairs were added and no retained row switched peaks. Neither removing long separations nor repeating the match on points restored the earlier majority. These constructed midpoints do not reproduce how the May times were obtained.

Counting one tick either way as a tie left 28 earlier, 52 tied and 59 later. The earlier share ranged from 25.42% to 38.74% after omitting one block at a time. There was local variation. In the block starting at 208 s, 13 of 21 narrow peaks came earlier. In the next block none of 28 did, with seven ties. The block at 150 s had just one joint hit. These are sensitivity checks within a clip, without a population interval.

## Scope and exclusions

We used the first annotation task. Of 527 sperm whale boxes, 21 were in the tails, leaving 506 in nine complete blocks. No box crossed an internal block boundary. We excluded 19 wide-only, 54 narrow-only and 294 missed by both from the timing comparison. Unmatched picks are not verified false alarms. Conditioning on two hits selects a subset of the marked sounds.

This is one previously examined encounter. The second annotation task covers parts of the first block. The [WhaleSonic alignment](../current/close-lead.md) and [#834](../../experiments/path-profile-audit.md) involve the same recording. They add no independent encounters. A useful next question is whether the sign agrees across receivers for the same events, provided the links can be established independently of these offsets and checked against accidental matches.

## Replay

Use [Mine et al., Zenodo 24194869, v6.0](https://doi.org/10.5281/zenodo.24194869), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the [S87M annotations](../../SOURCES.md#s87m-norway-annotations) and [S09 WhaleSonic recording by Rychen et al.](../../SOURCES.md#s09-whalesonic). The authors' guide explains the two annotation tasks. The [original selector](https://github.com/ivanbaluta/whales2human/blob/6028adde3b05e940782db7704c5c49204e5ba554/experiments/norway-marks/score.py) checks all three original files against [#87's pins](../../experiments/close-lead.sha256). Only derived counts are included here. Use an empty folder `D` outside git, Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. From the repository root run

```sh
url=https://zenodo.org/api/records/24194869/files
for f in 2023-12-19--22-10-13--fully_annotated_clip.wav annotated_no_orca_clicks.csv annotated_with_orca_clicks.csv
do
  curl -fLsS --retry 3 "$url/$f/content" -o "$D/$f" || exit 1
done
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5483/head
git show 4fdebc406fa50836c689a14900381da91229767a:experiments/norway-marks/score.py > "$D/norway.py"
python3 -I experiments/norway-offsets/test_norway_offsets.py "$D/norway.py"
python3 -I experiments/norway-offsets/norway_offsets.py "$D" "$D/norway.py"
```

Expect eight tests and [these results](../../experiments/norway-offsets/results.txt) ending in `Earlier narrow majority failed`. SciPy may warn about the non-audio `FLLR` chunk [checked in #5483](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/theories/failed/norway-marks.md#replay). The [timing code](https://github.com/ivanbaluta/whales2human/blob/956d6ef42edfd20ef00161f1de7364944459f432/experiments/norway-offsets/norway_offsets.py) calls the original matcher on successive prefixes to recover the row claimed by each pick. A separate assignment calculation using the independently computed #5483 centers agreed on all 522 picks and all 27 sets of rows and peak pairs (three comparisons in nine blocks). A repeat run reproduced the output. No change to the plan after scoring.
