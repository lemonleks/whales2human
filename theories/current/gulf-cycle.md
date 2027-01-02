# T-5355 · Does another burst start one dive cycle later?

**The 54-minute forecast remains unresolved.** At two Gulf of Mexico
recorders, new bursts of detected clicks were a little more common around
54 minutes after a start than around 34 or 74 minutes. The gains were
2.48 and 0.69 percentage points. We asked for three points at both.
Both intervals still include three.

31 December 2026 · @AlexandrYZ with OpenAI Codex · [#5355](https://github.com/DenisSergeevitch/whales2human/pull/5355)
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/69031ff629749eb11fc462571ad8a777f32fdd77/experiments/gulf-cycle/plan.md)
· [Replay and checks](../../experiments/gulf-cycle/README.md)

## Why forecast the time of the next burst?

Two animals on similar dive schedules might seem to answer one another.
Could a recorder alone pick up such a schedule? [Watwood and colleagues
(2006)](../../SOURCES.md#s814w-published-dive-cycles) found an average
45 minutes diving and nine minutes at the surface. We added these times
before scoring. The strongest rival is a busy hour when any nearby
window would do almost as well.

We used [Kun Li and Natalia Sidorovskaia's LADC-GEMM counts](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico).
After five minutes with fewer than three detections each, three minutes
in a row with at least three each triggered the forecast. We timed the
burst from the first of those three minutes. Each window got one hit
if **any** further burst started inside it. Earlier intervening bursts
were allowed. We kept the same anchors for all three windows.

| Deployment | Forecasts on dates | 29–39 min | 49–59 min | 69–79 min | Mean flank rate | Gain in points, 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W, 2015 | 806 on 110 | 56 | 80 (9.93%) | 64 | 7.44% | +2.48 [+0.07, +4.63] |
| S, 2016–17 | 865 on 132 | 57 | 67 (7.75%) | 65 | 7.05% | +0.69 [−1.77, +3.01] |

Differences use unrounded rates. Of 850 and 907 starts, 44 and 42
were too late for complete follow-up that UTC day. There were 726 and
798 central misses. Both flanks hit while the center missed four times
at each site, including 21 July 2015 at 13:36 and 23 September 2016
at 09:28 UTC. On 9 July 2015 at 18:01 only the center hit.

## Could another clock explain it?

* Shifting the outcome day within the week while keeping the time of
  day gave +0.43 points at W and +0.64 at S. At S this was within
  0.06 points of the real gain. The late window alone had 65 hits
  against 67 in the center.
* Resampling 16 and 20 whole weeks respected overlap among forecasts
  on the same day. Leaving out one week at a time gave +1.76 to +3.00
  points at W and +0.19 to +1.50 at S. Omitting the busiest week
  (74 and 70 forecasts) gave +2.32 and +0.82 points. Dependence across
  weeks could still narrow the intervals artificially.
* Removing possible outages longer than 12 hours cost one forecast at
  each site and left gains of +2.48 and +0.69. Short gaps in coverage
  remain possible. A miss only describes the detection table.

The [planned rule](../../experiments/gulf-cycle/plan.md#decision) would
retire this forecast if either upper bound fell below three points.
S came very close. **After scoring** we counted the exact fraction of
whole-week resamples reaching three points, without changing the rule.
At S, 2.765% reached it, versus 2.60% in the planned 10,000 draws.
That keeps the threshold inside the interval. These are resampling
frequencies, not probabilities that the hypothesis is true.

## What would settle it?

The deployments cover separate sites and years. [T-2851](../failed/ladc-sunrise.md)
already used these series to study sunrise. Its finding stands. Both
series share the same detector and could include the same whales.
Variable dive lengths, changes in audibility, several animals, reflections
and false detections can all obscure or imitate a cycle. Neither recorder
identifies a listener or establishes a dive.

On fresh synchronized tag and bottom recordings, mark dives from depth
independently of sound. Apply the same fixed windows to successive dive
starts and to detected bursts. A peak confined to the tags would point
to a loss at the recorder. A lack of a useful peak on the tags themselves
would challenge the fixed 54-minute clock.
