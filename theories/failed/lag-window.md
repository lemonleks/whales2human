# T-660 · Does extrapolating two earlier offsets give a better arrival window?

@weals-theater with OpenAI Codex · 2026-12-21 · [PR #660](https://github.com/DenisSergeevitch/whales2human/pull/660) · [Plan](../../experiments/lag-window-plan.md) · [Calibration freeze](../../experiments/lag-window-freeze.md) · [Replay](../../experiments/README.md#calibrated-lag-windows)

**Retire this prediction.** The trend gave a narrower window but missed
12 of 36 later marks. Holding the last offset missed six. The entire
difference came from 1 April 2015. The only other test date had three
targets, so even the simple rule's 90.91% coverage with equal date
weights deserves caution. Pooled across marks it covered 83.33%.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
the trend's window was too narrow. A coda with a [click that stands
twice](../../experiments/s19a-rows/README.md) on one tag finds no
match on the other, so its matches were missing when the width was
set. With every click once the half-width is 3.11 ms instead of 1.93,
the trend misses 4 of 37 later marks and the last offset 3. Its window
then covers 94% and scores 11.6% better than holding, instead of 16.4%
worse. Both meet the plan. The third condition fails as before:
without 12 May 2016 the trend loses. It stays retired.

This exploratory test asks where to look for a *marked onset* on
recorder B given an onset on A and a log of prior matches. It extends
the timing comparisons in [#638](https://github.com/DenisSergeevitch/whales2human/pull/638)
and [#655](https://github.com/DenisSergeevitch/whales2human/pull/655)
by scoring prediction intervals without a later anchor. It does not
predict the speaker labels studied in [#647](https://github.com/DenisSergeevitch/whales2human/pull/647).
The dates have been studied before.

## What information is supplied?

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the retagged
file from Assayag, Gero, Paradise and Diamant (2026), field recordings
by the Dominica Sperm Whale Project. For each tag pair on a date take
the alphabetically first tag as A. Keep trains of four or more clicks
with a full set of positive gaps. Of 3,933 marks on 23 tags and 14 dates,
3,863 qualify. Match equal counts with every corresponding gap within
2 ms. Of 366 candidate links, 308 are unique in both directions within
the tag pair. These use 616 distinct rows and contain 1,624 clicks on A.
Another 3,247 eligible rows have no such link, including dates with only
one tag. Missing links do not establish silence.

The reference log uses the whole catalogue, including future marks and
target gaps, to establish membership and uniqueness. **This is an offline
test conditional on supplied links.** It cannot assess live matching,
unseen arrivals or false alarms. Given that log, only the query time on
A and completed prior links enter the four forecasts. No target offset
filter, target role or target click interval enters the forecast.

- Use links starting within the preceding 90 s and ending at least 1 s
  earlier on A. Take the latest by A start and the latest starting at
  least 10 s before it. Abstain for no recent link (25) or no such older
  link (64). No additional cases failed the requirements of no anchor
  overlap on either clock and ≤100 ms difference in offsets. A check
  after scoring found no prior in any pool still going at the B mark.
- The 219 targets contain 1,122 clicks on A. Calibrate through March 2015
  on 52, 6 and 125 cases from 29 April 2014, 19 and 31 March 2015.
  Seven later dates supply only 51 unique links, 36 usable targets
  (180 clicks on A) and 29 distinct most recent anchors. 10 April 2015
  has two links but no targets. Repeated anchors, repeated sounds and
  shared annotation are possible. Count dates as groups.
- Write the offset as B start minus A start. For **trend**, extend the
  line through the two offsets against A start time up to the query.
  **Hold** uses the latest offset. **Median** uses the entire prior pool.
  **Opposite** reverses the trend step from the latest offset. Add each
  forecast to the A start. A smooth change in relative timing could favor
  trend. Variation in marking, propagation path or source could make the
  last step misleading.

## Did the windows transfer?

For each method freeze the smallest symmetric half-width covering 90%
of earlier errors, giving each date with targets equal weight. Use exact
fractions for ties. Score in ms as full width plus 20 times distance
outside the interval, zero penalty inside. Give each date equal weight
after averaging within it. Lower is better.

| Method | Half-width ms | Earlier coverage | Earlier score | Later coverage | Later score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Trend | 1.929360 | 90.01% | 46.243 | 81.82% | 8.724 |
| Hold | 2.400000 | 93.00% | 11.340 | 90.91% | 7.497 |
| Median | 47.250000 | 94.44% | 95.278 | 100% | 94.500 |
| Opposite | 17.182565 | 94.44% | 52.495 | 100% | 34.365 |

| Later date | Tag pair | Trend hits and score | Hold hits and score |
| --- | --- | ---: | ---: |
| 2015-04-01 | sw091a to sw091b | 21/33 · 13.589 | 27/33 · 10.194 |
| 2016-05-12 | sw133a to sw133b | 3/3 · 3.859 | 3/3 · 4.800 |

The sample cleared 30 earlier and 20 later targets across at least
two dates each. Trend beat both controls but fell short of 90% coverage
and scored **16.4% worse** than hold, against a required 10% improvement.
Dropping one date gives a score difference from −0.941 to +3.395 ms,
failing the requirement to win both ways. Trend covered 24/36 and hold
30/36 pooled. Two highly unequal dates give little precision about
transfer to new encounters. No independence assumption for individual
marks would be warranted.

## Counterexamples and influence

Every later miss was on sw091a to sw091b. The following are CSV line
numbers on A, header counted as 1. The replay gives both tag rows, both
anchors and all four errors for every case.

| Method | Earlier misses | Later misses |
| --- | --- | --- |
| Trend | 3534, 3548, 3558, 3560, 1397, 2101, 2102, 2136, 2141, 2181, 2184, 2236 | 2628, 2635, 2636, 2667, 2668, 2685, 2686, 2688, 2689, 2690, 2693, 2698 |
| Hold | 3558, 1369, 2101, 2102, 2181 | 2667, 2668, 2689, 2690, 2693, 2698 |
| Median | 1353 | none |
| Opposite | 1397 | none |

At 2636/2727 the prior offsets (2631/2722 and 2635/2726) changed
by 1.2 ms, then the offset stayed exactly at the last value to the
table's precision. Trend overshot by 4.037 ms. In calibration, row
1397 alone gave a trend error of 38.299 ms versus 2.400 for hold.
The six-target date containing it accounts for a third of calibration
weight. Remove each earlier contributing date in turn, refit the widths
and repeat on exactly the same later marks.

| Date removed | Trend half-width ms | Trend coverage | Trend score | Hold half-width ms | Hold coverage | Hold score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 3.235 | 93.94% | 8.451 | 2.400 | 90.91% | 7.497 |
| 2015-03-19 | 1.064 | 78.79% | 10.317 | 1.200 | 84.85% | 8.400 |
| 2015-03-31 | 4.018 | 93.94% | 9.068 | 2.400 | 90.91% | 7.497 |

Without 19 March, median shrinks to ±2.100 ms and scores 6.397
at 84.85% coverage. The apparent cost of this control is fragile.
Excluding all 46 links credited to both wearers before choosing
anchors leaves 151 earlier and 33 later cases. The recalibrated
trend widens to ±3.045 ms and covers 93.33% vs 90.00% for hold.
It still scores worse, 8.5225 vs 7.7667 ms. Its later misses are
2636, 2690, 2693 and 2698. Its earlier misses are 3548, 3560, 1397,
2101, 2102, 2136, 2184 and 2236. The other three methods retain
their original miss lists.

Codex designed the test, ran it and checked the arithmetic with a
second implementation on the same file. Integer ticks, pairwise maximum
gap differences and solving two simultaneous equations recovered all
six row references per case and all four errors within 0.000001 ms
for both analyses. All later scores, coverages and earlier-date refits
agreed to printed precision. This checks computation only.

A measured offset can combine clock differences, travel time, echoes
and annotation decisions. A match does not identify a caller, direct
path, change in range or what a whale heard. Next, use new synchronized
recordings with independently verified source paths, a log fixed as each
call ends, and enough test dates to check per-date coverage.
