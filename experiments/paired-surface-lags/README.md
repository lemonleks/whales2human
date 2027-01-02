# Replay the two-route test on 1378

[T-5418](../../theories/current/paired-surface-lags.md) ·
[plan](plan.md) · [geometry and interval proof](proof.md) ·
[SHA-256](inputs.sha256) · [expected output](expected.txt)

This is a retrospective check on one recording. The same eight energy
peaks and the direction of their lag contrast were known from
[T-5353](../tag-clock/plan.md). The models, margins and search for
unsupported arrivals were explored before the public plan. There is no
holdout. The contrast is available after the clip, with no listener
response or prospective behavioral target.

## Original inputs and credit

Keep the files outside the repository. Each script checks the hashes of
its inputs before loading them. The two optional files concern the same
Dominica deployment and supply no extra encounter.

* [S07](../../SOURCES.md#s07-wham-clips). Dominica Sperm Whale Project
  via [Paradise et al., WhAM](https://arxiv.org/abs/2512.02206),
  [1378.wav](https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/1378.wav),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use the
  original 216695 frames. The peak and lag summaries derive from the
  original stereo samples.
* [S06](../../SOURCES.md#s06-depth-and-posture). Jacobs, Gero, Malinka,
  Tønnesen, Beedholm, DeRuiter and Madsen
  [2024](https://doi.org/10.1242/jeb.246442), [data v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. Extract the original sw15_061bprh10.mat from the deployment
  data. Use pressure-derived depth, acceleration and magnetic field
  to construct one interpolated example.
* [S19A](../../SOURCES.md#s19a-retagged-deployment). Assayag, Gero,
  Paradise and Diamant [2026](https://doi.org/10.1080/09524622.2026.2684665),
  [pinned retagged table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Supply locally as s19a.csv if permitted. No separate table redistribution
  permission assumed. Only the time origin on line 167 including the
  header is used, conditional on the recording match and a half-second
  lead. Neither assignment labels nor table rows are distributed.

## Commands from repository root

Use a normal Python build with assertions enabled. Tested on Python 3.12.16.
Replace /data with the directory holding the inputs.

```sh
python3 -IB experiments/paired-surface-lags/check.py /data/1378.wav
python3 -IB experiments/paired-surface-lags/examples.py /data/1378.wav /data/sw15_061bprh10.mat /data/s19a.csv
```

1. [check.py](check.py) uses the standard library and audio only. It
   computes the two stereo lags, then uses exact fractions after rounding
   the measured intervals outward. Expect 24 time exclusions and four
   lag exclusions under the stated assumptions. With ±2.5 µs only three
   survive as exclusions. The rows below that report frame offsets to
   the unselected path before and after intersection with all centers
   above the integer threshold. Both final sets are empty. The ratio
   3234/31 is a lower bound selected after inspection. No optimality claim.
2. [examples.py](examples.py) adds NumPy 2.3.5 and SciPy 1.18.1.
   The 10 Hz proxy gives 253.396–259.672 m and a small change of the
   second tag axis. Its treatment of the clip origin and tag axis is
   conditional. Pressure alone gives no horizontal speed. The stationary
   source fits the lag intervals to 1.047848 µs. Its predicted return
   for frame 206869 falls beyond the clip at about 1.933 s. For all
   five radii, 0/7 remaining predictions pass either screen. Each of
   the eight actual picks passes its own local screen, which is only a
   sanity check. Shifted controls give at most one hit per seven. These
   overlapping searches provide no independent trials or detection rate.
   The last lines reproduce the variable-spacing example.

Last digits of floating-point results can vary. A failed assertion, a
nonempty final set or loss of a strict inequality calls for rechecking
the corresponding result. The receiver depth, geometry, motion, path
model and lag accuracy are assumptions even when the example succeeds.

The first command also prints [post-review sensitivity checks](proof.md#checks-prompted-by-review-31-december-2026-utc).
The column "empty" requires both energy intersections empty after the
assignment tests. An inconclusive result can follow from a failed assignment
test or a surviving interval. One in-memory perturbation changes the
exact-ratio result but leaves the round 20 dB result intact.
