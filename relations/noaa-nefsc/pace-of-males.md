# Five of six grown males off New Zealand pass as a social group by the time between clicks

**Is this about your data, your instrument or your work?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), every click of 118 tagged sperm whales, and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) |
| For | Teams that tell social groups, midsize animals and adult males apart by the time between clicks (ICIgrams). |
| They say | “examined IPI and validated the use of ICI distribution to analyse size class and demographic composition, this analysis uses only ICI” ([Westell and others 2024](https://doi.org/10.1093/icesjms/fsae012)) |
| You can now | You can say how often each class of the method fits tagged whales, with two windows of five minutes in a row or with five, and that grown males told apart by photographs pass as a social group. |
| Look here first | Question: how would you sort [these six ICIgrams](../../experiments/pace-and-size/kaikoura.png)? Answer: each is one grown male off Kaikōura, six different ones by photographs. A program with your bands and limits finds a social group in five of them, and an adult male in five if two windows in a row are enough, in none if it has to be five, [table and page](../../experiments/pace-and-size/README.md#two-windows-in-a-row-or-five). |
| Check it yourself | Open [this recording](https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon2-ecs/aeon_aeon2-ecs_amar705.1-2-3-4.16000/audio/AMAR705.20230906T032128Z.flac) (55 MB), any of its four channels, 2 to 7.5 kHz. One whale clicks there at 75 to 125 s every 1.4 s, falling, and at 328 to 331 s every 0.36 s. Zoom into single clicks: in both parts the second pulse comes after 7.2 ms. That is a whale of 14.8 m. |
| One question | Which of these six would you have called an adult male? |
| Found by | @lemonleks, [two plans, public before the count](../../experiments/pace-and-size/README.md) |
| Made by | @lemonleks, 2026-12-27, programs [with five windows](../../experiments/pace-and-size/again.py) and [with two](../../experiments/pace-and-size/fewer.py) |
| Way | Paper: corresponding author. Then a talk where all who use ICIgrams are: DCLDE, Ithaca, [abstracts](https://www.dclde.org/event-details) |
| Date | 2027-02-14, abstracts for DCLDE |
| Offered | |
| Came of it | |

## What would be sent

> **Six ICIgrams: how would you sort them?**
>
> The picture shows six ICIgrams in your bands. Each is of one grown male sperm whale off Kaikōura that wore a recorder, six different ones by photographs of their flukes (Guerra and others 2017). The clicks are from the table of Marques and the tag teams, one steady row each.
>
> A program with your limits and two windows of five minutes in a row finds a social group in five of the six and an adult male in five as well, four of them both. With five windows in a row, as Solsona-Berga and others ask, no adult male is left. You see whole encounters and a program does not. Which of the six would you have called an adult male? One line would be enough.
>
> Why it may matter: a male who is fast most of the time can pass as a social group. Two slow windows in a row stand on 41 of 46 tags on males and on none of 38 on females, so to look for them first may find the males. The table, the programs and an open recording of one whale that goes from 1.4 to 0.36 s with 7.2 ms between its pulses all the time: LINK

## What is not sure

- **Two slow windows as the sign of a male** were found on these tags and tried on no others. 6 of 22 small whales of unknown sex have them too
- **This does not show that a class in a paper is wrong.** Off Alaska the authors read the pulses too, and only 3% of 2,387 whales at 0.6 s or less were longer than 12 m ([Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068)). How often males are fast depends on the place
- **On a shallow shelf it may matter less.** Where the tagged males stayed above 250 m only 4% of their windows are at 0.6 s or less. At the entrance of the Gulf of Maine, in 244 m, one in five of the large whales that arrive loud is at 0.6 s or less (87 readings). Among faint ones it is far more. A part of that is our program, which loses faint slow whales ([#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270)), but [not all of it](https://github.com/lemonleks/whales2human/blob/research/found-by-pace/tools/whale-minutes.md#would-a-fast-whale-still-be-found-with-half-of-its-clicks)
- **Slow need not mean a large male.** In the Mediterranean eight tagged whales of unknown sex are slow in 30% of their windows, six of them 10.1 to 10.9 m by their pulses. One of only 8.4 m would pass as an adult male, with three rows of slow windows
- **Off Norway it goes both ways:** of nine tags on males four pass as a social group and six as an adult male with five windows in a row, seven and seven with two. One tag can have both. Their sex comes from size and place
- **A tag is not a whale.** The 38 on females are from 30 animals at most
- A rule by slow clicks in steady rows finds more males on tags and [fails on the sea floor](../../experiments/pace-and-size/README.md#a-better-rule-good-on-tags-poor-on-the-sea-floor)
- Off southern New England we could not read the pulses. In 40 m of water, and with one hydrophone, few clicks show them

## Small steps for others

- [ ] 15 min: Count the rows again from the text of [the plan](../../experiments/pace-and-size/plan-runs.md), with a program of your own.
- [ ] 30 min: Find out who the tagged whales of the Mediterranean were, males or females. The papers on them are older than the table.
