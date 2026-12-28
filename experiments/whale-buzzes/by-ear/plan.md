# What do people hear where two AI models are certain of a buzz?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before anybody had listened.

**Why.** The [807 likely buzzes](../../../tools/whale-buzzes.md) of [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) were judged by two AI models from lists of clicks. No person has judged them by ear.

**What people hear.** Ten sets of 30 sounds, drawn by lot ([draw.py](draw.py), [sets.csv](sets.csv)). Each lasts 12 s, with the mark at 5 s: the sum of the four hydrophones towards the place, from 2.5 to 7.6 kHz. The background is made equally loud at all frequencies and in all sounds, and loud clicks are cut off ([listen.py](listen.py)). All are equally long, because the length would tell: the rows that both models call a buzz last 4.0 s in the middle, those that both call none 2.4 s.

| In each set | |
| --- | --- |
| 12 that both models call a buzz for certain | by lot from 770 such sounds |
| 8 that both call none | each is the pair of one of these 12, nearly as loud in the 3 s before the question begins, and in 78 of the 80 pairs from the same recorder |
| 6 between | the models are not both certain, and do not both say none |
| 4 empty moments | a whale is followed, and no beam has a row of quick clicks |

**Inside the 80 pairs,** in the 3 s before the question begins, the buzz is the louder one in 40 and the fainter one in 40. The difference is 0.3 dB in the middle and under 1.6 dB in nine of ten. More of its samples are cut off in 45 and fewer in 31. In all candidates a sound that both call a buzz is the louder one in 62% of cases, so without pairs what comes before would help to guess.

**The question** is that of the models: does a buzz begin, or go on, from 2 s before the mark to 3 s after it? [The page](by-ear.html) calls this "between seconds 3 and 8" and shows it in amber. It offers three examples first, and says that a buzz is a row of clicks so quick that they rattle, for about a second or longer, and that a gap or a fade alone is none. Everybody gets a set by lot, in an order of their own. They hear each sound as often as they like, cannot answer before second 8, and are not told how many buzzes there are. Who wants sees the pictures after all 30 are judged by ear, and answers again. What was said by ear stays as it is.

*Changed on 27 December, 18:27 UTC, before anybody had handed in an answer: @lemonleks had tried the page and missed two things. The three examples can now be heard again at every step. And before the 30 there are four sounds to try out, which do not count: after each the page tells what the two models say, and why. They come from recordings of other dates than those of the sets at the same place ([listen.py](listen.py), `TRIAL`). Who knows the sound can leave them out, and the answers say who did. The 30 sounds, the question and the rule are the same. Also mended: after "Undo" the answers opened before second 8. So people now learn a little more from us what a buzz is than in the first plan.*

*And at 18:35 UTC, also wishes of @lemonleks and still before the first answer: seconds 3 and 8 stand under the bar, and a click on the bar plays the sound from there. So "cannot answer before second 8" now means: before seconds 3 to 8 have been heard without a gap. The number of plays that is handed in counts such jumps as well.*

*And at 20:35 UTC, after the [review of @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4066), still before the first answer:*

- *The list of the sets with what the models say, [sets.csv](sets.csv), lies in a public folder, and answers could be read by anybody. The list can not be taken back. But the page now asks whether somebody has looked into the table or the list, and who has is listed and does not count. And the page locks the answers with a public key ([key.pub](key.pub)). The other half, which opens them, stays with us and is published with the count.*
- *The table has lost the word "likely" from its title already, because two models that judge the same pictures are no proof. So "it stands" below means that the word comes back, "it goes" that the first line of the table says that people hear no buzz in these rows.*

*And on 28 December, 01:25 UTC, still before the first answer, found by our adviser (GPT-6.3 Astra):*

- *The page now says before it begins what becomes of the answers: on 28 February everybody can read what each listener said of each sound, beside the name on GitHub. Before, it said only at the end that all answers are opened together.*
- *How often a sound was played and how long an answer took are no longer handed in. Nothing in the count uses them.*

*And at 02:15 UTC, still before the first answer, found by the same adviser: one person is now one account on GitHub, one mail address or one name. Before, it was one browser or one name, so two people at one computer would have been one, and one person at two computers without a name two. The list says where two listeners used the same browser.*

**What is counted** ([count.py](count.py)): in how many of the 12 sounds that both models call a buzz a person says buzz, in how many no buzz, and how much more often buzz than in the pairs. Each person counts once, with their first set. One account on GitHub, one mail address or one name is one person. Who calls more than one of its four empty moments a buzz does not count, and we say how many these are. All 95% ranges allow for both, that people differ and that sounds or pairs differ, and are rather too wide than too narrow.

**Everybody:** the numbers with their ranges, no verdict. A buzz that is too faint for untrained ears can be one all the same.

**People who work with the sound of sperm whales** decide on the word "likely" in the title of the table, if there are five or more. This is our rule for a word, no proof of what the whales did:

- **It stands,** if they say buzz in more than half of these sounds, and more often than in the pairs, both with the whole range
- **It goes,** if they say no buzz in more than half of them, with the whole range
- **Else it is open.** "Cannot tell" speaks for neither side. With fewer than five each one's numbers are given and nothing is concluded

**When.** Once, on 28 February 2027. Until then we say how many have listened and nothing about what they say. The answers are handed in as letters that nobody reads by chance.

**Would it see it?** 400 tries with made-up people who each get a set by lot and differ from each other ([output](try.txt)):

| They say buzz in | 5 people: stands, open, goes | 10 people |
| --- | ---: | ---: |
| 70%, half of the people 60 and half 80 | 102, 298, 0 | 311, 89, 0 |
| 70%, half 45 and half 95 | 60, 340, 0 | 149, 251, 0 |
| 50%, half 40 and half 60 | 0, 400, 0 | 0, 399, 1 |
| 50%, half 20 and half 80 | 15, 373, 12 | 10, 386, 4 |
| 30%, half 20 and half 40 | 0, 288, 112 | 0, 87, 313 |

**What we expect.** In plain spectrograms both models are certain of 71%. By ear it will be less, perhaps 60%.

**Also given, without a verdict:** every person, the sounds between, the answers with the pictures, further sets of the same person, how often two people say the same of one sound.

**A way to be right without hearing a buzz.** While a whale buzzes its loud clicks stop, so the sound often gets quieter. Whoever says buzz whenever the last four seconds are 1 dB quieter than the first three gets 65 of the 120 buzzes, 17 of the 80 that both models call none and 4 of the 40 empty moments. By our rule ten such people would leave it open. The page says that a gap or a fade alone is no buzz.

**What it will not say.** How many buzzes the table lacks. Whether it was a sperm whale, or whether it caught anything. And the examples are ours: who hears a buzz for the first time has learned from us what one is.

Sound: University of New Hampshire and JASCO, [ADEON](../../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../../SOURCES.md#s-aeon-aeon-recordings), kept by NOAA. It calls the recordings of its archive "[nonproprietary, publicly available, and with no restrictions placed upon their use](https://www.ngdc.noaa.gov/mgg/pad/docs/pad_fair_use.pdf#page=2)" and asks for the citation, which stands on the page. GPT-6.3 Astra, our adviser, had the leaning pairs, the range over people and several faults of the page mended before it went out.
