# Does unit repertoire change persist among the same named callers?

T-2736 follow-up · @SeiOkami with Codex · 2026-12-31 · [#5256](https://github.com/DenisSergeevitch/whales2human/pull/5256) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/fe05beca1b267aefccd04a18ce32007d3bc14d45/experiments/recheck-named-repertoire-shift/plan.md)

**Changes within returning callers contributed 0.1052 to the observed shift, compared with 0.1660 for changes in caller shares and coverage.** Across the same named whales, equal three-mark samples differed by 0.3689 between years versus 0.4502 between dates within a year. Both comparisons fell short of the planned direction on these reused recordings.

The 8,719 rows of [S01](../../SOURCES.md#s01-dominica-dialogues) left 1,483 codas in 88 caller-date cells across 40 historical dates after screening. Exclusions in sequence were 3,789 outside the key range or nonunique, 814 outside EC1, 271 by unit or type label, 2,333 by ID, eight by gap validity, four in duplicate groups and 17 in cells with fewer than three codas. The date, unit-conflict and click-count screens excluded zero. Eight unit-year pairs in F, J and U qualified. The two years had at least two credited callers in common in every candidate pair. The [parent study](../../theories/current/vocal-preferences.md) measured whether the same caller's repertoire returned. Here the quantity of interest is each component of the unit's recorded change.

## Where the shift came from

Full shift is total variation. Each component is signed and aligned with the direction of the observed change at each type. Share covers changes in the weights of returning contributors, within covers changes in their type distributions, and coverage includes entering or departing contributors in the catalogue and the date weights affected by restricting to returners. The three components sum to the full shift. Year pairs have equal weight within each unit and units have equal weight overall.

| Unit and years | Returning / earlier only / later only | Full shift | Within | Share | Coverage | Within minus share and coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| F 2005–2008 | 3 / 3 / 0 | .3260 | .3117 | −.0774 | .0917 | +.2973 |
| F 2005–2009 | 3 / 3 / 0 | .1702 | −.0951 | .2591 | .0062 | −.3603 |
| F 2005–2010 | 4 / 2 / 1 | .3629 | .2192 | .1739 | −.0302 | +.0755 |
| F 2008–2010 | 3 / 0 / 2 | .3650 | .1054 | .2625 | −.0029 | −.1543 |
| J 2007–2009 | 2 / 1 / 1 | .1300 | .0383 | .0086 | .0831 | −.0534 |
| J 2007–2010 | 3 / 0 / 0 | .1669 | −.1341 | .3010 | .0000 | −.4351 |
| J 2008–2010 | 3 / 1 / 0 | .1647 | .0661 | .1372 | −.0386 | −.0326 |
| U 2008–2010 | 2 / 0 / 2 | .3537 | .1902 | .0019 | .1616 | +.0268 |
| Unit-weighted mean | | .2712 | .1052 | .1018 | .0642 | −.0608 |

The within-caller component came out larger than share plus coverage on three of eight pairs. Even when restricted to returners, the aligned within-caller contribution was .1031 versus .1091 for changing caller shares. Reweighting the earlier individual profiles by the later caller shares left .2016 total variation error on the observed later returner profile, versus .2123 from keeping the earlier returner profile unchanged. J in 2007–2010 had no changing caller roster, yet the caller-share component alone exceeded the full shift as the within-caller term pointed against it.

## How large were ordinary date differences?

For the same ID and year pair, compare the expected squared distance between two three-coda samples on different dates. Averaged over 20 supported ID-by-year-pair comparisons from nine IDs, the cross-year distance was .368914 versus .450165 within years, a difference of −.081250. The 11 comparisons with a within-year reference in both years gave .428528 versus .485413, a difference of −.056885. Seven of eight unit-year pairs contributed. The three remaining returner comparisons had only one usable date in each year. The table includes all nonpositive ID-level differences without identifying callers.

| Unit and years | Mean cross-year minus within-year | Nonpositive / supported | Nonpositive differences |
| --- | ---: | ---: | --- |
| F 2005–2008 | +.131161 | 1 / 3 | .000000 |
| F 2005–2009 | +.023908 | 2 / 3 | −.009259, .000000 |
| F 2005–2010 | +.031036 | 2 / 4 | −.208226, −.013889 |
| F 2008–2010 | −.177003 | 2 / 3 | −.533333, −.091360 |
| J 2007–2009 | undefined | 0 / 0 | |
| J 2007–2010 | −.253509 | 2 / 2 | −.507018, .000000 |
| J 2008–2010 | −.149537 | 2 / 3 | −.480357, .000000 |
| U 2008–2010 | −.044504 | 1 / 2 | −.095714 |

| Omit one | Deletions | Within minus share and coverage | Cross-year minus within-year |
| --- | ---: | ---: | ---: |
| Date | 40 | −.128994 to +.031632 | −.226545 to −.012064 |
| Caller | 22 | −.105368 to +.088932 | −.135963 to −.011431 |
| Unit | 6 | −.104563 to −.004342 | −.123013 to −.021114 |

Both contrasts remained defined in all 68 deletions. Removing 12 February 2010, the most represented date with 186 marks, left gains of −.060135 and −.072124. Removing F, the most represented unit with 45 cells, left gains of −.073466 and −.123013. These are sensitivity ranges for the historical comparisons. Dates and IDs recur across pairs, and changes within an ID could reflect activity, age, attribution or what the observers recorded. The coverage component concerns credited contributors in this catalogue. The catalogue cannot establish arrival or departure from the social unit, the amount of time recorded, who was present or how a coda was learned. A new test needs repeat callers localized in comparable activities with documented coverage and attendance.

## Replay

Use Python 3.10+ and verify the pinned S01 file against the plan. The path in the example can be replaced with the local path to the archived CSV. Codex wrote the scorer and an independent recount. The recount rebuilds date cells, computes contribution by averaging two orders of reweighting and derives the squared sample distance by counting matches among pairs of sample positions. It agrees exactly for all 88 screened cells, eight decompositions and 20 sampling comparisons. After the scorer was run, the independent checker was corrected to use a rational zero rather than a floating-point zero when a type was absent. The frozen scorer and its result were unaffected. The plan header records the batch start on 30 December. The plan commit and both analyses were made on 31 December, with the plan and scorer committed before scoring.

```sh
python -I -B experiments/recheck-named-repertoire-shift/score.py --self-test
python -I -B experiments/recheck-named-repertoire-shift/score.py ../private/DominicaCodas.csv --cases ../private/cases.json
python -I -B experiments/recheck-named-repertoire-shift/check.py ../private/DominicaCodas.csv --against ../private/cases.json
```

The optional case file is kept outside the repository. It includes all comparisons, date/caller coverage, omission runs, and abstentions. The scorer reports `direction_not_supported`. The recount prints `CHECK PASS cells=88 pairs=8 ineligible=0 sample_ids=9`, `wish -0.060790100` and `sample_gain -0.081250429`.
