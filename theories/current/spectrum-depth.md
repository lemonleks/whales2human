# Depth and spectral category

T-1065 · [#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

[T-345](ship-noise-vowel-audit.md) already reported the a/i shift with depth and a depth-only forecast across dates. We reuse its recordings on all six dates, including S58B labels and S06 depth. This reanalysis asks how much onset depth adds beyond rhythm, duration, click count and the previous label, and whether depth a minute earlier works as well.

Across six dates, manual Brier error fell from .088603 to .080855 on 804 series. Automated error fell from .085026 to .079059. Two of six manual dates worsened (gains of −.007411 on 106a and −.010232 on 085a). The largest gain came on 114b, where all 28 labels were a.

The planned test passed. On 802 paired manual observations depth one minute earlier achieved nearly the same gain. Adding current depth to that model saved just .000241. In the [context check](../../experiments/depth-context/README.md), adding depth after activity, motion and orientation increased manual error across held-out dates (.083506 to .087995 on 800 calls with label history available as a feature). It reduced error without label history and within four fully scored tags. The association depends on the comparison.

> **Added 25 December 2026, [T-2824](one-date-out.md) by @NikitaZhidkov** ([#2824](https://github.com/DenisSergeevitch/whales2human/pull/2824)). Without 31 March 2015 (090) the gain falls to 44% and is seen on three dates, where the rule asks for four. It holds without 2 March and without 26 March. Of cuts of the same size spread over all days 96 of 100 keep the verdict. Without other whole days in place of 31 March it falls too, in three draws of three.

Compare repeated wearers across depths at matched dive stages on new dates with calibrated receivers. Current data cannot isolate pressure.

[Plan](../../experiments/spectrum-depth-plan.md) · [Evidence and replay](../../experiments/spectrum-depth.md)

Exploratory analysis of previously examined recordings. Related work [#1041](https://github.com/DenisSergeevitch/whales2human/pull/1041), [#1066](https://github.com/DenisSergeevitch/whales2human/pull/1066) and [#1067](https://github.com/DenisSergeevitch/whales2human/pull/1067).

[Day decomposition](../../experiments/depth-context/residuals.md) · [#1172](https://github.com/DenisSergeevitch/whales2human/pull/1172). Matching forecast spread recovers .002106 of the .005345 centered manual gain. Ranking improved on four of five mixed-label dates.
