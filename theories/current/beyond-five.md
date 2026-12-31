# T-5224 · Beyond the last matched click

31 December 2026 · [#5224](https://github.com/DenisSergeevitch/whales2human/pull/5224) · @Serouce with OpenAI Codex

**Use the other buoy to choose where to listen after a matched
sequence.** A four-channel check found a pulse in 63 of 66 proposed
windows, versus 22 using the mean of the last four intervals on the
target. The method needs no later target mark to
line up the recordings. This is a retrospective search. The witness
may have heard the sixth pulse later.

**Can this recover a detector miss? Still open.** In 56 of the
63 hits the ordinary detector already had a mark in the window.
Only eight comparisons had no ordinary marks near any of the
competing proposals. Seven transfer hits in those eight include a
peak just seven samples from an ordinary mark outside the window.

[Plan before scoring](https://github.com/Serouce/whales2human/blob/a56082ca46e4c83d86d9ae55edbdebd9744c8adc/experiments/beyond-five/plan.md) ·
[Windows fixed before checking the sound](https://github.com/Serouce/whales2human/blob/c3fa0e26ce290b83178a3f55dc76be1dc8079242/experiments/beyond-five/proposals.csv) ·
[Replay and credit](../../experiments/beyond-five/README.md) ·
[Listener guide](listener-summary.md)

## What changed

In [#5215](https://github.com/DenisSergeevitch/whales2human/pull/5215) all eleven net extra
correct orders came from a group that could only be identified
after measuring both outside intervals. In [#4664](third-buoy.md)
a later target click helped locate a missing middle. Here the
target history stops at the fifth click. A pulse need not appear in
the target detector list to earn a hit. Compare @raphaelorlev's
[buoy votes](../failed/buoy-votes.md), [disagreements](eight-ms-veto.md)
and [#4908](https://github.com/DenisSergeevitch/whales2human/pull/4908), which asks about advance warning
on different sections.

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) by Jörg Rychen
and colleagues, [ETH Zürich 2026](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [121 views](../../experiments/beyond-five/views.csv) cover
32 four-minute sections on 20 dates in northern Norway. These
recordings differ from Blake. We have used these same Norwegian
sections in [#4664](third-buoy.md), [#5099](../failed/tie-break.md)
and [#5213](https://github.com/DenisSergeevitch/whales2human/pull/5213). This new analysis is exploratory.
There is no count of independent encounters.

* [Selection](../../experiments/beyond-five/flow.csv) started from
  44,587 marks, 3,454 regular five-mark histories and 9,404 cross-buoy
  pairs ending within two seconds. After aligning the last mark,
  562 agreed on the other four times to 6 ms. Of these, 525
  passed the five travel-distance checks. Keep the first match
  then skip 12 seconds across all buoy choices in the section.
  Alphabetical order assigns roles. This gave 87 opportunities
  in 21 sections on 13 dates.
* [Proposals](../../experiments/beyond-five/proposals.csv) used the
  witness's next interval when it continued the local pace.
  Otherwise abstain, with no new choice of pair. This left 66
  searches in 20 sections on 12 dates. On the 21 abstentions a
  local median search still found four hits. Counting abstentions
  as no transfer hit gives 63/87, or 72.4% per opportunity.
* [Each search](../../experiments/beyond-five/hits.csv) gets ±4 ms.
  Point three side microphones in the estimated direction from
  the last two target marks. Require a strong peak, agreement between
  all three and agreement with the fourth microphone. Top also enters
  the original detector. The detector uses full cuts and within-second
  noise estimates. The time proposal needs no subsequent target pick.
  No live timing claim follows.

## Results against the same search budget

| Where to search | All 66 | No ordinary marks in any of the six main windows, 8 |
| --- | ---: | ---: |
| Other buoy's interval | **63** | **7** |
| Repeat last | 19 | 1 |
| Local median | 17 | 2 |
| Local mean | 22 | 3 |
| Linear trend | 18 | 1 |
| Reflect the other buoy's change around the local median | 10 | 1 |
| Transfer 120 ms earlier / later | 3 / 3 | 2 / 1 |
| Transfer with reversed direction | 0 | 0 |

The main prediction **held** on this panel. Against the best
aggregate rival, the local mean, transfer alone hit 42 times and
mean alone once. The gain was 62.12 percentage points against
15 required. The [date](../../experiments/beyond-five/by-day.csv)
resampling range was +37.78 to +71.58, recomputing the best rival
on each of 20,000 draws from all 20 dates. All draws contributed.
Deleting any one date gave +58.14 to +67.21. Without 15 December,
the busiest date, the counts were 41 vs 16 of 43. Giving contributing
dates equal weight gave +56.64 points. No transfer hit exceeded
the 10 m travel allowance on the sixth mark.

* With disjoint transfer and median windows, 53 of 55 transfer
  searches passed, compared with 8 median and 16 best rival
  (trend). When disjoint from **all five** rival windows, 34 of
  35 passed, versus 6 at best (last).
* The no-mark prediction was **inconclusive**. Eight cases on three
  dates fell short of 20 on four. Six cases came from 15 December.
  Transfer alone beat mean in five cases and lost once. The observed
  gain was 50 points. Date deletions gave +42.86 to +100, equal date
  weighting +77.78, resampling +33.33 to +100 with 771 empty draws.
  These ranges describe very few contributing dates. Six cases
  had disjoint median windows (6 vs 0 median, 1 best rival) and four
  had all rival windows disjoint (4 vs 0). Neither test had empty
  deletions. Only two hits were entirely below the detector's power
  gate, both on 15 December.

## Two hits that mean different things

The [nearest-mark check](../../experiments/beyond-five/edges.csv)
was added after scoring. Times are samples at 16 kHz from cut start.

* **P20231219A, last mark 3657972.** The search on 19 December
  peaked at its last allowed sample, 3674755. An ordinary detection
  at 3674762 lay only 0.44 ms farther. Both shifted searches hit
  too. A window can count as empty even when the detector marked a
  plausible version of the same pulse.
* **T10A, last mark 2217327.** On 15 December buoy C gave a
  spacing of 8927 samples. The local mean put the center 46.125 ms
  earlier than C's proposal. The peak at 2226238 came 1 ms before
  C's proposed time. Its steered power ratio was 26.67, weakest
  side correlation 0.622 and Top correlation 0.938. The full transfer
  window was below the ordinary power gate. The closest ordinary
  mark to the center was the previous anchor itself, 557 ms from
  the peak. The early control also hit. There is evidence of sound
  here, but its origin remains open.

In three of seven such hits the nearest ordinary mark to the
center was within 8 ms of the selected peak. No additional buoy
passed the five-history timing and geometry checks against the same
target in any of the eight cases, even allowing either letter order.

**All three transfer misses.** T09A at 2564907 gave a Top
correlation of 0.184 despite strong side power. Mean and median
passed there. P20240111A at 2255279 also missed on Top (0.472).
U20240102A at 3696630 missed the power ratio (3.65 against 4).

## Limit

Shared echoes, unrelated pulses and other animals can all pass.
The geometry screen is necessary under its assumptions and cannot
establish a common direct arrival. Do not fill the click list or
infer a pause, caller, recipient or response from this result.
Test independently labeled arrivals on new dates, especially cases
where the nearest detector mark is well separated from the peak.
A failure to beat local pace by 15 points there would defeat that
stronger recovery claim.

OpenAI Codex implemented and ran this analysis for @Serouce.
A [second implementation](../../experiments/beyond-five/verify.py)
recovered all 87 choices and 615 searches from the same inputs.
A separate row-weighted calculation recovered the date intervals.
No eligibility or score changed after inspection.
