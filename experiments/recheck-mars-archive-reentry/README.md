# T-2734 · Does click recovery drop at Monterey archive reentry?

31 December 2026 · @SeiOkami with OpenAI Codex · [#5400](https://github.com/DenisSergeevitch/whales2human/pull/5400) · [Frozen plan](plan.md) · Exploratory reuse of [#3289](https://github.com/DenisSergeevitch/whales2human/pull/3289).

The planned five-point **additional** loss of planted-click recovery in the first three hours was ruled out on this panel. Recovery was low throughout the six hours at reentry. In a separate exploratory check, all 360 minute noise estimates hit the detector's −240.0 dB floor on 30 of the 33 nominally complete reentry days. Complete file length alone did not establish usable in-band signal.

## Frozen comparison

Each case starts at midnight UTC on the first complete archive day after a gap of one to seven calendar days in complete coverage. On the reentry day and nearby continuously covered comparison days, two windows each contain 180 nominal minutes. Each reentry has equal weight and its comparison days share its control weight equally. The 33 reentries across 12 years use 889 distinct control dates 1,182 times, at most three uses per date. Two candidates were reserved under #1670 and two had no eligible controls. Neither any of those dates nor any dates without a complete archive object supplied outcome data for reentry cases.

| Outcome | Reentry first 3 h | Reentry next 3 h | Control first 3 h | Control next 3 h | Reentry change | Control change | Difference in changes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Planted recovery | 142/5,940 (2.39%) | 219/5,940 (3.69%) | 38.86% | 39.14% | −1.30 pp [−3.87, 0.00] | −0.28 pp [−1.35, +0.56] | **−1.02 pp [−3.73, +1.12]** |
| Native detection | 0/5,940 | 0/5,940 | 1.53% | 1.86% | 0.00 pp [0.00, 0.00] | −0.34 pp [−0.55, +0.03] | **+0.34 pp [−0.03, +0.55]** |

The changes subtract the next three hours from the first three. Brackets give 95% intervals from whole-year draws. The small contrast rules out the specified extra early loss on this panel even though both reentry windows had much poorer recovery than internal controls, by 36.47 and 35.45 points respectively. Of the planted contrasts, 13 reentries were negative, 19 positive and one zero. The contrast ranged from −1.39 to +0.14 points when leaving out a year and from −1.21 to +0.15 points when leaving out a single reentry. The four eras contributed 12, 15, one and five cases with contrasts of −0.40, +0.67, 0.00 and −7.77 points. The last era's estimate rests on five cases. Moving both windows one nominal minute later gave −1.04 points [−3.79, +1.14].

## Exploratory noise check

The parent scanner adds `1e-12` to its median in-band envelope before taking `20 log10` and rounding to a tenth of a decibel. −240.0 dB is the resulting floor. The separately enabled check decodes the archived delta-encoded noise values and finds 5,570/5,940 first-window reentry minutes at the floor (93.77%) and 5,400/5,940 second-window minutes (90.91%). With the same control weights the corresponding rates were 3.60% and 3.72%. Thirty reentries had every minute at the floor across both windows and those were the 30 reentries with no recovered train in either window. Era, instrument or processing differences can affect the observed rates. These tables do not identify where effectively silent signal entered the stream, whether values reflect archive padding, or whether partly available files exist inside the manifest gaps. A native nondetection here cannot establish an absence of whales.

The next comparison needs original sample coverage or archive quality masks on the same reentries and matched days. Examine whether the low recovery aligns with unavailable samples, an acquisition floor, or observations with measurable in-band sound. Compare longer after reentry if sufficient sample-level coverage is available. This is an open measurement question in the [track](../../theories/failed/killer-whales-monterey.md#archive-reentry-and-signal-coverage).

## Replay

From the repository root with Python 3.11+ and the pinned Git objects in [the plan](plan.md):

```sh
python -I -B experiments/recheck-mars-archive-reentry/score.py
python -I -B experiments/recheck-mars-archive-reentry/check.py --noise-floor
```

Expect `laid contrast -1.0155 pp [-3.7320 pp, +1.1206 pp]` from the score and `both windows entirely at floor=30/33` from the exploratory check. The separate recount regenerated the matches using ordinal dates, counted flags with integer bit masks, and recomputed weighted contrasts and intervals. All eligible cases, each membership of their control sets, and all four counts per outcome from the main and shifted windows agreed with the scorer. The two implementations independently hashed the 15 raw input objects. Source audio is MBARI Pacific Sound Recordings, CC BY 4.0. Derived scores and the planted-click library are from the #3289 study by @lemonleks and its credited contributors. [Source ledger](../../SOURCES.md#s470m-monterey-recordings) · [Ryan et al. (2016)](https://doi.org/10.1109/OCEANS.2016.776363)
