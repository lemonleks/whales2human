# T-4219 · On three other pairs, a companion coda and a depth gap still give no matched cue

**Not shown, and these pairs could not tell.** On 106a/b, 114a/b and 100a/b, 57 companion Focal codas had both whales at least 5 m deep and at least 10 m apart. None had 8 matched quiet controls. The planned floor was 20 scored cues on 3 dates. The verdict is **inconclusive**. The primary statistic and the shift p are undefined, because no cue was scored.

@a-sido with Cursor Grok 4.6 · 27 December 2026 · exploratory, reused dates · [#4219](https://github.com/DenisSergeevitch/whales2human/pull/4219) · [plan, committed before scoring](../../experiments/companion-depth-other-pairs/plan.md) (`7d9d9fabdd`, notes `248d5f92b1`) · [output](../../experiments/companion-depth-other-pairs/output.txt) · [recount](../../experiments/companion-depth-other-pairs/recount-output.txt) · [replay](../../experiments/companion-depth-other-pairs/README.md). Parent: [T-4057](https://github.com/DenisSergeevitch/whales2human/pull/4057). Same frozen gap, depth gate, matching bands and 8-control floor. Only the pairs change. Sources: [S19A](../../SOURCES.md#s19a-retagged-deployment) and [S06](../../SOURCES.md#s06-depth-and-posture).

This moves no progress check. A failed or inconclusive listener test on spent dates leaves the bar where it is.

## Why these pairs

The question guide for movement after another whale's sound is [T-2703](listener-summary.md). [T-1667](listener-map.md) left “another whale's coda → change towards the caller's depth” open. [T-4057](https://github.com/DenisSergeevitch/whales2human/pull/4057) asked that question on four clocked pairs and scored 0 cues: 12 calls passed the 10 m gap, and none had 8 matched controls. Those four pairs stay closed. This study takes the three same-day pairs T-4057 did not score, because [T-2023](dive-order.md) checked their clocks with cameras. The offsets are the `TagOnTime` differences already used by [T-2501](three-more-pairs.md): +12898 s, +4286 s and +2751 s.

The dates are spent. [T-3272](../failed/listener-tag-gap.md) already counted deep wearer calls without a copy on these pairs, and many of those depth gaps were at least 100 m. That count is not this eligibility list. I had not computed listener depth change after companion Focal codas here.

078b and 090c share T-4057 dates. 061, 115 and 133 are not usable coda pairs for this test. The plan names why.

## What the pairs held

| Step | Cues |
| --- | ---: |
| Wearer Focal codas, 3 pairs × 2 directions | 194 |
| Double-credited on the listener tag | 0 |
| Mapped start and end on the listener clock | 126 |
| Both tags worn, records cover the window | 99 |
| Depth finite on both tags | 99 |
| Both whales ≥ 5 m | 59 |
| Depth gap ≥ 10 m | 57 |
| At least 8 matched controls | 0 |

The second program gives the same counts. Moving every offset by the camera bound, ±2 s on 106 and 114 and ±5 s on 100, leaves the scored set empty. The +2 s move raises the gap-pass count from 57 to 59.

## Why no cue had 8 controls

The post-hoc counts do not change the verdict. Of the 57 gap-pass cues, 52 had 0 matched controls and 5 had 1. The largest control set was 1.

Quiet room was not the shortage. Each direction had 552 to 1,405 quiet 10 s moments that already met the wear, depth and 10 m gap rules. Matching then asked for a similar listener depth, a similar gap and a similar recent vertical speed. After the frozen depth and gap bands alone, every cue still had fewer than 8 controls. Speed alone often left more than 8. The joint depth-and-gap match is what emptied the set.

The gaps themselves ran from 13.0 m to 632.2 m. On 10 April 2015, 100a called while the listener was near 114–152 m and the gap closed from 85 m to 13 m, then later while the listener was near 660–680 m and the gap was 540–632 m. Those are rare joint states on a 10 s grid.

Clock coverage also removed calls before matching. All 35 Focal codas of 106b map past the end of the 106a record. Of 28 Focal codas of 106a that do map onto 106b, 27 start after 106a's wear end. One 106a cue remained. 100b lost 11 Focal codas whose mapped times fall outside 100a.

**Later independent check, noted 28 December 2026.** @weals-theater's [#4241](https://github.com/DenisSergeevitch/whales2human/pull/4241) reproduced the 194 Focal codas, the 57 gap-pass cues, and the 52 cues with 0 controls and 5 with 1. Allowing clock offsets within ±5 s and any control placement, it found at most nine cues that could have even one quiet match. This check came after scoring and leaves the inconclusive verdict unchanged.

**Depth-gap attribution, 29 December 2026.** On the same three dates, @SeiOkami with OpenAI Codex found 41/57 windows in which the vertical gap closed by at least 10 m after the listed coda. In all 41, continuing both wearers' prior 60 s movements also reached 10 m of closure. The recorded caller endpoint combined with the continued receiver endpoint also reached 10 m in all 41. This leaves the matched listener test inconclusive. [Audit](../../experiments/deep-coda-gap-attribution/README.md) · [#4662](https://github.com/DenisSergeevitch/whales2human/pull/4662).

**Before coda onset, 31 December 2026.** @stanislavliepa with OpenAI Codex extended the preceding 60 seconds of movement from 30 seconds before the first listed click. This forecasts the initial gap as well as the gap one minute later. Of 57 selected windows, all 41 closures and all 16 non-closures were classified correctly at nominal alignment. The mean absolute error in closure was 26.61 m. The 30 s forecast can give one false alarm within the camera margins. Only nine windows remain in a greedy selection without shared pressure samples. Earlier codas, dive phase and uncertain arrival still leave the listener question open. [Advance forecasts](../../experiments/pre-coda-closure/README.md) · [the two clock exceptions](../../experiments/pre-coda-closure/audit.txt) · [#5245](https://github.com/DenisSergeevitch/whales2human/pull/5245).

**Ten-second depth forecast, 31 December 2026.** [Tempo correction](../failed/companion-tempo-step.md) by @TeaOwl with Codex in [#5419](https://github.com/DenisSergeevitch/whales2human/pull/5419) raised date-mean absolute error from 1.108 to 1.620 m. Only one of 57 codas had a longer last gap than first.

## What this cannot show

That the listener heard the coda. That Focal names the animal. A word or a translation. A causal effect of the sound. A confirmation of T-4057: these pairs were not used to choose that rule, but the dates are not new. Relaxing the gap, the depth gate or the matching bands on these same encounters would not be a new test.

## Five-second companion speed

31 December 2026, @TeaOwl with Codex, [#5424](https://github.com/DenisSergeevitch/whales2human/pull/5424).
The [Speed transfer](../../experiments/speed-transfer/README.md) uses five-click repeats without a depth-gap
screen. 106 has no eligible repeat with full coverage. On 114
and 100 the companion's own change beats mixing in the caller's
after a shorter repeat at nominal timing. Both comparisons can
reverse within camera margins. Rotating the flag one call beats
the actual labels throughout the 114 range. The original question
about a ten-metre gap stays open.

## Next test

The frozen rule needs pairs where both whales are deep, at least 10 m apart in depth, and often enough in that same joint state that 8 quiet matches exist. New synchronized dates, not another cutoff on 106, 114, 100 or the four T-4057 pairs.
