# Second step · The same whales, made fainter

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), while the copies were being made and before anybody had seen a row of them.

**Why.** After [the count](plan.md) we looked at how loud the whales are. In an hour of following 0.2 buzzes are heard from whales whose usual clicks stand less than 15 dB over the noise, and 13 from 35 dB on ([table](loud.csv)). Two things can make that. We may hear few buzzes of faint whales, because a buzz is many weak clicks. Or whales that are faint for us may do something else: 52% of the minutes of whales over 30 dB are 600 m deep or deeper, and 6% of those under 21. If it is the first, every count of buzzes at a recorder has to be put right for the loudness, and it can be.

**What is done.** All 263 recordings of Blake Escarpment in the first set, those with a loud whale. Each is turned down by 6 dB and by 12 dB. To each copy the sound of the sea is added, from another recording of the same recorder in which no whale was followed, all four hydrophones at once, until the background is as loud as it was. So the whale is fainter and the sea is as it was. Then everything runs as on a new recording: the programs find the whales anew, aim at them, look for buzzes and for their side ([program](fainter.py)). Nothing is told to them. With 0 dB taken, six recordings gave the old tables again, minute by minute and row by row.

**Who judges.** Every row that the rule finds in the copies, at both levels, is read blind by GPT-6.3 Astra and Claude Fable 5.2, with the same words, the same four kinds of controls and the same conditions as [before](plan.md). If they miss one condition, nothing is counted.

## The question

**Of whales that are equally loud for us, how many buzzes are heard in an hour from the real ones for each one from the copies?** Both sets of real recordings, all minutes in which a whale clicks, against all minutes of the copies, among like recorders and like loudness: less than 15 dB, to 18, to 21, to 24, to 27. The loudness of a copy is measured anew, not calculated. A buzz counts if both readers see it, once, in the minute and for the whale from whose side it comes, as in the first count.

- **Hearing is enough:** the whole 95% range lies between 0.5 and 2. Then faint whales are heard to buzz seldom because they are faint
- **Faint whales buzz less than loud ones made as faint,** if the whole range is under 1
- **More,** if it is over 1
- Else it stays open. The first can come together with the second or third

The range comes from 2,000 draws of whole dates, for the real recordings and the copies at the same time. With fewer than 20 buzzes on one side nothing is said.

**Would it see it?** Under 27 dB there are 343 hours of real whales, and 64 of the copies with 6 dB less and 33 of those with 12. With made-up buzzes in these minutes, as many as the loudness lets hope for, "hearing is enough" comes out in 193 of 200 tries if it is so. If real whales buzz half as often as the copies, "less" comes out in all 200 ([hours](fainter/hours.txt), [output](fainter/try.txt)).

**Also given, without a verdict:**

1. Of the 316 buzzes of the first count, how many are found again at 6 and at 12 dB less: by the rule, and by both readers. By the loudness that the whale then has. Found again: a row that begins within 3 s of it, from a side within 6 degrees of it
2. How many hours of following are lost
3. How many rows of the copies are a buzz for both readers where nothing was found in the original
4. The question once more among whales at a like depth, for each level alone, and with all rows of the rule whatever the readers say
5. The question once more with no recording in common: only recordings of the second set as the real ones, and as copies only those of whales whose clicks had 25 dB or more in the middle of their own track. For a recording was taken into the first set if one of its whales was loud, and others in it were not

## What it will not say

- **How many buzzes there are.** It tells how many of those that we hear from a loud whale are still heard if it is fainter
- **Anything about whales that point away.** A copy is fainter in all it does. A whale that turns away may lose more of its buzz than of its usual clicks
- **Other places and other programs.** The numbers are for four hydrophones and this rule. The way to get them can be used anywhere

*Amended at 15:25 UTC, before anybody had seen a row: copies with 3 and with 9 dB less are made as well, for a better curve. They serve only for "found again" (1 to 3 above) and are read in the same go. The question itself stays with 6 and 12 dB: a copy that is hardly fainter says little about it.*

*At 15:30 UTC: the first run was broken. From the second recording on each copy was made of the copy before it and not of a recording. We saw it by its speed and by the few whales in it, before anybody had looked at a buzz. All copies are made anew. The trial with 0 dB is repeated with twice as many recordings as processes, so that such a thing would show.*

*At 15:45 UTC, still before anybody had seen a row, two things in the count program were mended after our adviser had read it: a whale of a copy gets the depth of the whale of the original with which it shares at least half of its clicks ([program](fainter_whose.py)), and new buzzes are looked for over originals without any row as well. With 0 dB taken the program gives the first count again, for 12 recordings. At 15:50 UTC number 5 of the list was added, also his thought. At 16:00 UTC: hours and buzzes count only in classes that have both sides, also for the limit of 20. The planned number is one for all classes together, so it can hide a difference in one of them. Each class is given beside it, without a verdict. In 7 of the 28 recordings of the sea something clicks quickly for some seconds, though no whale was followed there. So the question is also given without the copies made with these, and the rows of the copies at those seconds are counted.*

**Ready at 16:00 UTC.** 1,052 copies, their background within 0.3 dB of the original in the middle and 1 dB at most. The rule finds 800 rows in them. 1,000 pictures on 84 sheets, controls as before. Each maker's part is read by three agents, one maker forwards, the other backwards. SHA-256 of the key `da41f9167c4fd4bcde616fca731a732a68bfe9e32123a758924986234719e959`, of the sheets one after the other `f20ab26474eb0fc4315e2ee04fd6529c9d3e1cf672ec02ea1c124e3057addfd2`.

**The readers meet all conditions** ([output](fainter/look-rest-said.txt)): of 30 buzzes read before 29 are one again, of 30 that were none for both 1 is one now, of the 80 empty moments none. 392 of the 800 rows are a buzz for both ([table](fainter/buzzes.csv)). The question is asked after this commit.

*After the count, 16:25 UTC: in the lines "whale then" of the [output](fainter/count.txt) 7 of 1,264 cases have the loudness of the wrong one of two tracks. They are on no page. 25 of the 28 recordings of the sea were used, 6 of them with quick clicks, in the copies of 52 originals. Four of the added recordings are from the same day as the original, the others from other days.*

*The idea to run the whole chain on real loud recordings made fainter, with the readers at the end, is also that of our adviser (GPT-6.3 Astra).*

*Corrected on 27 December, 18:08 UTC: the clock times on this page were written by hand, and some are later than the commit that holds them, by up to 12 minutes. Our adviser (GPT-6.3 Astra) found it. The commits have the right ones (UTC), and the order is as said: copies with 3 and 9 dB and the broken first run 15:24:06 (2a95266237), count program mended 15:38:47 (2093e88a95), 15:40:23 (6c362c7d9e), 15:42:58 (9c798c1e56) and 15:50:59 (e5f7a4102a), sums of the key and the sheets 16:01:38 (0b1e296cea), read 16:04:51 (1afd7221a3), counted 16:06:07 (f9a99903d4).*

*Corrected the same evening, found by our adviser as well: "none for both" among the rows read again means that neither reader was certain. 26 of these 30 were "perhaps" for both, two "perhaps" for one, two none for both.*
