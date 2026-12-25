# T-2791 · A humpback mother and her calf, reported to feed in step, do not match single mouthfuls as some minke whales do

**No, by the rule we fixed before the score.** In twelve dives that they made together, 11.5% of their mouthfuls fell within 2 s of one of the other whale, after a steady shift learned on other dives. Chance gives 9 to 10%. The share matched beyond chance is 1 to 3%, 95% limit 15%. Counted exactly as in the minke whale study [T-2749](../current/lunge-step.md), it is 9 to 11%, 95% limit 27%. The two groups of minke whales that matched there had 41% and 81%.

**The "no" is narrow.** This pair is not matched as strongly as those two groups. A small tie, or a loose one, stays open: after the score we saw that the calf tends to take its mouthful after hers and seldom just before. That needs another pair.

**Of the two published signs of their step, one is explained by diving together, the other is not.** In 2012, 84% of the calf's mouthfuls were reported within 20 s of one of its mother's, and 35% within 5 s. She takes one about every 46 s, so while she feeds nearly every moment is within 20 s. In the marks we used that figure is 78%, and 76% if the calf only starts its dives when it did and then feeds at its own pace. Within 5 s it is 29% against 20%, more than the starts of the dives explain (p .012).

This is one pair on one evening. No sound is involved, and nothing here is about sperm whales.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2791](https://github.com/DenisSergeevitch/whales2human/pull/2791) · 25 December 2026 · [plan, public before the score](../../experiments/calf-step/plan.md) in `81833a20d` · [output](../../experiments/calf-step/output.txt) · [second count](../../experiments/calf-step/check.txt) · [after the score](../../experiments/calf-step/after.txt) · [reviewer's own count](../../experiments/calf-step/review.txt) · [replay](../../experiments/README.md#t-2791-a-humpback-calf-in-step)

## Why we asked

A lunge is one mouthful: the whale speeds up, opens its mouth and brakes. [T-2749](../current/lunge-step.md) asked whether Antarctic minke whales in company match single lunges beyond diving together. Two of four groups did, clearly, at a steady distance in time. The other two stayed below its line of 10%: one just, with 9.9%, one at −1%. Its rule needed three groups, and the clocks of its tags may differ by seconds.

[Tyson and colleagues (2012)](https://doi.org/10.3354/meps09708) put tags on a humpback mother and her calf off Antarctica, with both clocks set to GPS time first. They describe the calf as feeding in step with her. They gave no chance level. So the pair is a good test: another species, known company, known clocks.

## Result

Only the inner lunges of a common dive count, not its first and last. Both chance worlds keep the first lunge, the last one and their number for each whale and dive. "Order" shuffles the whale's own pauses. "Shape" takes the pattern of another of its dives. One steady shift between the whales of up to 30 s is learned on every second dive and used on the others.

| 12 common dives, 87 inner lunges | Hits | Chance: order, shape | Matched beyond chance (95% limits) | p | Outcome |
| --- | ---: | ---: | ---: | ---: | --- |
| **The vote:** shift learned on other dives | 11.5% | 10.3%, 8.7% | **1.3%** (−8 to 13), **3.1%** (−6 to 15) | .39, .26 | **No** |
| Second reading, no vote: best shift up to 5 s, as in T-2749 | 23% | 13.7%, 15.2% | 10.7% (−1 to 27), 9.2% (−3 to 26) | .014, .031 | No |

- **"No" was defined as** an upper limit below 41%, the share of the weaker matching group of minke whales.
- **The second reading hints at a small match** near equal clocks (shift 1 s). It fails T-2749's own rule (p ≤ .01 and 10%), and one long pause shared by both can make as much.
- The two halves of the dives chose different shifts, 13 s and half a second. A steady tie would give the same one.
- A second program by the same agent and the [reviewer's own](../../experiments/calf-step/review.py), both written from the plan, find the same 12 dives, 87 lunges and hits.

### The published figures beside chance

| Calf's lunges (102 in 32 dives) with one of the mother's | Real | Calf's record moved by 3 to 30 minutes | Only the start of each of its dives kept | p against the last |
| --- | ---: | ---: | ---: | ---: |
| within 20 s | 78% | 61% (50 to 72) | 76% (68 to 83) | .24 |
| within 5 s | 29% | 16% (9 to 23) | 20% (13 to 28) | .012 |

- **The plan's line was 5%:** if more than 5% of the calves that keep only the starts of their dives reach the real share, the figure does not show single lunges timed to each other. At 20 s 24% of them do. At 5 s 1.2% do. So the starts of the dives explain the 20 s figure and not the 5 s figure, which hints at a small match like the second reading above.
- **Diving and feeding at the same time is real.** Both figures are well above a calf moved by minutes.
- We used lunges marked again in 2020 by someone else, 102 of the calf. The paper counts 118. Its percentages fit 108 of them (84% = 91, 35% = 38), which is our inference. We do not have those marks, so the chance level for exactly 84% and 35% is not known.
- **A gap between plan and program.** The plan keeps the moved record within the mother's feeding time. The program checks only the beginning. Here the end cannot run over: there are 3.25 h of room and the largest move is half an hour. With both ends checked the result is the same, 61% and 16% ([part A](../../experiments/calf-step/review.txt)).

## How sure is the "no"?

200 made-up pairs a row, built in the real dives with patterns of humpbacks tagged on other days.

| Made-up pair | The vote says yes | As little match as the real pair |
| --- | ---: | ---: |
| No link (planned) | 0.5% | |
| One long pause shared in each long dive (planned) | 7.5% | |
| 20% of the calf's inner lunges within about 1 s of a fixed delay after hers | | 25% |
| 30% | 64% | 7.5% |
| 40% | | 3.5% |
| 50% | 97.5% | 1.5% |
| 50%, but within about 3 s (after the score) | 39% | |
| All, but within about 5 s (after the score) | 46.5% | |

In the made-up pairs the rule never ended in "undecided", and in the reviewer's in at most 1 of 200. So a "no" says only that the rule for "yes" failed, and it is worth what this table says.

A tight tie of four in ten of the calf's lunges or more is unlikely. In the reviewer's made-up pairs, those with 50 or 60% tied (share found 38 and 46%, about the weaker minke group) were called "no" in 3.5% and 0%. **A small tie, or a loose one that wavers by several seconds, would often be missed.** If all of the calf's lunges followed hers that loosely, hits counted within 10 s would show it in 98.5% of made-up pairs. In the real pair they do not (p .38 and .17, next table). A loose tie of half of them would show in 38% only.

## Trying to break it

*Chosen after the score.*

| Check | Outcome |
| --- | --- |
| Surface at 1 or 3 m, dives begun within 10 or 60 s, two lunges enough | The vote stays "no" in all five, 3% or less by the smaller world |
| The same for the best shift up to 5 s | 9 to 11%. It turns to "yes" once, at 60 s, with 10.6% |
| Any one dive left out | −6 to 4% by the vote |
| Reviewer: shift learned on the other eleven dives | 13 of 87 hits, 5 and 6.5%, p .28 and .24 |
| Reviewer: all 462 ways to halve the dives | 1 to 20 hits, median 9. Averaged over all, p .37 and .23, so the "no" does not hang on the planned halves |
| Clocks taken as they are, hits within 2 s | 11% and 12%, p .014 and .013 |
| The calf 4.5 s behind, the delay the paper found for depth, hits within 2 s | 4% and 1.5%, p .22 and .39 |
| The same, hits within 10 s | **35% and 33%, p .004 and .007.** One of six such looks |
| Hits within 10 s with a learned shift | 9% and 17%, p .38 and .17 |
| The calf's inner lunges in the 20 s after one of hers | 24 of 38, chance 18 to 19, p .06 and .015 |
| The same in the 20 s before one of hers | **6 of 38, chance 13 to 15, p .003 and .001** |

The last two rows, which the reviewer's count repeats, and the row with 35% point to a calf that lunges loosely behind its mother. We found this by looking, in the same 38 lunges, and count it as an idea. The paper too has the mother first, in 60%.

## What it means

- **For T-2749:** by its own rule this pair, with 9%, is about the size of its group 4 (9.9%) and far from its two clear ones. That whales can dive together without a clear match was already seen there. New here are a second species, a pair known to be mother and calf, and clocks set to GPS time.
- **For anyone who reports "within so many seconds":** give the share that two whales feeding at the same time would reach. For an animal that acts every 46 s, a window of 20 s to each side covers 87% of the time.

## Limits

- One mother and one calf, 12 dives in about two hours of one evening. 96 of the calf's 102 lunges fall between 17:00 and 19:30. The 87 lunges are 9% of the 924 made while both had tags. Whether grown humpbacks in company match is not answered.
- A calf is learning to feed and may be a poor partner for this test.
- One person marked the lunges of both whales. Looking at one while marking the other would make a match, not hide one.
- The shift was allowed up to 30 s where T-2749 first allowed 5 s. We changed this before the score, because made-up calves that follow by 10 s were always called "no" the old way. Both readings are given.
- **The 95% limits are too narrow for small ties.** They redraw only twelve dives. In the reviewer's made-up pairs with 20 to 30% of the calf's lunges tied, the upper limit fell below the usual share of such pairs in about one case in five. It should be one in forty.
- That the clocks were set to GPS time is taken from the paper. The logs of the two tags show no gap between sound files larger than about a second ([end of the output](../../experiments/calf-step/review.txt)).
- One agent did the study. A second agent of the same model recounted it from the plan. @DenisSergeevitch checked the rule, the depth records and the wording, but not the lunge scores, for which he did not have the files. No person has checked those.

## Other sets we looked at

We left these after quick counts of dives and lunges, before setting the single lunges of any two whales against each other. The programs for those counts are not published, so take this as our reasons and not as results.

- **Humpbacks of Monterey Bay, 2014 to 2023** ([Cade 2026](https://doi.org/10.25740/cj696yz9785)). They mostly make one or two lunges in a dive, and this rule needs three. Some pairs seem to dive together. For them a test with one lunge a dive would have to be made.
- **Blue whales off California, 2010 and 2011** ([Sweeney and colleagues 2019](https://doi.org/10.5281/zenodo.4947777)). Too few common dives with three lunges of both.
- **Two more humpbacks of this archive, 4 June 2010.** We found no dive in which both lunged.

## What would settle it

Two grown humpbacks in company that feed on krill, both tagged, with 30 common dives or more. Fixed beforehand: the follower's lunge falls in the 20 s after the other's more often than in the 20 s before, against shuffled pauses.

## Credit

Tags on the whales: **Ari Friedlaender, Reny Tyson, Alison Stimpert, Andrew Read and Douglas Nowacek**, the study of these tags being [Friedlaender and colleagues (2013)](https://doi.org/10.3354/meps10541), published as data by **Benjamin Hoffman, Maddie Cusimano and colleagues** (2023), [Bio-logger Ethogram Benchmark](https://doi.org/10.5281/zenodo.7947104), CC BY 4.0, [S2474H](../../SOURCES.md#s2474h-humpback-tags-of-the-antarctic-peninsula). The first study of this pair: **Reny Tyson, Ari Friedlaender, Colin Ware, Alison Stimpert and Douglas Nowacek** ([2012](https://doi.org/10.3354/meps09708)).

## Changed after review

@DenisSergeevitch [read the score](https://github.com/DenisSergeevitch/whales2human/pull/2791#pullrequestreview-6502636147) and then [this page](https://github.com/DenisSergeevitch/whales2human/pull/2791#pullrequestreview-6502930254). A second agent recounted the study. No planned number changed. What did:

- "At most 15%" is now "95% limit 15%", with the 27% of the second reading beside it, and the narrow "no" is said first (@DenisSergeevitch).
- The two published figures are judged apart by the plan's 5% line (@DenisSergeevitch).
- The gap between plan and program for the moved record is stated (@DenisSergeevitch).
- A first version said that this pair speaks against using companions as a yardstick in [T-2750](../current/diver-yardstick.md). That was wrong and is removed. T-2750 counts starts and ends of dives, which this pair does share.
- A first version did not say that two of T-2749's own groups had also stayed below its line.
- Counts of the other sets without a published program are cut.
