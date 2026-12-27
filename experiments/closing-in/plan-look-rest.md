# Seventh step · Every buzz read by two, in one table

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before anybody had judged one of these pictures.

**Why.** [buzz-sides.csv](buzz-sides.csv) has 1,336 buzzes that a rule found at 22 recorders, each with the side it comes from. Two blind readers have judged 738 of them, those of the Gulf of Maine ([look.csv](look.csv)) and those with a neighbour in the south ([look-south.csv](look-south.csv)). A biologist who wants to use the list needs all of them judged, in the same way, in one table: when, where, from which whale, how sure.

**What is judged.** The 598 that nobody has read, 393 of them with a known whale. Hidden among them:

- 60 rows that the same rule finds in the beams aside, where no whale is followed
- 40 moments of whales of 33 dB or more at which it finds nothing
- 60 that were read before: 30 that both readers had called certain, 30 that neither had

758 pictures, shuffled, on 64 sheets, each as [before](plan-look.md): loudness and gaps of the clicks from 12 s before to 10 s after. Two readers of different makers (GPT-6.3 Astra and Claude Fable 5.2) judge them by the [same words](look.txt), each in two halves by two agents, pictures 1 to 384 and 385 to 758. Astra reads the sheets forwards, Fable backwards, so that a reader who changes on the way shows. They know neither the kinds nor their numbers, nor that some were read before, nor each other's answers.

**What we will say.** `both_say_buzz` is yes if both say B. For these 598 it is given only if all three hold:

1. at most 2 of the 40 empty moments are a buzz for both
2. of the 30 that were a buzz for both before at least 24 are so again
3. of the 30 that neither had called a buzz at most 3 become one for both

If one fails, both answers go into the table and none of the 598 counts as a buzz for both. These are screens and no proof: a pair of readers that is wrong about 10% of empty moments, forgets 30% or changes 20% would still pass one of them in 22, 16 and 12 of 100 tries. So the counts themselves are printed, by quarters of the pictures too.

**What it does not mean.** Two readers see a dense row of clicks that comes faster, no more. It does not say that a sperm whale made it: dolphins and other whales live there and buzz as well. For the sperm whale speak two other columns: the buzz comes from the side of a whale that is followed by its usual clicks, and these stop in the buzz. Where all three come together the row is called `firm`, as in the [Gulf](README.md).

**The table** (`buzzes.csv`) then has every one of the 1,336 rows, and the one of the Gulf whose side could not be read: a name that stays, recorder, UTC time, link to the recording and second in it, length, loudness, side, the whale if known with its calculated distance and depth, whether its usual clicks stop, both answers, firm or not, and the name of the same sound where it was found in the beams of two whales. Rows on which the readers differ, or whose whale is not known, stay in.

**What it will not say.** How often whales hunt: only recordings that had been chosen before were heard, a buzz is faint, and many are lost behind the usual clicks of others. And no catch: a buzz is an attempt.

SHA-256 of the key `0f2ada95a8ad1cc75587cc48ff2df62b42d43ef0d7768fc5f6af48d51d1b2c5b`, of the 64 sheets one after the other `cca9914c5a30657ff1044c4b7e1f0f1dfb9c22f9c707e3c4aff68e38726644db`.
