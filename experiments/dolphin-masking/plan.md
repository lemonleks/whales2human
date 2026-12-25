# Does the machine lose sperm whales when dolphins click over them?

Plan of 24 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

Several studies here read missing sperm whale clicks on a sea floor recorder as silence. Examples are [T-2672](../../theories/failed/killer-whale-visits.md) and [#2734](https://github.com/DenisSergeevitch/whales2human/pull/2734), both about killer whales. If the program that finds the clicks goes deaf while other animals click, a part of such silence is a fault of the tool.

**Test.** Does the share of 5-minute pieces with sperm whale clicks drop while dolphins click, compared with the minutes just before and just after? How large is the drop, and is it over in the first piece without dolphins?

**Closest results.** Nobody here has measured it. T-2672 only used hours without killer whale calls, so that calls could not hide clicks. A search with two engines found no published rate of missed sperm whale clicks with and without dolphins. The recordings of this table are not used anywhere else in this project.

## What was heard, and how

Cohen, Frasier, Baumann-Pickering and Hildebrand 2023, [Zenodo 10017459](https://zenodo.org/records/10017459), CC0, a copy of [Dryad D1WS32](https://doi.org/10.6076/D1WS32). Eleven recorders off the United States east coast, 1 May 2016 to 30 April 2019. For every 5 minutes: number of clicks of each kind. Checksums: [inputs.sha256](inputs.sha256).

How the authors' program works ([Cohen and others 2022](https://doi.org/10.1371/journal.pone.0264988), methods):

1. It takes every sharp sound louder than 118 dB between 5 and 100 kHz. Loud sounds less than 2.5 ms apart are first joined into one event.
2. In each 5-minute piece it sorts the clicks into groups of like pitch. "Multiple clusters formed in a bin if there were sufficient clicks representing two or more distinctly different signal types." On average it formed **1.2 groups** a piece.
3. A trained network gives each group one name. A piece can therefore carry two names, and some pieces here do. But a kind with few clicks can be swallowed by a larger group.
4. The counts are multiplied by the share of right names at that recorder. The smallest count that occurs is near 50 at most recorders. **So a piece with fewer than about 50 sperm whale clicks reads as zero.**

The authors checked how often a given name was wrong. They did not measure how often a kind was missed.

## Two explanations

| | The program loses clicks | The whales fall silent or leave |
| --- | --- | --- |
| Drop during dolphin clicks | yes | yes, if they react at once |
| More dolphin clicks in the same 5 minutes | larger drop, at once | no need for it |
| First piece without dolphins | back to usual | still low |
| The hour after against the hour before | same | lower |

**What this cannot tell apart:** a whale that stops at the first dolphin click, starts again at the last, and stops more often the more they click. Without the sound the cause stays unproved.

## Rules

- **Dolphins.** Short-beaked common dolphin, both Risso's dolphin types and short-finned pilot whale, clicks added up. The paper names three more dolphin click types that are not in the table, so a "quiet" piece may still hold dolphins.
- **Visit.** Pieces with dolphin clicks (count above 0) with no more than 12 pieces (1 h) from one to the next. At most 36 pieces (3 h) from first to last. All four tables recorded from 12 pieces before to 12 after. So at least 12 quiet pieces lie between two visits.
- **Whale heard.** Sperm whale count above 0 in the piece.
- **Just before and just after.** Pieces 2 to 7 before the first and after the last dolphin piece (10 to 35 min away). Piece 1 is kept apart as the "first quiet piece".
- **Usual course of the day.** The same clock time at the same recorder on the nearest 10 days, up to 30 days away, with the whole window recorded and without dolphins. A visit with fewer than 3 such days is left out.
- **Loss.** 1 − (pieces with whales during dolphin clicks / the number expected from just before and just after), divided by the same ratio on the usual days. Each dolphin piece counts once. No visit is dropped for having no whales, since choosing by whales would bend the comparison.
- **By number of clicks.** Under 200, 200 to 999, 1,000 or more dolphin clicks in the piece.
- **Step test.** Two neighbouring pieces of one visit, one with 1 to 199 dolphin clicks and one with 1,000 or more. Loss = 1 − whales in the heavy piece / whales in the light one. Steps up and steps down have equal weight, so whales that slowly come or go cancel out.
- **First quiet piece.** 1 − whales in it / whales in pieces 2 to 7 after, against the usual days.
- **After against before.** Pieces 2 to 12 after against pieces 2 to 12 before, each visit counted once, against the usual days.
- **Range.** 95%, weeks of the calendar drawn again 2,000 times, all recorders together.

**First answer, in this order:**

| Answer | Condition |
| --- | --- |
| company | loss −.10 or lower with the range below 0: whales are heard *more* while dolphins click. Then the loss by the machine may be hidden, and only the step test speaks |
| small | the range of the loss ends below .10 |
| machine-like | loss .10 or more, range above 0, at least .05 without any one recorder, step test above 0, and the first quiet piece has lost less than half as much (all by 95% ranges) |
| undecided | otherwise |

If light pieces lose more than heavy ones, wrong names are the likelier fault: a few sperm whale clicks called dolphin would make a "dolphin visit" out of nothing.

**Second answer:** "fewer after" if the share after against before is lower by .10 or more with the range above 0. "Same after" if the range ends below .10. Else undecided. "Fewer after" would not say that dolphins drove them off: dolphins that come as whales leave look the same.

**The number for other pages:** the loss during dolphin clicks with its range, by number of clicks, and the same for the first quiet piece. Why .10: the studies above look for a loss of a fifth or a quarter.

## Already seen

Counts of structure, the share of pieces with sperm whales over the whole table, the hour before the visits, and sperm whales on days without dolphins (used for the made-up visits). It is known that some pieces carry both names, not how many. **Nothing about sperm whales during or after a visit.**

## Counts before the score

[results/count.txt](results/count.txt)

| | |
| --- | ---: |
| Dolphin visits at 11 recorders | 34,868 |
| Left out: not fully recorded | 19 |
| Left out: longer than 3 h | 7,653 |
| Left out: fewer than 3 usual days | 2,469 |
| **Scored visits** | **24,727**, in 157 weeks |
| with a sperm whale in the hour before | 6,050 (24%) |
| Dolphin pieces: under 200 clicks, 200 to 999, 1,000 or more | 73,903, 47,715, 31,346 |
| Steps light to heavy, heavy to light | 2,008, 2,172 |

Sperm whales fill 9 to 19% of all pieces at the seven northern recorders and 0.5 to 3% at the four southern ones, which will carry little weight.

A scout had counted 5,260 arrivals of common dolphins with sperm whales in the hour before. By his rule we count 5,268. The difference is one piece at the edge of the hour.

## Would the test see it, and can it be fooled?

[results/trials.txt](results/trials.txt). 200 made-up sets a row, seed 7. Each real visit is moved to a day without dolphins within 60 days, same clock time. The sperm whale clicks there stay as they are. Then a loss is planted.

| Planted | machine-like | small | company | undecided | fewer after | True loss | Loss found | Step test | First quiet piece |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| nothing happens | 0 | 200 | 0 | 0 | 0 | +0.000 | -0.001 | +0.006 | -0.001 |
| nothing, both like the same days | 0 | 200 | 0 | 0 | 0 | +0.000 | -0.012 | +0.007 | -0.010 |
| nothing, dolphins come as whales fade | 0 | 200 | 0 | 0 | 200 | +0.000 | +0.004 | +0.013 | -0.079 |
| nothing, dolphins come in whales' breaks | 3 | 0 | 0 | 197 | 0 | +0.000 | +0.257 | +0.007 | +0.103 |
| machine loses clicks, weak | 0 | 200 | 0 | 0 | 0 | +0.045 | +0.043 | +0.114 | -0.001 |
| machine loses clicks, middle | 100 | 3 | 0 | 97 | 0 | +0.102 | +0.100 | +0.262 | -0.000 |
| machine loses clicks, strong | 200 | 0 | 0 | 0 | 0 | +0.169 | +0.168 | +0.449 | -0.000 |
| machine gives one name, weak | 12 | 39 | 0 | 149 | 0 | +0.089 | +0.088 | +0.082 | -0.001 |
| machine gives one name, middle | 198 | 0 | 0 | 2 | 0 | +0.178 | +0.177 | +0.169 | -0.002 |
| machine middle, both meet on purpose | 0 | 0 | 200 | 0 | 0 | +0.100 | -0.137 | +0.267 | -0.099 |
| whales leave in 15% of visits | 0 | 200 | 0 | 0 | 200 | +0.065 | -0.011 | +0.011 | -0.001 |
| whales leave in 30% of visits | 0 | 200 | 0 | 0 | 200 | +0.129 | -0.026 | +0.009 | -0.002 |
| whales silent till 15 min after, 20% | 0 | 0 | 0 | 200 | 0 | +0.201 | +0.171 | +0.009 | +0.142 |
| whales silent exactly during, 20% | 7 | 0 | 0 | 193 | 0 | +0.198 | +0.197 | +0.008 | -0.001 |
| 2% of heavy pieces falsely named whale | 0 | 200 | 0 | 0 | 0 | -0.032 | -0.032 | -0.144 | +0.000 |

- **Nothing planted: no false alarm** in 600 sets of the first three rows. If dolphins like to come in the whales' own breaks, the loss looks large (.26) with no fault at all, but the step test stays at 0 and the answer is "undecided" in 197 of 200.
- **A true loss of .17 is found in every set.** At .10, the limit itself, it is half and half. "Small" is given for a true loss of .045 in every set.
- **Whales that fall silent exactly while dolphins click** pass as machine in 7 of 200 sets. That is the case that cannot be told apart if it also grows with the clicks.
- **Whales that leave** do not show in the loss, since after is as low as during. They show in the second answer. But so do dolphins that come as whales fade (200 of 200), so "fewer after" is not proof of a reaction.
- **If whales and dolphins meet on purpose**, a true loss of .10 is hidden and the loss comes out below 0. The step test still shows it.
- The range held the true loss in 191 to 199 of 200 sets in the plain worlds. If both like the same days, it is off by .012 and held it in 147.

## What it cannot show

- The cause, without the sound. The number is what the machine loses only if whales neither avoid nor seek dolphins within minutes.
- Loss within a piece that still keeps its name. We count pieces, as the other pages do.
- Rates for other programs. The Gulf of Mexico and Alaska tables were made with other settings.
- Loss from calls of killer whales or ships. Those sounds are different.

## Commands

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
T=folder_with_the_csv_files
python3 -I masking.py $T count
python3 -I masking.py $T trials 200 7
python3 -I masking.py $T score
```

## Notes after the score, 24 December 2026

- The plan says that our count of common dolphin arrivals differs from an earlier one (5,268 against 5,260) by "one piece at the edge of the hour". That was a guess. Moving the edge by one piece gives 5,018 or 5,507 ([after.txt](results/after.txt), part 16). The difference of 8 is unexplained. It touches no scored number.
- Rules and program were not changed. The score was run once with the program of commit ef0d5d245.

## Notes after the review, 25 December 2026

Nothing in the rules, the program or the score was changed.

- **A step was left out above.** After the network named the groups, analysts compared them by eye: "spectra whose frequency content was highly inconsistent with the characteristics of their labeled class were manually flagged for removal" ([Cohen and others 2022](https://doi.org/10.1371/journal.pone.0264988)). They did so "conservatively to remove blatantly incorrect labels". So "the program loses clicks" in this plan means the program and this check by eye. The score cannot separate them.
- **The fault itself was already described.** "Closest results" says that our search found no published rate of missed clicks with and without dolphins. We still know of none. But [Frasier (2021)](https://doi.org/10.1371/journal.pcbi.1009613) counted pieces in which several kinds clicked and only one group formed as the majority of the errors in her test. And [Frasier and others (2024)](https://doi.org/10.1038/s43247-024-01920-8) write of the Gulf of Mexico program: "bins containing thousands of clicks of a common class, which can prevent small numbers (tens or less) of clicks of a minority class from forming a cluster for classification". For sperm whales they give false positive and negative rates of 1 to 7% at deep sites, due to confusion with ship noise.
- **The smallest whale count** is 17 to 50, depending on the recorder ([count.txt](results/count.txt)), not near 50 everywhere.
- **A second count** by a reviewer, written from this plan alone, gives the same numbers: [check.py](check.py), [check.txt](check.txt).
- **Added on 25 December 2026 after a review by @DenisSergeevitch:** the made-up visits above plant dolphins falsely named whale, but not whales falsely named dolphin. [names.py](names.py) tests this for pieces with 1,000 or more dolphin clicks and for the step test, [names.txt](results/names.txt). Chosen after the score.
