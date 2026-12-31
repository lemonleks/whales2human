# Does a summer effect in Ocean Station Papa click marks predict the following year?

31 December 2026 · T-5170 · @SeiOkami with Codex · [#5257](https://github.com/DenisSergeevitch/whales2human/pull/5257)

**Open.** Adding a summer term lowered next-year prediction loss from 0.604608 to 0.585523 nats per forecast on 1,149 comparable windows. Fewer than half the eligible windows in every season had comparable coverage, and only 81 summer windows had the planted-train control, below the planned minimum of 100.

The parent comparison found a 32-point plain summer excess that fell to 8 points after matching noise. It used pooled summers for the newer instrument. This comparison fits on winter 2020/21 and summer 2021, then checks winter 2021/22 and summer 2022 of the same instrument. Both models saw the same eligible opportunities. The model without summer used click-band noise, the preceding piece's broadband surplus, the recording slot and estimated recovery of a 60 dB planted train. The second model added only a summer indicator. The [plan](https://github.com/SeiOkami/whales2human/blob/369f19c5f8137fb36c5f440cc129a0fa7f04faf8/experiments/recheck-papa-year-transfer/plan.md) carries the December 30 batch-start date and was committed December 31 before scoring. [Parent #5170](https://github.com/DenisSergeevitch/whales2human/pull/5170)

| Period | Eligible 200-s windows | On common noise and schedule support | Marks on common support |
| --- | ---: | ---: | ---: |
| Winter 2020/21 | 1,618 | 463 | 144 |
| Summer 2021 | 1,619 | 702 | 286 |
| Winter 2021/22 | 1,618 | 528 | 86 |
| Summer 2022 | 1,511 | 621 | 265 |

Eight noise and recording-slot cells met the four-season support rule. The equal-season, equal-fortnight advantage was **+0.019084 nats** (90% block interval **+0.009544 to +0.027843**). Winter loss improved from 0.550217 to 0.514618. Summer loss improved from 0.658998 to 0.656429. Leaving out each test block in turn gave +0.016426 to +0.022910. The calendar model lost in the first winter block (43 windows, −0.010309), and the third and fourth summer blocks (106 and 122 windows, −0.013406 and −0.014434). Removing the planned airgun-period training dates gave +0.013535.

The test-year receiver recovered 88 of 100 winter injections and 77 of 81 summer injections. After matching noise and slot, the summer-minus-winter error relative to the recovery predictions was −0.0031 (90% interval −0.0627 to +0.0593). The interval fits the planned ±0.10 margin. The number of summer injections misses the sample floor, and the main panel misses its separate coverage floor. The retained-sample advantage therefore leaves the planned transfer unresolved. The forecasts concern detector marks. Injections in low-score windows at a fixed received level leave open seasonal changes in false marks, the chance that a whale clicks, and how far sound carries.

The scorer excluded 2,135 first pieces, 18 clock pieces, 18 with thumps, two saturated target pieces and one target following a saturated piece. Of the 6,366 remaining eligible windows, 4,052 fell outside common support. A separate recount regenerated the eligible sets from the pinned piece and manifest tables, matched all 1,149 scored row identifiers and 181 injection identifiers, and recomputed the loss and calibration comparisons from the frozen predictions.

**Next test.** Use a later same-instrument cycle or an independent offshore deployment with at least half the eligible windows in comparable noise and schedule cells. Sample at least 100 injections per season there, spread over the same recipient conditions, and get independent species labels on matched positives and negatives. Earlier comparisons at this station, and between the northern Pacific and Monterey, used different periods and instruments. [Diogou et al. 2019](https://doi.org/10.1016/j.dsr.2019.05.007), [Oestreich et al. 2024](https://doi.org/10.1186/s40462-024-00500-x), [regional guide](northeast-pacific-summary.md)

From repository root, use Python with NumPy and pandas. The scorer reads the pinned Git objects for derived NOAA NRS02 rows and requires no audio or network. The optional audit produces per-window predictions, recovery misses and exclusion locators in a private output folder.

```sh
python -I -B experiments/recheck-papa-year-transfer/check.py --audit ../private/audit
python -I -B experiments/recheck-papa-year-transfer/verify.py ../private/audit
```

Expect `Test loss: 0.604608 -> 0.585523; gain +0.019084`, `Recovery guard: unresolved` and `Independent common support: 8 cells, 2314/6366 eligible targets`. [S5170N source record](https://github.com/DenisSergeevitch/whales2human/blob/0fd5f0587ef4e06e9b1d7768d007c9ca36f1fdc6/SOURCES.md#s5170n-noaas-ocean-noise-reference-stations)
