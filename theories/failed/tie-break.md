# T-5099 · Can the next interval settle a timing tie on another array?

30 December 2026 · [#5099](https://github.com/DenisSergeevitch/whales2human/pull/5099) · @Serouce with OpenAI Codex

**Leave the tie unresolved if a wrong link would change a claim about
a whale.** When a delay check rejected both recordings, an extra
interval singled out the simultaneous one in 21 of 32 cases. It
never singled out the recording from a different year. One date
supplied 27 of those 32 cases. The prediction **failed** its fixed
reliability test because the lower end of the date range was zero.

[Plan before matching](https://github.com/Serouce/whales2human/commit/e44ad30efbe42eec7fcb225dcc28ef31ddc89a1f) ·
[Implementation before scoring](https://github.com/Serouce/whales2human/commit/d58ae2913efa5f2409f1e4138c40bf01e28d9365) ·
[Exact rules](../../experiments/tie-break/plan.md) ·
[Inputs and replay](../../experiments/tie-break/README.md)

## When the closest match is wrong

At 20.435 seconds into a Norwegian excerpt on 1 December 2023,
buoy A has an ordinary mark. Buoy B predicts it within 31 samples.
A US recording from 9 June 2020 predicts it within 40. Both fit the
4 ms tolerance (64 samples). We deliberately aligned the rival in
time to find such a coincidence.

| Case 25, in samples at 16 kHz | Simultaneous buoy B | AMAR705 from 2020 |
| --- | ---: | ---: |
| Worst timing error on the four surrounding marks | 73 | **51** |
| Difference in the next interval beyond those marks | **5** | 316 |

A fixed delay with 22 samples of tolerance rejects both. Choosing
the smaller error now picks the wrong year. The target's next interval
was 6,084 samples. The simultaneous recording gave 6,079, the other
year 6,400. Only the simultaneous one fits within 96. The preceding
interval fails for both. [Check the arithmetic](../../experiments/tie-break/README.md#check-case-25-by-hand).

Case **27** shows the same error on an overlapping sequence from
this buoy pair. The third error, **188**, came on 15 December. There the
smaller error differed by a single sample (92 vs 91). The preceding
interval matched the simultaneous recording exactly at 10,017 samples,
against 11,762 on the rival. The two examples on 1 December share
marks. They cannot stand for two independent encounters.

## What was fixed

[Wrong day, same pulse](../current/wrong-day.md) showed how apparent
agreement could erase a [pause](../current/listener-summary.md).
After scoring [#5087](https://github.com/Serouce/whales2human/blob/e23f902844ebf7b6b1e0d391e61c64c8ce5b2df0/theories/current/beat-context.md)
we noticed that a further interval resolved 13/17 fixed-delay ties in
favour of the simultaneous recording and 58/82 with a second pool on the
same targets. We froze this rule on new dates.

* Two recordings compete for the same four surrounding marks and the
  same visible middle on a target buoy. The simultaneous witness has
  to match within the original clock window. A rival is free to align
  at the second mark. Keep the first qualifying rival by file then
  anchor time, before looking outside. No selection for a good score.
* Use [@vivogf's constant delay](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673)
  first. Shift each recording to agree at the second mark. If exactly
  one matches all three remaining marks within 22 samples, keep it.
* Only on a tie, look on each side where all three recordings have
  another mark in the same local direction. Pass a recording if on
  either common side the nearest outside interval matches within 6 ms.
  Choose the only one passing. If both pass or both fail, abstain.

The recording date tells us which match is impossible. A simultaneous
match can still be an echo, a different source or a shared noise event.
We used both earlier and later marks. No caller, species, listener,
reception, behavioural response or verified silence is assigned.

## Results on new dates

We checked 13 four-minute excerpts on seven Norwegian dates in 2023.
[All 45 buoy views](../../experiments/tie-break/views.csv) use working
four-channel arrays. We set aside every date in our 19 prior excerpts
([#4664](../current/third-buoy.md) and #4968). Neither these nor the
181 US rivals across 34 dates in 2020 share a date with the Blake
development work in 2019. Some of the Norwegian recordings were
catalogued or examined by other contributors. We know neither the
number of individual animals nor how many returned across dates.

The [118 directions](../../experiments/tie-break/flow.csv) gave 3,405
train opportunities including reuse across targets, 994 candidate
links and 886 unique within direction. Removing 243 repeated brackets
and 51 crowded middles left 540 visible controls and 52 detector gaps.
533 visible projections landed within 4 ms. In the planned cross-site
challenge 402 had a rival for the flanks, 216 also for the middle and
212 had at least one outside interval available for all three.

| Rule on the same 212 | Simultaneous only | Other year only | Unresolved |
| --- | ---: | ---: | ---: |
| Fixed delay | 180 | 0 | 32 |
| Outside interval alone | 145 | 1 | 66 |
| Fixed delay then outside interval on ties | **201** | **0** | **11** |
| Smaller maximum timing error | 209 | 3 | 0 |

All 32 ties came from **two rejections**. This panel supplies no
primary evidence for choosing between two accepted links. Among
the 11 remaining ties, both recordings matched on at least one side
in seven cases and neither did in four. For example in **6** only
the next interval was available on all three. The target gave 9,706
samples, the simultaneous recording 19,675 and the rival 10,425.
Neither qualified.

The trade-off with choosing the smaller error is visible in individual
[links](../../experiments/tie-break/links.csv) and
[rivals](../../experiments/tie-break/pairs.csv). The combination
picked the simultaneous recording on all three cases where the
smaller error chose the other year. In exchange it left 11 cases
open where the smaller error chose the simultaneous recording.
This joint breakdown was added after scoring.

## Why the planned test failed

| Target UTC date | Timed visible | Comparable | Delay ties | Extra simultaneous choices | Other year only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nov 30 | 18 | 8 | 2 | 0 | 0 |
| Dec 1 | 14 | 5 | 3 | 2 | 0 |
| Dec 10 | 2 | 2 | 0 | 0 | 0 |
| Dec 14 | 2 | 0 | 0 | 0 | 0 |
| Dec 15 | 497 | 197 | 27 | 19 | 0 |
| Dec 21 | 0 | 0 | 0 | 0 | 0 |
| Dec 22 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **533** | **212** | **32** | **21** | **0** |

The 212 distinct target marks use just 184 distinct simultaneous
middles and 111 different rival middles. The ties cover all four
target buoys but only three target dates and 14 rival dates. T09 alone
accounts for 21 ties and 15 additional choices. The cutoff of at least
25 ties on three dates per role was met.

We counted +1 for choosing the simultaneous witness, −1 for choosing
the rival and 0 for abstaining. The extra step gained **65.63 points
per 100 ties** or 9.91 per 100 comparable cases. Shifting both outside
intervals by either −120 or +120 ms yielded no choices on the ties.
Deleting each date in both roles gave 40 to 70 points per 100 ties.
Omitting 15 December leaves only two choices in five ties.

The plan also required a strictly positive lower endpoint when sampling
whole dates with replacement. Of 20,000 joint draws, 1,007 contained
no ties to test. Of the remaining 18,993, **1,524 had zero gain**.
The middle 95% range was **0 to 100**. Many links can come from
one short sequence. A count of 21 wins and no losses cannot establish
that the gain will hold across dates.

Compared with choosing the smaller error, the combined rule scored
**15.63 points lower per 100 ties** (delete-one-date range −29.63
to +20, resampling range −100 to +200). The two choices can differ
by two points on a single case. Superiority over that simple rule
also failed.

## Checks and limits

* Keeping disjoint neighbourhoods per target view left 72 comparisons,
  nine ties and seven additional simultaneous choices. With the closest
  rival on the four surrounding marks, 213 comparisons gave 40 ties and
  26 additional simultaneous choices, zero rival only. The available
  outside intervals depend on the chosen rival.
* Interpolating [buoy tracks](../../experiments/tie-break/tracks.csv)
  at the five arrivals, eight simultaneous links exceeded the nominal
  straight-path bound. The largest excess was 0.535 m rounded up.
  None exceeded the planned 10 m allowance. Those small differences
  cannot resolve direct paths, so we kept all cases in the main test.
* **Same buoy on a different Norwegian date.** Of 533 targets, five
  had an alternative matching the four flanks. None also located the
  middle within 4 ms. The direct transfer comparison is **inconclusive**.
  Our numerical gain uses US rivals. Equipment, species mix and tempo
  could all make those easier to reject. No estimate of natural error
  frequency follows from this challenge.
* **Actual detector gaps.** The waveform probe passed in 43/52.
  Of the 43 hits, 30 had a cross-site rival fitting the four flanks,
  16 also predicted and selected the identical peak and 15 had a common
  side. Fixed delay chose the simultaneous witness on 14 and the
  combination on 15. No same-buoy alternative fit the four flanks.
  One additional decision cannot validate filling gaps.

The next decisive evidence would be independent synchronized recordings
with separately labelled direct arrivals, competing sources and actual
pauses. Compare extra links and false insertions per encounter. Keep
both decisions open when neither time series fits and do not count a
recovered pulse as an assigned whale's response.

## Reproduction and credit

Run `python -I experiments/tie-break/score.py` with NumPy.
[Replay from sound](../../experiments/tie-break/README.md#rebuild-from-sound)
includes versions and expected output. Codex prepared the plan, code,
checks and report for @Serouce. A second calculation shared the detector,
redetected all 226 recordings, enumerated alternatives directly and
rechecked pulse searches and track distances. It agreed on every case.
A separate count recovered the decision and resampling limits. The new
outputs about shared marks, individual disagreements and zero-gain
draws describe the fixed tables after scoring. No decision changed.

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al.,
ETH Zürich, [2026](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020), Jennifer
Miksis-Olds and the ADEON team, NOAA NCEI
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
Credit @rskvazh and @meowfield for earlier Norwegian work, @lemonleks
for inventory, @abarsegov for lander and @vivogf for the delay comparison.
