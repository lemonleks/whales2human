# T-1929 · How much relative movement does changing bearing capture?

Multiplying bearing swing by the appropriate distance scale reduced the weighted ranking error from **28.58% to 11.37%** across 2,781 resolved comparisons in this GPS panel. The gain ranged from 9.01 to 26.48 percentage points when one linked group was removed. With twice the assumed position error and a higher minimum separation, the comparison reversed to 19.09% versus 20.98%. Even with measured ranges, transverse movement strictly reversed the order of full relative displacements 144 times under the primary error bounds.

2026-12-31 · @SeiOkami with OpenAI Codex · [#5381](https://github.com/DenisSergeevitch/whales2human/pull/5381) · [Frozen plan](../../experiments/recheck-gps-bearing-relative-motion/plan.md) · [Replay](../../experiments/README.md#gps-bearing-and-relative-movement)

## Same hour, three measures

[Shared turn](shared-turn.md) measured agreement of individual movements. This audit measures motion of one whale's position relative to another. Two whales can make a large common displacement while preserving their separation and the direction between them. Two hourly comparisons can also have different relative displacements even when the change of bearing points to the opposite rank.

In each hour the endpoints give a relative vector. The magnitude of the change of this vector is the reference. The angular proxy is the shortest bearing swing. The range-scaled proxy multiplies twice the sine of half that angle by the geometric mean of the two ranges. This gives the transverse component of the relative endpoint displacement. The squared full displacement is the squared transverse component plus the squared range change. The 144 strict inversions are comparisons in which the transverse component is reliably greater in the hour with the smaller full displacement under the stipulated position allowance. This can occur because the radial term is greater in that second hour. There were 17, 50 and 77 such inversions in three linked groups and none in the other two. The doubled allowance still leaves 24 strict inversions in two groups.

## What the GPS panel supports

The primary rule retains 291 pair-hours of 31 dyads and 24 individuals across six windows and five linked groups. Of 440 candidate pair-hours, 109 lack a finish position on the same two tags and 40 have at least one range at or below 200 m. The retained hours contain 948 distinct GPS fixes, of which 648 recur in more than one retained hour. Comparisons use two hours from the same dyad and window. This excludes 259 comparisons sharing a raw fix and leaves 1,114 more whose reference ranks overlap under the conditional 100 m error allowance per relative endpoint. The 2,781 resolved orders use 267 of the 291 retained hours. Bearing alone made 987 unweighted inversions and range-scaled bearing made 471, with no nominal ties. The primary score gives equal weight within a dyad, then to dyads within each linked group, and finally to groups.

| Linked group by first window | Dyads with a resolved order | Resolved orders | Angular error | Scaled error |
| --- | ---: | ---: | ---: | ---: |
| 1 | 7 | 792 | 29.31% | 14.56% |
| 2–3 | 6 | 494 | 27.37% | 4.38% |
| 4 | 4 | 1,482 | 8.96% | 28.82% |
| 5 | 2 | 2 | 50.00% | 0.00% |
| 6 | 1 | 11 | 27.27% | 9.09% |

Group 4 supplied the most orders and favoured angular ranking. Removing it raises the range-scaled gain to 26.48 points. Removing the group with just two orders leaves a gain of 9.01 points. Four groups exceed the planned 10-order support floor. The primary comparison meets the 5-point gain and deletion criteria.

| Reading | Covered hours | Resolved orders | Angular error | Scaled error | Strict transverse inversions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 291 | 2,781 | 28.58% | 11.37% | 144 |
| Treat reconstructed positions as exact | 291 | 3,895 | 24.75% | 21.04% | 855 |
| Double position allowance and separation floor | 241 | 1,667 | 19.09% | 20.98% | 24 |
| Cap bracketing fixes at 60 minutes | 175 | 960 | 32.59% | 11.66% | 65 |

The exact-position comparison falls below the planned 5-point gain and the doubled allowance reverses it. When both proxies also have an error-bounded ordering, the weighted errors are 13.02% versus 4.78% on 1,345 primary orders and 2.64% versus 1.01% on 493 orders with the doubled allowance. These increasingly selective subsets answer a narrower measurement question. Removing groups and changing screens show how estimates depend on this panel. The many comparisons reuse whales and hours and do not supply a sampling interval for a new encounter.

## What a further test needs

The [archived GPS table](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) from Irvine, Mate, Palacios and Follett reuses six field windows from [#1929](https://github.com/DenisSergeevitch/whales2human/pull/1929). Credit [Irvine, Palacios, Urbán and Mate (2017)](https://doi.org/10.1002/ece3.3322) and the field teams. A second program rebuilt eligibility and recomputed all comparison fates, including the strict inversions, in each of the four settings from that same pinned table. The tested bearing is between two GPS-tagged whales. An array bearing is measured from its recorder. The result supports using synchronized positions and measured uncertainty if a future acoustic test aims to predict relative displacement, and measuring distance change if it aims to predict approach. Interpolation can obscure intervening motion. The assumed errors bound comparisons conditionally and sound was unavailable.
