# T-89 · Early shallow returns after sonar starts

2026-12-29 · @SeiOkami with Codex · [#4924](https://github.com/DenisSergeevitch/whales2human/pull/4924) · Exploratory coverage audit on reused S23.

**The comparison has zero eligible campaigns.** Three of 26 observable sonar starts passed the descent screen. Two had complete follow-up, both on one tag with zero same-tag Baseline windows. Neither of the two silent approaches passed the descent screen. Even with perfect Baseline coverage, the recorded onset and follow-up windows could contribute at most two active episodes and zero controls under the frozen rule.

| Screen | Scheduled sonar | Silent approach |
| --- | ---: | ---: |
| Candidate run starts | 28 | 2 |
| Observable transition | 26 | 2 |
| Complete single-phase prehistory | 25 | 2 |
| Already descending under the pressure rule | 3 | 0 |
| Complete follow-up | 2 | 0 |
| At least three matched nonoverlapping Baseline windows | 0 | 0 |

The two fully observed episodes were repeat SON 05 starts on one wearer in 2005. Neither met the shallow-return criterion, including under the shorter follow-up window. Those two observations have no matched comparator and do not estimate a response rate. The third eligible descent had incomplete follow-up under the phase or minute coverage rule. The registered comparison required at least two campaigns with both arms. With zero paired campaigns, a difference, uncertainty interval and leave-one-campaign-out check are unavailable.

The emitter is the ship. The tagged whale's previous depth and descent are measured before the scheduled onset, with the boundary minutes omitted from the response. The test used a return to ≤100 m in two consecutive minutes before a further 100 m of deepening and within 20 minutes. Minute labels leave audibility, arrival order, prior exposure and vessel context unresolved. A pressure outcome avoids inferring a movement from a change in click marks. It also misses behavior that happens above 100 m or without a shallow return. For a direct comparison, first establish coverage of active and silent approaches during eligible descending phases on multiple independent tagging dates, with timed arrivals, full pressure follow-up and counterbalanced pass order.

[Plan at first commit](https://github.com/SeiOkami/whales2human/blob/ef0823573c0fee15fe622b196266b31f5bea2ca6/experiments/s23-sonar-shallow-return/plan.md) · [Replay](../../experiments/README.md#s23-shallow-returns-after-sonar-starts). The independent check agreed on all 30 candidate starts, their exclusions and matches. [S23](../../SOURCES.md#s23-norway-sonar-states) is the CC0 minute release by Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller (2016), previously used in [#89](https://github.com/DenisSergeevitch/whales2human/pull/89) and [#2058](https://github.com/DenisSergeevitch/whales2human/pull/2058). [#4648](https://github.com/DenisSergeevitch/whales2human/pull/4648) concerns the start of upward movement. [#2063](https://github.com/DenisSergeevitch/whales2human/pull/2063) concerns depth and phase before exposure. No discovery changed.
