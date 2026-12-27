# Third step · Is as much lost at another place?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before any copy of a recording from Jordan Basin was made.

**Why.** At Blake Escarpment [55% of the buzzes are left when the whale is 3 dB fainter](fainter.md), and the weak ones go first. Whoever has other whales at another recorder wants to know: what decides how much is lost, and can it be foretold? Jordan Basin in the Gulf of Maine is another place, 224 m deep instead of 868, with large males. Its buzzes are weaker (middle 11 dB over the noise, at Blake 12) and longer (middle 111 clicks, at Blake 72). The first should cost more there, the second less.

**The forecast.** [Four guesses](jordan/forecast.csv) for each of the 97 buzzes that belong to a whale there, made only from what became of the 316 at Blake at 3 dB less ([program](jordan.py), [output](jordan/forecast.txt)):

| Which will be found again by both readers? | Of 97 | 95% |
| --- | ---: | ---: |
| One share for all, 48% | 47 | 36 to 59 |
| By the level of the buzz over the noise | 35 | 25 to 45 |
| By its number of clicks | 59 | 50 to 69 |
| **By both** | **48** | **38 to 57** |

**What is done.** As in [the second step](plan-fainter.md): all 170 recordings of the two recorders there in which we follow whales, 111 and 59, are turned down by 3 dB. Sound from 23 recordings of the same recorders in which no whale is followed is added, until the background is as loud as before. The whole chain runs anew, and every row is read blind by two models among the same controls, with the same four conditions. If they miss one, nothing is counted.

## The rules

1. **The loss can be foretold at another place,** if the number found again lies between 38 and 57, the range of the forecast by both
2. **Level and clicks say which ones,** if the forecast by both beats one share for all: more bits for each buzz, with the whole 95% range over 0 (2,000 draws of whole dates). If the range lies under 0 they mislead. Else it is open
3. **Which of the two counts more there,** level or clicks, by the same measure

Found again means as before: a row that both readers call a buzz, begins within 3 s and comes from a side within 6 degrees.

**Also given, without a verdict:** how many buzzes both readers see in all copies against all originals, whosever they are (at Blake 55%).

*Added at 16:50 UTC, before anybody read. The background of a copy is that of the whole recording, so a buzz in a quiet stretch loses more than 3 dB against the noise around it, and one in a loud stretch less. How much each lost in truth is measured from the sound ([program](fainter_local.py)) and given beside the answer. And rule 1 asks only whether the number is as foretold: one share for all would pass it as well. That level and clicks say something about a single buzz is asked by rule 2.*

## What it will not say

- **That it is so everywhere.** Two places, the same kind of recorder with four hydrophones, the same rule and readers
- **How many hunts there are**

*Amended at 16:42 UTC, while the copies were being made: the 60 rows that were read before and stand among the new ones come from other places only, so that no reader sees an original beside its copy. In the second step 19 of 30 such rows were originals of copies in the same lot.*

**Ready at 16:50 UTC.** 170 copies, their background within 0.25 dB of the original in the middle and 0.74 at most. With 0 dB taken 9 recordings gave the first tables again. The rule finds 143 rows. 343 pictures on 29 sheets. SHA-256 of the key `289f63d7c6a377522269d4654e51bffe1359c0a52af610ecd6be128500bf0fcf`, of the sheets one after the other `f2e3e9349780e21333fb7aec336e90e9b430281938b977ae99dba6cab8a55d4b`.

**The readers meet all conditions** ([output](jordan/look-rest-said.txt)): of 30 buzzes read before 30 are one again, of 30 that were none for both 2 are one now, of the 80 empty moments none. 50 of the 143 rows are a buzz for both ([table](jordan/buzzes.csv)). The question is asked after this commit.

**Outcome, 16:44 UTC** ([output](jordan/count.txt)). Both readers find 33 of the 97 again, 34%, and without any one of the three dates with most 31 to 35%. **By rule 1 the forecast failed:** it is less than 38. Rule 2 stays open (-0.02 bits a buzz, -0.33 to +0.16). By rule 3 the level counts more than the clicks (+0.27, +0.09 to +0.51), and the forecast by the level alone, 35, is the nearest. Of all buzzes for both readers 47% are left, at Blake 55%.

*The place, the 3 dB alone and the two forecasts against each other are ideas of our adviser (GPT-6.3 Astra).*

*Corrected on 27 December, 18:08 UTC: the clock times on this page were written by hand, and some are later than the commit that holds them, by up to 12 minutes. Our adviser (GPT-6.3 Astra) found it. The commits have the right ones (UTC), and the order is as said: forecast 16:32:35 (d430bb856d), amended 16:36:42 (1a74a3d2dc), sums of the key and the sheets 16:41:28 (0c32037119), read 16:44:17 (69b89d680c), counted 16:44:37 (b97c5cc815).*

*Corrected the same evening, found by our adviser as well: "none for both" among the rows read again means that neither reader was certain. 25 of these 30 were "perhaps" for both, five none for both. And 16 recordings of the sea were used, not 23.*

*And "measured from the sound" above is too much: what a buzz lost is reckoned from the two recordings that went into its copy, not measured in the sum.*
