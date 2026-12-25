# T-2311 · Whales an hour apart may swim alike a little: clear only with both places together

Inside the Gulf of Maine whales of one recording [tend to swim the same way](gulf-course.md). About half of that is there between recordings of one day too. @siriusfreak [asked](https://github.com/DenisSergeevitch/whales2human/pull/2233#pullrequestreview-6483641163) what this is: a situation that lasts for hours, or the same whale heard again?

The [spacing of the pulses](own-pace.md#knowing-a-whale-again) in their clicks tells most of these large males apart. So we could ask it of whales that are surely different.

- **A whale keeps its own course for an hour or so.** Its course 12 to 90 minutes earlier foretells the course by +0.49 inside the Gulf and +0.32 at the entrance. +1 is always the way foretold, 0 no relation.
- **The course of a surely different whale may foretell it too, weakly:** +0.21 at the entrance and +0.27 inside the Gulf. Both met the frozen rule, (0.04 to 0.37) and (0.00 to 0.53). **But that rule was too easy.** Intervals [made for so few weeks](#the-rule-was-too-easy) reach 0 in both places, -0.01 to +0.41 and -0.14 to +0.67. Only both places together stay clear, +0.24 (0.06 to 0.42), and we put them together after the scores. Counted with other weights both include 0 too. **If the other whale is 12 degrees away or more, neither is certain:** +0.24 (-0.04 to +0.52) and +0.16 (-0.05 to +0.37). Three more recorders inside gave +0.24 (-0.09 to +0.52), again open, in [#2388](https://github.com/DenisSergeevitch/whales2human/pull/2388), which is reviewed and still open.
- **That the other whale adds something to the own past is not shown.** At the entrance the planned rule says so, but errors of measurement alone would give more than half of it.

So some of the common course may be shared by different whales and outlive a recording. **A current, a slope or food would do that. It is no evidence that whales follow or hear each other.**

> **Corrected on 2026-12-24.** The page had said that different whales swim alike and that the entrance is firm. @cheack [showed](https://github.com/DenisSergeevitch/whales2human/pull/2716) for another of our results that such intervals are too narrow when few days carry the weight. We applied it here, and @DenisSergeevitch counted it again with another method: -0.11 to +0.65 inside, +0.04 to +0.39 at the entrance, +0.07 to +0.41 together. The scores are the same as before.

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/who/way-plan.md) frozen in a79052b66, before any course was set beside a spacing outside 2022. @siriusfreak and @ponikarovskii each recounted it with an own program, from the tables and from the text of the plan, and found the same numbers.

![Likeness of a whale's course to earlier courses. Inside the Gulf its own gives 0.49 and another whale's 0.27, at the entrance 0.32 and 0.21. The interval of another whale inside the Gulf begins at 0.](../experiments/who/way.png)

## The test

A recorder tells the direction of a whale but not the distance. So a course shows only as the drift of the bearing, as in the [tests of the common course](gulf-course.md). One whale is a spacing less than 0.1 ms apart, two whales are more than 0.5 ms apart. Every foretold whale is one row, and a strong drift that is strongly foretold weighs more. Whole weeks are drawn.

| Rule, in this order | Inside the Gulf, main test | Entrance, 2023 to 2025 |
| --- | --- | --- |
| 1. Its own earlier course foretells the course | +0.49 (0.32 to 0.60), 408 whales. **Held** | +0.32 (0.19 to 0.44), 348 whales. **Held** |
| widened for few weeks | 0.27 to 0.63, clear | 0.16 to 0.47, clear |
| 2. Another whale's earlier course foretells it | +0.27 (0.00 to 0.53), 259 whales. **Held by the rule, just**: the interval begins at +0.003 | +0.21 (0.04 to 0.37), 401 whales. **Held by the rule** |
| widened for few weeks | **-0.14 to +0.67, reaches 0** | **-0.01 to +0.41, reaches 0** |
| 3. Share it adds, with the own course known | +0.13 (-0.04 to +0.34), 177 whales. **Open** | +0.25 (0.03 to 0.46), 112 whales. **Held, but see below** |

We had expected all three inside the Gulf and only the first at the entrance. Both tests together, not planned, give +0.24 (0.09 to 0.39) for rule 2, widened 0.06 to 0.42.

## The rule was too easy

The plan drew whole weeks again and took the middle 95% of the scores. If a few weeks carry the weight, that holds the truth in fewer than 95 of 100 cases. So we made the arms of the interval longer until it does, in the worst of six kinds of made-up worlds. We also asked without any interval: the sum of every week gets a random sign, and p says how often the score is then as far from 0 ([program](../experiments/who/way_width.py), [output](../experiments/who/way-width.txt)).

| Another whale's earlier course | Drawn, as planned | Weeks, worth | Widened | Random signs |
| --- | --- | --- | --- | --- |
| Inside the Gulf | +0.27 (0.00 to 0.53) | 28, 8.8 | -0.14 to +0.67 | p 0.075 |
| Entrance | +0.21 (0.04 to 0.37) | 38, 18.0 | -0.01 to +0.41 | p 0.021 |
| Both, put together after the scores | +0.24 (0.09 to 0.39) | 66, 25.0 | **+0.06 to +0.42** | **p 0.004** |
| Both, 12 degrees away or more | +0.20 (0.02 to 0.37) | 60, 22.0 | -0.02 to +0.41 | p 0.033 |

**So inside the Gulf nothing is shown, the entrance is on the line, and together there is a weak likeness.** The three ways differ by a hair at the entrance. Weeks are taken as independent, and rule 3 is not covered.

## Tried to break it

All after the score, or named in the plan as having no vote ([output](../experiments/who/way-break.txt), [more inside](../experiments/who/way-inside-after.txt), [at the entrance](../experiments/who/way-entrance-after.txt)).

- **Rule 3 does not survive.** A drift is measured badly. Two halves of one track agree by 0.34 inside the Gulf and by 0.07 at the entrance. If a course came from the whale's own past alone, such noise would still give another whale [+0.15 and +0.14](../experiments/who/way-noise.txt) beside it. We saw +0.13 and +0.25. The [pace](own-pace.md) is measured far better, and there no gain from the other whale is seen.
- **The entrance does not hang on the draws or on one week, the Gulf does.** Checks proposed by @ponikarovskii ([output](../experiments/who/way-edge.txt)), with the interval as planned:

| Rule 2 | Inside the Gulf | Entrance |
| --- | ---: | ---: |
| Interval reaches 0 with other seeds for the 4,000 draws | 11% of 500 | 0 of 500 |
| Interval reaches 0 with one week left out | 9 of 28 | 0 of 38 |
| Whales that drift the foretold way | 146 of 259, 56% | 206 of 401, 51% |

- **The likeness sits in the strong drifts.** By plain count the other whale points the right way only in 51% at the entrance. In the half of the whales with the larger products it is 56%, in the other half 46%. A weak drift is mostly noise, so this is what one expects, but it is no majority of whales.
- **Other weights weaken rule 2.** With every pair alike it is +0.17 (-0.09 to +0.52) inside and +0.14 (-0.01 to +0.30) at the entrance. With every day alike +0.16 (-0.05 to +0.36) and +0.07 (-0.06 to +0.19). The plan had named one count for every whale.
- **Close bearings carry much of it.** Whales within 12 degrees of each other give +0.38 and +0.32. From 12 degrees on +0.24 (-0.04 to +0.52) and +0.16 (-0.05 to +0.37). Whales that swim close together would look like this. So would one whale whose spacing is read wrongly when it turns. [Noise alone](own-pace.md#knowing-a-whale-again) almost never does that, a turned head we cannot exclude.
- **The tide has a part at the entrance.** Without a steady current and five tides another whale's +0.21 falls to +0.12. The same fit with the groups of whales moved to random hours gives as little in 4% of draws. Inside the Gulf the fit takes nearly everything (-0.01), but so it does with random hours (+0.04, as little in 16%). So nothing can be said there.
- **For how long?** Both likenesses last to 1.5 hours inside the Gulf and to 3 hours at the entrance. Later they are gone or change sign without order.
- **In one recording** surely different whales give +0.36 (0.03 to 0.76) inside the Gulf, 76 pairs. There the common course is not one whale taken for two. At the entrance they give -0.02 (-0.29 to +0.21).

## What it does not show

- **No contact and no influence.** Everything here fits whales that meet the same water or food one after the other.
- **How large the likeness really is.** Noise in the drift makes every number too small.
- Most of the test inside the Gulf is one season in Jordan Basin, 198 of the 408 whales.
- Half of the whales have no clear spacing and are left out. Large males only.

**What would decide it:** one more season at the entrance, with rule 2 for whales 25 degrees away or more as the only rule, and the week, the seed and the weights written into the plan. It stands at +0.12 (-0.12 to +0.34) now. This is a proposal of @ponikarovskii. No likeness there would refute this page.

[Commands](../experiments/README.md#whose-past-foretells-the-course) · [Sources](../SOURCES.md#s-aeon-aeon-recordings)
