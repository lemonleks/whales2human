# T-2706 · Click density around Gulf ship passages

2026-12-31 · @SeiOkami with OpenAI Codex · [#5307](https://github.com/DenisSergeevitch/whales2human/pull/5307) · [Frozen plan](plan.md)

**The ordinary detected-density explanation was not rejected.** Around closest approach, the average share of click-positive five-minute bins was **39.74% versus 12.00%** at matched no-passage times, an excess of **27.75 percentage points** (95% week interval 17.76 to 38.40). A positive bin held **16.06 detected clicks versus 6.81** in the matched windows by the pooled rate calculation. Relative to the two half-hour flanks, the log density contrast was **+0.640** (−0.287 to +1.823). The point estimate corresponds to a rise of 89.6%, in the opposite direction from the dilution prediction. The interval admits a lower density as well.

| Minutes from closest approach | Click-positive bins, observed vs expected | Clicks per five-minute bin, observed vs expected | Observed / expected clicks per occupied bin |
| --- | ---: | ---: | ---: |
| −45 to −15 | 9.40% vs 8.41% | 0.24 vs 0.31 | 0.678 |
| −15 to +15 | 39.74% vs 12.00% | 6.38 vs 0.82 | 2.360 |
| +15 to +45 | 24.79% vs 15.01% | 5.15 vs 1.36 | 2.285 |
| +45 to +105, descriptive | 22.65% vs 19.79% | 2.11 vs 2.50 | 0.738 |

The three primary windows use the same 39 passages across 17 weeks. Each comparison within a window uses the same control times for counts and occupancy. S supplies 32 passages, N four and W three. The point contrast stays positive when dropping S (+1.982, seven passages), N (+0.614), W (+0.529), or either of the two busiest weeks (+0.444 and +0.591). Applying the full rounding allowance to the export gives +0.638 to +0.641. No passages lacked a required window and none of the 10,000 week draws had undefined density.

The export cannot distinguish whale clicks from ship sounds. A ship may add dense streams of detections, and occupancy and detected density can change through masking, whale movement or the way the detector counts. Adjacent windows may also contain ship sound. In 2015 the source ledger records disputed recorder positions, so the radii and centers inherit the parent's clock uncertainty. The week intervals hold the released control averages fixed, since shared control days, raw bin coverage and their exact timestamps were not released. This audit leaves the original 45–105 minute result and the [mirror audit](../gulf-ship-passes-mirror/README.md) intact. Reclassifying synchronized recorded detections and measuring noise across the approach and both flanks could distinguish the sources.

## Replay and sources

Git and Python 3.11+ from the repository root. Both commands verify the pinned input digest. The scorer prints intervals for the component rates, exact integer sums in units of 0.0001 and omission and rounding checks. The independent checker uses SQLite, exact fractions and a separate bootstrap calculation. It reproduced the window sums, 17 week memberships, primary estimates and intervals, and every omission estimate. This is an independent calculation on the same evidence.

```sh
python -I -B experiments/recheck-ship-passage-click-density/score.py
python -I -B experiments/recheck-ship-passage-click-density/check.py
```

Kun Li and Natalia Sidorovskaia provided the click table ([S2706L](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico)). NOAA, BOEM and the U.S. Coast Guard provided AIS ([S2706A](../../SOURCES.md#s2706a-ship-tracks-of-the-gulf-of-mexico)), and @NikitaZhidkov published the derived rows in [#2706](https://github.com/DenisSergeevitch/whales2human/pull/2706). The earlier Gulf observations of [Azzara, von Zharen and Newcomb (2013)](https://doi.org/10.1121/1.4828819) are independent context. No source rows or audio redistributed. The archive's CC0 wording and conflicting linked terms are detailed in S2706L.
