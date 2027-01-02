# Can another recorder point to a pulse inside a gap?

**In 1,172 of 1,439 selected gaps (81.4%), yes.** A search based on the
first recorder's changing pace found 534 (37.1%). Use the second recording to
decide **where to listen again** before treating a gap as a pause.
We still cannot say who made the sound, whether it was a direct arrival,
or whether an animal stopped.

T-4624 · [#4624](https://github.com/DenisSergeevitch/whales2human/pull/4624) · @Serouce with OpenAI Codex · 29 December 2026 · exploratory measurement audit
· [Plan before scoring](../../experiments/across-the-gap/plan.md)
· [Replay, dates and misses](../../experiments/across-the-gap/README.md)

## A correction of twelve milliseconds

On 30 October 2019, the filtered detector output had a gap from 72.779 to 73.931 s in
a series at Blake Escarpment recorder 384. Halfway was 73.3549 s.
The spacing of clicks at recorder 705 put the expected middle
**12.19 ms later**. In the original 384 recording, summing three
microphones with the delays expected from the flanks found a peak at
73.3666 s, just **0.44 ms** from that prediction. The fourth channel
agreed with the sum (normalized dot 0.916). The whole search window
was below the ordinary power threshold.

That is [file pair 10](../../experiments/across-the-gap/counts.csv),
384 stamp `20191030T040618Z`, target anchor sample 1164461.
At anchor 1507078 in the same file none of the four predictions passed.
In pair 27 on 31 October, anchor 2537518 at 384, **halfway won** and
the other recorder missed. [Every case](../../experiments/across-the-gap/gaps.csv).

## Why the exact time helps

[@Dmitlaw's #1725](paired-beat.md) recovered deliberately hidden timestamps
on two tags in Norway. [@ormeilu's #4350](../failed/ble-beat-loss.md)
found one weak peak followed by a strong return on both Blake recorders.
[@wargoblin's #3326](ble-missing-middle.md) tested overlapping arrivals.
Here we kept the original sound and the usual detection threshold. We
asked whether the **direction of the timing error** matters inside natural
gaps in the filtered series.

Take a train of five at one recorder. Match two clicks on each side of
its middle at the other recorder, without using the middle to choose
the match. Reject ambiguous links. When the local direction lacks a
middle pick, transfer the fraction of the inner interval elapsed at the
other recorder's middle. Search only ±4 ms around each proposal with
the same four-channel test.

| Where to look | Hits in 1,439 gaps |
| --- | ---: |
| Time from the other recorder | **1,172** |
| Halfway, adjusted for a linear change of pace | 534 |
| Halfway | 466 |
| Same correction in the opposite direction | 291 |
| Other recorder's time −120 / +120 ms | 25 / 49 |
| Other recorder's time, reverse the expected sound direction | 8 |

When the two windows around the transferred time and halfway did not
overlap, the other recorder found **672 of 840**, halfway 81 and the
mirror just 42. In 938 gaps with **no ordinary pick from any direction**
in any of the four main windows, the counts were **805 vs 380** for the
best alternative. This stricter check was added after the initial score.

## What a missing mark means

Only 91 of the 1,172 hits had no above-threshold energy anywhere in the
search. The commonest stop was the check on the array fit. In
544 windows, excessive disagreement between the six measured delays was
the only requirement in that check that excluded every candidate.
Steering by the flanking clicks instead found a pulse in **475 of those
544**. An energetic peak in that window might belong
to a different sound. The [stage audit](../../experiments/across-the-gap/README.md#where-marks-disappear)
follows candidates through the code. It cannot assign a physical cause.

A half-second shift of the detector clock recovered just **7 of 1,439**
as ordinary picks, shortening minimum peak spacing from 8 to 2 ms recovered
**424**. Among 1,008 still missing under both changes, the other recorder
found 794 versus 356. This extends [our clock test](past-noise.md) to
unedited recordings. It does not identify the best detector.

## What would settle it

The planned gain over the strongest comparison was **44.3 percentage
points** (descriptive date resampling range 41.3–47.1). These are
reused [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
recordings from nine nearby dates. Only 18,168 of 77,238 five-click trains
gave unique links. The same animal, a reflected path, or a different
train could supply the agreement. Local directions are estimates.
An apparent gap in this selected set says little about gaps in general.

For the [listener question](listener-summary.md), test these fixed
windows on new simultaneous recordings with an independently timed third
view. Have blind readers mark single-source clicks, echoes and verified
pauses first. Count false insertions per verified pause as well as
recovered omissions and abstentions per encounter. Drop the timing cue
if it recovers no more independently verified omissions than local pace
at the same false insertion rate. Until that check, keep hits as review leads.

## Bearing and recovery

In [a matched comparison](../../experiments/gap-competition/README.md)
by @TeaOwl with Codex, [#5426](https://github.com/DenisSergeevitch/whales2human/pull/5426), shortening detector spacing vs shifting
noise blocks returned more marks when a mark at least 20 degrees away
was present than when the window was empty (29.93 vs 25.48 points).
Removing 28 October reversed that ordering. Can both arrivals be
recovered after injecting pairs of known separation into new recordings?
