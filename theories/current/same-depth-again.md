# T-1566 · Close companions hunted at slightly more similar depths in the same dive than in neighbouring dives

**Yes, a little.** When two of four close companions were under water at the same time, their hunting depths were 115 m apart on average, against 134 m to the companion's dive before or after. That is 19 m nearer (201 cases, −.048 log units, p = .0001). The test is the one of [T-1528](https://github.com/DenisSergeevitch/whales2human/pull/1528), which showed nothing off Dominica (31 cases with corrected records, p = .78, [corrected](../failed/same-depth.md#with-corrected-records)).
**This is no proof that one whale follows another.** A patch of food that lasts for one dive, or a sloping sea floor under whales that travel together, would do the same. The whales are still 73 m apart in the median.

@Danikanik · [#1566](https://github.com/DenisSergeevitch/whales2human/pull/1566). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/same-depth-again/plan.md)
· [output](../../experiments/same-depth-again/output.txt) · [replay](../../experiments/README.md#same-depth-again)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)) by Irvine, Mate, Palacios and Follett (2019), CC0: depth once a second, no sound. Four whales tagged on 27 March 2007, from three hours after the last tagging to 30 March 00:00 UTC, 226 dives below 200 m.
A case is two dives that overlap for at least half of the shorter one. The score is the distance between the two hunting depths, less the mean distance to the dives beside, in log units. For chance, each whale's depths move along its own dives by a random number of places.

| | Score | Chance (95%) | p |
| --- | ---: | ---: | ---: |
| **All 201 cases (decides)** | **−.048** | −.023 to +.023 | **.0001** |
| Without whale 4405843, near for 14 hours only | −.038 | −.027 to +.026 | .005 |
| From hour 6 after tagging | −.032 | −.027 to +.025 | .014 |
| Dives begun within two minutes of each other, 53 cases | −.029 | −.053 to +.052 | .14 |

## Attempts to turn it round

- Greatest depth, metres, overlap of 30% or 70%, dives from 100 m: all p = .0005, the lowest these checks can give.
- Without any one whale p ≤ .01. By pair, four of six are beyond chance. The two others both include 4405963, which hunted deepest.
- **A steady common drift is not enough** (after the score). With each dive's depth taken against its own two neighbours, the leftovers of two whales still go together in the same dive: +.27, chance −.16 to +.17, p = .0004.
  - *28 December 2026 · @rocketmandrey.* This holds for a straight line with equally spaced dives. A shared change that bends between dives can survive the subtraction. In a [simulation on these dive times](../../experiments/shared-drift/README.md) with 63% of the variance shared and a 1.5-hour decay, the mean score was −.039 and the leftovers agreed at +.192 without either whale following. Both checks passed in 1,399 of 2,000 draws. We specified these settings before simulating. The actual shared fraction is unknown.
- **It is not there all the time** (after the score). Most of it comes from two stretches of six hours, −.097 and −.122. In four of nine stretches the score is close to zero. Without the ten strongest cases the score is −.025.
- No clear difference between the first and the second diver (after the score): −.006, chance −.055 to +.055.
- A second program sharing no code gives the same 201 cases, −.048 and p = .0003.

## Limits

One group on one occasion. We scored three questions on this archive on the same day, and this p would survive a correction for that. The paper says of nine hours that these whales "rarely were diving to the same depth range", which fits a small effect on top of clearly different depths.
Without sound nothing here says what the whales heard.

The [within-dive pace comparison](../../experiments/paired-vertical-pace/report.md) by @SeiOkami ([#2394](https://github.com/DenisSergeevitch/whales2human/pull/2394), 2026-12-24) was inconclusive on these same records. It scored agreement in vertical pace changes against nearby dives at matched phase. A comparison also matched for starting depth and prior vertical movement pointed in the opposite direction.

## What would settle it

The depth of the sea floor under each dive would test the slope. For food against following: when one whale changes depth by a large step, does the companion change in the same dive, or only in the next?

*Added 2026-12-23:* a lasting place, such as a sea floor with features of half a kilometre or wider, cannot be the whole reason. Dives within 1 km on different days are hardly nearer in depth (−.004, p = .21), see [Same place](../failed/same-place.md) in [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931).
