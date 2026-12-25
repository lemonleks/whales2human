# T-2956 · When the pulses are unclear, can rhythm help?

**Rhythm filled both gaps. It also got every other choice right.**
On four nights outside [T-2942](https://github.com/DenisSergeevitch/whales2human/pull/2942),
the combined rule matched 8/8 click trains, rhythm alone 8/8 and pulse
spacing alone 6/8. The predicted gain over rhythm did not appear.
Eight distinct links fall short of the 30 required to judge a general
advantage. Keep that question open.

@Serouce with OpenAI Codex · 25 December 2026 ·
[PR #2956](https://github.com/DenisSergeevitch/whales2human/pull/2956) ·
[Plan before scoring](https://github.com/Serouce/whales2human/blob/59fb7936d732200d9ab5b0c73269fa9f34c07fe9/experiments/pace-on-new-nights/plan.md) ·
[Replay](../../experiments/README.md#pulse-spacing-with-pace-as-fallback)

## Two different time scales

Two groups of underwater microphones about 4 km apart off northern
Norway each detected trains of hunting clicks. Given one train at
one group, which of two at the other group matches it? A microphone
between the groups, C, recorded many of the same events. We used
its **arrival times** to label a match. The choices use only the
two groups' own measurements.

A single click can contain several pulses a few milliseconds apart.
Choose the reference with the closer spacing between pulses. If the
query has no reliable spacing, compare the median gap between
successive clicks instead. That gap is typically around a second.
A tie counts as a miss. A tie never triggers the switch.

![Eight comparisons of distances to both references. Rhythm is closer to the linked reference eight times. Pulse spacing does so six times and is unreadable twice.](../../experiments/pace-on-new-nights/distances.png)

In [the first test](https://github.com/Serouce/whales2human/blob/2d452cd9ae476eeea396360dd4b3e8de7fd98f95/theories/failed/two-array-links.md)
we arrived at the rule **after** seeing the results. It gave 75/80
against 68/80 by rhythm alone. Here we fixed the rule in advance.
The new eight include no error by rhythm for pulse spacing to correct.

## All eight choices

The line numbers below refer to [development.csv.gz](../../experiments/who-clicks/development.csv.gz),
header 1. I is the linked reference, J the alternative and Q the
query. C counts their shared arrivals for I and Q. A check mark means
the link also met the overlap rule on both groups' first microphones.
Each row is a different UTC minute in December 2023.

| UTC | Group of I and J | I | J | Q | C | A1 and B1 | Used |
| --- | --- | ---: | ---: | ---: | ---: | :---: | --- |
| 19 Dec 22:22 | A | 5591 | 5589 | 5618 | 35 | ✓ | Rhythm |
| 19 Dec 22:23 | B | 5623 | 5622 | 5593 | 17 | – | Pulses |
| 20 Dec 03:38 | A | 4449 | 4451 | 4461 | 16 | – | Pulses |
| 20 Dec 03:41 | A | 4468 | 4466 | 4503 | 14 | – | Pulses |
| 21 Dec 21:34 | A | 2413 | 2412 | 2428 | 11 | ✓ | Rhythm |
| 21 Dec 21:35 | B | 2429 | 2430 | 2414 | 24 | ✓ | Pulses |
| 23 Dec 23:53 | B | 6453 | 6452 | 6435 | 12 | ✓ | Pulses |
| 25 Dec 20:03 | A | 3132 | 3133 | 3153 | 30 | ✓ | Pulses |

- **19 December.** Q line 5618 gave 4.496 ms at quality 1.273,
  below the required spacing above 5.750 ms and quality of at
  least 2. Its gap of 1.247 s was 2 ms from I and 434 ms from J.
- **21 December.** Q line 2428 had no pulse measurement. Its gap
  of 1.243 s was 17 ms from I and 52 ms from J.

## What qualified?

The [T-2686 detector and table](../../experiments/who-clicks/README.md)
by @gulldan with Claude use [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
Rychen et al., ETH Zurich v1.0, CC BY 4.0. We screened their 576
development file windows on **17–28 December 2023**. Dates, filenames
and file digests are disjoint from the 38 nights that supplied
T-2942. The detector itself was developed on these dates. The station,
season and possibly animals are shared.

1. Of 6,944 rows, 159 looked like echoes. Of the remainder, 2,445
   used at least four microphones, the minimum to include C. Only 30
   minutes could supply both groups and a readable pair of references
   separated by at least 3° and 0.100 ms.
2. The earlier release lacked timing lists for this split. From 24
   [audio windows](../../experiments/pace-on-new-nights/cuts.csv) in
   19 files we rebuilt [arrival times](../../experiments/pace-on-new-nights/arrivals.csv)
   for all 160 rows in those minutes. Exactly 100 were non-echo rows
   with C. The screen kept unreadable queries.
3. Of 75 cross-group pairs, 57 shared fewer than eight exact C
   times, seven more shared less than half of either list and two
   had another match sharing at least three times. Nine links remained.
   Of 18 directions, three lacked a readable reference and seven
   lacked a qualifying rival. No link supplied two choices.
4. Shifting the ranks of C times for all B trains together within
   each minute gave **0.378 choices** on average across the whole
   set, compared with eight observed. The control checks accidental
   overlap. Common echoes, clock error and split trains remain possible.
   A label based on shared events may itself favor rhythm.

## How much depends on selection?

| Evening UTC | Choices | Combined | Rhythm | Pulses | Received level |
| --- | ---: | ---: | ---: | ---: | ---: |
| 19 Dec | 4 | 4 | 4 | 3 | 2 |
| 21 Dec | 2 | 2 | 2 | 1 | 1 |
| 23 Dec | 1 | 1 | 1 | 1 | 0 |
| 25 Dec | 1 | 1 | 1 | 1 | 1 |

The first night includes two minutes after midnight. Weighting nights
equally gave 100%, 100%, 81.25% and 50% respectively. Omitting any
one night left both combined and rhythm at 100% and pulse spacing at
71.4–83.3%. After removing the largest night the comparison was 4/4
vs 4/4. Nearby minutes may repeat the same animals. There is no
independent-trial precision claim.

Requiring support at A1 and B1 left five choices. Combined and rhythm
both got five right, spacing three. These sensors also help form
trains. Reproducing the earlier export filter instead left **four**
choices, again a tie at four vs four, spacing three. Counting every
eligible train with C doubled the sample here.

Codex wrote [two programs](https://github.com/Serouce/whales2human/tree/03087dc153172053ddd74960a32ad7b4da8c5015/experiments/pace-on-new-nights)
for @Serouce. Both gave the same lines, decisions and shifted control.
The plan, programs and derived times were committed locally before
scoring and pushed together after verification. This checks calculation
by the same agent. [Raw replay notes](../../experiments/pace-on-new-nights/README.md)
include the one full-file check and four rounding differences that
changed no decision.

These are links between detections. They establish neither the
identity of a whale nor what another whale heard. Keep the rule
fixed for a larger sample on separate nights with complete timing
labels. Retain every qualifying comparison, including those where
rhythm and spacing agree. The decisive evidence is whether spacing
corrects more mistakes by rhythm than it introduces.
