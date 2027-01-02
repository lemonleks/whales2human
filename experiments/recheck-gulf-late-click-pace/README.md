# T-2730 · Late arrivals and apparent click slowing

31 December 2026 · @SeiOkami with Codex · [#5364](https://github.com/DenisSergeevitch/whales2human/pull/5364)

## 31 December 2026 correction after review

The [review of #5364](https://github.com/DenisSergeevitch/whales2human/pull/5364#pullrequestreview-6576577802) identified a mismatch with the [frozen plan](plan.md#same-opportunities-for-the-line-and-controls). The original scorer required unique reference times within each line. The plan requires them across all lines in a stretch. The detector-time check already applied to the whole stretch. The stretch-wide interpretation now governs the verdict. The original per-line score is retained below and replayable.

| Reference-time uniqueness | Retained triples, both strata | Early-miss triples | UTC dates with early misses | Line-lag matches | Displaced matches | Equal-date rates | Difference and 95% date interval |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Across all lines in a stretch | 39 | 18 | 8 | 2 / 18 | 1 / 108 | 18.75% / 1.04% | +17.71 points (−2.08 to +43.75) |
| Within each line, original | 194 | 52 | 21 | 5 / 52 | 2 / 312 | 11.90% / 0.66% | +11.24 points (−0.40 to +25.40) |

Of the 506 archive-qualified stretches, 97 had a repeated reference time somewhere in the stretch. Four already failed the original list checks. The correction excludes 93 additional stretches, leaving 16,827 interior triples before the remaining screens, down from 82,394. The corrected early-present diagnostic was 0 of 21 line-lag matches against 2 of 126 displaced checks. The corrected early-miss estimate remains inconclusive. It misses both coverage floors of 100 triples and 10 dates, and its date interval includes zero. The fixed rule and source pins are unchanged.

## Original per-line analysis

A detector report at the predicted late arrival could make the incoming inter-click interval look at least 25% longer when the detector missed the middle early peak. Five of 52 eligible gaps had such a report, versus two matches in 312 nearby displaced checks on the same gaps. The equal-date difference was **+11.24 percentage points**, with a 95% date-resampling interval of **−0.40 to +25.40**. The sample fell below the [frozen plan](plan.md)'s 100-gap minimum and the interval included zero. The comparison is inconclusive.

| Middle reference peak | Triples | Stretches | UTC dates | Matches at line lag | Matches at displaced lags | Equal-date rates, at lag / displaced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No detector report at the early peak | 52 | 26 | 21 | 5 / 52 | 2 / 312 | 11.90% / 0.66% |
| Detector report at the early peak | 142 | 34 | 29 | 32 / 142 | 5 / 852 | 12.73% / 1.25% |

The six displaced checks reuse each triple. Average within stretches, then within dates, then equally over dates. The primary component intervals were 0 to 26.19% at the predicted lag and 0 to 1.72% at displaced lags. The five target matches came from three dates, with three matches on one date. Omitting any one date puts the difference between +6.81 and +12.22 points. A 1.5 ms gate gave +11.24 points on the same 52 gaps. Shifting all search times −2 ms gave +3.54 points on 48 gaps, and +2 ms gave +8.96 points on 52.

## How the comparison was made

[#2730](https://github.com/DenisSergeevitch/whales2human/pull/2730) counted late reports following an earlier detector report. Here a separate energy peak search supplies the three reference times. It can include a peak that the neural detector missed. The first and third reference peaks both need unique detector reports. Interpolating their lags gives the predicted late time of the middle peak. We try the same matching rule at that time and at six nearby displaced times, requiring every possible hit to fall strictly between the anchors and to lengthen the incoming interval by at least 25%. A late hit with an early detector report answers the earlier copy question and appears separately in the table.

The archive checks accepted 506 of 879 published metadata rows. Core and tuning checks excluded 236, detector training exposure excluded 80, timestamp or archive joins excluded 56, and one stretch crossed midnight. Of the 506, 311 carried no published delay line and eight failed time-list validation. There were 82,394 interior triples on the remaining published lines. The most common exclusions were incompatible reference intervals (62,733), absent or ambiguous outer detector anchors (9,971) and competing early peaks (4,823). After the remaining shape, coverage, overlap and disjointness screens, 194 triples remained. All 47 predicted-lag misses in the early-miss stratum count in the denominator.

The line search and detector use the same hydrophone. Candidate matches can belong to another emitter or a different propagation path. The displaced checks estimate the local background under this selection. They cannot turn a candidate into a verified reflection, tell which animal clicked or measure a listener's response. The audit reuses the original busy stretches. Apply the same comparison to recordings with independently assigned early and delayed arrivals and enough eligible missed middles.

## Replay

```sh
python -I -B experiments/recheck-gulf-late-click-pace/score.py
python -I -B experiments/recheck-gulf-late-click-pace/score.py --uniqueness line
python -I -B experiments/recheck-gulf-late-click-pace/check.py
```

The commands use Python standard library and Git. The scorer was committed at `e9976eeb448d667a4801956f7e3e94869f71d609` before opening outcomes. The recount uses time buckets in place of binary searches and exact rational group weights. It reproduces both screens, including the corrected component rates of 3/16 and 1/96 and the original component rates of 5/42 and 5/756. The [plan](plan.md) pins the three tables and gives all timing and coverage rules.

[S1812G](../../SOURCES.md#s1812g-gulf-receivers) is the northern Gulf of Mexico Rockhopper archive from BOEM, Cornell University, WHOI and NOAA NCEI. @crimeacs produced the reused [T-2730](../../theories/current/echo-lines.md) detector and line tables. [#2349](https://github.com/DenisSergeevitch/whales2human/pull/2349) examines alternative origins of coherent lags. [#3230](https://github.com/DenisSergeevitch/whales2human/pull/3230) inserts returns into a clean observer stream. Here the late-only candidates are reports in the recorded detector list. The archive retains its original terms.
