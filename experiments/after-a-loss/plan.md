# Plan · When a killer whale is lost, do the survivors of its family keep more company with other families?

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the score

## Question

If a companion matters, losing it should change what the others do next. That is stronger evidence than being seen together. We ask it of killer whales, because no open table of sperm whales holds enough losses (see [below](#what-we-looked-at-first)).

[Busson and colleagues 2019](https://doi.org/10.1073/pnas.1817174116) wrote about the killer whales of the Crozet Islands, in the southern Indian Ocean, that survivors "responded to the loss of relatives in their social groups by associating with a greater number of other social groups". They compared **whole periods** for the whole population: before, during and after years of illegal fishing in which many whales were killed. Period and loss cannot be told apart that way. [Delaire and colleagues 2026](https://doi.org/10.1007/s00265-025-03688-z) found that the number of associates kept rising from 2005 to 2024 and suggest the same reason.

We test it **loss by loss**. After a family loses a member, do the same surviving whales meet more other families than before, beyond families that lost nobody in the same years?

| Explanation | Families after a loss | Families without a loss, same years | Two years before the loss |
| --- | --- | --- | --- |
| Survivors seek other families | more | no change | no change |
| Everybody meets more families as years pass, or as more photographs are taken | more | **as much more** | – |
| Families that were already changing are the ones that lose members | more | no change | **more already** |

There is no sound in this table. Nothing about calls follows.

## Closest results and shared encounters

- [T-2632](https://github.com/DenisSergeevitch/whales2human/pull/2632) asked with sperm whales off Dominica what a **birth** changes. It counted that adult losses with the family seen later exist in only three families there. We take over its one family, one vote.
- [T-2624](https://github.com/DenisSergeevitch/whales2human/pull/2624) counted rows in two other tables of the same Crozet whales (Auguin 2025). It tested nothing on them. The photographs overlap with ours.
- [Ellis and colleagues 2021](https://doi.org/10.1007/s00265-021-03006-3): killer whales of the northeast Pacific whose mother is dead keep closer to siblings of the other sex and to the grandmother, **inside** the family. [Firth and colleagues 2017](https://doi.org/10.1098/rspb.2017.0299) removed great tits from flocks. The others made more and stronger bonds.
- We found no test of single losses against families without a loss in whales. Our search was short, and we read Delaire, Ellis and Firth only as abstracts or summaries.
- **What separates the explanations:** the comparison families, and the same measure two years earlier.

## What we looked at first

| Data | Why not |
| --- | --- |
| Dominica sperm whales, 2005 to 2016 | losses with 20 later family days in 3 families (count of T-2632) |
| Galápagos sperm whales | open tables are daily summaries, no known deaths |
| Male sperm whales off Japan, New Zealand, Norway | no deaths known. A male that is not seen again may have left |
| Killer whales of the northeast Pacific | deaths and associations are held by the Center for Whale Research and Fisheries and Oceans Canada, on request |
| Do survivors leave the area, or die sooner? | a loss counts here only if the family is seen later, so this table cannot answer it fairly |

## Data

- **Photographs:** Delaire and colleagues, [figshare 29149493](https://doi.org/10.6084/m9.figshare.29149493.v1), version 1, `..._DATA_PhotoID.xlsx`. 251,951 identifications, 2,073 encounters, 196 whales, 10 April 2003 to 25 December 2022. An encounter is one fishing line being hauled, or one watch from the shore. **No licence is stated:** link only, no rows here.
- **Families:** summary table of the [2021 catalogue](https://doi.org/10.6084/m9.figshare.13677145) by Tixier, Gasco, Towers and Guinet. 23 families, 145 whales. Family there means maternal relatives seen together for more than five years. No licence stated.
- [Checksums](inputs.sha256). The text of the catalogue comes from `pdftotext -layout` (version 26.02.0).

## Rules

1. **Family.** The 23 lists of the catalogue. CR124 stands in two lists and is left out.
2. **Known movers.** The catalogue says that CR116, CR154 and CR207 joined another family, two of them after their own had died out. They helped to suggest the claim, so they are never survivors and never losses here. As company they count for the family that lists them.
3. **A loss.** A listed whale is never photographed after day *b*, and
   - other members are photographed on 5 later days or more,
   - a living whale would have been missed on all of them with a chance below 1%. The chance is (1 − p)^k, with *p* its share of the family's days while it was seen and *k* the later days,
   - it had been known for 365 days or more. This leaves out young calves.
4. **Episode.** Losses in one family at most 730 days apart count as one. *t0* is the last sighting of the first lost whale, *t1* that of the last.
5. **Survivors.** Listed members seen in the 730 days up to *t0* and also seen after *t1*. The same whales are used on both sides, so a smaller family is not missed more easily.
6. **Windows.** The 730 days up to *t0*, and the 730 days after *t1*. The time between is not used.
7. **Measure.** For each encounter with a survivor in it: **how many other listed families are photographed there**. Mean per day, then mean over days, apart for ships and shore.
8. **Comparison families.** All families with no loss from 730 days before *t0* to 730 days after *t1*. Same windows, same rules, at least 8 days on each side. At least three such families.
9. **Change.** (After − before) of the family, minus the mean of the same for the comparison families, for ships and shore apart. A place counts with 3 days or more on each side, in the family and in three comparison families. The two are averaged with weight 1/(1/days before + 1/days after).
10. **Who counts.** 8 days with a survivor on each side, ships and shore together.
11. **Vote.** Mean over the episodes of a family, then mean over families.
12. **Correction**, from the invented worlds below. Take off 0.08. Half range = the larger of 0.36 (1.645 × 0.22) and 1.25 times the usual 90% half range of the family votes (Student's t).

## Who qualifies, known before the score

43 losses in 17 families make 31 episodes. **24 episodes in 13 families qualify** ([every whale and every episode](counts.txt)).

| Left out | Reason |
| --- | --- |
| CR037 (2008), CR121 (2008), CR167 (2012, 2014), CR191 (2021), CR195 (2021) | fewer than 8 days on one side |
| CR128 (2005) | too few days at any one place |

Of the other listed whales, 61 have no later family day (mostly alive at the end), 32 were not surely gone, 5 were known for less than a year and 3 are the movers. The catalogue confirms 51 deaths from 2005 to 2020 in these families, small calves included. It lists some of our losses only as "missing" (CR009, CR106, CR142). They were not seen again up to the end of 2022.

**What share of the data meets the condition:** the 24 episodes hold between 9 and 75 family days on each side, median 28.

## What we have seen

- The two papers. Busson and colleagues tell the story of family CR002: after deaths in 2000 and 2010 the last whale of it made new bonds. **So one of our 13 families is partly known.** The score is given without it too.
- Company in stretches **without** a loss within two years, to measure drift ([output](blind.txt)). There a family-day has 2.5 other families on average, and 84% of days have at least one. So "any other family, yes or no" has little room to rise, and we count families instead.
- The share of all encounters with two families or more, by place and years.
- **Not seen:** company around any loss, in any family.

## Decision

| Verdict | When |
| --- | --- |
| **MORE** | the corrected range lies above 0, and the mirror is less than half as large |
| **MORE, REASON OPEN** | above 0, but the mirror is half as large or more |
| **NO LARGE RISE** | the range reaches 0 or below and stays under +0.63, a quarter of the usual 2.5 families |
| **LESS** | the range lies below 0 |
| **UNDECIDED** | anything else |

**Mirror:** the same, with all windows two years earlier. *t0* − 730 takes the place of both *t0* and *t1*. Nobody of the episode had been lost then.

**Planned checks**, all printed, none changes the verdict: each family left out. Any other family, yes or no. Number of whales of other families. Ships only, shore only. One year on each side in place of two. Any member of the family in place of the same survivors. Episodes with one loss, and with more. Do the survivors themselves stay together (share of them photographed in the same encounter)?

## What the rule does when we know the answer

**Invented worlds.** Real days, places, numbers of families and photographs per encounter, real life spans and real attendance of each family by year. Which families meet is drawn at random. Each family has a taste for crowded encounters that drifts from year to year. With a drift of 1.0 the invented families stray as far as the real ones do where nobody was lost (0.91 against 0.88, [output](drift.txt)). Whales are then "photographed" one picture at a time, so a smaller family leaves more pictures for others, as in life.

**First version thrown away.** With the usual range over 13 families, the rule said MORE in 16% of worlds without any link. Two causes: these days and families give +0.08 on their own, and families that lose members in the same years share comparison families, so their votes are not independent. Rule 12 mends both. New random worlds, 400 each ([output](synthetic.txt)):

| Invented world | Mean before correction | MORE (both kinds) | NO LARGE RISE | LESS | Undecided |
| --- | ---: | ---: | ---: | ---: | ---: |
| No link | +0.06 | **2%** | 84% | 3% | 11% |
| No link, more drift | +0.08 | 2% | 75% | 4% | 20% |
| No link, no drift | +0.05 | 0% | 98% | 0% | 1% |
| **Artefact:** no link, a tenth of the photographs | +0.06 | 2% | 87% | 2% | 9% |
| Rise of about 0.2 families | +0.23 | 10% | 65% | 0% | 25% |
| about 0.3 | +0.39 | 33% | 38% | 0% | 29% |
| **about 0.5 (a fifth)** | +0.58 | **72%** | 11% | 0% | 18% |
| **about 0.7** | +0.79 | **95%** | 1% | 0% | 4% |
| about 0.9 | +0.93 | 98% | 0% | 0% | 2% |
| **Artefact:** steady rise that began 2 years before the loss | +0.56 | 62%, half of them "reason open" | 12% | 0% | 26% |
| **Artefact:** steady rise that began 4 years before | +0.37 | 28%, over half "reason open" | 41% | 0% | 31% |

So the rule is strict about false alarms and sees a rise of a quarter or more. **The mirror is weak:** it catches a rise that was already under way only about half the time. A MORE will need that said beside it.

## What it cannot show

- **A one for one replacement of a lost whale.** One whale is about a third of a family. That is too small for this test.
- **Why.** Being at the same fishing line is not friendship. Food draws families to ships.
- Whether a lost whale died. It was not seen again while its family was.
- Anything about the years of illegal fishing before 2003, or about sperm whales.

## Replay

```sh
pdftotext -layout CATALOGUE.pdf report.txt
python3 -I loss.py PHOTOS.xlsx report.txt counts
python3 -I blind.py PHOTOS.xlsx report.txt
python3 -I loss.py PHOTOS.xlsx report.txt drift 12
python3 -I loss.py PHOTOS.xlsx report.txt synthetic 400     # 15 minutes
python3 -I loss.py PHOTOS.xlsx report.txt score             # once, after this plan is public
```
