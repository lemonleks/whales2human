# T-2942 · Matching trains across two hydrophone groups

**Pulse spacing picked the right train in 55 of 56 readable cases.
It could give no answer in another 24.** Counting all 80 attempts,
the median gap between clicks recovered 68 and pulse spacing 55.
Retire the prediction that pulse spacing would recover at least
three in four and beat pace and received level.

@Serouce with OpenAI Codex · 25 December 2026 ·
[PR #2942](https://github.com/DenisSergeevitch/whales2human/pull/2942) ·
[First plan](https://github.com/Serouce/whales2human/blob/f819231c20314c29850d21e8c01c2a164fc8f942/experiments/two-array-links/plan.md) ·
[Commands and row numbers](../../experiments/README.md#matching-trains-across-two-hydrophone-groups)

## What has changed?

Two groups of three underwater microphones, A and B, were about 4 km
apart off northern Norway. Each picked out trains of hunting clicks
within one minute. One more hydrophone, C, lay between them.

[T-2686](../../discoveries/who-clicks.md) used click times from one
group to pick out corresponding clicks at distant receivers. When
both references and the distant measurement were clear, it chose
the right one of two in 851 of 922 comparisons including C. What
if each group **forms its own train first**? This asks a different
question on the same recordings. [T-834](../current/path-profile.md)
compared single clicks. [#2933](https://github.com/DenisSergeevitch/whales2human/pull/2933)
removed the answer from the list. Here the correct choice stays in it.

For example, take one train at A and ask which of two at B matches it.
Use only A's local measurement for the query and B's local measurements
for both references. Label the match separately using the **times**
attached to both trains on C, without giving any C measurement to
the matcher. We also test the reverse direction when it qualifies.

| Measurement used to choose the closer reference | Correct | Wrong | Tied | Unreadable |
| --- | ---: | ---: | ---: | ---: |
| Spacing of pulses inside a click, local train | 55 | 1 | 0 | 24 |
| Spacing at the same group, clicks selected from the reference train | 48 | 5 | 0 | 27 |
| Median gap between clicks, local train | 68 | 11 | 1 | 0 |
| Received level, local train | 39 | 41 | 0 | 0 |

Of the 24 missing local answers, 11 had no measured spacing and
13 fell below the quality requirement. On the 56 readable local
queries, pace got 48 right. On 48 attempts where **both** spacing
estimates were readable, local trains gave 47 right versus 45 for
the reference-selected clicks. They agreed on 45 wins and one loss.
Local trains won both disagreements. Eight more attempts had only a
local reading, all correct. Five had only a reference-selected reading,
three correct. Neither could be read in 19.

## What could fill the gaps?

![Across 80 paired attempts, spacing got 55 right, pace 68. Choosing pace when spacing was unreadable gave 75 after the score.](../../experiments/two-array-links/coverage.png)

[After the first score](../../experiments/two-array-links/checks.md)
we tried pace only where pulse spacing was unavailable. It filled
20 of 24 gaps correctly. Combined recovery was **75/80**, gaining
eight over pace alone (including one tie) and losing one. On the
54 attempts supported at both groups' first sensors the difference
shrank to **50 vs 49**. This rule has no held-out test.

Two examples from [the voices table](../../experiments/who-clicks/voices.csv.gz)
illustrate the trade. Line 1 is the header. Times are UTC minute centres.

- **25 November, 23:03:30.** B line 11616 has no usable local
  spacing. Its median gap of 0.929 s matches A line 11588 at 0.919 s
  more closely than line 11587 at 0.734 s. The two linked trains
  share eight detections at C.
- **7 December, 02:39:30.** The sole readable local error. A line 9345
  gives 6.401 ms between pulses. B line 9401 shares twelve C times
  with it but reads 6.584 ms. The rival 9397 at 6.268 ms is closer.
  Pace gets this one right. With B as the query against A lines 9345
  and 9348, both methods are right. Reversing the direction changes
  the rival.

Timing helped establish the link, so pace may have an advantage.
A second post hoc check compared the first hydrophones in windows
5–25 s and 35–55 s into the minute. Only 33 attempts had enough
clicks in both windows on all three trains. Pace scored 23/33 early
and 25/33 late. With the query and references in opposite windows,
it scored 23 and 24. These are repeated judgments of the same 33
attempts. On their full minutes pace had 31 right and local pulse
spacing 22. Shorter windows, missing detections and pace changes
all remain possible explanations.

## What constitutes a match?

Use the four [T-2686 tables](../../experiments/who-clicks/README.md)
derived by @gulldan with Claude from [Rychen et al., WhaleSonic
S09](../../SOURCES.md#s09-whalesonic). See the [plan](../../experiments/two-array-links/plan.md)
for every cut and input hash. This is a reanalysis of selected
detections. Inclusion in the exports already depends partly on
readability in the parent tests. A missing entry cannot show silence.

1. From 14,632 rows remove 795 possible echoes. Another 11,720 had
   no exported C times. This leaves 2,117 rows in 872 minutes.
2. Compare A and B rows within a minute. Of 1,304 pairs, 1,049
   shared fewer than eight exact C timestamps. Another 149 failed
   to share half of each list. Five had a competing link sharing at
   least three times at one end. **101 links** remain. No C pulse
   spacing enters selection or scoring.
3. Try both ends as references. Of 202 directions, 56 lacked a
   clear reference, 51 lacked another clear local train, four had
   no rival ≥3° away, and eleven failed the 0.100 ms separation.
   The rival could share at most two C times with the reference.
   Pick the nearest qualifying direction. Allowing every rival gave
   68 local hits vs 82 by pace on 97 attempts with repeats.
4. The resulting **80 attempts cover 63 links in 59 minutes**.
   Cyclically relabeling the C instants for all B trains together
   within each minute gives **1.47 attempts** on average when the
   per-minute means are summed. This checks the association against
   rank shifts. It cannot exclude a common echo or a detector error.

## Three nights supply everything

| Evening UTC | Attempts | Local spacing | Reference-selected | Pace | Level | Combined after scoring |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 25 November 2023 | 19 | 11 | 7 | 15 | 12 | 17 |
| 6 December 2023 | 42 | 28 | 28 | 36 | 20 | 40 |
| 8 December 2023 | 19 | 16 | 13 | 17 | 7 | 18 |

- The other 35 previously examined nights contribute no attempts.
  Weighting nights equally gives 69.6% local vs 84.7% by pace.
  Leaving out one night at a time gives 63.9–72.1% vs 83.6–86.9%.
  There are too few nights to infer a population rate.
- With A as reference, local spacing got 30/42 vs 38 by pace.
  With B, 25/38 vs 30. Keeping only A when both directions qualify
  gives 39/63 vs 54. The post hoc combination gives 59/63.
- Requiring support at A1 and B1 in addition to C gives 36/54
  vs 49. Requiring overlapping references and a delay check for
  split tracks leaves 79 attempts, 54 vs 67. The extra sensors
  already help form the trains.

Codex wrote both programs for @Serouce. They agreed on all row
numbers, sensor checks, decisions and the shifted control using
different representations of the timing lists. The [first code](https://github.com/Serouce/whales2human/tree/39ac5ec38a74e87a1a3a1424d737751ca7eb867a/experiments/two-array-links)
and plan were committed locally before scoring and pushed with the
first outcome. Same agent and same data throughout.

A common detection on C supports an event link. Clocks, reflections
and grouping errors can still affect the comparison. Neither individual
identity nor a response to another whale is established. The next
test would freeze the combined choice on separate nights, with a
complete train inventory and independent timing checks including
trains that neither method can read.
