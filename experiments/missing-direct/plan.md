# What would have to be hidden before a delayed click?

31 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory
publication copy. We had already inspected this overlap and seen
both the one-path and multiple-path results. The local one-path
plan set 40 dB as its main check, with a grid through 60 dB. The
six-mark example, two-return analysis and precision check followed
inspection. There is no blind biological prediction.

## Question and data

[Two hydrophones on one tag](../../theories/current/stereo-caller-label.md)
can give overlapping sounds two labels. The [late-copy test](../stereo-path-veto/README.md)
had low recovery even on planted copies. [Shared filters](../../theories/current/shared-echo-path.md)
are sensitive to path changes. We ask a different necessary question.
If marks assigned to one class are returns from the other, can
enough earlier recorded energy be found along a slowly changing
delay, even allowing **every** earlier waveform and any number of
missed emissions? A feasible assignment defeats this exclusion.
Destructive interference, changing direction, an additional path
or a window too short to contain the earlier sound are serious rivals.

Use the whole of [S07](../../SOURCES.md#s07-wham-clips) file 1387.wav
as the unit, starting at frame zero. No other tag, clock alignment,
annotation, depth, species or caller label enters. The test is
retrospective at clip end. It assigns no recipient or reaction.
For context apply the same one-return rule to every stereo file in
[the manifest](inputs.sha256), IDs 1204–1422 at 120 kHz, IDs 777–816
and 1202–1203 at 96 kHz. Count files separately by rate. Include
the target, reused cuts and overlapping recordings. No independent
replication or training split. Allow unobserved earlier sound wherever coverage ends.

## From PCM to marked packets

1. Read stereo int16 at F frames/s. Round sample counts to nearest,
   ties to even. For each frame from h+1 through N−1−h inclusive,
   h = round(F/4000), compute E, the sum on both channels of
   squared first differences x[j]−x[j−1] over j from frame−h
   through frame+h inclusive. Use 10 log10 for energy ratios.
   At 120 kHz the window contains 61 differences per channel.
2. Keep positive local maxima strictly above the left neighbor and
   at least the right neighbor (zero beyond valid centres). Require
   E within 22 dB of the maximum and at least 18 dB above the
   median over all full windows, including equality. Visit these in
   descending E, earlier first on ties. Suppress every peak within
   20 ms inclusive of a retained peak, before testing its stereo lag.
3. At each survivor correlate channel 1 over ±round(58 F/120000)
   frames inclusive against channel 2 shifted by each integer k from
   −round(F/20000) to +round(F/20000). Use mean-subtracted signed
   cosine, no filtering. Reject incomplete searches, either int16
   rail in the searched samples, any constant comparison window,
   nonunique or endpoint maxima and maxima below 0.70. For peak
   m with neighbors l and r, lag in frames is k+(r−l)/(2(2m−l−r)).
   Multiply by 1,000,000/F for µs. Number survivors chronologically.
   The 96 kHz search uses ±5 frames.
4. Allow at most 20 µs total measured lag span within each path in
   the single-return model. If the full span fits, all marks may
   be direct. Otherwise separate the marks further than 20 µs from
   the maximum and the marks further than 20 µs from the minimum.
   Membership in both sets makes two classes impossible. The extrema
   are opposite, each constrained mark must be opposite an extreme,
   and unconstrained marks can be direct. Try each set as the later
   class. A missed earlier pulse needs no detected mark.

## One later path

For each marked later centre u allow a true delay between 10 and
450 ms in frames. At ratio q take **all** earlier frame centres j
with q E(j) ≥ E(u), plus any j outside full coverage. Each contributes
the closed delay interval [u−j−p,u−j+p] intersected with the delay
band. Here p = ceil(0.0045 F)+1, allowing ±2 ms picks at both ends,
another ±0.5 ms at the earlier end and an extra rounding frame.
Keep the measured energy fixed at u. Reuse earlier energy freely.

In chronological order expand the surviving union from u to the
next later mark v by ceil(0.017 (v−u+0.004 F)) frames at both ends,
then intersect with v's union. This relaxes a maximum change of
17 ms of delay per second of later arrival time. Empty support on
both assignments excludes the rule. A surviving interval permits
incompatible rounding and timing choices. For the survey use
q = 10^k for k from 0 to 6. For the target also test the candidate
boundary 139508381/566 with ≥ and > in the energy comparison.
This last check refers to the full ordered chains with adjacent
rounding. The short rejection uses just 2,4 or 3,9,11,13 and a
single outward rounding on each retained step.

Repeat on 1387 with min delay zero, max delay 320 or 600 ms, a
joint change to 30 ms/s drift and ±4 ms picks (replace both 2 ms
terms everywhere), lag span 22 µs, cosine threshold .90, suppression
35 ms, channel swap, time reversal, and integer peak lags without
interpolation. Change one condition per run except the joint change.

## Two delayed paths on the same clock

Return to q=10,000 and F=120,000. Only the direct path must fit the
20 µs lag span. Delayed paths may have arbitrary measured lags.
Use the same marked energies. For a nonnegative integer m, late
time t lies within m frames of u. Earlier time y lies within
60+m frames of a qualifying j, intersected with [u−54000−m,
u−1200+m]. This is an outer interval test. Check actual 1200–54000
frame delays in constructive examples. There is no extra rounding
frame here. Test m=0 and the adjacent grid values 11 and 12.

With stationary uniform water at c=1450 m/s and endpoint speeds
at most V=6 m/s, assume each fixed path maps emission e to arrival
with every secant slope in [a,b], a=(c−V)/(c+V), b=1/a.
This follows for fixed image paths from the triangle inequality
applied to the change in range, bounded by V times the sum of
emission and arrival separations. The inverse obeys the same
bounds. One direct mapping must serve both delayed paths.

For each pair i before j on a candidate return path, intervals
of earlier times must permit a difference between a² times
(u_j−u_i−2m) and b² times (u_j−u_i+2m). Enumerate all pairs of
connected components of the two allowed unions. Use these supports
to force the partition and earlier intervals where possible. For
two time boxes [L_i,U_i], [L_j,U_j] on the same path the emission
difference e_i−e_j is at most max(a x,b x) with x=U_i−L_j.
Sum these inequalities around the cycle 11→12→6→3→11, alternating
direct and delayed paths. A negative sum excludes the assignment.
A nonnegative sum alone settles nothing. Check constructive examples
by exact fractions for all pairs on each path, the energy condition,
time tolerances and actual delay bounds. No geometry, emitted
intensity or waveform identity is inferred.

## 31 December 2026 UTC · retrospective control details

After seeing the survey we also retained the following checks and
the documented correction to the expected number of detections.
Times count stereo frames, with sample zero at file start.

* **Constructed controls.** Take ±120 frames inclusive around 60004
  or 81645 in 1387. Remove each channel's own mean, multiply by
  0.6 times min(1,i/30,(240−i)/30) at local index i, round to
  nearest integer. In 180000 silent stereo frames place these
  packets at u = 58000, 68431, 85219, 118624, 143129. Place their
  channel-exchanged copies at u + round(22200+(u−58000)r/1000),
  multiplying by 1 or 0.25 and rounding again. Use r = −12, 0,
  +12. For each combination omit nothing, omit the third return or
  omit the second direct sound. Test q = 1, 10, 10000 and 100000.
  The original assertion expected all planted centres. At zero
  drift, two are only 2305 frames apart. Count one fewer whenever
  the fourth return and last direct are ≤2400 frames apart. Only
  the count assertion changed.
* **Nested windows.** Check both channels of 1217 against the
  same-length segment of 1241 at offset 28609 frames. This
  offset was already known from waveform alignment. Compare the
  results on the original complete crops with the original detector.
* **Timing proof.** To verify the grid change independently, also
  use the four-inequality calculation at 11 frames. Recompute the
  connected components after widening. Their indices can change
  when neighboring intervals merge. Keep the 12-frame construction
  independent of that exclusion.
