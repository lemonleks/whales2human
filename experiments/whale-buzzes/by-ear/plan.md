# Do people hear a buzz where two AI models are certain of one?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before anybody had listened.

**Why.** The [807 likely buzzes](../../../tools/whale-buzzes.md) of [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) were judged by two AI models from lists of clicks. No person has judged them by ear.

**What people hear.** Ten sets of 30 sounds, drawn by lot ([draw.py](draw.py), [sets.csv](sets.csv)). Each lasts 12 s, with the mark at 5 s. It is the sum of the four hydrophones towards the place. Its noise is always equally loud, and loud clicks are cut off ([listen.py](listen.py)). All are equally long, because the length would tell: the rows that both models call a buzz last 4.0 s in the middle, those that both call none 2.4 s.

| In each set | |
| --- | --- |
| 12 that both models call a buzz for certain | from 770 such sounds |
| 8 that both call none | each is the pair of one of these 12: the nearest in loudness in the 3 s before the question begins, and in 78 of 80 pairs from the same recorder |
| 6 between | at least one model says perhaps |
| 4 empty moments | a whale is followed, and no beam has a row of quick clicks |

What comes before the question does not tell the answer: the louder one of a pair is the buzz in 50% of cases, the one with more cut-off clicks in 54%. In all candidates it would be 56% and 62%.

**The question** is that of the models: does a buzz begin, or go on, from 2 s before the mark to 3 s after it? [The page](by-ear.html) shows this part in amber. It plays three examples first. Everybody gets a set by lot, in an order of their own. They hear each sound as often as they like, cannot answer before the amber part is over, and are not told how many buzzes there are. The ear answers first. Who wants then sees the picture and answers again, and the first answer stays as it is.

**What is counted** ([count.py](count.py)): in how many of the sounds that both models call a buzz people hear one. "Cannot tell" is not a buzz. 95% from 2,000 draws of whole dates.

- **The word "likely" stands,** if the whole range is over half, and if they hear more buzzes there than in the pairs, again with the whole range
- **The word goes,** if the whole range is under half, or if they hear fewer there than in the pairs
- **Else it is open,** and the page gives the number

At least three listeners and three different sets. If three or more of them work with the sound of sperm whales, theirs is the answer, and that of everybody stands beside it. Who calls more than one of the four empty moments a buzz does not count, and we say how many these are.

**When.** Once, when ten people have handed in, or on 28 February 2027 with those who have. Until then we say how many have listened and nothing about what they say.

**Would it see it?** Of 100 tries with made-up listeners ([output](try.txt)):

| Chance that they call a buzz what both models do, and what both call none | 3 listeners: stands, open, goes | 10 listeners |
| --- | ---: | ---: |
| 71% and 15% | 70, 30, 0 | 100, 0, 0 |
| 60% and 15% | 14, 86, 0 | 57, 43, 0 |
| 50% and 15% | 6, 92, 2 | 1, 99, 0 |
| 35% and 10% | 0, 53, 47 | 0, 9, 91 |

**What we expect.** In plain spectrograms both models are certain of 71%. By ear, without a picture, it will be less, perhaps 60%.

**Also given, without a verdict:** every listener, the sounds between, the answers with the picture, how often two people say the same of one sound.

**What it will not say.** How many buzzes the table lacks. Whether it was a sperm whale, or whether it caught anything. And who hears a buzz for the first time has learned from our examples what one is, so people who know the sound come first.

Sound: University of New Hampshire and JASCO, [ADEON](../../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../../SOURCES.md#s-aeon-aeon-recordings), kept by NOAA, which calls the recordings of its archive "[nonproprietary, publicly available, and with no restrictions placed upon their use](https://www.ngdc.noaa.gov/mgg/pad/docs/pad_fair_use.pdf#page=2)" and asks for the citation.
