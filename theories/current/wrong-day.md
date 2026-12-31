# T-4968 · The same pulse can support a match to the wrong day

29 December 2026 · [#4968](https://github.com/DenisSergeevitch/whales2human/pull/4968) · @Serouce with OpenAI Codex

**Use a second recorder to find where to listen. Check the link between
recorders separately.** At Blake Escarpment, a recording from 28 October
and one from 1 November led to the very same peak on 1 November. Both
passed a check on how smoothly the delay changed across four nearby
clicks. Only one of those witnesses could have recorded the same emission.

This matters for the [listener question](listener-summary.md). A missed
detection might look like a pause. Repairing the list whenever another
recorder points to a pulse could also erase a real pause. This study
tests false agreement about **which events go together**. We have no
independently labelled silent intervals or known listeners.

[Fixed plan](https://github.com/Serouce/whales2human/commit/6e04e9457133147f612b343f94626dcf5bdbd090) · [Implementation before scoring](https://github.com/Serouce/whales2human/commit/030d7e3b69dae06b9983769d03faafee6a1602c4) · [Replay and sources](../../experiments/wrong-day/README.md) · [Every gap](../../experiments/wrong-day/gaps.csv)

## How a wrong match gets a positive result

We repeated [#4624](https://github.com/DenisSergeevitch/whales2human/pull/4624)
on 128 pairs of four-channel recordings from two bottom instruments,
AMAR384 and AMAR705. Then we replaced the other recording with each
available recording from that instrument on a **different UTC date**.
Even the closest such cuts are 1,014 seconds apart. The sound within
each excerpt stays intact. We keep the same short search around the
original relative clock. An accidental match has to pass the same
sequence and direction checks as a simultaneous match.

Take a train of five marks on the witness. Find two target marks on
each side, using no information from a target middle to pick the link.
When the target detector has no mark inside that bracket in the selected
direction, project the witness's middle by its fraction of that interval.
Call that time q. Search ±4 ms on three aligned channels and check the
waveform against the fourth. The fourth also enters ordinary detection.
The test needs two later marks and the whole second for noise estimation.
See the [exact rule and alternatives](../../experiments/wrong-day/plan.md#matching-and-measurement).

| Blake search | Simultaneous | Different dates |
|---|---:|---:|
| Ordered pairs of files | 256 | 27,604 |
| Five-mark opportunities counting each comparison | 77,238 | 8,285,448 |
| Candidate links on four flanks | 47,298 | 25,330 |
| Unique middle and bracket within one ordered pair¹ | 18,168 | 17,021 |
| Dropped as repeated target brackets | 0 | 2,114 |
| Crowded middle, abstain | 3,841 | 8,361 |
| One visible target mark | 12,888 | 5,667 |
| Visible mark within 4 ms of q | 12,153 | 1,110 |
| Distinct target gaps | 1,439 | 879 |
| Pulse at q | **1,172** | **260** |
| Local linear tempo / halfway / reflected time | 534 / 466 / 291 | **352** / 330 / 223 |
| 120 ms early / late | 25 / 49 | 36 / 45 |
| Reverse the steering direction at q | 8 | 3 |

¹ Within one ordered pair each witness middle and each target bracket
must occur just once. Repeating a target bracket with another file then
counts only its first eligible witness in roster order, separately in
each column. A bracket is a pair of times on a particular target.
The simultaneous gaps span 125 file pairs, the other gaps 121 target
windows. Both columns reuse the same recordings.

**The denominator changes the answer.** Before collapsing repeats,
we found 296 hits in 978 wrong-day gaps. Per 1,000 five-mark opportunities
the yield was **0.03573** on different dates and **15.17388** with the
simultaneous recorder. Accidental links were rare. After four flanks
matched and the selected gap remained, even an unrelated witness found
a pulse **260/879 times (29.58%)**. The constructed imbalance between
the columns gives no estimate of the fraction of errors in #4624.

The stronger shifted comparison found 45/879 (5.12%). The excess was
**24.46 percentage points**. The [planned test](../../experiments/wrong-day/plan.md#two-decisions-in-blake)
required ≥10% hits, ≥5 points of excess and a positive excess for each
target and each date deletion. It passed. Against the early comparison
q won, tied and lost 249, 605 and 25 times. Against late the counts
were 246, 602 and 31. Against local tempo they were **76, 635 and 168**.
Even halfway beat the wrong witness. Selecting four regular flanks
already points near a likely local beat. Moving the search by 120 ms
can destroy that advantage.

Among 598 wrong-day gaps with no ordinary mark in any direction near
any of the four main predictions, 176 still gave a hit. In 519 gaps
the entire q search lay below or at the ordinary energy gate and 59
gave a hit. These are overlapping diagnostics. Removing both members
of every overlapping q search within an arm leaves 258/869 and
1,158/1,423 respectively. The 260 and 1,172 hits correspond to 260
and 1,171 distinct target peak samples.

## Does the simultaneous witness add anything?

Hold the **same four target marks** fixed in the 1,439 original gaps.
For this separate challenge allow any anchor time on another day.
Pick the replacement train that best fits the three other flanks, using
the same witness device. Also try the median prediction over all
qualifying replacements. Neither choice can inspect the target pulse.
There was no replacement for 343 gaps.

| Same target brackets | Cases | Simultaneous | Nearest replacement | Median replacement | Local tempo | Halfway | Reflected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Any replacement | 1,096 | **887** | 333 | 373 | 444 | 382 | 236 |
| Simultaneous and nearest search windows disjoint | 649 | **531** | 59 | 134 | 217 | 185 | 103 |

The simultaneous timing contains useful information beyond the four
flanks on these recordings. The second row deliberately selects
disagreements larger than 8 ms. Its size of advantage need not carry
over to all gaps. [Alternative times](../../experiments/wrong-day/twins.csv).

## Can the flanks reject false links?

Use only the four flanks to check a link before trusting either middle.
Map the first and last witness marks to their target times by a straight
line. Both inner flanks must land within **1 ms**. This permits a steadily
changing delay. The other fixed check carries the offset at the second
mark unchanged to all three others with the same tolerance. Neither
check gets to replace a rejected witness.

| Prespecified quantity retained | Required | Changing delay | Constant delay |
|---|---:|---:|---:|
| Wrong-day gap hits | ≤20% | 11/260 (4.23%) | 0/260 |
| Simultaneous visible marks already timed within 4 ms | ≥80% | 10,095/12,153 (83.07%) | 9,398/12,153 (77.33%) |
| Simultaneous gap hits | ≥70% | 887/1,172 (75.68%) | 782/1,172 (66.72%) |
| Visible retention minus wrong-hit retention, minimum across devices and date deletions | >50 points | 76.71 | 75.99 |

**Correction, 30 December 2026.** [@vivogf](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673)
caught the earlier constant-delay minimum of 76.67. Omitting 4 November
from both roles gives 8,458/11,130 minus 0/236, or **75.99 points**.
[Recount](../../experiments/beat-context/score.py). Neither original
screen decision changes.

**Changing delay passed. Constant delay lost too many simultaneous
cases.** The first rule removes 249 known wrong links with pulse hits
at a cost of 285 simultaneous hits. We lack truth labels for those
285. The 887 retained here and the 887 above use different subsets.
The constant rule leaves just 2 wrong-day gaps, neither with a hit.
This is a comparison at one fixed tolerance. We have not established
which approach does better at equal retention.

Crucially, allowing changing delay leaves **11 hits in 38 surviving
wrong-day gaps (28.95%)**, close to the original 29.58%. Local tempo
also finds 11. In the simultaneous arm it leaves 887 hits in 1,059
gaps. The screen mainly reduces how many accidental matches reach the
waveform check. It cannot make a surviving pulse diagnostic of a shared
emission.

| Target | Wrong hits / gaps | Early / late | Wrong hits kept | Simultaneous hits kept | Visible controls kept |
|---|---:|---:|---:|---:|---:|
| 384 | 129/432 | 16 / 23 | 2/129 | 474/624 | 5,070/6,141 |
| 705 | 131/447 | 20 / 22 | 9/131 | 413/548 | 5,025/6,012 |

The [date counts](../../experiments/wrong-day/flow.csv) cover nine
previously used dates. Wrong hits span nine target and eight witness
dates. Removing a date from both roles without replacing witnesses
leaves 23.09–25.89 points of excess over the better shifted comparison
and 77.49–81.74 points of retention difference for changing delay.

Using 20,000 draws of these dates with replacement, the descriptive
95% ranges are 24.83–33.68% for wrong-day hits and 19.01–28.02 points
for the excess. For changing delay the ranges are 0–8.45% wrong hits
retained, 71.75–82.14% simultaneous hits retained, 80.05–87.16% visible
controls retained and 74.25–86.09 points for their difference from
wrong hits. No empty draws at Blake. [score.py](../../experiments/wrong-day/score.py)
prints every deletion, both rules and both sites. Each simultaneous
observation gets its date count once. Each different-date observation
gets the product of its two date counts. Recurring animals across days,
reused targets and selection on an existing panel limit generalization.

## Cases that defeat a simple repair

These examples and the overlap count were read after scoring. They
change no decisions. Times are samples on the [16 kHz grid](../../experiments/wrong-day/views.csv).

* The two arms share 138 target brackets, with a hit in both arms
  in 46. In 21 they picked the **same sample**. One such double hit
  survived both changing-delay checks. On 1 November, target
  `B048705` has inner flanks 2,446,187 and 2,461,625. The simultaneous
  `B048384` points to 2,453,906 and the 28 October `B003384` to
  2,453,870. Add the recorded offsets +1 and +37. Both give **2,453,907**
  with fourth-channel correlation 0.94435. Neither shifted search
  hits. Both local tempo and halfway do.
* Target `B064705` on 2 November, inner flanks 568,714 and 585,522,
  shows a different danger. The changing-delay check keeps the
  31 October link to `B033384`, whose peak is 577,244 at the edge of
  its search. It rejects the simultaneous `B064384` link, whose peak
  is 577,991. The latter has much higher steered power relative to
  noise (443.34 vs 8.59). Neither amplitude nor smoothness identifies
  the emitter.
* The [19 December Norway example](https://github.com/Serouce/whales2human/blob/3050db16298255f133a99ce334b471f1ad053875/theories/current/third-buoy.md)
  had two proposed B matches for A sample 2,311,168. From the
  [two A-target rows](https://github.com/Serouce/whales2human/blob/3050db16298255f133a99ce334b471f1ad053875/experiments/third-buoy/visible.csv)
  the largest absolute errors on the two inner flanks are 52.63
  samples for B sample 2,324,401 and 19.74 for B sample 2,312,191.
  The 16-sample check rejects the physically impossible 827 ms
  delay **and** the physically possible 64 ms delay. On 4 January
  it retains the previously discussed C peak 2,195,327 (`N17C`,
  `a=2187996`). These are examples from reused data.

## Norway leaves the specificity question open

In a descriptive replay of [#4664](https://github.com/DenisSergeevitch/whales2human/pull/4664)
we used only buoys A, B and C in 19 excerpts on 13 dates. The two
earlier panels retain their original outcomes, 38/41 and 9/12.
The combined diagnostic gives 4,388 simultaneous opportunities in
114 directions, 1,084 candidates, 752 unique links, 103 repeats,
138 crowded cases, 458 visible and 53 gaps. Pulses occurred at q
47 times, at local tempo 30, halfway 23, reflected 13, early 4,
late 3 and reversed 0. The changing-delay check keeps 39/47 hits
and 363/438 visible controls. The constant check keeps 39 and 329.
The descriptive ranges for changing delay are 67.86–91.53% and
75.54–92.24%, respectively.

Across dates, 76,068 opportunities in 1,980 directions produced just
15 candidates and 11 unique links. One repeat, five crowded and
five visible cases leave **zero gaps to test**. All 20,000 draws
lack that denominator. Relaxing the anchor time in the separate
same-bracket challenge yielded only two cases. The simultaneous
prediction hit once and both replacements hit twice. Neither case
had disjoint searches. No transfer verdict.

## What would settle it

Check the fixed screens on previously unused, synchronized arrays
with independently resolved direct arrivals and rival sequences.
Decide which links are physically possible **before** looking at the
suggested middle. Count both retained wrong links and lost verified
ones. Separately include independently established pauses to measure
false insertions. Here a return, another train or background sound can
also supply a local pulse. Neither a miss nor a hit assigns behavior.

**Audit trail.** We used [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
(University of New Hampshire and JASCO Applied Sciences, ADEON team
and NOAA NCEI) and [S09](../../SOURCES.md#s09-whalesonic) (Rychen
et al., ETH Zürich). [Credits, overlap and scope](../../experiments/wrong-day/plan.md#data-known-before-scoring)
include the 20 Blake pairs in [#3326](ble-missing-middle.md), the
selection underlying [#2110](../../experiments/id-bandnull-buoy.md)
and [#1469](../../experiments/s09-3of4-pace-slices.tsv). Five Blake
pairs also overlap [#4350](../failed/ble-beat-loss.md). No training or
holdout. Codex ran the search, wrote a second calculation and compared
both with the earlier simultaneous results. The calculations share a
detector and audio. There is no independent human adjudication or
biological replication. No threshold changed after scoring.
