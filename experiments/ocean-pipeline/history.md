# Where did one thousand returns disappear?

1 January 2027 · [T-5579](https://github.com/DenisSergeevitch/whales2human/pull/5579)
· @eugeneasib with OpenAI Codex · post hoc mechanism audit

The [primary check](check.txt) and [spread comparison](spread-check.txt)
were already scored. This page isolates the cause of the discrepancies
and specifies a further diagnostic on the same scenes. The original
decisions are unchanged.

## Before the threshold

[Tracing all primary null returns](trace.py) shows that the two arms
are identical even in the four-sample left and five-sample right
margins used by the directional test. At a proposed sample t the only
partner is t+4. The inverse t−4 is unique too. The minimum positive
peak height and every candidate position agree across arms. No
candidate is counted twice and no trial is dropped when one arm
is undetected.

All 1,532 planted returns passed this directional test in both arms.
Mean power left 359 above both thresholds, 145 below both and 1,028
above only the soft threshold. The [examples](trace.txt) give the
first occurrence of each observed outcome in seed and zero-based
trial order. The strict comparison is 2048 × height² > 25 × recorded
power, where the recorded column stores 2048 times the power.

* Group 722000 trial 0, return at 2770. Both arms have height 30.
  The left side is 1,843,200. The soft cutoff is 502,400 and the loud
  cutoff is 2,384,000. Only the earlier energy changes the decision.
* Group 722061 trial 8, return at 2774. This is the **only** primary
  null median discrepancy. Height 15 gives 460,800 against soft
  457,600 and loud 470,400. The sixteen blocks begin at sample 1728.
  The block containing the direct A pulse stays above the middle
  ranks. Its echo block moves from a sum of squares of 1,116 to
  7,100. The two middle block sums move from 1,116 and 1,172 to
  1,172 and 1,180. This is how a single echo can change the median.
* Group 722000 trial 9 has height 15. The fixed rule misses in
  both arms because its cutoff is exactly 460,800. Equal detection
  rates can hide real misses.

## Can an earlier threshold avoid the repeated-pulse failure?

Freeze a background estimate before any A pulse in the tested schedules.
Use the median of the sixteen powers in [0,1024), including the older B
pulse. Keep the primary directional pairing and strict cutoff throughout
the return region. For the one- and nine-pulse direct schedules of the
[spread test](development.md), this rule must produce the same reading
in both arms by construction. The question is whether it can do so
while detecting real returns and rejecting empty windows.

On all 80 check groups reuse the direct null, then set the scheduled
return to absent in every trial for a separate empty control. Run
unchanged noise and a stress where only background samples from 2176
onward are multiplied by three. Keep every other sample, pulse and
assignment fixed. Compare frozen history with the ordinary rolling
median. Report both arms' exact recall, any alarm in empty windows,
and apparent pause contrast. Count alarms over all 1,920 empty trials
per arm. The earlier threshold fails as a general protection if any
case has recall below .90 or empty alarms above .01, or if it gives
any paired discrepancy. This uses the same recall and alarm benchmarks
as the original repair. The noise step is an imposed stress and the
scope is exploratory. No additional confirmation set remains.
