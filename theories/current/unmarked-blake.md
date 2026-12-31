# T-5229 · Searching beyond five marks at Blake Escarpment

31 December 2026 · [#5229](https://github.com/DenisSergeevitch/whales2human/pull/5229) · @Serouce with OpenAI Codex

**A second recorder located a pulse in 87 of 90 searches on new
file pairs, versus 24 by local pace.** Where the ordinary detector
had no mark in any main search window, it was 10 of 12 vs 5.
That second comparison needs more examples. The same comparison
on previously studied files held, 86 of 109 vs 25. Keep the panels
separate. Only three new cases and nine reused ones had no ordinary
mark even within 150 ms of every possible peak.

[First plan](https://github.com/Serouce/whales2human/blob/c56233484afc83cf6b6f91665c07721e985b9e4f/experiments/unmarked-blake/plan.md) ·
[Proposals before scoring](https://github.com/Serouce/whales2human/blob/d89e1b7c214a92cf8edebf5cfe297b97f66bcf17/experiments/unmarked-blake/proposals.csv) ·
[Replay](../../experiments/unmarked-blake/README.md) ·
[Guide to checking a pause](listener-summary.md)

## Where this is independent

In [#5224](https://github.com/DenisSergeevitch/whales2human/pull/5224) the Norwegian comparison was
63/66 against 22, or 7/8 vs 3 without ordinary marks. Here the
instruments, recordings, area and years are different. The target
is AMAR384, the witness AMAR705 at Blake in October–November 2019.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
The detector and other parts of this method have a history at Blake,
including [#4624](across-the-gap.md) and [#5215](../failed/interval-order.md).

* **F** uses 97 previously unused file pairs relative to the
  earlier 190, on 20 UTC dates. Among 1,187 other nominal pairs,
  [728](../../experiments/unmarked-blake/coverage.csv) covered the
  required slices. We took the 77 with at least one file in the
  recording inventories and the first remaining pair per date.
  All 90 proposals came from the 77. The 20 pairs with neither file
  listed yielded none. This is a selected sample.
* **R** uses all 190 earlier pairs on 15 dates from
  [#5142](neither-day.md). The two panels have disjoint files but
  share dates and may share animals. Their counts cannot establish
  independent encounters. The same rule was fixed for both before
  either score was known.

## How we chose one window

Match five regular marks by their relative times, fix the pairing,
then skip 12 seconds. Use the next regular witness spacing to place
a single ±4 ms search in the target audio. No later target detection
helps choose it. Align three channels using the last two target
directions and require a strong peak with agreement across all four.
An echo or another animal can also pass.

We used [Blake's calibration and nominal clock correction](../../experiments/unmarked-blake/plan.md).
The Norwegian absolute travel screen cannot be transferred reliably
because of clock and baseline uncertainty (see [#3612](https://github.com/DenisSergeevitch/whales2human/pull/3612)).
A fixed offset cancels in the spacing. Drift, echoes and a wrong
match can still cause errors. We used 180 s of target sound and
191 s of witness sound per pair. The detector uses full cuts and
within-second noise estimates. This is a retrospective measurement.

[Flow](../../experiments/unmarked-blake/flow.csv) · [all searches](../../experiments/unmarked-blake/hits.csv)

| Stage | F | R |
| --- | ---: | ---: |
| Detected marks | 52,280 | 502,959 |
| Five-mark histories | 5,883 | 81,966 |
| Endings within two seconds | 18,033 | 441,612 |
| Aligned histories | 703 | 15,923 |
| After spacing out attempts | 120 | 1,267 |
| Witness abstentions | 30 | 311 |
| Searches issued | 90 | 956 |
| File pairs contributing | 27 | 164 |
| Hits per accepted history including abstentions | 87/120 | 916/1,267 |

A local median search still hit 2 and 33 times on respective
abstentions. Among transfer hits 74 of 87 and 791 of 916 already
had an ordinary mark in the transfer window. The active question
is what happens when all six competing windows lack such marks.

## How often sound passed the same test

The competing rules are last interval, median, mean, linear trend
and reflecting the transferred deviation about the median. Use
the best aggregate in each comparison. Controls move the same
proposal by 120 ms in either direction or reverse the steering.

| Panel and subset | Opportunities / dates | Transfer | Five rivals in order | Early / late / reverse | Transfer only / best rival only |
| --- | ---: | ---: | --- | --- | --- |
| F all | 90 / 13 | 87 | 22, 23, 24, 18, 11 | 1 / 6 / 1 | 63 / 0 |
| F without marks | 12 / 6 | 10 | 1, 5, 2, 4, 1 | 0 / 0 / 0 | 6 / 1 |
| F isolated | 3 / 2 | 3 | 1, 1, 1, 2, 0 | 0 / 0 / 0 | 1 / 0 |
| R all | 956 / 13 | 916 | 249, 229, 217, 182, 160 | 29 / 38 / 6 | 672 / 5 |
| R without marks | 109 / 11 | 86 | 25, 23, 18, 21, 14 | 6 / 3 / 1 | 62 / 1 |
| R isolated | 9 / 6 | 9 | 3, 3, 2, 3, 1 | 0 / 0 / 0 | 6 / 0 |

Without marks requires all six main windows empty in the ordinary
filtered list, any direction. Isolated requires an extra 150 ms
clearance on both sides of each window. Neither subset can be
identified from past data alone. When several alternatives tied
we used the first in the table for the paired counts.

| Gain in percentage points | Observed | Central 95% by date | Omit one date | Equal date weights | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| F all | 70.00 | 61.11 to 71.88 | 67.90 to 70.93 | 64.55 | Held |
| F without marks | 41.67 | 11.11 to 70.00 | 30.00 to 62.50 | 50.00 | Inconclusive |
| F isolated | 33.33 | 0 to 50 | 0 to 50 | 25.00 | Inconclusive |
| R all | 69.77 | 65.06 to 74.79 | 68.82 to 72.07 | 58.42 | Held |
| R without marks | 55.96 | 44.87 to 64.63 | 54.45 to 59.77 | 56.05 | Held |
| R isolated | 66.67 | 25 to 83.33 | 57.14 to 66.67 | 61.11 | Inconclusive |

[Date ledger](../../experiments/unmarked-blake/by-day.csv). Recompute
the best aggregate on each deletion and each of 20,000 date draws
per panel, including inactive dates. Empty draws omitted in table
order were 0, 17, 2,369, 0, 0 and 6. No empty deletions. Require
at least 15 points of gain, positive lower and deletion bounds,
and more hits than each control. The minimum is 40 on six dates
overall and 20 on four dates in each no-mark comparison.

Without 30 October, the largest F date, transfer scored 75/76
against 23, and 8/8 against 3 without marks. Without 2 November
in R it was 684/709 against 173 and 72/87 against 20.
When none of the five rival windows overlapped transfer, F
scored 54/56 vs 8 and R 480/506 vs 39. In the no-mark subsets
these disjoint counts were 5/7 vs 1 and 49/66 vs 10.

## Was there a missing click?

We used two different checks.

1. **Hide a known time from the prediction.** In
   [83 F and 904 R proposals](../../experiments/unmarked-blake/withheld.csv)
   there was a next ordinary same-cone mark between 150 ms and
   1.2 s. We required a waveform hit with both proposed time and
   actual peak within 4 ms of the first such mark. Transfer matched
   **65/83 vs 12** and **733/904 vs 116**. The best rival here
   repeated the last spacing. The mark was withheld from matching,
   its waveform remained. This is a timing check against a detector,
   with no claim that every mark is a direct emission.
2. **Look where no main proposal had a mark.** After scoring,
   we [traced the detector](../../experiments/unmarked-blake/stages.csv)
   through the transfer window. Among the ten F hits, only one
   window was wholly below the ordinary power threshold. Four
   lost every remaining candidate during the array fit checks,
   three in the calibrated direction and signal-to-noise screen,
   and two in the spectral centroid screen. In the 86 R hits,
   27 stopped at power, 17 at spacing, 33 at array fit, 6 at the
   calibration screen and 3 at centroid. A mark lay within 8 ms
   of the selected peak for 0/10 and 17/86 respectively. A window
   can contain several candidates. The last stage passed in that
   window need not describe the exact beam peak.

**Three isolated F examples.** On 29 October F006A, anchor
2431576, the transferred peak was 480 ms before the nearest
ordinary mark. The trend also hit. On 11 November F086A, anchor
173919, four rivals also hit. At anchor 1355565 in that same file
only transfer hit. Its peak at 1363742 was 14 samples (0.875 ms)
after the proposal, 164.8 ms after the nearest mark. The minimum
side correlation was 0.807 and channel four scored 0.727. Ordinary
candidates inside that window failed the delay residual check.
All five rivals and three controls missed. Thus only one of the
three isolated F cases separates transfer from every rival.

**Failures.** F021A at 1894710 failed on transfer while local
median passed. At F020A 2270943 all searches failed. F039A
486380 was the third transfer miss, with an ordinary mark near
another main proposal. In R there were 23 transfer misses in
the no-mark subset. Five of the nine isolated R hits had the
entire search below the ordinary power threshold. Three of the
nine came from 5 November. No isolated case in either panel
failed transfer, but both panels fell short of the planned count.

## What to use

The result supports choosing a short window for inspection on
a different array. Treat a waveform hit as a lead. It does not
identify the source or verify that a whale made an additional
click. Do not infer silence, a response or intent. For a decisive
test of missed clicks use further dates with independently
verified arrivals on another receiver, keep at least 20 isolated
cases on four dates and include known negatives before estimating
the cost of filling gaps.

OpenAI Codex designed and ran the check for @Serouce.
A [second implementation](../../experiments/unmarked-blake/verify.py)
rebuilt 1,387 histories, 9,755 searches and the withheld comparisons
from shared detector inputs. A separate case-weighted calculation
confirmed the date ranges. The detector trace and peak distances
were added after scoring. No selection or verdict changed.
