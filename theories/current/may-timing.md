# Most of the gap closed on the same marks, but one file decides the second date

T-5486 · [#5486](https://github.com/DenisSergeevitch/whales2human/pull/5486) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/45929d5b543bca7a1fc454e9f6567726e232e1d4/experiments/may-timing/plan.md) · [All counts and matrices](../../experiments/may-timing/results.txt) · [Shared rhythm guide](shared-rhythm.md)

**Unresolved.** Giving each peak 5 ms instead of 2 ms to match a listed arrival cut the wide band's lead by 83 hits on May 20 and seven on May 23. The net gains on marks already found by the other band were 79 and five. Both exceed half the drop. On May 23 removing sw143a clip 2 takes that net gain to zero. [The original prediction at 2 ms](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/theories/failed/may-marks.md) still failed.

## Which marks did each band gain?

We held fixed all 29 peaks per band per 29 s block from the [May comparison](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/experiments/may-marks/plan.md). A **return** means that a previously unmatched peak now hits a worksheet mark that only the other band hit at 2 ms. A new mark here means that neither band hit it at 2 ms. A mark can be new to both bands.

| Date, 2018 | Band | Hits at 2 ms | Hits at 5 ms | Added | Returns | New marks |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| May 20 | Wide, 3-20 kHz | 1,281 | 1,328 | 47 | 3 | 44 |
| May 20 | Narrow, 6-12 kHz | 1,192 | 1,322 | 130 | 82 | 48 |
| May 23 | Wide | 408 | 437 | 29 | 5 | 24 |
| May 23 | Narrow | 399 | 435 | 36 | 10 | 26 |

On May 20 the lead fell from 89 to six. Of that change, 82 minus three came from returns and 48 minus 44 from new marks. On May 23 the lead fell from nine to two. Returns gave ten minus five and new marks gave 26 minus 24. These differences are signed contributions. They do not mean that nearly all the original disagreements disappeared.

In fact, of the 295 marks originally found only by wide on May 20, **213 still had no narrow pick within 5 ms**. In the other direction 203 of 206 still had no wide pick. On May 23 the counts were 38 of 48 and 34 of 39. In all four groups the missing band had no eligible pick near those remaining marks. No other annotation had taken the pick. Of the marks missed by both at 2 ms, 33 on May 20 and 18 on May 23 gained hits from both.

## Could the matcher itself move the credit?

At 200 ms minimum spacing a mark can be within 5 ms of at most one pick per band. A pick can still have several candidate marks. An earlier candidate becoming eligible could take credit away from the original mark without increasing the hit count. We found **zero** such switches. Keeping all previous assignments fixed gave the same transition matrix in every block.

- On May 20 all candidate choices for newly matched peaks give a net return count between 78 and 79. On May 23 the count is five for every choice. Requiring only one candidate at both peaks gives 78 and five.
- Among those unambiguous returns, the narrow peak fell after the worksheet time in 81 of 81 cases on May 20 and nine of ten on May 23. Wide did so in one of three and zero of five. These are selected disagreements. The direction does not establish an instrumental delay or a shared physical source.
- The [S04 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/) reports detector assistance. Some codas may be [missing](missing-codas.md). With near-full-scale marks removed from the gains, the drop and net returns were 53 and 51 on May 20, zero and zero on May 23. This comparison keeps the original peak lists and assignments. It cannot undo distortion in those lists.

## What prevented support?

The plan required a positive drop D and net returns R above half that drop on each date, even after omitting each contributing file. On May 20 the smallest remaining D was 56 and the margin 2R minus D ranged from 53 to 76. On May 23 it ranged from -2 to four. Clip 2 contributed D = 5 and R = 5. Without it, D = 2 and R = 0. Clip 8 went the other way with D = -1 and R = -1. These are sensitivity checks on one field period, without a population interval.

We reused the 27 launch pairs. The 107 complete blocks contain 3,132 and 772 eligible marks by date. The block and context rules left 336 and 181 marks outside, including two short files. We excluded repeated views b19 and b21. Following [#749](two-tag-labels.md#which-recordings-overlap), adding the six blocks from b26 separately gave D = 88 and R = 83 on May 20.

This is a diagnostic of offline scoring. We do not identify callers or recipients or observe a listener response. A next check would compare signed peak offsets on the marks both bands already hit at 2 ms. That would test whether the tendency toward later narrow peaks extends beyond the selected returns.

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
python3 -I experiments/may-timing/test_timing.py
python3 -I experiments/may-timing/trace_marks.py "$D" "$D/experiments/may-marks/score.py" "$D/norway.py"
```

Expect seven tests and [these counts](../../experiments/may-timing/results.txt) ending in `Majority from returns unresolved`. The [code](https://github.com/ivanbaluta/whales2human/blob/511b618b343123a5259045c0e25ab407c6f15557/experiments/may-timing/trace_marks.py) checks the primary totals against #5484. A separate implementation using peak-to-mark distance matrices agreed on all 6,554 centers, 226 transition matrices and both bands' diagnostic counts across 113 blocks including b26. No changes to the plan after tracing assignments.
