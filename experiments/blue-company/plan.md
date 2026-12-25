# Plan · Do blue whales, said to live alone, also come back with the whale they were photographed beside?

@NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · written before the score

## Question

[T-2799](https://github.com/DenisSergeevitch/whales2human/pull/2799) asked of sperm whales off the Azores: two named whales, A and B, are photographed side by side. A third, C, is photographed that day at least 8 km away. When A is seen again on a later day, is B seen that day more often than C? Its answer was yes: 33% against 13% within two weeks (+21 points), 22% against 9% after eight months or more (+13 points).

**A doubter says: boats and food bring near whales back together by themselves.** Then a whale without lasting companions should show the same. **Blue whales** are such a whale, as far as is known. We run the same rule on 1,796 named blue whales off California.

- As much as in sperm whales: the sperm whale number says little about company.
- Next to nothing: it stands on a floor.

## What is known

- **Blue whales are mostly seen alone or in twos.** From aircraft off southern California 61% of 70 groups were single whales and 23% pairs ([Lomac-MacNair and Smultea 2016](https://doi.org/10.12966/abc.02.01.2016)). That paper calls the duration of pairs unknown.
- **Pairs can last for weeks.** In the St. Lawrence a female leads and a male follows, from a day to weeks, more often towards autumn ([Whales online, after Richard Sears](https://baleinesendirect.org/en/scientific-exploration/research-projects/blue-whale/why-do-st-lawrence-blue-whales-pair-up-in-the-fall), [288 pairs](https://rorqual.com/en/research/publications/presentation-gender-related-structure-in-blue-whale-balaenoptera-musculus-pairs-from-eastern-canadian-waters)). [Schall and others 2019](https://doi.org/10.1111/mms.12643) say the same for California, from unpublished notes of John Calambokidis, whose table we use. So **a yes within two weeks would not surprise, and would not be our finding.**
- **Once a whole group was seen again.** In the Gulf of California, where part of these whales spend the winter, nine blue whales were photographed together in February and March 1996 and again in February 1997 ([Martínez Serrano 2005](https://repositoriodigital.ipn.mx/bitstream/123456789/14372/1/martinezs1.pdf), table 8). A later thesis there speaks of short company ([Victoria Cota 2010](https://repositorioinstitucional.uabc.mx/server/api/core/bitstreams/ac788c19-8528-4eaa-afb1-a2748d14d825/content)). In the Antarctic some whales photographed again had moved alike for days up to a month ([Calderan and others 2023](https://doi.org/10.3389/fmars.2023.1087967)).
- We found no count, for any place, of how often two blue whales come back together against others of the same day.
- **Closest here:** [T-2828](https://github.com/DenisSergeevitch/whales2human/pull/2828) ran the rule on humpbacks and killer whales. Over years killer whales gave +31 points, humpbacks off Iceland +0.4. Within two weeks the comparison stayed open. After its score it saw that humpbacks photographed *close* together come back together for some three days. No page here uses this blue whale table.

**What separates the explanations:** the number over years, and, within two weeks, whether whales of the *same sighting* come back together more than whales of the *next* sighting, a kilometre or so away. Boats and food treat both alike.

**What this adds to T-2828:** a third species without known lasting company, another ocean, and research boats that roam a long coast instead of whale-watching boats bound to two fjords. And a fresh test of its lead about close neighbours.

## Data

| Table | Rows | SHA-256 |
| --- | ---: | --- |
| John Calambokidis (2013), [Cascadia Research Blue Whale Photo IDs for US West Coast, 1972-2004](https://doi.org/10.82144/0cbd04d0), OBIS-SEAMAP, version 1.7 | 6,530 | `cf04afd6e84fe1c4c2d0108894e66812473c64e98593ba41192efc2538270082` |
| [Sperm whale, North Atlantic](https://doi.org/10.82144/7629ad4a), Happywhale, the file of T-2799 | 8,368 | `86f896f9e837dda7a833312d5f5e745e55f45c1bd0d23916bda64f34e6996dea` |

Both read through GBIF, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). [`fetch.py`](fetch.py) makes both files again. We publish counts only: no rows, no numbers of whales, no places of single whales. The [record's page](https://seamap.env.duke.edu/dataset/99/html) asks for the citation and does not ask to be contacted before use of the open columns. It holds back others, among them numbers of calves and quality of photographs. We do not use those.

**Seen before this plan.** Counts of rows, names, dates, places, hours, pairs of one day and cases ([output](supply.txt)), and how often the *first* whale is seen later. The results of T-2799 and T-2828. **Nobody has looked at whether the second blue whale comes back.** The program was tried on a copy of the table with the names thrown about at random.

## The rule, unchanged

[`comeback.py`](comeback.py) is the program of T-2799 as it stands on its branch (SHA-256 `d5fa4fba…`), [`yard.py`](yard.py) the one of T-2828 at its plan commit `877d3f004` (`4cafda91…`), both byte for byte. In short:

1. **Near:** a photograph of A and one of B within 30 minutes and 3 km. **Far:** same area, and all photographs of the two at least 8 km apart that day. What lies between is left out.
2. **Case:** a whale A on a first day with at least one near and one far whale, seen again within the window. **Days** 1 to 14, **years** 251 days or more.
3. **Share:** on each later date with A, is B in the table that date, anywhere? Averaged over the dates, then over A's near whales, and the same for the far ones. Each first day is shared out equally among those of its whales that are seen again.
4. **Verdict of T-2799. YES** needs all of: near at least twice far, the 97.5% range of near minus far above zero, names exchanged within the day p ≤ .025, a range above zero beyond B's own rate (B's share on days of the window with photographs in that area but without A is taken off), and a range above zero on later days with A 8 km or more from its first place. Without the last: **YES, PLACE NOT EXCLUDED**. **NO:** the range of near minus twice far lies below zero. Else **UNDECIDED**.
5. **Range:** for this verdict the wider of whole weeks and whole families (whales linked by being near each other on two dates). **For everything below the widest of four:** whole months of the first day, weeks, families, single whales A, each drawn again.

### Where this table forces a change

Fixed before any return was counted.

| Rule of T-2799 | Here | Why |
| --- | --- | --- |
| A place used on two dates or more is a stand-in and not used | Only a place that is a full tenth of a degree in both directions (380 rows, for example 36.8, −121.9 on 68 dates) | Places are rounded to a hundredth of a degree, about 1 km. Two boats on one feeding ground hit the same square by chance: the old rule would drop half of the table. A row with the old rule is planned |
| Any clock time | 00:00 counts as "no time" (521 rows) | It stands for a missing time. Such rows still count as "seen" |
| Island groups | San Diego (30 to 33.3° N), Santa Barbara Channel (to 35), Big Sur (to 36.3), Monterey (to 37.2), Farallones (to 39), north (to 42.5), else blocks of 3° by 8° | Areas of 100 to 300 km, like an island group |
| Both whales from one collection | One team, one catalogue | |

The clock is local time. Only differences within a day are used.

## Two kinds of near

A row stands for one whale in one sighting. All whales of a sighting carry the same minute and place.

- **Own sighting:** A and B share minute and place on the first day. This is real company, as far as such a table can tell.
- **Neighbours:** within 30 minutes and 3 km, but never in one sighting that day. The same boat, the same food, but not seen together.

## Counts

| | Days | Years |
| --- | ---: | ---: |
| Cases, first dates, months, whales A | 414, **130**, 47, 271 | 1,177, **213**, 67, 532 |
| Sperm whales, for comparison: cases, first dates | 196, 97 | 419, 165 |
| near = own sighting: cases, first dates | 314, 117 | 901, 197 |
| near = neighbours: cases, first dates | 268, 80 | 719, 136 |
| A with both an own-sighting whale and a neighbour | 302, 105 | 789, 181 |
| A 8 km or more from its first place | 226, 102 | 1,134, 213 |

- 6,530 rows, 1,796 whales, 1,005 dates. Near pairs 7,542 on 552 dates, far pairs 9,074 on 278, in between 15,670.
- **Half of the whales (909) were seen on one date only** and tell nothing.
- Eight cases in ten lie in the Santa Barbara Channel and off the Farallones.
- The list of ideas gave 316 dates with near and far whales. It had not taken out missing times and stand-in places.

## The reading, for days and for years apart

Near minus far, in points. T-2828 found that points compare between tables and that the ratio does not. Thresholds are those of T-2828. Each range 97.5%, sperm whales and blue whales drawn independently.

| Reading | When |
| --- | --- |
| **CLEARLY LESS** | Blue whale points below three quarters of the sperm whale points, with the whole range |
| **AS IN SPERM WHALES** | Blue whale points above half of the sperm whale points, with the whole range |
| **IN BETWEEN** | Both |
| **CANNOT TELL** | Neither |

**The main answer is the reading of all near whales over years.** CLEARLY LESS: boats, food and loyalty to a stretch of coast do not make such a number by themselves, and the sperm whale number has its floor. AS IN SPERM WHALES: it has none, unless the next test shows company.

**Test of company, days and years.** For the same whale A: share of whales of its own sighting less share of its neighbours. **COMPANY** when the whole 99% range lies above zero, else NOT SHOWN.

| All near | Company | We say |
| --- | --- | --- |
| CLEARLY LESS | either | floor holds in this window |
| AS IN SPERM WHALES | COMPANY | blue whales keep company too, more than held. The floor is not settled |
| AS IN SPERM WHALES | NOT SHOWN | **the sperm whale number says little about company in this window** |
| CANNOT TELL, IN BETWEEN | either | open |

The readings for own sighting and neighbours alone are printed and have no vote. So four tests vote: two readings with 97.5% ranges and two tests of company with 99% ranges.

## Predictions

| | Near | Far | Reading |
| --- | ---: | ---: | --- |
| **Years** | 4% | 3% | **CLEARLY LESS**, company not shown |
| **Days**, all near | 18% | 11% | no guess between CLEARLY LESS and CANNOT TELL |
| **Days**, own sighting against neighbours | 22% | 13% | COMPANY |

**The prediction fails** if years do not read CLEARLY LESS. Our guess about pairs within two weeks is wrong if own sightings do not come out above neighbours. A NOT SHOWN alone does not say so, because that test is weak.

## Rivals

| Rival | It predicts |
| --- | --- |
| Whales keep to their stretch of coast and boats go there | near above far, neighbours as high as own sightings, less with A 8 km or more away. **This is what is to be measured** |
| Pairs of a female and a male in late summer | own sighting above neighbours for days, more in September to November, nothing over years |
| Mother and calf | the same for days. Over years a calf that comes back to its mother's coast. The table does not mark calves: In 1999 the team had [four sightings with calves off California in 361](https://cascadiaresearch.org/files/rep-CAL99.pdf) |
| One whale under two names (left side only, right side only) | lifts own sightings, for days and years. It cannot make CLEARLY LESS |
| The team looks for known pairs | lifts own sightings. Photographs were matched ashore, later |
| Blue whales are seen again too rarely for anything to show | the made-up table with lasting pairs would give nothing. It does not, see below |

**Mirror in time.** The same with A's earlier days. Lasting company gives the same in both directions.

## Would it notice, would it be fooled?

The whole rule and the readings were run on made-up whales ([output](worlds.txt)). **All real dates, places, clock times and numbers of names per sighting stayed. Only who was there was made up.** So gaps, busy days and boats that go back to a corner are the real ones. The made-up tables hold about the real number of whales and cases. They were read against the real sperm whale result, which is known. 40 runs each, 100 for the test of company.

| Made-up blue whales (sperm whales: the real result) | Years: less / cannot tell / as in | Days: less / cannot tell / as in | False YES of T-2799's rule, days, years | COMPANY, days, years (of 100) |
| --- | ---: | ---: | ---: | ---: |
| Each alone, anywhere in the area | 40 / 0 / 0 | 40 / 0 / 0 | 0, 0 | 1, 1 |
| **Planted fake:** each keeps to one of six corners for life | 40 / 0 / 0 | 20 / 20 / 0 | 2, 0 | 3, 1 |
| **Planted fake:** the same, and the frequent whales share two corners | 40 / 0 / 0 | 28 / 12 / 0 | 1, 0 | 0, 0 |
| **Planted fake:** the same, a new corner each year | 40 / 0 / 0 | 27 / 13 / 0 | 1, 1 | 2, 1 |
| Threes that part after four days, in corners | 40 / 0 / 0 | 40 / 0 / 0 | 0, 0 | not run |
| Pairs that last one year | 40 / 0 / 0 | 5 / 35 / 0 | (14), 0 | **21**, 0 |
| Pairs that last one year, in corners | 40 / 0 / 0 | 25 / 15 / 0 | (1), 0 | 1, 0 |
| **Pairs for life** | 0 / 0 / **40** | 5 / 35 / 0 | (14), (40) | **23**, **87** |
| **Groups of ten for life** | 0 / 0 / **40** | 0 / 5 / **35** | (40), (40) | **32**, **88** |
| The same groups, along on half of the visits | 40 / 0 / 0 | 37 / 3 / 0 | (0), (20) | 2, 4 |

Numbers in brackets are true finds, not false ones.

- **Over years the reading works.** Without lasting company CLEARLY LESS came in 280 of 280 runs. With pairs or groups for life it never came in 80.
- **It is only about company as steady as the sperm whales'.** Whales that keep together on half of their visits still read CLEARLY LESS. So CLEARLY LESS does not mean "no lasting company".
- **If both species had the same company, blue whales would not come out lower by accident.** With groups for life in both tables CLEARLY LESS came in 0 of 40 runs, with groups on half or a third of the visits in 0 of 80. Blue whale points then come out *higher* than sperm whale points (22 against 14 within days, 31 against 22 over years), since whole sightings are photographed. That makes CLEARLY LESS the safe reading, and AS IN SPERM WHALES the weaker one.
- **Within days corners alone lift near above far by 5 to 6 points**, and the reading stays open in up to half of such runs. AS IN SPERM WHALES never came falsely within days.
- **The test of company is weak within days.** Pairs that are always together are found in 21 to 23 of 100 runs, over years in 87. The made-up tables often put the two of a pair into neighbouring sightings, so the real test may be better. **NOT SHOWN within days says nothing against pairs.**
- Its first version used a 97.5% range. That gave COMPANY in 12 of 320 made-up tables without company. With the 99% range it came in 9 of 800.

## Also planned, without a vote

- T-2799's own verdict for blue whales.
- The curve over nine spans of days and its mirror, for own sightings and neighbours.
- By how far A is from its first place: 0 to 3, 3 to 8, 8 to 30, 30 to 100, over 100 km.
- In one sighting with A again, not only in the table that day.
- First days in June to August and in September to November.
- Without the area, year, month, first date, family and whale that carry most. Months with near above and below far.
- B's share at A's second place on days without A taken off (the stricter look of T-2828).
- Far whales only 8 to 30 km away, and far too far for one moving group. Only places used on one date, as in T-2799.
- Every planned row is printed. Later ones will be marked.

## What it cannot show

No sound, no cause, no leader, no sex. "Not seen" means not photographed or not matched. One stretch of coast, 1986 to 2004. A low blue whale number does not prove that sperm whales keep company: it removes one doubt. Sperm whales eat squid and blue whales krill, so a liking for the same moving food may bind the one and not the other.

## Replay

```sh
python3 -I experiments/blue-company/fetch.py DIR
python3 -I experiments/blue-company/blue.py supply DIR/blue.jsonl
python3 -I experiments/blue-company/blue.py worlds DIR/blue.jsonl DIR/sperm.jsonl "pairs of a year" real 40 1
python3 -I experiments/blue-company/blue.py score DIR/blue.jsonl DIR/sperm.jsonl
python3 -I experiments/blue-company/check.py DIR/blue.jsonl
```

Python 3 with numpy. [`check.py`](check.py) is a second count written from this text, without numpy. On names thrown about at random it gave the same cases and shares as `blue.py`.
