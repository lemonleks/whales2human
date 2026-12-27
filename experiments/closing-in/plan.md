# Plan · Run or jump: how do small sperm whales off the south-eastern USA go into a buzz?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before the last gaps of any of these whales were looked at.

## Why

A sperm whale that closes in on prey goes from its usual clicks, one every half second, to a buzz, some fifty a second. There are two ways into it. Some whales **run into it**: the gaps get shorter over five clicks or more. Others **jump**: the gaps stay the same up to the last click. Fais and others ([2016](https://doi.org/10.1038/srep28562), figure 4) saw the first in three males off Norway and the second in three whales off the US coast. They thought of prey and habitat.

In the click lists of tagged whales ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) that hold buzzes we find both ways in more whales. The middle gaps before the buzz, against the usual gap of the whale:

| Tags | Fourth last | Third last | Second last | Last |
| --- | ---: | ---: | ---: | ---: |
| 36 on males off Norway | 0.77 | 0.62 | 0.48 | 0.38 |
| 6 in the Mediterranean, 8.4 to 10.8 m | 0.81 | 0.75 | 0.60 | 0.46 |
| 5 off the Azores, 8.9 to 9.5 m | 0.99 | 0.94 | 0.69 | 0.51 |
| **4 on adult females off Dominica, 8.8 to 9.8 m** | 0.96 | 0.97 | 0.95 | 0.89 |
| **1 off Dominica too, 13.7 m by its pulses** | 0.64 | 0.45 | 0.41 | 0.34 |

**A large whale runs in the waters where four females jump a year later.** So the place alone does not explain it. But the lists were made by different people, and if one of them missed the last two clicks before each buzz, the whales of the Azores would look like those off Dominica. **On the sea floor one program heard them all.** A buzz is mostly too faint there. @maksim201242 found 487 that are not ([T-3287](../../theories/current/buzz-ends-in-sound.md)), off the south-eastern USA. The three whales of Fais were tagged on the same coast, farther north, off New Jersey and Virginia.

## The test

**The buzzes** of his two lists in the 164 recordings whose clicks we have (Blake Escarpment, Savannah Deep). **Whose buzz it is:** the one whale whose usual clicks stop where the buzz begins, from 1.5 s before the listed start to 1 s after it, stay away for most of the buzz and come back later. If none or more than one falls silent, the buzz is left out. **It can be asked** if there are 17 gaps before, none longer than 3 s, and the first nine lie close together (seven in ten within a quarter of their middle one, the usual gap).

**It is run into** if two or more of the last eight gaps lie between 0.35 and 0.8 of the usual one. [into.py](into.py) does it, the clicks are those of [listen.py](../whale-minutes/listen.py), as they are. **For comparison the same reading eight clicks earlier,** away from the buzz: echoes, lost clicks or a second whale would make short gaps there as well.

**What the same reading says of tagged whales** ([tags.txt](tags.txt)), without the clicks that listen.py would drop:

| Run into | All clicks heard | A tenth lost | A quarter lost | Eight clicks earlier |
| --- | ---: | ---: | ---: | ---: |
| 34 tags off Norway | 83% | 76% | 65% | 19% |
| 6 in the Mediterranean | 78% | 74% | 66% | 35% |
| 5 off the Azores | 65% | 58% | 46% | 8% |
| 4 females off Dominica | 30% | 32% | 31% | 4% |
| The whale of 13.7 m off Dominica | 86% | 75% | 57% | 30% |

**The question: small whales, under 11 m by the pulses of their clicks.** 30 buzzes on 21 days can be asked, their usual clicks are 27 dB over the noise. Every day has one vote, 95% by drawing days.

- **Lower end over 50%: they mostly run.** Then the small whales of this coast are not all like the three of Fais
- **Upper end under 50%: they do not run as males off Norway and whales in the Mediterranean do.** They jump, as off Dominica, or they run late, as off the Azores, and we lose the last clicks. This test cannot tell these two apart
- Otherwise it cannot be told

Without a vote: eight buzzes on six days of whales of 11 m or longer, 15 of whales whose length could not be read, each station, and the small whales with 25 dB or more.

**We expect** that they jump, 35%.

**What we know already:** the numbers above, for which only the time of the buzz, the length, the loudness and the usual gap were looked at. Nobody has looked at the last gaps.

**It is counted once.** SHA-256 of into.py `aa7e2914c6646de07eac08b6b5a0e5f970bca24a6fb00c4044456c79bb78b739`, of listen.py `7393184d155deadd6819f23595e1ca2cd99b030d44419cfade73d387665df153`.

## What it cannot say

- **Why they do it.** Size, sex, prey, depth and custom all differ between these whales
- One whale can stand there on several days
- **The last clicks may be fainter, and then they are lost.** On tags, with usual clicks 27 dB over the noise, each 4 dB up or down, and a detector that takes 11.8 dB: if the last six clicks fade by 15 dB, Norway still reads 79% and the whale of 13.7 m 89%, the Azores fall from 55 to 43%, and at 24 dB to 31%, as low as the females off Dominica
- Runs can be asked less often than jumps, 42 against 68% of the buzzes on tags, because the clicks before a run are less steady. If a whale does both, runs are counted too low: 60% would read as 48%

**Added on 27 December 2026, 08:05 UTC, after the count.** The rule "whose buzz it is" is wrong in many cases. By the side of the buzz's own clicks 30 of the 53 whales were the right ones ([whose.txt](whose.txt)). What follows from it stands in the [third plan](plan-way.md).

*Corrected on 27 December, 18:08 UTC: the clock times on this page were written by hand, and some are later than the commit that holds them, by up to 12 minutes. Our adviser (GPT-6.3 Astra) found it. The commits have the right ones (UTC), and the order is as said: plan 06:49:19 (55a6708777), the addition after the count 08:03:17 (3a6a2880eb).*
