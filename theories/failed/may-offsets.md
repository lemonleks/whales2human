# Narrow peaks usually fell earlier on shared May marks

T-5487 · [#5487](https://github.com/DenisSergeevitch/whales2human/pull/5487) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/181f8e3d3b90c890a48d32541e8123786de8949f/experiments/may-offsets/plan.md) · [All counts by file and date](../../experiments/may-offsets/results.txt) · [Shared rhythm guide](../current/shared-rhythm.md)

**The prediction failed on both dates.** Among marks both bands hit within 2 ms, the 6-12 kHz peak came later than the 3-20 kHz peak in 24.54% of pairs on May 20 and 17.22% on May 23. We required more than half on each date, counting ties in the denominator. Most narrow peaks came a little earlier.

| Date, 2018 | Pairs | Earlier | Same sample | Later | Later minus earlier, % of pairs | Median offset | Median absolute offset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| May 20 | 986 | 649 | 95 | 242 | -41.28 | -2 ticks | 3 ticks |
| May 23 | 360 | 260 | 38 | 62 | -55.00 | -3 ticks | 4 ticks |

Each offset is the narrow center minus the wide center on the same worksheet mark. At 48 kHz the signed medians are about -42 and -63 microseconds. These are centers of 49-sample energy windows. A difference of a few samples cannot tell us which physical pulse, echo or onset each band picked.

## Why did the earlier comparison look different?

[In #5486](https://github.com/ivanbaluta/whales2human/blob/e814f677a18713a6c0fbdd722df110ec406fca78/theories/current/may-timing.md), the narrow peak landed **after the worksheet time** in 81 of 81 and nine of ten unambiguous returns. Those marks had a wide hit at 2 ms and gained a narrow hit only at 5 ms. This selects a tail of the narrow band's timing errors. The 1,346 marks here were already hit by both bands at 2 ms. There is no basis here for applying a general delay correction to the narrow picks.

We reused [#5484's lists](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/theories/failed/may-marks.md) of 29 picks per band per 29 s block, spaced at least 200 ms apart. A shared mark selects a unique peak in each band and bounds their separation by 4 ms. The worksheet time cancels when subtracting the two centers, but it determines which pairs qualify. The [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/) reports detector assistance in 2018. The sheets may [omit codas](../current/missing-codas.md).

## Does the result depend on the marks?

We shifted only the worksheet times within the original blocks and matched again at 2 ms. Retained means the same two peaks in the same block.

| Date | Shift | Retained | Lost | Added | Earlier | Tied | Later | Later share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| May 20 | -1 ms | 973 | 13 | 8 | 647 | 95 | 239 | 24.36% |
| May 20 | +1 ms | 958 | 28 | 7 | 635 | 93 | 237 | 24.56% |
| May 23 | -1 ms | 335 | 25 | 17 | 254 | 36 | 62 | 17.61% |
| May 23 | +1 ms | 357 | 3 | 1 | 259 | 38 | 61 | 17.04% |

Pairing picks directly within 4 ms without the worksheets recovered every primary pair. Of the remaining pairs, narrow came later in 236 of 706 on May 20 and 60 of 307 on May 23. Those pairs could include other sounds. An unmatched peak is not a verified false alarm.

- With differences of one tick either way counted as ties, narrow came later in 195 of 986 and 46 of 360. Excluding marks near full scale gave 209 of 758 and 23 of 164. This exclusion cannot repair clipping in the audio.
- Giving each contributing file equal weight gave 23.78% and 18.17% later. Omitting one file at a time gave 23.11-26.13% and 14.37-19.44%. Only sw143a clip 3 had a strict later majority, with 14 later, two ties and ten earlier.
- The 27 launch pairs supplied 107 complete blocks. The context rule excluded 336 and 181 marks by date, including two short files. Of 3,132 and 772 eligible marks, 2,146 and 412 lacked a hit from one or both bands. That left 17 and eight contributing files. We excluded overlapping views b19 and b21. Adding [b26](../current/two-tag-labels.md#which-recordings-overlap) separately gave 257 later of 1,090 on May 20.

These are dependent measurements from two dates in one field period. File omissions describe sensitivity within these recordings. There is no population interval, caller assignment or listener outcome. A separate check could compare the sign and magnitude on the [139 shared Norway marks](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/theories/failed/norway-marks.md), where humans marked intervals.

## Replay

Credit [Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant](https://doi.org/10.1038/s41598-025-97009-z), the Dominica Sperm Whale Project and the recording and annotation teams listed under [S04](../../SOURCES.md#s04-may-recordings). Separate reuse terms for the external files are unclear. Only aggregate counts and analysis code are included.

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, soundfile 0.13.1 (libsndfile 1.2.2) and xlrd 2.0.2. Set `D` to an empty directory outside git. From the repository root, download the 27 original pairs via [may.tsv](../../experiments/voice-id/may.tsv) and the two b26 files via [inputs.tsv](../../experiments/third-coda/inputs.tsv). Retain basenames in a single folder. For example in Bash

```bash
while IFS=$'\t' read -r digest name url || [[ -n "$name" ]]; do
  curl -fLsS --retry 2 "${url%$'\r'}" -o "$D/${name##*/}" || exit 1
done < experiments/voice-id/may.tsv
while IFS=$'\t' read -r name digest size url; do
  [[ "$name" == S04/sw140b_Coda_26.* ]] || continue
  curl -fLsS --retry 2 "${url%$'\r'}" -o "$D/${name##*/}" || exit 1
done < experiments/third-coda/inputs.tsv
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5483/head refs/pull/5484/head
git show 4fdebc406fa50836c689a14900381da91229767a:experiments/norway-marks/score.py > "$D/norway.py"
git archive --format=tar --output="$D/may.tar" c429aaf69677d1056eeab61cb35e4ca5d584fdb4 \
  experiments/may-marks experiments/voice-id/may.tsv experiments/sensor-shape.sha256
tar -C "$D" -xf "$D/may.tar"
python3 -I experiments/may-offsets/test_offsets.py
python3 -I experiments/may-offsets/offsets.py "$D" "$D/experiments/may-marks/score.py" "$D/norway.py"
```

Expect seven tests and [these results](../../experiments/may-offsets/results.txt) ending in `Narrow usually later failed`. The [scorer](https://github.com/ivanbaluta/whales2human/blob/d7f8418896de315fe1948914747920ccc6c47b6f/experiments/may-offsets/offsets.py) checks the original category totals. A separate calculation agreed on all 6,554 centers and all five sets of peak pairs in each of 113 blocks including b26. The original #5483 matcher returns mark IDs. We also checked the peak-to-mark assignments against that matcher in both bands at all three worksheet positions in all 113 blocks. A second run reproduced the output. No change to the plan after scoring.
