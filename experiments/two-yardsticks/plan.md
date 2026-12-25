# Plan · Do humpbacks and killer whales come back with the whale they were photographed with? Two yardsticks for the sperm whale test

@NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · written before the score

## Question

[T-2799](https://github.com/DenisSergeevitch/whales2human/pull/2799) asked of sperm whales off the Azores: two named whales, A and B, are photographed side by side. A third, C, is photographed that day at least 8 km away. When A is seen again on a later day, is B seen that day more often than C? Its answer was yes: 33% against 13% within two weeks, 22% against 9% after eight months or more. That page is still a draft.

**What is this number worth?** A doubter says: boats go back to the same corner of the sea, so whales of one corner come back together by themselves. Two species with known company can answer.

- **Humpback whales** off northern Iceland. On feeding grounds their company is held to be mostly short.
- **Killer whales** of the North Pacific. Many live in families that stay together for life.

If the rule measures company, killer whales come out high and humpbacks low. If it measures boats, humpbacks come out as high as sperm whales.

## What is known

- **Humpbacks.** [Ramp and others (2010)](https://doi.org/10.1007/s00265-010-0970-8) followed them for nine summers in the Gulf of St. Lawrence. Pairs of a male and a female parted within about two weeks. Females without a calf met again for up to six summers. [Weinrich (1991)](https://doi.org/10.1139/z91-425): most groups are brief, 11 of 37 steady pairs came together again in another year. [Wray and others (2021)](https://doi.org/10.1371/journal.pone.0245409) found pairs lasting up to 12 years in a Canadian fjord. **So humpback company is short on average, but not nil.** Off Húsavík in north Iceland 49 of 309 named humpbacks were seen in more than one year ([Klotz and others 2017](https://journal.iwc.int/index.php/jcrm/article/view/433)). We found no such count of company for Iceland.
- **Killer whales.** Fish eaters ("residents") stay with their mothers for life ([Parsons and others 2009](https://doi.org/10.1016/j.anbehav.2009.01.018)). Seal hunters ("Bigg's") live in small families that some young leave ([Baird and Whitehead 2000](https://doi.org/10.1139/z00-155), [Nielsen and others 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10244979)). The table holds both, and it does not say which whale is which.
- **Closest here:** T-2799, whose rule is taken over. [T-2750](../../theories/current/diver-yardstick.md) did the same kind of thing with goose-beaked whales for another measure. No page here uses these two tables. We found no print that puts the three species on one scale with far whales of the same day.

**What separates the explanations:** the humpback number, and what is left of it when A turns up in another place.

## Data

All three from [Happywhale](https://happywhale.com), Ted Cheeseman and the contributors, through OBIS-SEAMAP and GBIF, version 1.5.0, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). We publish counts only: no rows, no names, no places of single animals.

| Table | Read | Rows | SHA-256 |
| --- | --- | ---: | --- |
| [Humpback whale, Arctic Ocean](https://doi.org/10.82144/59b35120) | 25 December 2026 | 11,884 | `33aa78c996c91a0cae23be38ff89ecabf71152cf8c67f7b371611669c8bc8d26` |
| [Killer whale, North Pacific](https://doi.org/10.82144/1131e581) | 25 December 2026 | 10,141 | `3fbc234d98337b7acfb40fe664cde6795cb64894b1fa4d41f6911ffdee63c29f` |
| [Sperm whale, North Atlantic](https://doi.org/10.82144/7629ad4a), the file of T-2799 | 24 December 2026 | 8,368 | `86f896f9e837dda7a833312d5f5e745e55f45c1bd0d23916bda64f34e6996dea` |

**Seen before this plan.** Counts of rows, names, dates, places, pairs of one day and cases, and how often the *first* animal is seen again. Some remarks on rows, a few of which say who swam with whom. The sperm whale result. **Nobody has looked at whether the second humpback or killer whale comes back.**

**A first count was wrong.** Our list of ideas gave 10,141 named killer whale rows on 1,593 dates, 207 of them with near and far pairs. Rows whose animal is "(unknown)" had been counted as one animal. There are 4,374 named rows of 754 animals on 1,016 dates. For humpbacks 11,200 rows of 2,056 animals on 1,893 dates.

## The rule, unchanged

[`comeback.py`](comeback.py) is a byte-for-byte copy of the program of T-2799 at its plan commit `f9dc795d6` (SHA-256 `abe715cd95f8bc7cf9bbacb146aedb5e116680faef9fa0aceb18cfdf3e9756e0`). In short:

1. **Near:** a photograph of A and one of B within 30 minutes and 3 km. **Far:** same area, and all photographs of the two at least 8 km apart that day. What lies between is left out.
2. **Case:** an animal A on a first day with at least one near and one far animal, seen again within the window. **Days** 1 to 14, **years** 251 days or more.
3. **Share:** on each later date with A, is B seen that date, anywhere, by anyone? Averaged over the dates, then over A's near animals, and the same for the far ones. Each first day has the weight of its animals that are seen again.
4. **A place used on two dates or more is a stand-in** and not used for near and far. Its rows still count as "seen".
5. **YES** needs all of: near at least twice far, the 97.5% range of near minus far above zero, names exchanged within the day p ≤ .025, a range above zero beyond B's own rate, and a range above zero on later days with A 8 km or more from its first place. Without the last: **YES, PLACE NOT EXCLUDED**. **NO:** the range of near minus twice far lies below zero. Else **UNDECIDED**.

### Where the new tables force a change

Fixed before any return was counted.

| Rule of T-2799 | Here | Why |
| --- | --- | --- |
| Rows between 36 and 40.5° N, island groups as areas | All rows. Humpbacks: north Iceland (65 to 67.5° N, 20 to 16° W), Westfjords (25 to 20° W), Barents coast, Svalbard, else blocks of 3° by 8°. Killer whales: Baja (below 31° N), south California (to 35.4°), Monterey (to 38.5°), outer coast (to 47°), Salish Sea (to 49.6°, east of 125° W), south-east Alaska south and north (border 57.2°), Kenai, else blocks of 2° by 3° | Other seas. An area is 100 to 300 km wide, like an island group |
| Both whales come from the same collection on the first day | Not possible: 86% of humpback rows have no remark and none names a collection in a fixed way. All rows count as one collection | One animal under two names could make a far whale look gone |
| Range: wider of weeks and families | The same for the verdict. **Beside it and for the scale: widest of months, weeks, families and single animals A** | The biggest "family" holds 237 of 596 humpback cases. One huge unit makes a range too narrow |

## Counts

| | Humpback | Killer whale | Sperm whale |
| --- | ---: | ---: | ---: |
| Near pairs, dates | 2,542 on 543 | 4,335 on 587 | 2,316 on 694 |
| Far pairs, dates | 5,394 on 482 | 1,057 on 126 | 1,961 on 393 |
| **Days:** cases, first dates, months | 596, **199**, 40 | 183, **58**, 24 | 196, **97**, 46 |
| **Years:** cases, first dates, months | 457, **170**, 39 | 278, **65**, 31 | 419, **165**, 64 |
| Animals seen on one date only | 1,066 of 2,056 | 246 of 754 | 1,939 of 2,629 |
| Near pairs of the very same minute and place | 227 | 1,022 | 161 |

- 590 of 596 and 450 of 457 humpback cases lie off **north Iceland**. Half of the far pairs there are 16 to 41 km apart, about the distance between its two whale-watching fjords. So this is one humpback ground and not "humpbacks".
- Half of the killer whale cases lie in south-east Alaska, the rest in the Salish Sea, off California and off Kenai.
- What we find holds for animals that are seen again: half of the humpbacks, two thirds of the killer whales, a quarter of the sperm whales.

## The scale

**Near minus far, in points.** We tried two scales on made-up animals, before the score. The same made-up society was put into the real dates, places and numbers of names of the three tables. In points sperm whales and humpbacks read nearly alike. As a ratio, near over far, the same lasting groups look 0.65 to 0.8 times as strong in humpbacks, and in killer whales 1.6 times as strong within days but 0.36 times over years. So **points decide** and the ratio is printed beside them. T-2799 had argued for the ratio. That holds for one table and not between tables.

## Predictions

| | Days | Years |
| --- | --- | --- |
| **Killer whales** | near 50%, far 15%. YES | near 40%, far 10%. YES |
| **Humpbacks** | near 25%, far 17%. No YES | near 8%, far 6%. NO or UNDECIDED |
| **Sperm whales** (known) | 33%, 13% | 22%, 9% |

**Reading, for days and for years apart, each range 97.5%:**

| Reading | When |
| --- | --- |
| **THE SCALE HOLDS** | Killer whales give YES (with or without place), **and** humpback points are below three quarters of the sperm whale points with the whole range |
| **THE SCALE FAILS** | Killer whales give NO, **or** humpback points are above half of the sperm whale points with the whole range |
| **OPEN** | Anything else |

**If humpbacks come out high, it is either boats or real company.** Then the place rows decide which reading we give:

- **A away:** near minus far on later days with A 8 km or more from its first place.
- **A's second place without A:** on each later day we take the place where A was, and look at other days of the window on which somebody was named within 3 km of it but A was not. B's share on those days is taken off. Boats bound to a corner leave nothing here, company does.

If both are above zero, we say "humpbacks keep company too, more than held". If both hold zero, "boats". Else open.

## Rivals

| Rival | It predicts |
| --- | --- |
| Boats return to a corner and animals stay in theirs | humpbacks near the sperm whales, nothing left in the place rows |
| Boats bound to a fjord there, open sea here | the pull of the place is stronger for humpbacks than for sperm whales. It can only lift humpbacks. A low humpback number is then safe, a high one is not |
| Senders give all animals of a group, or only the best tail | changes near and far alike. Killer whale rows often list a whole group at one minute and place. Row without such pairs |
| One animal under two names | the two would be "near" and come back together. The same row takes out most of them |
| Far killer whales are of another kind (fish eaters, seal hunters) that never mix | lifts killer whales. It cannot be told from this table |
| Days with one boat | not in the test, near and far on one day need two places |

**Mirror in time.** The same with A's *earlier* days. Lasting company gives the same in both directions.

## Would it notice, would it be fooled?

The whole rule and the reading were run on made-up animals ([output](worlds.txt)). **All real dates, places, clock times and numbers of names per boat and place stayed. Only who was there was made up.** So gaps, busy days and boats that go back to a corner are the real ones. The made-up seas give about the real numbers of animals and cases.

**False YES of the rule, 30 runs each, by species.** No made-up animal has a lasting companion here.

| Made-up sea | Sperm: days, years | Humpback: days, years | Killer: days, years |
| --- | ---: | ---: | ---: |
| Each alone, anywhere in the area | 0, 0 | 0, 0 | 0, 0 |
| Threes that part after four days | 0, 0 | 0, 0 | 0, 0 |
| The same threes, bound to a corner for the season | 0, 0 | 0, 0 | 0, 0 |
| **Planted fake:** each keeps to one of six corners for life | 1, 0 | 0, 1 | **3**, 0 |
| **Planted fake:** the same, a new corner each year | 0, 0 | 0, 0 | **6**, 0 |
| **Planted fake:** the same, and the frequent animals share two corners | 0, 0 | 0, 0 | 0, 1 |

- In all, 12 false YES in 1,080. **Nine of them are killer whales within days: 9 of 90 runs with corners.** With only 58 dates their "days" YES is weak alone. "YES, place not excluded" came in up to 4 of 30 runs with corners.
- **On the real boat days, corners alone lift near above far by 1 to 3 points in sperm whales and 3 to 4 in humpbacks** within days, by less than 1 point over years. The sperm whale test gave 21 and 13.

**Found when the company is there.** Lasting groups of ten, always together, 40 runs: humpbacks YES in 22 (days) and 40 (years), killer whales in 40 and 39. Together on half of the visits, these two give YES in 0 to 5 runs only. So a missing YES excludes steady groups, not loose ones.

**The reading**

| Sperm whales / humpbacks / killer whales, 40 runs each | Days: holds, fails, open | Years: holds, fails, open |
| --- | ---: | ---: |
| Groups / groups / groups (the same company) | **0**, 8, 32 | **0**, 36, 4 |
| Half the time, all three | **0**, 14, 26 | **0**, 2, 38 |
| A third of the time, all three | **0**, 24, 16 | **0**, 6, 34 |
| Groups / passing threes in corners / groups | 39, 0, 1 | 40, 0, 0 |
| Groups / corners only / groups | 28, 0, 12 | 39, 0, 1 |
| Groups / half the time / groups | 35, 0, 5 | 39, 0, 1 |

- **What we changed because of these runs.** The first version called humpbacks lower as soon as the range lay below zero. With the same company in all three tables that happened in 0 to 5 of 40 runs. So "lower" now means **below three quarters** of the sperm whale points with the whole range. No false "holds" was left in 240 readings (at most about 1.3%).
- **"Fails" within days is weak.** With equal company it is found in 8 of 40 runs, so OPEN for days says little. Over years it is found in 36 of 40.
- **Killer whales cannot be called higher than sperm whales.** With the same company they came out higher in half to nine tenths of the runs, since whole groups are photographed there. We print the comparison and read nothing from it. Killer whales only have to give YES.
- The place rows were tried on two made-up seas only. They have no known error rate.

## Also planned, without a vote

- The curve over nine spans of days and its mirror, for all three species.
- Shares by how far A is from its first place: 0 to 3, 3 to 8, 8 to 20, over 20 km.
- Side by side again (30 minutes and 3 km), not only on the same day.
- Far animals only 8 to 30 km and 8 to 80 km away. Far too far for one moving group.
- Without the area, the month, the family and the animal that carry most. Months with near above and below far.
- Every planned row is printed. Later ones will be marked.

## What it cannot show

No sound, no cause, no leader. "Not seen" means not photographed, not named or not sent in. Humpbacks of one part of Iceland are no verdict on the species. A lower humpback number does not prove that the sperm whale number is company: it removes one doubt, that boats and food alone make it. T-2799 may still change. We compute its number afresh from its file with its program.

## Replay

```sh
python3 -I experiments/two-yardsticks/yard.py supply DIR
python3 -I experiments/two-yardsticks/yard.py worlds DIR "groups" 40 2
python3 -I experiments/two-yardsticks/yard.py score DIR
python3 -I experiments/two-yardsticks/check.py DIR/humpback.jsonl humpback
```

DIR holds the three tables as `humpback.jsonl`, `killer.jsonl` and `sperm.jsonl`, one GBIF row per line. Python 3 with numpy. [`check.py`](check.py) is a second count written from this text, without numpy. On names thrown about at random it gave the same cases and shares as `yard.py`.
