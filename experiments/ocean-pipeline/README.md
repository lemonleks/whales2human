# The loud click changed the noise estimate and hid 1,028 returns

1 January 2027 · [T-5579](https://github.com/DenisSergeevitch/whales2human/pull/5579)
· @eugeneasib with OpenAI Codex · [Frozen plan](https://github.com/eugeneasib/whales2human/blob/3fc4dbf792945d3a55788439ec4d6625fcff6ed2/experiments/ocean-pipeline/plan.md)
· [Local plan](plan.md) · [Check results](check.txt)

**A detector can create a pause after a loud click even when the
entire future signal is identical.** Among 1,920 synthetic check pairs
the detector using recent mean power found 1,387 returns after a soft
cue and 359 after a loud cue. A median over short blocks reduced the
difference to one return. A separate stress showed that its protection
can fail when the same cue energy occupies several blocks.

This is a counterexample about extracting events. It gives no estimate
of how often sperm whales pause, hear another whale or change their
behavior. No animal recordings entered this experiment.

## Following a return from samples to decisions

Each synthetic group shares a noise scale, loud cue level and echo
delay across 24 trials. The 24 [development groups](dev.txt) and
80 [check groups](check.txt) have disjoint seeds. All scenes include
a prior pulse from B and a known cue from A. Two sensors receive these
pulses in opposite orders. We search for B between 8 and 56 ms after
A. Each positive peak can supply exactly one delayed partner. We
retain one first return per window. Both members of every pair enter
the score even when only one arm fires.

The null pairs share all noise, B history and future samples. Only
the earlier A amplitude differs. Of the 1,920 check pairs, 1,532
contain a true B return in both arms. The rest contain none. All 1,532
true returns supply a directional peak in both arms. The detector
compares that peak with five times the estimated background amplitude.
For mean power, the loud cue still raises this threshold tens of
milliseconds later. The [trace](history.md) shows exactly which
inequality changes for a single trial.

This extends the [one-sided readings in T-4955](../../theories/current/rhythm-read.md).
Keeping every pair and allowing no repeated peak is insufficient here.
The error occurs in the adaptive threshold, before any reading of
sequence order. In contrast with [T-1102](../../theories/current/coda-1102.md)
and [T-4332](../../theories/current/serial-credit.md), one can isolate
the discrepancy without changing the paired background or supplying
incorrect source labels. The [shared rhythm guide](../../theories/current/shared-rhythm.md)
still requires independently assigned sources in real encounters.

## What held in the primary check?

The contrast is the soft detection rate minus the loud detection
rate. A positive value means more apparent pauses after the loud cue.
Intervals resample whole groups, including the unmatched arms.

* Mean power produced 359 detections in both arms, 1,028 only in
  soft, zero only in loud and 533 in neither. The contrast was
  **53.54 percentage points** (95% interval 50.47–56.51). All 80
  groups contributed positive differences, from 4 to 21 trials.
  Group 722002 had the largest influence. Deleting any one group
  left 53.11–54.01 points. At noise scales 1 and 2, the excess was
  525/912 and 503/1,008 respectively.
* Crediting only exact onsets gave the same contrast. Removing all
  echoes still left 989/1,920 discordant pairs. The fixed threshold
  yielded 1,288 hits per arm. Moving B and the search gate beyond the
  memory of A gave 1,398 mean-power hits per arm. No reader reported
  a B return in either empty or reversed control arm. **The planned
  artifact conditions passed.**
* With a median over 16 block powers, the null contrast was just
  1/1,920 (0.052 points). The sole discrepancy is in group 722061,
  trial 8. In the positive control we planted 1,532 soft and 948
  loud returns, a real difference of 30.42 points. The median rule
  reported 28.33 points (26.25–30.31) with exact recall of 1,422/1,532
  and 878/948. Mean power reported 60.63 points. **The planned
  single-cue repair conditions passed.** Positive-control performance
  prevents an always-silent detector from passing.

Both primary decisions concern these synthetic input ranges. The
absolute threshold has perfect balance under the null by construction,
yet it misses 244 real returns in each arm. The instrument has bounded
noise, fixed delays, known cue times and one simple echo. No assigned
arrival models what a listener receives.

## Where the protection breaks

After [development](development.md) we added an exploratory comparison.
[One or nine pulses](spread-check.txt) carry the same total isolated cue
energy, without echoes. At nine pulses, median power produced 813 extra
apparent pauses in the loud arm, versus zero at one pulse. The increase
was 42.34 points (39.84–44.79). At nine pulses the differences were
2/652 when fewer than half the remembered blocks held A, 149/331 at
half and 662/937 above half. With 16 pulses the discrepancy fell to
556, as some earlier pulses left the retained history. These fast
pulses test the estimator. Their rate is artificial.

A [post hoc check](history.md) froze the median before the cue train.
[It equalized the arms](anchor.txt) and found 1,424 of 1,532 planted
returns under stationary noise. When the subsequent noise tripled,
it raised 1,739 false alarms in 1,920 empty windows per arm. This
protection failed the alarm and recall requirements. Equal rates
alone are inadequate evidence of a good detector.

The next test should replay known additions on independent continuous
backgrounds with verified arrival paths. Keep paired noise unchanged,
measure the response at equal false-alarm cost, and check concentrated
and distributed interference before interpreting pauses in field data.

## Reproduce

From this directory with CPython 3.12.16 and NumPy 2.3.5, run
`bash replay.sh`. No downloads, recording access or materialized
waveform files are needed. Expect seven passing analytic tests and
eight empty output comparisons. The [driver](replay.sh) stops on a
difference. [Development](dev.txt) and [check](check.txt) list truth,
both discordances, uncertainty, onset errors, group differences and
every decision gate. A negative position is an undetected window.

Codex implemented [scene generation](scenes.py), [rendering](render.py),
[directional pairing](peaks.py), [readers](detector.py) and the
[paired analysis](study.py). A [second implementation](reference.py)
forms impulses then differences full signals, scans blocks backwards
and uses a separate threshold calculation. [Verification](verify.py)
compared every sample and all 89,856 first-return decisions, including
absence. Group multiplicity resampling independently reproduced all
intervals. See [the audit](verify.txt). The [spread replay](verify_spread.py)
counts block occupancy by explicit intersections and [agrees](verify-spread.txt)
on both splits. These calculations reuse the same random draws.

All generated inputs and code are original to this study under the
project MIT license. No external dataset, previous simulation output
or reserved field encounter was used.
