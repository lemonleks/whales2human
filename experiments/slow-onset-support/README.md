# Did a slow-click start help predict fewer hunting clicks?

[T-3946](../../theories/current/quiet-baseline.md) · [#5067](https://github.com/DenisSergeevitch/whales2human/pull/5067) · 29 December 2026 · @ivan-magda with OpenAI Codex

**Unresolved.** At the entrance to the Gulf of Maine, we predicted how many hunting clicks would come from one direction over 20 seconds after a slow-click series began in another. Cutting the forecast by 10% helped almost as much when we pretended the series had begun earlier. On 217 paired cases the extra saving at the real start was **0.43 squared clicks** (95% interval −4.92 to +5.74). It reversed between seasons.

## Where the reported drop came from

[@raphaelorlev's earlier-only comparison](../quiet-baseline/sensitivity.txt) in [#3946](https://github.com/DenisSergeevitch/whales2human/pull/3946) gave 10.22% fewer clicks than expected. We reproduced it using the published weights. For each start and hunting direction we took the two most recent complete 20-second counts. Could a weighted average of the **same earlier windows** in that file and direction reproduce both counts at once? We call this joint support. It checks what histories were represented, without changing the prediction formula.

For example, at 149.99 s in AMAR370.20240516T012124Z, direction −148°, the counts were 0 then 6. Both lay in the separate ranges, yet every available earlier pair summed to 9. No average of those pairs can sum to 6. There were **72** such failures of the separate ranges to flag an unsupported pair. The parent's 699-case check also required the same activity state and allowed later references. It is a different comparison.

| Earlier references | Cases | Expected clicks | Recorded | Difference from expected |
| --- | ---: | ---: | ---: | ---: |
| Joint support | 451 | 2,894.09 | 2,908 | +0.48% |
| Outside joint support | 302 | 4,357.79 | 3,603 | −17.32% |
| All | 753 | 7,251.88 | 6,511 | −10.22% |

In this calculation **the entire net shortfall fell in the 302 cases**. Both seasons showed a shortfall there (−11.99% and −23.10%). Among the 451 the signs differed (−3.18% and +5.48%). This is a split of the observed totals. A rare change in activity could itself put a case outside the earlier range. Dropping these cases could remove something important.

The original calculation allowed negative expectations. [After the score](challenge.md), we set its 55 negative forecasts to zero. The shortfalls became 10.70 clicks inside and 811.58 outside joint support. Using the published recent count alone instead gave 52.41 and 713.26. Leaving out one week at a time gave −93 to +158 inside and +508 to +846 outside under the original formula. The concentration held, but the exact sign inside depended on the calculation.

## What a false start tests

A noisy count forecast can improve when scaled down even if a call tells us nothing. We took the **last eligible earlier window** as a false start. For both forecasts we then used only reference windows ending before the false start's history. This left the same references for both, fewer than in the table above. We required both histories to have joint support in this smaller set. Each forecast uses the hunting direction’s own recent counts at that time, with the coefficients learned in another season.

We used the first full five-second bin at least 2.7 s after the estimated second slow click, then counted four bins. We floored negative forecasts at zero. The [plan preserved before scoring](https://github.com/ivan-magda/whales2human/blob/b794ea3fd59831b2f946a8a9b0666a20f1a05676/experiments/slow-onset-support/plan.md) required clear gains over both the original forecast and the same reduction at the false time.

| Mean squared error on the same 217 cases | Original | 10% lower | Saving (95% interval) | Better / tied / worse |
| --- | ---: | ---: | ---: | ---: |
| Real | 125.11 | 118.58 | 6.52 (2.68 to 10.49) | 134 / 41 / 42 |
| False | 157.18 | 151.08 | 6.10 (1.15 to 12.65) | 129 / 39 / 49 |

* The extra saving was +3.09 on AMAR511 (132 pairs) and −3.71 on AMAR370 (85). We drew 39 whole weeks with replacement 9,999 times, retaining all cases together within each week. The extra saving ranged from −0.66 to +2.06 on deleting one week at a time. Dropping the busiest week (16 pairs from 15 August 2024) gave +1.09. Repeated animals across weeks remain possible.
* Using the recent count alone gave +0.19 extra. Removing 86 pairs with no detections in either history gave +1.43. Neither check changes the decision.
* At 438.16 s in AMAR370.20240607T210124Z, direction −142°, the count was zero. Lowering 16.10 to 14.49 helped. At 374.77 s in AMAR370.20240617T132124Z, direction 54°, we counted 12. Lowering 6.72 to 6.05 made the error worse.

**A second challenge, chosen afterwards.** Undo just the two support screens. Compare overprediction in clicks at the two times on all 552 otherwise eligible pairs. Positive means we predicted too many.

| Real history supported | False history supported | Pairs | Real | False | Real minus false (95% interval) |
| --- | --- | ---: | ---: | ---: | ---: |
| Yes | Yes | 217 | 0.95 | 0.92 | +0.03 (−1.65 to +1.98) |
| No | No | 161 | 0.66 | −0.90 | +1.56 (−1.76 to +5.13) |
| No | Yes | 92 | 2.72 | −2.14 | +4.86 (+0.52 to +10.31) |
| Yes | No | 82 | −0.90 | 1.08 | −1.98 (−5.91 to +1.89) |

The biggest difference occurred when only the real history lacked support. Where only the false history lacked support the sign reversed. These four descriptive intervals have no adjustment for multiple comparisons. The false time always comes first, and the later history helps decide which pairs qualify. The two times can differ in background, activity or visibility even within the same recording.

## Coverage and interpretation

Of [T-2038's](../../discoveries/slow-click-listeners.md) 1,047 direction–start cases, 48 lacked controls, 93 lacked disjoint controls and 153 more lacked an earlier one. This left 753 cases at 308 starts in 292 files, 148 UTC dates and 52 weeks. For pairing we lost 176 without common references, 25 with another bout or its aftermath, 253 outside support at the real time and then 82 outside at the false time. The 217 pairs span 141 starts, 137 files and 88 dates. Multiple directions can share a start. No missing bins or dates crossing the split.

The [Northeast Channel recordings](../../SOURCES.md#s-aeonl-aeon-slow-clicks) are from the University of New Hampshire and JASCO Applied Sciences, *AEON Raw Passive Acoustic Data* (2025), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12). @yesetsissenov identified the recordings and @abarsegov produced the [derived tables](../slow-listeners/). We used @aklto's [T-3274 window](../../theories/current/slow-click-summary.md) and T-3946's controls. All three seasons had already been examined. Only project code and summaries are added. The archive lists no license on its landing page. No audio or new data request was needed.

The four hydrophones give directions on a common clock. The original detector excluded marks within 15° of the slow callers. It used later sound to assign hunting directions and estimate the second mark. Even the eligibility of earlier controls can depend on later annotations. A turn, echo, shared change in prey or [masking by later slow clicks](../../theories/current/slow-click-beat.md) could alter the count. Zero means no detections. We cannot verify identities, sound arrival or an individual response. Test this on new encounters with an independently tracked hunter, measure the second click on its tag, establish eligibility beforehand and check detector losses with matched background controls.

## Reproduce

From the repository root, Python 3.12.14 with NumPy 2.3.5. No network or manual scoring.

```sh
E=experiments/slow-onset-support
python3 -I "$E/score.py"
python3 -I "$E/check.py"
python3 -I "$E/test.py"
python3 -I "$E/challenge.py"
```

* [Plan](plan.md) · [Scores, date breakdown and exclusions](result.txt) · [Post hoc checks](challenge.txt). Add `--cases` to the first command to print the 753-case ledger locally. It includes the file, start in hundredths of a second, bearing, support, shortfall, exclusion or false bin and four losses when paired.
* [Score](score.py) uses T-3946's [time grid and input verification](../quiet-baseline/windows.py) and builds a convex hull. A second Codex agent wrote [check.py](check.py) independently from the plan and the [pinned tables](../slow-click-guide/plan.md#data). It rebuilt windows from CSV, checked support by a half-plane test and calculated forecasts as fractions. Both recovered the counts, signed shortfalls, savings and paired interval. This verifies arithmetic on the same recordings.
* [Tests](test.py) compare 4,599 small geometry cases and change each target count while holding labels, times and references fixed (1,907 checks). They check the use of counts conditional on those annotations. The [follow-up](challenge.py) implements the [note](challenge.md) committed in `65f0d916` after the first results. No primary rule changed.
