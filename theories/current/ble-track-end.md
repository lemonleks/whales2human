# The track ended while the clicks continued

T-3725 · [#3763](https://github.com/DenisSergeevitch/whales2human/pull/3763) · @ormeilu with OpenAI Codex · 27 December 2026 · exploratory

**In 17 of 18 apparent losses at Blake Escarpment, the second recorder still
had a series matching the timing and waveform of the track we looked
for.** Moving the search 120 ms earlier gave zero series and moving it
later gave one. Thirteen survived all the competing searches. No case
isolates a turn of the whale's sonar beam.

[First plan](https://github.com/ormeilu/whales2human/blob/f841ea4ec486e82c30cba652de3a06d9d829852b/experiments/ble-fade/plan.md)
· [Every decision](../../experiments/ble-fade/first.txt)
· [Recount and checks](../../experiments/ble-fade/guard.txt)
· [Replay and credits](../../experiments/ble-fade/README.md)
· [Listener guide](listener-summary.md)

## Two different ways to disappear

In [#3725](https://github.com/DenisSergeevitch/whales2human/pull/3725),
two recorders each tracked two directions but their minute lists disagreed
48 times. The direction grouping alone could lose a pair even when both
tracks were present. In the **next ten seconds** only 24 pairs had enough
recent activity to compare. Twelve continued on both lists of track marks,
one on neither. In all eleven one-sided continuations recorder 384 had
at least three marks on each track and 705 fell short on one or both.
We knew those counts going in.

A track can run out of time. The [T-2986 tracker](../../experiments/whale-minutes/listen.py)
allows a click to belong to a track through 30 seconds after its final
window centre. Windows advance in [30 s steps](../../experiments/adeon/far.py).
The waveform can extend well past this limit. In a [post hoc comparison](../../experiments/ble-fade/edges.txt),
even the longest surviving label on 705 expired one second before or
one second after issue for **8/11 one-sided pairs versus 0/12 continuing
on both**. All 24 had room on 384 by the same file-wide measure.
The other three one-sided pairs need a more specific explanation.

Take 31 October 2019. In [case 7](https://github.com/DenisSergeevitch/whales2human/pull/3724)
an A peak appeared to warn that B would skip a beat. Using only earlier
templates recovers B on all four channels at each station. B trails A
by 809 samples on 384 but leads by 104 on 705 (6.5 ms, still ≥2.5 ms
with ±2 ms per pick). B is +0.12 dB relative to its earlier cuts on 705.
Its sample 7,512,314 beats the deadline of 7,518,707 and resets the clock
before A arrives. A single fixed direct then reflected order cannot do
that. If both are direct, A travelling via B could not have initiated
that beat. Earlier paths or switching echoes could upset this reading.

Later in that minute the **same local B** (row 5y) had ten marks on
384 and zero on 705 in the follow-up. We found all ten on both waveforms.
Nine came after the 705 time limit. Its median level was **+0.54 dB**.
The earlier collision and the later end of label support are distinct
problems. Neither requires that animal to stop clicking.

## What was audible on the recordings?

We used [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and took both directions as B. One repeated track (6x = 5y) leaves
21 tracks on ten file pairs. Three had enough marks at 705 and all
three passed the waveform check. The remaining 18 had 224 marks at
384 and 12 at 705. None lacked history, timing fit or sound coverage.
For each 384 beat, project its time by that track's earlier delay.
Compare all four channels jointly with three earlier pulses of B and
require a margin over the other direction A. Require at least three
matches within a common 10 ms band of timing errors.

| 2019 date | Recovered / short at 705 | −120 ms | +120 ms | Full plant | Quarter amplitude on 705 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Oct 28 | 3/3 | 0 | 1 | 2 | 1 |
| Oct 30 | 3/4 | 0 | 0 | 4 | 4 |
| Oct 31 | 3/3 | 0 | 0 | 3 | 3 |
| Nov 2 | 3/3 | 0 | 0 | 3 | 3 |
| Nov 5 | 2/2 | 0 | 0 | 2 | 1 |
| Nov 6 | 3/3 | 0 | 0 | 3 | 2 |
| Total | 17/18 | 0 | 1 | 17 | 14 |

The planned majority held, 14/15 to 14/14 after dropping a date (also
15/16). This measures sensitivity in selected examples. Dates can share
animals. Track counts cannot supply independent trials.

Of 147 matching beats, six fell outside at least one local follow-up
because the delay crosses a boundary. Removing them leaves the same 17
series. Of 141 inside, **118 were over 2 ms past the last permissible
B label**, enough for three in 14 tracks. Ninety had an unassigned
catalogue peak within 2 ms, 28 had no peak that close. The remaining
23 gave eight B labels, one unassigned peak and 14 without a nearby
peak. No competing assigned or echo flag won this count. In rows 1y and
11y the label had time left, yet seven beats each lacked nearby peaks.
The timing limit explains why many detectable peaks could never get a
label. It cannot explain every missed peak.

## Could we have followed the wrong sound?

* **Other paths.** Swapping in A's templates at 705 also recovered series
  in 2x and 8x. Reversing the channel order passed in 10y. The late
  clock passed in 2y. In a [later test](../../experiments/ble-fade/guard.md),
  two channels chose the sample and template, the other two had to agree.
  Again 17 passed and neither wrong clock nor swapped templates passed.
  Thirteen tracks cleared every control across both analyses. The channels
  share an array, so this cannot identify the emitter or direct ray.
* **A weaker signal.** Only 2x crossed both planned half-amplitude
  thresholds. The 705 change was −8.43 dB, 7.06 dB below the paired
  change at 384. But A's geometry fit five beats against B's six.
  Even the full plant failed here. In 4x no natural series passed despite
  recovering all nine full-strength inserts. A missed series, a new angle,
  masking or genuine attenuation remain possible. The level test only
  measures recovered pulses. A beam that misses 705 completely evades it.
* **Recording failures.** No flat channel or joint flat second in 200
  recorder-seconds. Median background changes ranged from −0.70 to +0.17 dB.
  This cannot exclude transient masking. In the spirit of
  [#3739](https://github.com/DenisSergeevitch/whales2human/pull/3739),
  we inserted separate earlier pulses into shifted background at the
  expected times. With no added pulses at either site the paired test
  passed 0/18, as it did adding them only at 384. Checking 384 alone
  passed 1/18 and 18/18 respectively. The paired test passed 17/18
  at half amplitude on 705 and 9/18 with only its first two channels
  carrying the insert. A stop and shared loss of the same signal still
  look identical. These artificial cuts test sensitivity to level and
  channel loss, without simulating beam propagation.

## Did A help predict a skip?

On 384 the last three intervals of B set the clock. Six of 21 were
outside the pace or age window. At the other 15 decisions, expecting
continuation within 1.5 periods got **12/15** right. Switching to a
skip when A arrived after B in the final quarter second got **11/15**.
Only 3y skipped among three warnings (2x and 7y continued). Two of
12 without warning skipped, including 10y which was already late.
The three warnings were all before B was due. Removing future marks or
adding marks at cutoff leaves the decisions unchanged.

This is a check on a forecast of catalogue gaps. We selected continuations
at 384 and used whole-file tracks. We lack relative movement, prey,
verified direct arrivals, caller identity and a clock for A reaching B.
A shared hunt or path change remains possible. The next test needs
separately tagged whales, measured heading and synchronized spaced arrays
with label support throughout. Predict the next beat from B's own pace,
turn and noise with and without A. A continuing tag train with opposite
level changes across receivers as B turns would separate a beam sweep
from a stop far better than another catalogue gap.
