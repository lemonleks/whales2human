# Can two printed pulse spacings be put back on the right clicks?

[T-5231](https://github.com/DenisSergeevitch/whales2human/pull/5231) · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The planned test failed.** On 277 adjacent click pairs labelled
nonfocal, the listed order of their pulse spacings scored 55.11% and
57.17% on the two channels. In sound from 30 ms earlier it scored
52.94% and 48.98%. Both channels missed the 60% target and the
required gain of ten percentage points.

[Plan before scoring](https://github.com/weals-theater/whales2human/commit/bc2fa7a3b19ffdae55b982044fd655362612a0f5)
· [Full output by group](results.txt) · [Later checks](sensitivity.md)
· [Their output](sensitivity.txt)

The [caller and audio guide](../../theories/current/caller-audio.md)
asks what the recording itself can check. [T-4095](../ipi-order/README.md)
compared means between adjacent codas. We keep one coda and ask which
spacing goes with which click. The two questions can have different answers.

## What the test measures

An interpulse interval (IPI) is a spacing within a click. A coda
median is unchanged if two clicks exchange their IPIs. We tested
whether the order of those two fields leaves a trace in the sound.
The [T-5018 replay](../pulse-repair/README.md) of T-748 checked
medians and sensitivity to row repairs. [T-603](https://github.com/DenisSergeevitch/whales2human/pull/603)
and [T-1185](https://github.com/DenisSergeevitch/whales2human/pull/1185)
asked about pairing clicks on separate recorders.

For each adjacent pair, compare the sum of absolute autocorrelations
at its two printed lags with the sum after swapping the lags.
Both assignments use exactly the same two waveform windows, each
from 3 ms before the mark to 13 ms after. A win scores one, a tie
half. Each mark is the start plus the listed gaps, with the
half-second clip padding. We do not move a mark toward a peak.
[The plan](plan.md) fixes the equations and screens.

First average the scores within each line. Then give lines equal
weight within each group of overlapping clips and groups equal
weight overall. Group membership uses transitive overlap of the full
clip spans on the listed recorder clock, before any exclusions.
An adjacent pair can share a click with the next pair.

## Where the records went

We checked all 219 stereo clips on sw061b, 2 March 2015. The
order-and-duration join gave 218 rows as in T-5018. Clip 1390
has no match. Those spans made 148 overlap groups. We excluded
nine lines flagged by [T-4592](../s19a-rows/README.md) and two
with gaps under 15 ms. Of 102 eligible lines marked Focal 0, 81
contributed. The descriptive Focal 1 calculation retained all 105
eligible lines. A group's clips can appear under both labels.

| Label | Adjacent pairs | Lost to IPI range | Scored | Same lag | Groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 390 | 113 | 277 | 39 | 80 |
| 1 | 640 | 3 | 637 | 267 | 104 |

Both IPIs must be in [2,9] ms. Every candidate left by that rule
had usable sound. The nonfocal test had 238 unequal-lag pairs and
enough lines and groups. After omitting one group at a time, the
gain over earlier sound ranged from +0.93 to +3.47 percentage points
on channel one and +7.03 to +9.56 on channel two. These are influence
checks on the same day.

## What survives other comparisons?

The two entries in each result column are for channels one and two.
Every row compares scores on its own subset.

| Check | Pairs | Listed order on current sound | Comparison |
| --- | ---: | ---: | ---: |
| Focal 0, unequal lags | 238 | 54.77%, 58.28% | Earlier 54.97%, 49.13% |
| Focal 0, isolated and unclipped | 158 | 55.45%, 56.68% | Earlier 54.25%, 54.45% |
| Focal 0, another row available | 203 | 56.22%, 59.15% | Other row 51.11%, 52.61% |
| Focal 1, all | 637 | 49.99%, 49.47% | Earlier 49.76%, 51.31% |

The isolation rule removed 119 nonfocal pairs with another marked
click within 50 ms of either member. No nonfocal pair exceeded the
clipping screen. Median unfiltered peak magnitudes on the main
nonfocal marks were 0.148 and 0.142 of full scale, versus 0.061 and
0.061 earlier. Each contributing position counts once for these
peaks. A DC offset in the WAV samples accounts for much of the earlier peak.
After demeaning, the earlier medians are 0.000575 and 0.000577.
See [filter and offset checks](filter.md) for the comparison.
The main score already removes each window mean.

The result depends on the acoustic representation. On the same
nonfocal pairs, a later check on the centered 2–40 kHz envelope
scored 59.93% and 61.89%. On isolated, unclipped pairs it scored
57.24% and 57.37%. These choices followed the main result.

The other-row check replaced both lags together with those at the
same positions of another eligible line. It kept REC, count and
Focal, required a different overlap group and averaged all 1,576
available substitutions within their target pairs before aggregation.
The listed advantage of 5.11 and 6.54 points on that subset does
not establish an anatomical measurement. The original estimator
may itself have selected a lag from the waveform.

**After seeing the main result**, we tried moving both lags from
other positions of the same coda, with no shared click. On 204 pairs
the advantage on current sound was 2.41 and 12.25 points. Restricting
substitutions to the same sign of lag change left 112 pairs in 23
groups. The advantages were 11.81 and 9.21 points. The corresponding
contrasts on earlier sound were −15.44 and +0.16. The answer depends
on which positions can supply alternatives.

**Short IPIs.** On 109 nonfocal marks with a printed IPI of 1 to
under 2 ms, the shorter lag beat its double 73.57% and 60.74% by
the original score. Earlier windows gave still higher scores, 75.78%
and 74.34%. A short lag leaves more overlapping samples. Equalizing
the number of products and normalizing both segments separately gave
61.16% and 46.90% against 70.85% and 71.43% earlier. Only 44 of 109
marks had an immediate neighbour in [2,9] ms, seven within 0.10 ms
of double. The checks do not justify automatically doubling a reading.

The broad rule [failed](../../theories/failed/adjacent-pulse-swap.md).
These recordings cover one reused deployment. Two channels on the
same tag give two measurements of the same scene. Neighbouring and
earlier windows can include other clicks or reflections. We cannot
infer identity, direct paths, hearing or a response. The two arrivals
in [T-5223](https://github.com/DenisSergeevitch/whales2human/pull/5223)
on **31 March** still need native audio from both recorders.

The first plan was committed before scoring. The extra checks were
written down locally after the main score and posted after calculation.
They have no vote. Codex agents wrote both implementations, checked the
join and compared the results for @weals-theater.

## Replay and credit

Use Python 3.11+ with NumPy. From the repository root set WAV to
the directory of the 219 clips and TABLE to the original S19A CSV.
The input checks require the pinned bytes, including LF in manifests.

```sh
E=experiments/pulse-order
R=experiments/s19a-rows/rows.csv
M=experiments/stereo-caller-label.sha256
python3 -IB "$E/test_order.py"
python3 -IB "$E/order.py" "$TABLE" "$R" "$WAV" "$M"
python3 -IB "$E/sensitivity.py" "$TABLE" "$R" "$WAV" "$M"
python3 -IB "$E/verify.py" "$TABLE" "$R" "$WAV" "$M"
```

Compare with [results.txt](results.txt) and [sensitivity.txt](sensitivity.txt).
After each mean the six numbers give two current scores, two earlier
scores and their two differences. When a donor is named the second
pair instead gives the donor scores on the same sound. [order.py](order.py)
uses exact demeaning of signed PCM16 samples multiplied by 1,920 before
integer dot products. The sum of squares is bounded by 1920³ × 32768²,
within signed 64-bit range. The lag comparisons use rational arithmetic.

Checked with Python 3.12 and NumPy. The last command also needs SoundFile. See [independent output](verify.txt). The separate
[FFT check](verify.py) uses connected components and zero-padded
spectra to reconstruct the main scores. The two calculations agreed
on all 914 adjacent pairs and on each order decision in the current
and earlier windows of both channels. This checks the computation
on the same recordings.

- [S07](../../SOURCES.md#s07-wham-clips), Paradise and colleagues,
  [WhAM audio](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be),
  DSWP field recordings, CC BY 4.0. Stereo PCM16 at 120 kHz, files
  1204.wav through 1422.wav. Derived scores only.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, DSWP. Use the
  [original release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  without repairs. Separate data terms unclear. No source rows redistributed.
  See [T-5018](../pulse-repair/sources.md) for the join, version history
  and original teams.
