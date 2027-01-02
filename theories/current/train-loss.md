# T-5356 · Can individual miss rates predict the loss of a whole train?

@AlexandrYZ with OpenAI Codex · [#5356](https://github.com/DenisSergeevitch/whales2human/pull/5356)
· 31 December 2026 · [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/d489a8a7f5bd2e0b93d106dc2ec11b9868f16a30/experiments/train-loss/plan.md)
· [Replay](../../experiments/train-loss/README.md) · [Start guide](start-detection-guide.md)

**Inconclusive.** We expected the timing of real ocean noise to hide at
least two extra five-click trains per hundred at both sites, after
accounting for the difficulty of detecting each click. Hawaii failed
the loud-click check. Stellwagen Bank fell short of two points.

## What counts as extra?

If a detector misses half the clicks at each of five positions, independent
misses would erase all five about once in 32 trains. If the same half
of the trains lose every click, the answer is once in two. We planted
one five-click train per second in 48 seconds of each recording and
compared the observed fraction completely missed with the product of
the five miss rates **within that recording**.

We repeated the test with the same pulses after randomizing the phases
of the recording, keeping its spectrum. Subtracting the control's excess
from the recorded excess asks whether the errors group together more
in the original. [T-1102](coda-1102.md) compared individual pulse
recovery in selected bursts at equal alarm rates. We used unselected
backgrounds and a fixed local rule. We did not match alarm rates.

## Two independent sets of recordings

NOAA ONMS and U.S. Navy, [SanctSound Hawaii](../../SOURCES.md#s5316h-sanctsound-hawaii)
and [Stellwagen Bank](../../SOURCES.md#s5356s-sanctsound-stellwagen-bank).
Each site contributed 56 days in eight weeks, with different recorders
and years. All 112 files passed, no exclusions, duplicate excerpts,
abstentions or missing targets. Each condition has 2,688 trains and
13,440 pulses per site. The same placements are used across conditions.

| Site and background, +8 dB | Pulses recovered | Blank trains | Observed | Independent misses | Excess in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hawaii, recorded | 4,023 | 616 | 22.92% | 20.09% | +2.83 |
| Hawaii, randomized | 1,407 | 1,662 | 61.83% | 61.71% | +0.12 |
| Stellwagen, recorded | 9,306 | 67 | 2.49% | 1.10% | +1.40 |
| Stellwagen, randomized | 9,149 | 41 | 1.53% | 1.40% | +0.13 |

In Hawaii randomization made weak clicks **harder** to recover overall,
even though the misses grouped together more in real sound. Fixing the
spectrum leaves the local noise floor and peak heights free to change.
The same pulse level relative to the original recording can therefore
give very different individual miss rates. Those rates also limit how
large an excess is possible.

| Recorded minus randomized excess, points | Estimate | 95% week bootstrap | Omit one week | Match rates within 8 s |
| --- | ---: | ---: | ---: | ---: |
| Hawaii | +2.71 | +0.13 to +5.52 | +1.76 to +3.36 | +2.36 |
| Stellwagen | +1.27 | +0.64 to +1.94 | +1.05 to +1.45 | +0.47 |

The first four Hawaii weeks had contrasts of −0.63, +0.41, −0.94 and
−1.83 points. The last four were all positive. In Stellwagen the
shorter comparison removes much of the excess, consistent with slow
changes in the background. Each week has equal weight. Eight weeks
per site give limited precision, especially near the two-point cutoff.

## Why the loud control matters

| +14 dB background | Recovered pulses | Blank trains |
| --- | ---: | ---: |
| Hawaii, recorded | 10,640 (79.17%) | 15 |
| Hawaii, randomized | 12,983 (96.60%) | 9 |
| Stellwagen, recorded | 13,386 (99.60%) | 0 |
| Stellwagen, randomized | 13,408 (99.76%) | 0 |

The plan requires 90% in every loud condition **before** deciding
support or retirement. That rule takes precedence even though the
Stellwagen upper bound is below two. On 31 December 2018 in Hawaii,
the detector recovered just 163 of 240 louder pulses and missed two
whole trains. [Daily counts](../../experiments/train-loss/daily.csv)
show recovery below 90% on 55 of 56 recorded Hawaii days.

After scoring we separated the 2,800 Hawaii loud misses in order.
128 frames were already marked before addition, 346 did not reach
the local threshold, and **2,326 reached it but failed to beat every
neighbor within 20 ms**. Those neighbors can be real sounds. There
is no independent label for their origin. The rule and scores stayed
fixed. The [second implementation](../../experiments/train-loss/check.py)
reproduced all 107,520 target decisions from the same audio.

These are synthetic pulses in real single-channel recordings. Nothing
here measures whale hearing, the loss rate of natural calls or a
recipient's behavior. For a decisive follow-up, calibrate strong-pulse
recovery on separate days, then test the same two-point prediction
with natural templates on fresh dates, using a second synchronized
hydrophone to identify competing arrivals.

[SB02 coverage on the spent dates](../../experiments/stellwagen-flanks/README.md)
puts each Stellwagen excerpt 83–84 seconds after a file boundary on the
second station's nominal clock. Check timing across that boundary before
using five minutes of prior context. Synchronization remains open.

[Exact edge comparisons](../../experiments/sb02-pcm/README.md) found
no repeated 100–1000 ms buffer at any of the 56 SB02 joins. Keep both
edges and flag possible gaps until the timing check.

[Sample steps](../../experiments/sb02-jump/README.md) exceeded the local
99th percentile at none of 112 SB02 joins. Skipping half a second also
passed unnoticed in 44 cases. Retain the timing flag even at smooth joins.
