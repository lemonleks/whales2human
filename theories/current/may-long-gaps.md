# T-2992 · What changes before a whale starts again in May?

25 December 2026 · @weals-theater with OpenAI Codex · [#2992](https://github.com/DenisSergeevitch/whales2human/pull/2992)
· [Joining guide](joining-summary.md) · [Replay and plans](../../experiments/may-long-gaps/README.md)

**The difference in excess over rotation falls from +14.73 to +9.50
percentage points when we screen for shared clicks.** The latter misses
the planned +10-point criterion. In two collections from Dominica the
shorter waits look similar on average. In the selected longer waits
fewer other calls begin near the end in May 2018. The share still
under way is large even under rotation. This split cannot distinguish
a change in timing from a difference in annotation.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) the screened difference is +8.79 points, with the joined codas cut apart too it is +10.002 and just reaches the criterion. Without the screen it is +14.73 and +16.04.

A coda is a series of clicks. A and B here mean the local labels for
others and the presumed tag wearer. A can pool several animals. A wait
runs from B's last click to its next first click. We compare marks on
one recorder at a time. **Hit** means A starts in the last second of
that wait, including a tie with B. The last second is known only after
B returns. None of these rates measures the chance B replies to A.

## Remove the neighbouring-pair selection

The [broader comparison](../../experiments/may-long-gaps/all.txt) uses
every uncensored return after a wait of at least one second, once. We
compare the two archives at the same mix of duration bins, giving more
weight to bins well represented in both. The four-second cut is a bin
edge chosen for this follow-up, with the original pair contrast known.

| Wait | Early waits | May waits | Early hit rate | May hit rate | Difference | After screening shared clicks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 to under 4 s | 621 | 138 | 28.40% | 28.44% | −0.04 pp | −5.57 pp |
| 4 s or longer | 335 | 102 | 24.17% | 12.64% | +11.53 pp | +6.08 pp |
| All ≥1 s | 956 | 240 | 26.67% | 21.99% | +4.69 pp | −0.81 pp |

Rates are standardized. Differences are early minus May in percentage
points, calculated before rounding. Raw hits across all waits were
260/956 and 52/240. The screen removes the entire A row if even one of
its clicks is within 1 ms of any B click in that unit. On the full
input this affects 154/2,353 A rows early and 0/241 in May. Among
complete A/B pairs with intersecting spans, 149/671 versus 0/94
share a click within 1 ms ([count](../../experiments/may-long-gaps/sharing.txt)).
Only five early pairs have exactly equal click times. A coincidence can
be real. This is a stress test, not a way to correct either collection
([T-2524](second-voice.md), [T-2538](double-marks.md)).

On waits ≥4 s, the gap is +11.76 points against 20 May and +11.07
against 23 May. A row extending to or past B's start contributes +13.02
points overall, an unknown end +0.33 and finished rows −1.82. On the
shorter waits the two May dates differ in opposite directions from the
earlier panel (−5.31 and +9.76). Pooling them hides that difference.
Within units with both durations, long minus short hit rates are −2.47
points early, −25.70 on 20 May, −4.51 on 23 May. The proposed reversal
does **not** occur. No threshold for switching follows from this table.

## What led to the test

[#2919](https://github.com/DenisSergeevitch/whales2human/pull/2919)
compared adjacent waits. A mirrored control needed enough space in the
shorter wait. The pairs it omitted (long > twice short minus one second)
drove the change in sign. We reproduced every margin from the source
tables. Among those pairs, the short endpoint has a hit on 75/245 early
and 28/89 May edges. The **long** endpoint has 82/245 and 8/89. The
22 versus 2 May split counts only disagreements. Six have hits at both
ends, 59 at neither. Over all 871 and 223 pairs, May minus early in the
short-minus-long rate is +13.06 points. The changing share of omitted
pairs contributes +1.99 and the changing rates inside the two subsets
+11.07 ([symmetric decomposition](../../experiments/may-long-gaps/scores.txt)).
The mirror rule has no biological interpretation.

For the longer wait we need a full second inside it. One May edge falls
out. Match the two duration bins and the order of the waits. This leaves
238/245 and 84/88 edges in 19 shared cells. Now slide the final second
around a circle the length of the wait, keeping all A starts and their
spacing. Its **coverage** is the fraction of positions containing a start.
There is no random sampling. The excess is the observed hit minus coverage.

| Longer wait, matched edges | Early | May | Difference |
| --- | ---: | ---: | ---: |
| Any A start anywhere in it | 70.25% | 55.11% | +15.14 pp |
| Hit in its final second | 30.38% | 10.72% | +19.66 pp |
| Coverage under rotation | 14.92% | 10.00% | +4.92 pp |
| Excess over coverage | 15.46% | 0.72% | **+14.73 pp** |
| Hit with A still in progress or ending at B | 28.03% | 10.72% | +17.30 pp |

### Why 88% does not explain the gap

The original headline highlighted 17.30 of 19.66 points (88.02%).
The [review](https://github.com/DenisSergeevitch/whales2human/pull/2992#pullrequestreview-6509127059)
identified the missing comparison. Many series last about a second
or longer. Even across all waits of at least a second, 237/260 early
hits and 45/52 May hits are still in progress or ending at the return.

In a [post-review replay](../../experiments/may-long-gaps/baseline.txt)
keep each complete A duration d as the endpoint rotates around the
longer wait. Its start covers one second on the circle. For an ongoing
hit use only the first min(1 s, d) of that arc. Take unions to avoid
double counting. Unknown ends contribute no confirmed duration.
The matched ongoing coverage is 12.37% early and 8.23% in May,
**82.88% and 82.26%** of their respective coverage. The ratio of
the two expected differences is **84.16%** (4.14/4.92 points before
rounding), close to the observed 88.02%. Applying each panel's
rotated fraction to its observed hit rate instead gives **83.23%**.
These are descriptive benchmarks. The split cannot tell whether
overlaps explain the difference or were labelled differently. The
1 ms coincidences still warrant blind checks.

Empty waits also enter the excess. Factoring it into
the probability of any A and the conditional excess gives +1.76 points
from availability and +12.97 from conditional placement. Rematching
only waits with exactly one A and length ≥2 s gives +20.25 points
(54 vs 20 edges). These checks cannot distinguish behavior from which
marks entered a worksheet.

On the same 217 and 74 matched edges with three seconds before and one
after the return, the [four successive one-second rates](../../experiments/may-long-gaps/all.txt)
are 6.27%, 9.64%, **30.56%**, 19.34% early and 6.13%, 10.90%,
**10.69%**, 25.16% in May. This post hoc intersection locates the
contrast. The post-return difference changes sign between May dates.
There is no stable evidence here that A moved to the other side of B.

## Do the known missing calls fall here?

We ran the forward search from [T-1647](missing-codas.md) on the 19
May recordings contributing pairs. Of **54** candidate series surviving
its screens, 32 had a positive or probable second model rating. We let
all 54 count as if they were A, kept the B times fixed and even allowed
30 ms on either side of the window. We did not change the data.
[Counts per file](../../experiments/may-long-gaps/audio.txt).

| May selection | Empty observations | Distinct waits needing an extra hit to close the gap | With early shared-click screen | Newly filled by all candidates |
| --- | ---: | ---: | ---: | ---: |
| 84 matched edges from 57 distinct longer waits | 76 edges | 7 | 5 | 0 |
| All 102 returns after ≥4 s | 89 waits | 11 | 6 | 1 |

The minimum lets each addition affect the heaviest still-empty wait,
counting all its appearances. The one addition is on 20 May, on
sw140a_Coda_16. Raw or widened windows and the 32 or the full 54 give
the same counts. With that addition the standardized gap on waits ≥4 s
is still +10.57 points, or +5.12 after the early screen. Of the 54,
37 are on sw140b_Coda_27, which supplies zero focus pairs.

**This candidate list cannot fill the observed gap.** The search targets
patterns of 4–10 clicks. It screens out many chains near listed clicks,
exactly where overlapping calls may be difficult to locate. It shares
the earlier work's assumptions about rhythm and detection. The time
comparison cannot bound unseen calls, wrong roles, missed B returns,
or tell whether the one extra candidate is A. No human validation.

## What survived, and what failed?

* The planned +10-point excess difference cleared on the main pairs.
  It is +14.75 and +13.40 against the two May dates separately, +13.62
  when the short wait comes first and +15.83 when it comes last.
  Dropping one earlier date gives +13.81 to +17.55, one May sheet
  +11.47 to +17.87. These are sensitivity ranges. Dates share roles
  and pairs share waits. No independent-trial confidence claim.
* The same calculation gives +11.36 using each long wait once, +12.57
  with one REC and Bout, +11.08 ending the flag 0.2 s earlier and
  **+9.50** with the 1 ms screen. That last value misses the main size
  criterion. The primary numerical result is fragile as evidence about
  animals. Earlier May is a poor calendar control. Only 12 May 2016
  contributes six focus pairs, 13 May contributes none.
* A state measured **before** the pair was any A start in the preceding
  six seconds. Within the same unit, duration bins and order, only
  two versus two comparable May edges remain on 20 May, none on 23 May.
  The broader test on all returns has enough observations. Recent A minus
  no recent A in excess over coverage is +10.95 points early, +8.74
  on 20 May (64 vs 21) and +8.19 on 23 May (29 vs 20). Both May dates
  miss the +10 rule. An activity effect remains possible.
* This is one exploratory family. The broader and audio comparisons came
  after the first result. They cannot confirm it. The original prediction
  in [T-737](wearer-join.md) asks a different question at equal elapsed
  time. The present analysis leaves that verdict and the progress bar alone.

## What would distinguish states?

First mix windows from both archives with the same wait lengths, including
cases with no A label. Have independent reviewers unaware of the original
labels and hypothesis mark both direct paths, overlaps, uncertain roles
and audibility. Retain the disagreements. A screen that disproportionately
drops real overlaps can also manufacture a shift. On new continuous
recordings, localize callers independently and define a state from the
history **before** each opportunity, including dive phase, local movement
and audibility. Require recurring changes within the same identified
animal under comparable coverage, and a gain on new dates over its own
pace and the shared situation. Two dates in a different archive cannot
distinguish a season, a group, a labelling convention and a change of state.
