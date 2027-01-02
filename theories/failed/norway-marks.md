# The wider band recovered 35 fewer human marks on a Norway clip

T-5483 · [#5483](https://github.com/DenisSergeevitch/whales2human/pull/5483) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/cea9db4d4e83fe223728b61a23584c6fc46ba87f/experiments/norway-marks/plan.md) · [All counts](../../experiments/norway-marks/results.txt) · [Shared rhythm guide](../current/shared-rhythm.md)

**The prediction failed.** With 261 picks per band, 3-20 kHz recovered 158 of 506 human sperm whale marks (31.23%). The 6-12 kHz band recovered 193 (38.14%). The paired difference was -6.92 percentage points on one recording.

## Why this recording?

[HydroMoth #5478](https://github.com/ivanbaluta/whales2human/blob/7a658861ff57b79c045bdf0d419dd8d3e7ed5bc9/theories/failed/hydro-width.md) measured agreement between recorders. Even a shared disturbance can produce that. Here we keep the two bands, the 29 picks per 29 seconds and [200 ms spacing](https://github.com/ivanbaluta/whales2human/blob/90289603a316c9623f2a78eb41109da3b4efa9e4/theories/failed/hydro-spacing.md) but ask how often the peaks hit a human mark on a different recording.

Mine and colleagues reviewed the spectrogram of channel B throughout a 270.90629 s clip from 19 December 2023. Their first task included sperm whale clicks and excluded orca clicks. Their second included orca clicks in two short sections. Regular spacing and loudness helped identify sperm whale clicks. The marks may favor clear regular trains.

This clip overlaps WhaleSonic exactly as described in [#87](../current/close-lead.md), which used early marks to inform a different screen. [#834](../../experiments/path-profile-audit.md) also used it. Neither the second task nor the other hydrophones give another encounter. Use the 100 kHz WAV header and times relative to its start. The guide's 102.4 kHz and the time in the filename would give different alignments.

We needed a continuous reviewed channel. [The existing request for Dominica](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8037358473) describes another candidate behind a subscription. We did not use it. The Norway clip supports counting marked events recovered. We could not verify negatives for all unmarked intervals.

## What counted as a match?

We resampled channel B to 48 kHz once. In each of nine consecutive 29 s blocks starting at 5 s we selected the 29 strongest local energy peaks in each band independently, with circular spacing of at least 200 ms within the block. This uses the complete block and filter context. No mark guided selection. We excluded 21 of 527 marks in the tails. None crossed internal block boundaries.

We matched each peak to at most one box and each box to at most one peak within each band. A hit at 2 ms can fall anywhere from 2 ms before onset to 2 ms after offset. Both bands hitting a box need not hit the same sample. At the main tolerance 103 wide and 68 narrow picks were unmatched.

| Timing | Both | Wide only | Narrow only | Neither | Wide hits | Narrow hits | Wide minus narrow (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 ms | 139 | 19 | 54 | 294 | 158 | 193 | -6.92 |
| Inside box | 128 | 17 | 49 | 312 | 145 | 177 | -6.32 |
| 5 ms | 142 | 19 | 53 | 292 | 161 | 195 | -6.72 |
| Next block at 2 ms | 2 | 1 | 2 | 501 | 3 | 4 | -0.20 |

The control used the next block's picks at the same relative times, wrapping the last block to the first. Both bands beat that control. With 261 picks, even perfect placement could cover at most 261 of 506 boxes before accounting for spacing. These fractions measure recovery at this budget.

## What went the other way?

The wider band won one block, tied two and lost six. In the block starting at 208 s, it found 29 of 80 marks against 28. At 92 s, it found 17 of 50 against 28. Dropping any one block left a difference between -8.45 and -5.26 percentage points. That range describes sensitivity within a clip. It cannot measure variation between encounters.

In the second annotation task the same picks recovered 5/14 marks in each band at 2 ms. Only two of those marks were common to both. All 14 came from the first block. This view gives no additional vote.

The recording, instruments and target all differ from the HydroMoth comparison. We cannot attribute the reversal specifically to changing the target. These data establish neither false alarm rates nor a general band preference. There are no identified speakers, recipients, prior behavior or listener outcomes. A useful next check would use the same selection rules on separately dated recordings with human click times and explicit coverage.

## Replay

Use [Mine et al., Zenodo 24194869, v6.0](https://doi.org/10.5281/zenodo.24194869), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the [S87M annotations](../../SOURCES.md#s87m-norway-annotations) and [S09 WhaleSonic recording by Rychen et al.](../../SOURCES.md#s09-whalesonic). The authors' guide explains the two annotation tasks. The [scorer](https://github.com/ivanbaluta/whales2human/blob/6028adde3b05e940782db7704c5c49204e5ba554/experiments/norway-marks/score.py) checks all three original files against [#87's pins](../../experiments/close-lead.sha256). Only derived counts are included here. Use an empty folder `D` outside git, Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. From the repository root run

```sh
url=https://zenodo.org/api/records/24194869/files
for f in 2023-12-19--22-10-13--fully_annotated_clip.wav annotated_no_orca_clicks.csv annotated_with_orca_clicks.csv
do
  curl -fLsS --retry 3 "$url/$f/content" -o "$D/$f" || exit 1
done
python3 -I experiments/norway-marks/test_marks.py
python3 -I experiments/norway-marks/score.py "$D"
```

Expect seven tests and [these counts](../../experiments/norway-marks/results.txt) ending in `Wider band advantage failed`. SciPy may warn about the non-audio `FLLR` chunk. Reading all 27,090,629 four-channel frames directly from the data chunk at byte 4096 gave identical samples.

An independent recount used the same SciPy filters with a separate energy calculation, masking and label matcher. All 522 centers and 72 block comparisons agreed. Maximum bipartite matching also gave the same hit counts. The two implementations share the WAV and annotations. No rule changed after scoring.
