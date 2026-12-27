# Does it hold in recordings that nobody has read?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), while the programs were still listening to these recordings and before any buzz in them was seen.

**Why.** At Blake Escarpment we found that [deep whales are heard to hunt far more often than high ones](../closing-in/far.md), and that they are heard to hunt [by night as by day](../closing-in/night.md). The first was seen after the count, on the same sound that it was made of. It has to be tried on other sound.

**The new sound.** All 1,327 recordings of the same two recorders, November 2018 to October 2020, in which whales were followed and none came at 25 dB or more over the noise. We had left them out because their whales are faint. Sixteen of them were made while the other recorder, 281 m away ([T-3512](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/two-landers.md)), made one that we had read. The same whales may be in both, so these 16 are not counted. That leaves 1,311 recordings and 269 hours, in which whales were followed 3,167 times on 146 dates, against 98 hours before. Days of other animals are left out as before.

**Nothing is changed.** The programs that listen, that find a buzz by its rhythm, its side and its whale, that draw the pictures, the words for the readers and the limits are those of [../closing-in](../closing-in/README.md), to the byte ([that version](https://github.com/lemonleks/whales2human/tree/4ba88fb9c3db3e827ec7f09246251c529dd085e9/experiments/closing-in)). Again GPT-6.3 Astra and Claude Fable 5.2 read each row blind, with 60 beams aside, 40 moments of loud whales without a row and 60 that were read before hidden among them, and [the same three conditions](../closing-in/plan-look-rest.md) for believing them. One thing is added ([look.py](look.py)): 40 moments without a row of whales as faint as these, 12 to 25 dB. Of them, too, at most 2 may be a buzz for both. A buzz counts if both say B and its whale is known.

## Two questions

**1. Depth.** How often are whales 600 m deep or deeper heard to buzz, for each time that whales less than 400 m deep are, at the same recorder and a like distance (up to 1.5 km, to 2.5 km, farther)? In the first recordings it was 6.5 times (3.7 to 13.6).

- **It holds: more than twice as often,** if the whole 95% range is over 2
- **It holds, but less than twice may be,** if it is over 1
- Else it is not confirmed

**2. Night.** How many buzzes in an hour by night for each one by day, at the same recorder, in the same month and third of the loudness? It was 0.88 (0.52 to 1.41). The rule is [as before](../closing-in/plan-night.md): more by night, more by day, neither twice as often, or open.

The range comes from 2,000 draws of whole dates.

**Would it see it?** We do not know how many buzzes there will be. With 200 made-up ones and deep whales six times as often heard, it holds in 198 of 200 tries, in 162 as "more than twice". With 100 it is 184 and 112. If depth made no difference, it would be called to hold in 1 to 6 of 200 ([output](try.txt), [hours](hours.txt), [program](again.py)).

**Also given, without a verdict:** depth among whales whose distance is alike to 250 m, among whales alone on their side, and with all rows of the rule whatever the readers say, both sets together, the new one without the 46 dates from which something had been read (only 1.1 of the 7.9 deep hours are left then), depth only with buzzes in which the usual clicks of the whale stop, depth among whales of like loudness in the same month, and near and deep, for which there is less than an hour here.

**What it will not say.** That whales hunt more down there. It may be the hearing. And it is the same place and the same two recorders, with fainter whales, and 100 of the 146 dates are new.

*Amended on 27 December, 14:05 and 14:15 UTC, after our adviser (GPT-6.3 Astra) had read it and before any row was looked at: the 16 recordings that are left out, the faint moments without a row, the 250 m, the whales alone on their side and all rows of the rule. In the class farther than 2.5 km deep whales are nearer than high ones, 2.9 against 3.6 km in the middle. If only the distance worked, as strongly as we had found it, that would make 1.2 times out of nothing. The two questions and their rules are the same. At 14:45 UTC, before anybody read: if the readers miss one of their conditions nothing is counted, and with fewer than 20 buzzes nothing is said.*

885 rows of the rule in 387 recordings, 1,085 pictures on 91 sheets. Each maker's part is read by three agents, one maker forwards, the other backwards. SHA-256 of the key `acc7acfc0e3c9e2ba8fcf57497c259a36a0b79ecf5c52a4aed524e151e6b14a1`, of the sheets one after the other `1494f138d90cd45abf20a7c1fc8b62bac29a169013f7949f994c0171f3a28306`. In nine recordings with rows two tracks have the same side to a tenth of a degree. In two of them the program that looks for the side of a buzz took the wrong track: ten rows were lost, and two had become doubles of a third. These twelve were read again with the right one before the pictures were drawn ([program](buzz_sides.py), it differs from the first in this only).

**The readers meet all conditions** ([output](look-rest-said.txt), 15:00 UTC): of 30 buzzes read before 28 are one again, of 30 that were none for both 3 are one now, of 40 empty moments of loud whales none, and of 40 of faint whales none. 237 of the 885 rows are a buzz for both ([table](buzzes.csv)). The two questions are asked after this commit.

*Corrected on 27 December, 17:30 UTC: "none for both" above means that neither reader was certain. 26 of these 30 were "perhaps" for both, two "perhaps" for one, two none for both. And the 60 rows are the same as those read again in [plan-look-rest.md](../closing-in/plan-look-rest.md), our adviser (GPT-6.3 Astra) found it. The conditions are met as before.*

*Put right after the count, 15:30 UTC. Whales were followed 3,175 times and not 3,167: eight tracks have the side of another one to a tenth of a degree. The recordings go on to 27 November 2020, not to October. "None came at 25 dB" is meant for the middle of a whole track: in 434 single minutes a whale is louder. For both sets together the count laid thirds of the loudness side by side that are not alike, so the page gives that number anew.*

*Corrected on 27 December, 18:08 UTC: the clock times on this page were written by hand, and some are later than the commit that holds them, by up to 12 minutes. Our adviser (GPT-6.3 Astra) found it. The commits have the right ones (UTC), and the order is as said: plan 13:55:51 (f31327ec73), amended 14:04:36 (34fe561c5b) and 14:07:10 (f00e6d8139), sums of the key and the sheets 14:45:49 (6cbb889773), read 14:51:20 (5e2e821bb8), counted 15:20:12 (8e096c4a90).*
