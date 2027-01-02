# Can one pressure repair reverse both published signs?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Correction and exploratory diagnosis on familiar data, base
`e249c84692135fadfa010ed3f85f10c8bd70bf1f`. Credit @sergey-nechaev
for the [faults](../pressure-faults/faults.csv), the
[T-2032 audit](../fault-audit/README.md) and
[report on T-732](https://github.com/DenisSergeevitch/whales2human/pull/732#issuecomment-7987003189).
Both published failures stand. Both original pages need the
direction of a number qualified.

**Already known and rerun before this note.** With pressure repaired,
the development gain in [T-732](../../theories/failed/depthreach.md)
changes from −0.51% to +0.44%. The later gain of H1 in
[T-760](../../theories/failed/hydrotime.md) changes from −.00322
to +.00805 nats. T-2032's automatic repair and `tools/s06.py`
in faults mode agree. We have seen original date results, known
fault intervals and the separate posture warnings. We also tried
the default repairs and all repairs including posture. With all,
the gains above are +.46% and +.00740 nats. With posture alone the
second program stopped on its convergence check. No individual
fault or exclusion score below has been run.

## Keep the old measurements

Replay the original programs without changing their selections or
settings. [T-732 plan](../depthreach-plan.md), [code](../depthreach.py)
SHA-256 `a247c183fa16778461dfc5a94245925518c644d35666b0de60f8040d5c5da44b`.
[T-760 plan](../hydrotime-plan.md), [code](../hydrotime.py)
`b9aba8bd64d5a3f7cad245108e1b436a4bbca870c40ba89c19f22bf8af6f957b`.
Check the versions pinned there. [S19A](../../SOURCES.md#s19a-retagged-deployment)
aab40e2, Assayag et al. and DSWP. [S06](../../SOURCES.md#s06-depth-and-posture)
v2, Jacobs et al. Same recordings. No reclassification of callers
or new prediction. Use only original main cases.

* Development tags 114b, 119b, 078a, 085a and 090b, testing each on
  the other four. Train on all five to score 091a, 097a, 100b, 133a
  and 134a. One tag per date. Mean losses within date then equally
  across dates. Keep nominal clocks, old windows and old release cuts
  to isolate the pressure correction.
* At the third annotated nonwearer click T-732 uses a pulse spread
  ≥.10 ms to predict the first ≥1 m miss in the next eight seconds.
  Gain = 100 × (1 − mean squared error with cue / without). It needed
  ≥2% in both sets and positive slopes throughout, among other checks.
* In T-760's return comparisons H1 adds braking over two consecutive
  two-second windows ending before the candidate start. Gain = loss
  omitting braking minus full loss in nats, with a refit. It needed
  ≥.01 in both sets and positive slopes throughout. Use these same
  loss definitions also for the other three terms in the full replay.
  Neither timing comparison can establish reception or silence.

## Identify the source of each reversal

For each of the 13 intervals on these clocks in T-1927's
[table](../pressure-faults/faults.csv), SHA-256
`2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2`,
convert each endpoint in seconds to its nearest zero-based sample
(round ties to even). Extend both sides by round(fs) samples.
Replace this inclusive set by linear interpolation between adjacent
good samples, constant extension at a file edge. Use the original
rate, 10 Hz except 134a at 12.5 Hz. Change pressure alone. Clip at
file limits, verify the repaired full panel against T-2032.

1. Score raw, full repair and each interval alone. If the main
   predictors, targets and selections are identical there is no
   need to refit. Count changed T-732 histories and targets and
   T-760 candidate vectors (the first 13 entries) and affected
   return comparisons. Verify identity of selected lines. Repeat
   with each active interval left out of the full repair. A single
   interval accounts for both if it alone produces both sign
   reversals and leaving it out removes both. Otherwise report the
   separate contributions. Inspect 119b in particular given its
   poor raw H1 gain. No biological decision depends on this test.
2. Repeat full repair **without the extra samples** on either side.
   If an effect requires the added margin, avoid attributing it
   solely to the recorded bad values.
3. To avoid reading interpolated values, exclude each T-732 case
   whose entire pressure window intersects a padded interval
   (any sample in the 13 s before through 8 s after the decision,
   left closed and right open). Exclude a whole T-760 race if any
   candidate uses a padded pressure sample at t, t−2 or t−4 seconds
   (last sample strictly before each boundary). Keep the surviving
   races and alternatives fixed, refit all training folds, and
   report lost support. Compare raw and repaired on this restriction.
   Check the main losses with separate ridge and conditional fits.
   All diagnostics are retrospective. Smoothing across a fault can
   use later observations. These are sensitivity checks, with no
   inference of missing behavior.
