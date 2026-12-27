# Plan · Does the pace tell a male from a female, when one knows who it is?

Written on 27 December 2026, 05:32 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the time between the clicks of these whales was looked at here.

## Why

A [rule in use](README.md) takes 0.6 s or less from click to click for a social group of females and young and 0.8 s or more for an adult male. So far we have asked it of whales whose length we had read ourselves, from the same sound. **Whales that wore a recorder are a harder test: one knows which clicks are theirs, and who they are.**

## The whales

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales): every click of 118 tags that met no sonar, from Tiago A. Marques and the tag teams. Two groups decide:

- **17 large males:** nine off Norway, six off Kaikōura, two off Delaware. Male or probably male in the table of the authors, and 11 m or longer by the pulses of their clicks in another table of theirs. The names stand in [tags.py](tags.py)
- **38 females:** 29 off Dominica, eight in the Gulf of Mexico, one off the Azores

54 whales of unknown sex, nine more males and 32 tags off Norway with sonar are listed without a vote.

**What we know already.** For four of the Norwegian males a [figure](https://doi.org/10.1016/j.jembe.2007.10.010) shows peaks between 0.4 and 0.8 s, one of these four is among the 17. The authors write that the mean time between clicks grows with length and differs between the sexes. They also give tables of it for each tag. We have not opened them. Nobody seems to have asked how often the rule is right.

## The test

As in an ICIgram: windows of five minutes from the first click on, the gaps from 0.3 to 2 s in steps of 0.1 s, the fullest step gives the class. Up to 0.6 s “social group”, from 0.8 s “adult male”, between “midsize”. Windows with fewer than 15 gaps are left out. Each whale has one vote: the share of its windows in each class. 95% by drawing days whole, 10,000 times.

1. **Does the rule find the males?** Mean share of “adult male” among the 17. Lower end above 50%: yes. Upper end below 50%: no
2. **Does it take males for a social group?** Mean share of “social group” among the 17. Lower end above 10%: yes. Upper end below 10%: no
3. **Does it take females for adult males?** Mean share of “adult male” among the 38. The same limits of 10%

Otherwise it cannot be told. Without a vote: how many whales are a tenth of the time or more in both classes, the class of most of their windows, the other whales, and the males by depth (up to 250 m, 600 m, deeper), because the stations where the rule is used on the shelf are shallow.

**We expect** 1 no or cannot be told (40%, 25 to 60), 2 yes (20%), 3 no (under 5%).

On [made-up whales](tags.py) the program says yes, no, no when the rule holds, and no, yes, no when males click like females.

**It is counted once.** SHA-256 of tags.py `97efabbee1a8ec4812d0bc419e9e2d09ea12c998ee66257919a9b135f7232e08`, clall.txt `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, ListOfTagsUsed.txt `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`.

## What it cannot say

- One tagged whale is not what a recorder on the floor hears: there several whales click at once, and an analyst looks at a whole encounter
- The males are from Norway, Kaikōura and Delaware, none is from the stations where the rule is used
- The tables have no license. We publish shares, no clicks, times or depths

**After the count, 27 December, 06:05 UTC:** “Delaware” in the table is the ship R/V Delaware. The two large males were tagged on 16 July 2003 on the southern edge of Georges Bank, between Hydrographer and Munson canyons ([cruise report](https://www.govinfo.gov/content/pkg/GOVPUB-I-a6b92aba1d3237ca937264ce7c4cc6b5/pdf/GOVPUB-I-a6b92aba1d3237ca937264ce7c4cc6b5.pdf), page 6 and table 2), the shorter ones off New Jersey and Virginia. Our adviser found it. And the 38 tags on females are from 30 animals at most.
