# When does a frame boundary hide a five-click train?

[T-5188](../../theories/failed/stream-peak-memory.md) · @storozhukkk with OpenAI Codex · [#5188](https://github.com/DenisSergeevitch/whales2human/pull/5188) · [P3.2 in #4995](https://github.com/DenisSergeevitch/whales2human/issues/4995) · [Plan](plan.md) · [Counts](counts.csv) · [Summary](summary.json)

**Keeping two peaks per 256 ms made 154 of 2,048 synthetic trains switch between hit and miss when we moved the frame grid.** Keeping three reduced that count to 3, exactly as with all the peaks. The full search gained 1.65 percentage points over two on the planned paired outcome. The predicted five-point gain failed.

## What was compared

[Joint rescue](../joint-rescue/README.md) asked whether another detector could recover a missed train. Its [context test](../joint-rescue/context.py) kept the last 256 ms of two examples identical. Could a reader keep a little information from each earlier frame and still recognize the difference while listening continuously?

Each of 256 new four-channel test streams contains eight five-pulse trains in continuous noise. The reader knows the direction and has no event times. For every stream we also ran a copy with one early pulse in **each** train switched to the opposite bearing, and noise alone. The switched copy keeps the same noise, pulse times, competing train and final 256 ms ending at each fifth center. A switched pulse takes its reflection with it. There were no exclusions.

Every 256 ms, rank the peaks available over the last 2.048 s and take the fifth largest. Compare keeping all peaks with keeping the strongest two, three or five in each of eight frames. A timing control uses just the last frame. All use the same continuous filter. A peak at sample `s` is usable at exclusive cutoff `s + 425`, including steering, filter support and the wait to confirm a local maximum. Frame membership uses this availability time. No filter or alarm state resets at a planted event.

Calibrate each reader on **128 separate switched streams**. Choose the lowest positive observed threshold allowing at most 512 emissions over four grids and 128 decisions per grid per stream. All used 512. One alarm per 32.768 scored seconds is a deliberately permissive stress test. After an emission skip seven ticks, then allow the eighth. Freeze thresholds before the test split.

A hit is an emission from the fifth center up to, but excluding, 512 ms later. Every window has two decisions. A **paired success** (`good`) requires a hit and no emission in that same window on the switched copy. This tests sensitivity to the change across a stream. A success alone cannot identify the five peaks responsible or exclude an effect of earlier alarm history.

## Results at each reader's calibrated threshold

Four offsets (0, 64, 128 and 192 ms) give 8,192 train–grid opportunities per reader. The same 2,048 trains appear four times. The resampling unit is the **whole original stream**.

| History | Threshold | Hits | Misses | Hits also on switched copy | Paired successes | Median / p90 delay on hits, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All peaks | 5.320909 | 2,420 | 5,772 | 1,090 | 1,330 | 153.8 / 257.4 |
| Two per frame | 5.263317 | 2,294 | 5,898 | 1,099 | 1,195 | 160.1 / 258.9 |
| Three per frame | 5.320909 | 2,420 | 5,772 | 1,090 | 1,330 | 153.8 / 257.4 |
| Five per frame | 5.320909 | 2,420 | 5,772 | 1,090 | 1,330 | 153.8 / 257.4 |
| Last frame alone | 3.170149 | 209 | 7,983 | 209 | 0 | 123.9 / 342.4 |

In the full-versus-two comparison, 197 opportunities favored full and 62 favored two. The difference was (197 − 62) / 8,192 = **+1.65 percentage points** (paired 95% percentile interval +0.99 to +2.31). Leaving out one stream at a time gave +1.58 to +1.74. The excess switched alarms per 32.768 s averaged −0.0098 (−0.0518 to +0.0293). Both intervals use the same 10,000 resamples of 256 streams, conditional on the fitted thresholds. The alarm upper bound passed the +0.20 limit. The gain upper bound fell below +5 points, retiring that prediction here.

**Weak trains remain largely undetected.** The full and two-peak readers had 16 and 14 hits, respectively, and just 4 and 2 paired successes in 4,096 weak opportunities. For strong trains the paired counts were 1,326 and 1,193 in 4,096. The [breakdown](counts.csv) also separates duration, clutter and offset (in samples). Differences between subsets are descriptive.

| History | Switched alarms (per hour) | Noise alarms (per hour) | Unmatched positive alarms | Extra above-threshold ticks¹ / observed later ticks | Trains changing hit / paired outcome across grids |
| --- | ---: | ---: | ---: | ---: | ---: |
| All, three or five | 1,092 (117.16) | 0 (0) | 4 | 8,775 / 16,491 | 3 / 1 |
| Two | 1,102 (118.23) | 0 (0) | 8 | 7,922 / 15,621 | 154 / 86 |
| Last frame | 1,135 (121.77) | 689 (73.92) | 930 | 4 / 1,409 | 152 / 0 |

¹ Count every later tick still at or above threshold after a hit and before the fifth center + 2.048 s, including consecutive ticks. **Zero repeats were emitted by construction** because of the eight-hop separation. In 663 of 8,192 windows, all at the last train, only seven of eight ticks were observed for this diagnostic. Timely windows were complete. Rates use 256 × 4 × 32.768 seconds per condition, including replayed grids. Switched streams contain many real simulated pulses. These are stress-test rates, with no field interpretation.

Delays include algorithmic wait and exclude CPU time. Timing alone can count a hit before a peak exactly at the fifth center is available. The recount found three such hits each for full and two, including one paired success each at 424 samples. These were the same events for both readers. We kept the planned window.

## Why the boundary mattered

Hold the **full threshold** fixed, before suppressing repeats. This separates information lost in a frame from calibration and alarm history. Assign each planted center to its frame at center + 425 samples.

| Three or more centers in one frame? | Opportunities | Full search above threshold in time | Lost by two | Lost by three |
| --- | ---: | ---: | ---: | ---: |
| Yes | 730 | 213 | 213 | 0 |
| No | 7,462 | 2,211 | 1 | 0 |

- **Stream 3, first train** (zero-based stream indices). At offset 0 the five peaks fall in frames 12, 14, 15, 16, 16. Both scores are 6.8593. Moving the grid by 192 ms puts the last three in frame 15. Their magnitudes are 9.177, 9.371 and 6.859. Keeping two drops the fifth required peak. At both timely ticks the score falls to 3.5966 while the full score stays at 6.8593. The paired success disappears only for two.
- **Stream 208, first train, 128 ms offset** accounts for the one other loss. The planted centers occupy frames 13, 14, 14, 15, 15. The first selected peak is 160 samples later, exactly the simulated reflection delay, moving it into frame 14. Timing cannot prove which path caused it. At the first eligible decision the scores are 6.3373 and 3.9466. Neither reader earns a paired success here.

## When would three fail?

Three matched **every threshold decision and emission** on the calibration and test streams. Scores still differed on 195 of 65,536 calibration ticks and on 439, 477 and 369 of 131,072 test ticks for positive, switched and noise streams respectively.

The generator helps. Four consecutive centers span at least about 273 ms on short trains (410 × 2.4 / 3.6) and 421 ms on long ones (800 × 4 / 7.6), before sample rounding. Thus at most three planted centers from a train fit in a frame. Noise and reflections can still move or add peaks. With four above-threshold peaks in one frame and only one elsewhere, keeping three would fail. **Five** preserves this particular score for any peak list, since each discarded peak already has five at least as large in its own frame. This argument says nothing about learned classifiers, memory use of the shared filter or other scores.

A useful next challenge would freeze a denser or overlapping simulator and unknown bearings. Track the alarms it adds as well as the misses it recovers. A field test needs continuous coverage and independent direction labels even where every detector is silent. See the [start detection guide](../../theories/current/start-detection-guide.md) and [T-4992 field proposal](../joint-rescue/field.md).

## Replay and credit

From the repository root with Python 3.11.1, NumPy 2.2.6 and SciPy 1.15.3 (versions used on Windows), run offline in fresh output directories.

```sh
python3 -IB experiments/stream-peak-memory/run.py --test
python3 -IB experiments/stream-peak-memory/run.py --out ../stream-out --trace ../stream-trace --workers 4
python3 -IB experiments/stream-peak-memory/recount.py ../stream-trace
```

Compare the two output files with [counts.csv](counts.csv) and [summary.json](summary.json). Expect `retire`, 197 wins, 62 losses and 214 raw losses for two. The [separate NumPy recount](recount.py) re-sorts the saved peaks, fits thresholds, masks later ticks, matches events and recomputes the intervals without importing [run.py](run.py) or reading its decisions. It checks key counts against the published summary and prints both examples. It shares the simulator and peak extraction. The tests include changing future samples, a peak exactly on a boundary and tied cutoffs. Floating-point differences near local maxima or cutoffs can affect a replay. Keep the traces local.

The [plan](https://github.com/storozhukkk/whales2human/blob/7d83197ec8ba3ee569e567250b61e7280ee3fa42/experiments/stream-peak-memory/plan.md) and [implementation](https://github.com/storozhukkk/whales2human/blob/c62a070a4846747f67cfdb48cd7768830ad86c49/experiments/stream-peak-memory/run.py) were committed locally before scoring and published afterwards. No retuning. The individual examples, early-hit and coverage checks, score differences and spacing argument are explanatory follow-ups.

@eugeneasib’s [S4992M](../../SOURCES.md#s4992m) synthetic methods (2026, project MIT), especially [context.py at d1d0b68b94](https://github.com/DenisSergeevitch/whales2human/blob/d1d0b68b94b78669db5a201990396ba26f854929/experiments/joint-rescue/context.py), supplied the geometry, timing idea and paired intervention. This study uses new streams and original readers. It does not rerun the trained detectors or use recordings, annotations, animal identities or external datasets. OpenAI Codex prepared the plan, analysis and report. A separate Codex run implemented the recount from peak traces.
