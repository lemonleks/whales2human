# How many peaks survive an overlapping train?

[T-5190](../../theories/current/dense-bearing-search.md) · @storozhukkk with OpenAI Codex · [#5190](https://github.com/DenisSergeevitch/whales2human/pull/5190) · [P3.2](https://github.com/DenisSergeevitch/whales2human/issues/4995) · [Plan](plan.md) · [Counts](counts.csv) · [Summary](summary.json)

**Three peaks per 256 ms per bearing were too few.** On dense overlapping trains the full reader earned 374 paired successes and three peaks earned 227 out of 2,048 opportunities. The loss of **7.18 percentage points** (95% interval 5.22–9.18) exceeded the planned two-point margin. Four nearly matched the total but changed individual decisions. Five preserved every score.

In [T-5188](https://github.com/storozhukkk/whales2human/blob/bd1ac210825d6f9b984e0fb7bb9ba29dcc20e458/experiments/stream-peak-memory/README.md) the reader knew the bearing and four true centers could never fit in one frame. Three reproduced every decision there. Here the spacing, interference, levels and search all change. The useful comparison is between readers on the **same new sound**. Comparing the two studies' rates cannot isolate the effect of hiding direction.

## What counts as success?

Each of 256 new continuous test streams has eight target trains, one per combination of spacing, overlap and level. Each contains five pulses. Gaps are 104–144 ms or 44–76 ms. Overlap adds an independent five-pulse rival on a different axis, ending within 64 ms of the target. We replay each stream with grid offsets 0, 64, 128 and 192 ms. The primary cell contains 512 target trains in 256 streams, each heard on four grids. No exclusions.

Every reader searches four candidate bearings on four synchronized channels. The target bearing is drawn independently for each train and hidden from the reader. Every 256 ms each bearing gets a score equal to its fifth strongest available peak over the previous 2.048 s. A peak becomes available 425 samples after its center. Readers keep all peaks or the best three, four or five **per frame per bearing**. The top scoring bearing can trigger a single global alarm. After a trigger, the next seven ticks are suppressed. The [plan](plan.md) fixes the filter, ties, clocks, levels, switching rule and seeds.

- A **hit** is an emission on the designated target bearing in the first 512 ms from its fifth center. Both ticks were observed in all 8,192 windows. A target label is used only for evaluation. A rival is a genuine simulated source. The detector has no cue for which of two sources we chose to score.
- A **paired success** also requires no emission on that target bearing in the same window on the paired stream. This copy switches one early pulse of each target to the opposite bearing while preserving the rival, noise, times and waveforms. This contrast includes any effect of earlier alarm history. It cannot certify which pulses caused an alarm.
- A separate **all-switched** copy breaks both trains, where present. It tests false alarms when neither source has an intact train. Fit each threshold on 128 separate all-switched streams with at most 512 emissions over four grids of 32.768 s each. The budget is intentionally permissive. Freeze the thresholds before testing.

## Dense overlapping trains

| Peaks per frame | Target hits | Rival chosen | No emission | Paired successes | Median / p90 hit delay, ms | Trains with hit status changing across grids / 512 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 475 | 484 | 1,089 | 374 | 145.1 / 246.3 | 31 |
| Three | 300 | 299 | 1,449 | 227 | 166.1 / 215.2 | 177 |
| Four | 471 | 476 | 1,101 | 377 | 157.0 / 253.2 | 71 |
| Five | 475 | 484 | 1,089 | 374 | 145.1 / 246.3 | 31 |

Every non-target emission in these windows pointed at the rival. Counting **either** planted direction gives 959 versus 599 emissions for full versus three. The timing window still belongs to the target, so this is no estimate of rival recall. Delays include processing wait and exclude CPU time. Different sets of hits contribute to the percentiles.

The full and three-peak readers disagreed on 257 paired outcomes. Full alone succeeded 202 times, three alone 55 times. The difference (202 − 55) / 2,048 was 7.18 points. Leaving out one stream at a time gave 7.01–7.35 points. The intervals here resample 256 whole streams 10,000 times, preserving all copies and grids, conditional on calibration. The 2,048 opportunities are correlated.

**Four is a useful caution.** It gained three paired successes in total while trading 24 full-only successes for 27 four-only successes. At the same full threshold the totals instead were 374, 210, 368 and 374 for full, three, four and five. Only the comparison with three at separately calibrated thresholds had a prespecified decision margin.

## Where the loss occurs

Keep the full threshold (7.612047477 rounded) fixed. Look at the target bearing **before** choosing a winner or suppressing repeats. An opportunity crosses if at least one timely tick reaches threshold. A storage loss requires that full crosses and the capped reader never does. A selection loss means full crosses on the target but never wins above threshold there.

| Spacing and overlap | Full target crossings / 2,048 | Lost by three | Lost by four | Full selection losses | Paired successes at own thresholds, full / three / four |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spaced solo | 704 | 0 | 0 | 0 | 588 / 656 / 596 |
| Spaced overlap | 708 | 0 | 0 | 236 | 392 / 373 / 384 |
| Dense solo | 768 | 406 | 58 | 0 | 568 / 283 / 531 |
| Dense overlap | 716 | 372 | 37 | 223 | 374 / 227 / 377 |

In the primary cell, 1,086 opportunities had at least four planted target centers in a frame, assigning each by center + 425 samples. Full crossed on 372 of them and three lost **all 372**. It lost none of the remaining 344 full crossings. Of the 223 full selection losses, 106 also appear among the 372 storage losses. Adding these counts would double-count them. The solo comparison shows that dense spacing alone can produce storage losses in this setup.

The gap was concentrated in the louder band (350 versus 208 paired successes in 1,024). At the moderate level even full earned just 24 versus 19 in 1,024. Noise, imperfect peak placement and responses on another bearing can all matter. The counts do not identify the physical path of a peak.

### Four cases from the recount

Indices start at zero. These examples and the five-in-one-frame breakdown are descriptive checks after the primary test.

1. **Stream 0, event 0.** At offset zero the five strong target peaks occupy frames 15, 15, 15, 15, 16. Keeping three in frame 15 drops the peak of 9.733. At the first eligible tick the target score falls from 9.733 to 4.421. Moving the grid by 128 ms gives frames 14, 14, 15, 15, 15 and restores the paired success. Full succeeds on all four grids.
2. **Stream 7, event 3, offset zero.** Three wins in the other direction. The target score 7.561 is identical for both readers. Only the lower calibrated threshold of 7.334 admits it.
3. **Stream 21, event 0, offset 128 ms.** All five strong peaks land in frame 15. The full target score is 9.433. Four discards a required peak and emits on the rival bearing. Of 38 full target crossings with all five planted centers together in the primary cell, four lost 37.
4. **Stream 191, event 1, offset zero** is the exception. A peak becomes available in the next frame. At the second tick four recovers a target score of 8.356, but the rival scores 8.566 and wins. Preserving a crossing need not preserve a decision.

## Alarm costs and repeats

| Reader | Threshold | Calibration alarms | All-switched test alarms (per hour) | Extra raw ticks / observed later ticks after target hits | Changed positive ticks at shared threshold |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full | 7.612047 | 512 | 984 (105.57) | 13,469 / 16,433 | 0 |
| Three | 7.333705 | 511 | 1,019 (109.33) | 10,978 / 13,950 | 933 |
| Four | 7.581431 | 509 | 994 (106.64) | 13,091 / 16,108 | 149 |
| Five | 7.612047 | 512 | 984 (105.57) | 13,469 / 16,433 | 0 |

These totals cover all cells. Every reader emitted zero alarms on noise alone. Rates divide by 256 × 4 × 32.768 seconds of scored grids. Three minus full added 0.034 alarms per scored stream (95% interval −0.034 to +0.103), below the +0.20 upper limit. Calibration counts vary because the next lower thresholds would exceed the budget.

Count later above-threshold ticks on any bearing after a hit and before the fifth center + 2.048 s. In 655 of 8,192 windows the last possible tick lay outside the scored range. Zero repeats were emitted by construction. At the full threshold the 933 changed positive ticks comprise 861 with an emission from just one reader and 72 with emissions on different bearings. Four gave 133 and 16 respectively. Five matched on every view. In any frame each peak discarded after the fifth has five others at least as large, so the fifth-largest score on their union is preserved. This guarantee is specific to this score.

## Inputs and replay

From the project root, offline with Python 3.11.1, NumPy 2.2.6 and SciPy 1.15.3 (versions used on Windows), run in fresh directories.

```sh
python3 -IB experiments/dense-bearing-search/run.py --test
python3 -IB experiments/dense-bearing-search/run.py --out ../dense-out --trace ../dense-trace --workers 4
python3 -IB experiments/dense-bearing-search/recount.py ../dense-trace
```

Expect `material loss`, 202 versus 55 wins, and 372 storage losses in dense overlap. Compare [counts.csv](counts.csv) and [summary.json](summary.json) with the new outputs. Floating-point changes near maxima or thresholds can affect a replay. The CSV groups include spacing, overlap, level and grid offset in samples. `good` means paired success, `shadow` counts target hits in the switched-target copy, `other` includes `rival_win`. The columns `true_raw`, `storage` and `selection` use the common full threshold. CSV selection is per reader. The [recount](recount.py) prints full selection losses alongside each storage comparison.

The [plan](https://github.com/storozhukkk/whales2human/blob/5e1f979aab971cf320635b8ca8ea43259b68a98e/experiments/dense-bearing-search/plan.md) and [implementation](https://github.com/storozhukkk/whales2human/blob/2eed9622653205a1644b7f15947e25d13e03c6e9/experiments/dense-bearing-search/run.py) were committed locally before scoring, published afterwards and kept without retuning. OpenAI Codex prepared the experiment and report. A separate Codex run wrote a NumPy recount from the plan and trace format. It groups peaks, sorts, calibrates, suppresses and matches again without reading the main decisions. It shares the simulation and peak extraction. Later printouts expose the four examples and overlapping diagnostics. Traces stay outside the repository.

[S5190M](../../SOURCES.md#s5190m) · @storozhukkk with OpenAI Codex, 2026, project MIT. New synthetic streams. Adapted the continuous reader and paired intervention from [T-5188](https://github.com/storozhukkk/whales2human/blob/bd1ac210825d6f9b984e0fb7bb9ba29dcc20e458/experiments/stream-peak-memory/README.md) and the geometry from @eugeneasib’s [S4992M](../../SOURCES.md#s4992m) ([array at 0a98da5fa5](https://github.com/DenisSergeevitch/whales2human/blob/0a98da5fa513ff6c4b378c9e367925016d0ee4e6/experiments/joint-rescue/instrument.py)). No field recordings, external data, prior scores or labels enter the analysis. Bearings are hidden but exactly on a four-direction grid. A next test should move them between grid points. See the [start detection guide](../../theories/current/start-detection-guide.md) for the independent evidence needed on real recordings.
