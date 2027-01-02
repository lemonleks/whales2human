# Received peaks rank new turns higher on thin support

T-3401 · @SeiOkami with Codex · 30 December 2026 · [#5161](https://github.com/DenisSergeevitch/whales2human/pull/5161)

On 15 of 35 reused video anchors, received peak counts ranked the visual neighbour's new turn more concordantly than its prior movement. The planned directional criterion held at both peak spacings. Three single-anchor deletions removed the support needed to compare the outcomes in one group. The lead was unstable under deletion.

[Follow-up #5440](../turn-rank-bounds/README.md) included seven unresolved ratings. New still outranks prior in all 128 assignments, but 24 lose the positive Dominica ranking. [Within individual recordings](../turn-rank-bounds/within.md), Mauritius has no comparison informative about prior motion.

## Same count, different visual outcomes

The [frozen plan](https://github.com/SeiOkami/whales2human/blob/c405b20dd9ef854ce154136afdf91aa58326ef3a/experiments/recheck-neighbour-turn-timing/plan.md) compares two labels against one received peak count in the three seconds preceding the anchor. Prior movement means noticeable projected heading or tilt change in those same three seconds. New turn means that two judges agreed the neighbour began a turn of roughly 20 degrees or more in the following four seconds. Continuation scored zero for the turn label. The [parent #3401](https://github.com/DenisSergeevitch/whales2human/pull/3401) used prior movement as a predictor and retired its forecast. [#4631](https://github.com/DenisSergeevitch/whales2human/pull/4631) kept that forecast fixed and examined unresolved turns. Here only the visual outcome changes. The comparison tests whether the same count also tracks visible activity during the counting window.

Pair anchors within camera group and identical prior approacher motion and silhouette overlap. A pair earns +1 for ranking the positive label higher and −1 for the reverse. Ties in count or label yield zero. All eligible pairs enter the denominator for both outcomes.

| Minimum peak spacing | Group | Pairs | Prior movement | New turn | New minus prior | Pairs informative for both labels |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 25 ms | Dominica | 29 | −12/29 | +1/29 | +13/29 | 0 |
| 25 ms | Mauritius | 6 | −1/6 | +4/6 | +5/6 | 2 |
| 80 ms | Dominica | 29 | −5/29 | +1/29 | +6/29 | 0 |
| 80 ms | Mauritius | 6 | −1/6 | +4/6 | +5/6 | 2 |

The equal-group difference is +0.640805 at 25 ms and +0.520115 at 80 ms. Among pairs with different future labels, all five rank that label correctly, one in Dominica and four in Mauritius. At 25 ms the prior label ranks correctly in 2 of 16 Dominica contrasts and 1 of 3 Mauritius contrasts. Dominica's 25 ms difference comes mainly from the inverse prior association, accounting for 12 of the 13 net pair-score points. The one pair with different future labels in that group has the same prior label.

| First exclusion reason | Dominica | Mauritius |
| --- | ---: | ---: |
| Disputed roles | 5 | 2 |
| Incomplete visual predictors | 6 | 0 |
| Unresolved judge rating | 3 | 3 |
| Definite disagreement | 1 | 0 |
| Retained | 11 | 4 |

One retained Dominica anchor is alone in its stratum. Dominica has six prior-movement and one future-turn positives among its 11 retained anchors. Mauritius has one prior-movement and two future-turn positives among four anchors. Only one Mauritius stratum has anchors. Pairs with the same future label can contribute through different prior labels. Pairs share anchors throughout.

At 25 ms, supported single-anchor deletions give gaps from +0.409091 to +0.590909 in Dominica and +0.666667 to +1.333333 in Mauritius. At 80 ms the Dominica range is +0.090909 to +0.363636 and the Mauritius range is the same. Deleting either anchor of Dominica's sole future-label contrast removes that group's future comparison. Deleting Mauritius's only prior-positive anchor removes that group's prior comparison. The lead remains after all 12 deletions with support in both groups. These ranges describe influence in the selected anchors.

## Replay

From the checkout root with Python 3.11+ and Git, run:

```sh
python -I experiments/recheck-neighbour-turn-timing/score.py
python -I experiments/recheck-neighbour-turn-timing/check.py
```

The scorer and frequency recount were committed in [`0ba209b78f428368b0d6d1e9231180a4cba64e1d`](https://github.com/SeiOkami/whales2human/commit/0ba209b78f428368b0d6d1e9231180a4cba64e1d) before scoring. The recount multiplies frequencies of count and joint-label cells and agrees with direct pair enumeration for both spacings and all 15 deletions. Both output all stratum summaries and concordance, miss and tie totals. Add `--cases PRIVATE_JSON` to the scorer for the complete private list of exclusions and pair results. The pinned input is the project's published anchor table, derived from Juan-Carlos Martinez's [S3401D](../../SOURCES.md#s3401d-dominica-surface-video) upload and Berkenbaum and colleagues' [S130](../../SOURCES.md#s130-mauritius-sparring) encounter. The first filming date is unverified. The second group is one encounter from 4 May 2023. The underlying media terms are unclear. The audit adds no media or copied inputs.

The prior window overlaps the sound measurement, the future window is longer and uses a different rating rule, and requiring agreement on later motion selects the sample after the anchor. Anchor selection, beam orientation, projection and acoustic paths remain unresolved. Unassigned peaks and two reused camera groups cannot support an inference about listener response. The parent forecast stays retired. A new test needs independent synchronized encounters, identical blind movement ratings on both sides of prescheduled anchors, and bounded direct arrivals for identified individuals.
