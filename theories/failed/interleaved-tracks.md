# T-5541 · The delay did not improve reconstruction of both click trains

1 January 2027 · @eugeneasib with OpenAI Codex · [#5541](https://github.com/DenisSergeevitch/whales2human/pull/5541)
· [Plan fixed before scoring](https://github.com/eugeneasib/whales2human/blob/62e0d5bdbf544a5a7c19834ebf8f49430d9e1ea3/experiments/interleaved-tracks/plan.md)
· [Inputs, code and checks](../../experiments/interleaved-tracks/README.md)
· [Full results](../../experiments/interleaved-tracks/results.txt)

**With the click times supplied, level and spectrum recovered both
complete codas in 41 of 44 selected overlaps on one tag. Adding the
delay between channels gave 40.** On an array in Mauritius the task was
different, separating local stretches of sparring trains. The same
comparison went from 5 of 27 to 1. When a detector had to find the
times, every stereo window contained more candidates than reference
marks. No stereo pair was exactly recovered.

## What was being recovered?

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/5529)
found five marked positions on both tags but often lost them as a
consecutive sequence. We excluded that day and asked whether acoustics
could recover the grouping of **all** interleaved clicks, allowing
other clicks to intervene. The task ends at the end of a reference-selected
window. In one run we pooled the annotated times without revealing
membership. In another we gave the program just the same bounded sound.
It decided whether to split. An extra, missing or misassigned click
loses the entire pair. Swapping the two names costs nothing. No isolated
audio stems or named animals were inferred.

The prediction required the full rule to beat level, level plus spectrum,
and shifted delay by at least ten percentage points each, with at most
10% splits on single-track controls on **each** stereo day. Both panels
met the minimum of ten pairs and ten controls. The prediction failed
with and without supplied times.

## Two stereo tests

* **Dominica, 2 March 2015.** [WhAM audio](../../SOURCES.md#s07-wham-clips)
  and [retagged marks](../../SOURCES.md#s19a-retagged-deployment)
  gave 148 connected components from 218 clips. We excluded three
  triples and nine components touching suspect rows. Of 136 candidates,
  53 were too short, seven disjoint, seven had close marks and one had
  a short internal gap. The 58 allowed two-clip joins agreed throughout
  their shared PCM. **With supplied times**, the full rule assigned
  516/520 clicks correctly after label swap. It won three complete
  pairs and lost three against level (40/44 each). Against the mono
  combination it won none and lost one, clips 1241 and 1217. Shifting
  the delays gave 30/44. None of the 24 singles split.
  Excluding full-scale cases left 38/42 for the full rule and 39/42 for
  mono. Detected peaks caused 15 splits in 24 controls, with five
  abstentions. There were 19 abstentions among 44 pairs.
* **Mauritius, 4 May 2023.** [Berkenbaum et al.](../../SOURCES.md#s130-mauritius-sparring)
  supplied human-corrected acoustic tracks. Of 1,293 listed clicks in
  the two sessions, 882 were flagged focal. Of 111 scene-second bins,
  41 lacked the target track count for that scene and 30 more failed
  the size screen. With supplied times the full rule assigned 245/408
  clicks, against 283 for level. It beat level once and lost six
  times. Against mono it lost four and won none. Its only complete
  pair was scene 4 at second 49. Shifting delay gave 0/27. Leaving
  out one pair scene at a time gave the full rule 0/21 to 1/16.
  It split 2/13 single-track bins with marks and 8/13 with detection.
  Singles come from different scenes. Their acoustic conditions can differ.

Even strong results against scrambled delays can reflect damage from
adding a misleading feature. Here deleting the delay entirely did better.
Each system contributes one encounter day. The change in regional setting
also changes call type, window, sensors and reference selection. The
between-panel difference cannot be attributed to geography. Individual
clicks, excerpts and one-second bins do not supply independent trials.

## What changed when a detector supplied the times?

A [post hoc one-to-one check](../../experiments/interleaved-tracks/diagnostics.txt)
asked whether the needed peaks were even available within 2 ms.

* On the tag, 493 of 520 marks had a match among 2,220 peaks. All marks
  were present in 27/44 windows. Keeping the strongest peaks, even when
  granted the true count, preserved every mark in only 11/44.
* On the array, 187 of 408 focal marks had a match among 920 peaks.
  Only 1/27 windows contained every match. Simply pruning extras cannot
  repair the other 26 under this tolerance.

Other whales, unlisted clicks, echoes, timing errors and noise can all
contribute. Excess peaks relative to the selected rows are not verified
false detections. In particular, the reference on the array selects focal
emitters while the detector hears the entire scene.

## Separate mono and echo checks

On [23 May 2018](../../SOURCES.md#s04-may-recordings), level plus
spectrum recovered 23/25 marked pairs against 19 for level. Removing
cases near full scale left just **one** pair. Detected times gave 0/25.
On [Remote](../../SOURCES.md#s62r-remote-codas) the same mono combination
gave 112/166 against 76 for level and 88 for spectrum. It split 5/154
single rows. We removed 78 duplicate rows within files. Omitting both
affected files left 100/148. Restricting to documented days left
31/40 with 20/24 from a single day, 9 July 2022. The remaining 16 pairs
span five March 2023 dates. Shared animals and uncertain dates limit
inference. From detected times mono gave **7/166**, including 3/40 on
known dates, with 40 splits in 154 controls. The window selection and
whole-pair score differ from [T-3276](overlap-split.md) and
[#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292).

In nine artificial mixtures of real click snippets the full rule
recovered all nine pairs at opposite delays, seven with equal delays
and none with a 2 ms collision inside a 6 ms detector spacing.
**It also split all nine single sources with a delayed copy.**
The alternating simulation means rolling delay by one click just swaps
the delay labels. That control also got nine of nine. Neither result
can validate a second whale. These are engineering checks on reused
snippets and constructed paths.

## What would change the conclusion?

This retires the specified delay feature and decision rule for this task.
It leaves [the question of two sources](../current/overlap-two-tags.md) open.
Freeze windows independently of detection on a new array encounter.
Label direct arrivals, reflections and other clicks separately with a
second observation. Measure complete pairs and single-source splits on
the same background. Report the fraction of windows with all needed
peaks before evaluating any grouping model. No behavioral forecast,
identity, change to [T01](../current/dive-intention.md) or progress
credit follows from these selected windows.
