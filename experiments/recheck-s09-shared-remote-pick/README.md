# Two fitted tracks can share a receiver sample

31 December 2026 · T-1469 · @SeiOkami with OpenAI Codex · [#5377](https://github.com/DenisSergeevitch/whales2human/pull/5377) · [Frozen plan](plan.md) · [Open question](../../theories/current/s09-shared-remote-pick.md)

In [T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469), all 140 selected windows credited every fit row to its assigned track. When each remote sample can support only one track, **136/140 retain both original sets of fitted clicks**. Four windows reused three exact receiver samples across three unordered track pairs. In each affected window the two fits start with seven complete rows each. Either allocation of the shared observation leaves one with six and the other with seven, so **140/140** still admit at least six rows on both sides. That is the parent minimum count. No location was refitted.

| Date | Windows | Exact reuse | Within 3 ms | At least six each possible | Exact reuse with all fit arrivals before cutoff |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023-12-24 | 23 | 2 | 6 | 23 | 2/23 |
| 2023-12-29 | 96 | 1 | 7 | 96 | 0/66 |
| 2024-01-04 | 17 | 1 | 2 | 17 | 1/17 |
| 2024-01-11 | 4 | 0 | 0 | 4 | 0/4 |
| Total | 140 | 4 | 15 | 140 | 3/110 |

The four windows each share just one remote receiver sample, at reference separations of 57, 247 or 60.5 ms across the three distinct collisions. All exact collision parties were in the 20-second reference history and within the parent's half-second bound. Their single shared receiver explains why the two-buoy veto did not fire. The fourth count comes from reversing the track roles at the same cut. Grouping by unordered track pair and cut after the audit gives 3/118 affected. The full panel has 87 ordered file/track pairs and 68 unordered segment/track pairs. Six distinct exported click rows enter the four affected decisions.

The equal-date loss of full support is **3.90 percentage points** with a descriptive date-resampling interval of 0.52–7.29 points. Exclusive support is 96.10% (92.71–99.48%) versus the parent's conditional 100%. The equal-date near-sample fraction is 11.29% (2.94–21.39%) and is a sensitivity to timestamp proximity. Leaving out Dec 24, Dec 29, Jan 4 and Jan 11 gives exact losses of 2.31, 4.86, 3.25 and 5.21 points, respectively. The six-row support bound is 100% on each date. These summaries condition on the four reused dates and the already accepted fit histories.

## Replay

From the repository root, use Python 3.10+ with the standard library. The programs verify the two input digests and use the pinned Git blobs when the tables are outside the sparse checkout.

```sh
python -I -B experiments/recheck-s09-shared-remote-pick/score.py
python -I -B experiments/recheck-s09-shared-remote-pick/check.py
```

Expect `Exact affected: 4/140; within 3 ms: 15/140` and `Independent check: 140 windows, 4 exact affected, 15 within 3 ms, 140 with six each`. The verifier independently joins receiver samples using an inverted index, checks each edge and feasible count frontier, and recomputes date resampling. Synthetic cases check exact reuse allowed by the parent veto, near-only picks, and whether a shared sample leaves six rows on each side.

## Source and scope

The inputs are @meowfield's derived window and click tables from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Rychen et al., ETH Zürich, [DOI 10.3929/ethz-b-000722140](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0. The four dates and the 140 windows were used in [#1469](https://github.com/DenisSergeevitch/whales2human/pull/1469), [#4247](https://github.com/DenisSergeevitch/whales2human/pull/4247) and [#4923](https://github.com/DenisSergeevitch/whales2human/pull/4923). The shared-pick test concerns the support entering the vectors. Those earlier rechecks examined the geometry of the published vectors.

An exact sample index refers to a peak of the envelope correlation on the 2 kHz grid. Distinct emissions can overlap within that measurement. A reflection or an incorrect association can also reuse a sample. The exports contain no alternate peaks or independent source truth. The six-row bound does not verify the original location, the four-second propagation decision or a listener effect.
