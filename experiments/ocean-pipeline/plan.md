# Can detector memory manufacture a pause after a loud click?

1 January 2027 · @eugeneasib with OpenAI Codex · synthetic methods study
· [Shared rhythm](../../theories/current/shared-rhythm.md) · [Chance guide](../../theories/current/chance-summary.md)

**Prediction.** After a louder A click, a detector using recent mean
power will report fewer B returns even when B's entire future waveform
is unchanged. An unusually loud click can raise the detector's estimate
of background noise. Taking the median power over short blocks should
reduce this error while preserving a real planted difference.

The closest result, [T-4955](../../theories/current/rhythm-read.md),
found one-sided readings after a shared screen. We share no recordings,
scores or simulated groups. Keeping both views and allowing each peak
only one position, a difference on **identical future samples** that
vanishes when the earlier A leaves memory would distinguish this
failure from reuse of a peak. [T-1102](../../theories/current/coda-1102.md)
compared bursty backgrounds and phase controls. [T-2586](../../theories/current/masked-middle-peak.md)
attenuated the target itself. [T-4332](../../theories/current/serial-credit.md)
introduced correlated caller errors. [T-4574](../../theories/current/reply-background.md)
changed activity balance. Here the cue alone changes on paired null
trials, no caller labels are flipped, and the detector sees raw
synthetic samples. No outcomes of this new generator have been viewed.

## One paired scene

All constants below are design choices for a counterexample, without
fitting or calibrating to field recordings. No launch, reserved or
shared dates. This can resolve a failure of a measurement procedure.
It cannot advance a listener or translation check. The relative level,
lag, echo and noise laws need independent measurements before field use.

* One independent group has 24 trials. Use 24 development groups
  with seeds 721000 through 721023 and 80 check groups with seeds
  722000 through 722079. No selection, exclusions, training or tuning.
  Keep all views, sensors and trials of a group together. Development
  checks implementation and separability only. Keep the same gates
  even if development fails. Record corrections before opening check.
* For each group start NumPy 2.3.5 Generator(PCG64(seed)). All calls
  are integers, upper endpoint excluded, default int64 and row-major.
  Draw scalar scale in [1,3), loud amplitude index in [16,21) then
  echo delay in [48,97). Draw three vectors of length 24 in order,
  assignment in [0,100), return lag in [384,768), return amplitude
  index in [2,6). Draw common noise [−1,2), shape (24,4096), then
  private noise [−2,3), shape (24,2,4096). Add common noise to
  scale times private noise. Reuse these exact draws in all views.
* Samples are simultaneous at 16 kHz, indices 0 through 4095.
  Add integer pulses (+amplitude, −amplitude) beginning at the listed
  sample on the first sensor reached and four samples later on the
  other sensor. A reaches channel 0 first and B reaches channel 1
  first. Add one same-polarity copy per pulse at the drawn echo delay
  and one quarter amplitude on both channels. Sum without clipping.
  Include a prior B at 704 with amplitude 24, then A at 2048 with
  amplitude 24 (soft) or eight times the loud index (loud). There is
  no overlap of an A pulse or echo with the search region.
* The cue is the assigned level at sample 2048, treated as known.
  By 2176 all cue paths have passed. Predict a B return in the next
  768 samples [2176,2944). B starts at 2048 plus the return lag,
  amplitude eight times the return index. Its history and the entire
  background are paired. No earlier B pulse is in progress. The
  lag is defined at the array. There is no model of reception by B.
* In the **null** plant B on assignment below 80 in both arms. In
  the **positive control** keep soft as before but plant in loud
  only below 50. For an **empty** control omit the return in both.
  For **late** use the null with B and the search region both moved
  forward 1024 samples, keeping A fixed. For **direct** use the null
  with all echoes removed. Evaluate all five cases on both arms.
  As a direction control, reverse just the future B lag between the
  sensors in the null by making channel 0 lead, at unchanged onset.

## Read the signal

For each candidate time t in the half-open search region, compute the
power in each of the 16 complete 64-sample blocks immediately before
the block containing t (blocks start at 0,64,…). Power averages
squares across 128 samples including both channels. Use the mean of
the 16 powers, or their median (mean of middle two), as background P.
A fixed control takes P = 9. These three detectors see the same signal.

Take a positive local peak at channel 1 time t and channel 0 time t+4.
For each peak require strict increase from its predecessor, value at
least its successor, and squared value strictly above 25P. Require the
channel 0 peak to exceed channel 0 at t−4, the opposite delay.
No cue or truth mask enters detection. Report a return if any pair
passes, retaining only the earliest. The exact lag makes pairing
one-to-one. The same channel sample cannot fill two positions.
Record missing, shifted and spurious detections against planted
onsets separately. For the detection audit count exact onset, echo
at the drawn delay if present, or any other time. Direction controls
have zero true B returns. Compute the missed-return contrast again
with only exact onsets credited, to remove echoes and off-time hits.

## Decision fixed before scoring

A miss here means **no detection** in a complete window, including
intentionally empty windows. Compute D = soft detected fraction minus
loud detected fraction, equivalently excess apparent pauses after
loud. Report all four paired decision counts. Truth uses the same
score on planted presence. Report fractions and uncertainty over
whole groups. No selection on detected history. The primary metric
does not estimate the probability of a real whale remaining silent.

1. For the **artifact**, require zero null truth contrast, identical
   paired samples from 2176 onward and at least .15 null D for mean
   power with lower 95% limit above zero. Require exact-onset D and
   the direct-only mean-power D each at least .10. Require zero D
   for fixed power in the null and for mean power in the late case.
   Require at most .01 false detection fraction in each empty and
   reversed arm with each detector. Failure on any condition rejects
   this mechanism at the chosen scale.
2. For the **repair**, require absolute median-power null D ≤ .03,
   positive control D within .05 of the realized truth difference
   with a positive lower 95% limit, and at least .90 exact recall
   in each positive arm among actual returns. Require the same
   empty and reversed bounds. Undefined recall blocks a pass.
   A repair can fail independently of the artifact.
3. On each split give group counts, leave-one-group-out extremes
   and paired percentile limits using 4,000 draws of as many groups
   as observed with replacement. Reset PCG64(721999) for each split
   and reuse one integers array of shape (4000, groups) for all
   contrasts. Use linear 2.5 and 97.5 percentiles. Decisions use check
   alone. Report the group of largest absolute influence and any
   dependence on scale. The .15 artifact is half the intended .30
   positive effect. The .03 residual tolerance is a tenth. These
   are practical stress levels, with no biological interpretation.

Reconstruct the readout from a second waveform implementation and
direct block sums. Verify both exposures, signs, ties, unique
positions, empty controls and exact cutoffs. Keep raw arrays outside
Git. Summaries and a small set of counterexamples are sufficient.

## Reproduction

From this directory with CPython 3.12.16 and NumPy 2.3.5, run in order.
The test cases include one pair with different decisions and one that
must agree. The check run consumes all check groups once. Repeating it
checks reproducibility on the same scenes.

```sh
python -IB tests.py
python -IB study.py dev
python -IB study.py check
python -IB verify.py
```
