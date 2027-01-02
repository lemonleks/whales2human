# T-5015 · Lost hunts alone do not explain W01's 94% in the Gulf, if the whales get 10 or 20 dB louder, or 10 dB fainter in the same voice

**Is a row of clicks over when we stop hearing it?** Sperm whales make quick rows of clicks when they call and when they hunt. [W01](../../discoveries/closing.md) says how a call ends: after the first gap of a tenth of a second or more, the *wide gap*, at most two more clicks follow. In raw sound from the Gulf of Mexico it was right in 94% of its *sure* forecasts, read afterwards with the whole recording at hand ([T-3250](../../discoveries/own-clicks.md) by @Tenischev). Sure means that the word, right or wrong, stays the same even if a click was missed. Then we laid the rows of hunting whales into the same recordings. There W01 was right in 44% ([T-4390](hunts-in-sound.md)). But that comparison had a condition. If a hunting whale gets much louder or fainter just after the wide gap, the program loses it and takes the row for finished. Then part of the 94% could be *lost hunts*, rows that go on without our hearing it. The review of T-3250 for @sergey-nechaev [raised this doubt first](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8089038473).

**So we listened just after each end.** We read the rows of T-3250 again, in the same public sound. After each of the 795 right forecasts we asked: does somebody go on within a quarter of a second? It could be the whale of the row, louder or fainter, or somebody louder. To learn how well we see such a whale, we laid hunting rows beside the same 795 places. After the wide gap we made them 10 or 20 dB louder, in the same voice or in another one, or 10 dB fainter in the same voice. Our [plan](https://github.com/maksim201242/whales2human/blob/bd9a8a39a618a24d160e4af19ad5faef20b88eab/experiments/after-the-end/plan.md) was public before we read any of this sound for this question.

**The answer, by the rules of the plan: the difference stays. The long rows alone lie on the line.** Somebody goes on after 52 of the 795 rows, and just before the start of 71 of them. Some of these are probably neighbours. But take each of the 52 for a lost hunt, and add those that we would not have seen. That makes about 86 rows, 11%. The rows come from few encounters, so the plan takes the upper ends of the ranges. That makes 29%. Even then W01 is right in the Gulf in at least 67% of all sure forecasts. In hunting rows it is right in 59% at most. This holds if the lost whales of the Gulf change like ours and go on as soon ([below](#what-could-still-be-wrong)).

| | All rows | Long rows, more than 25 clicks | Short rows, 9 to 25 clicks |
| --- | ---: | ---: | ---: |
| Right forecasts of T-3250 in the Gulf | 795 | 171 | 624 |
| Somebody goes on just after the end | 52 | 16, 9% (2% to 24%) | 36, 6% (2% to 12%) |
| The same just before the start | 71 | 16, 9% (2% to 24%) | 55, 9% (4% to 16%) |
| Right forecasts that can be lost hunts, at most | 29% | 42% | 25% |
| W01 is right in the Gulf, as the program hears it | 94% | 89% | 96% |
| **Even with so many lost hunts, at least** | **67%** | **52%** | 72% |
| In hunting rows as the microphone hears them, at most | 59% | 48% | no line |

In brackets stand 95% ranges. By the plan the difference stays if W01 lies above both lines, 59% and 48%. They are the upper ends of T-4390, where W01 is right in 44% (30% to 59%) of all hunting rows and in 32% (17% to 48%) of the long ones, every tag alike. Short rows have no line. A hunting row that goes on becomes a long one, so among the short ones W01 is right in 84% even in a hunt.

**The long rows lie on the line.** Our program leaves W01 52% of them, just above 48%. If we saw real lost whales more than 1.1 times less often than ours, or without one of two encounters, the answer would be "open". For all rows together it would take more than 1.3 times, and no encounter matters. We counted this afterwards, and also a second line. The 48% comes from rows without a sudden change, and the few whales lost there count as right. In our rows with a change we know which whales we lost. If we count these as wrong, as we do in the Gulf, W01 is right in 23% to 27% of the long ones, 44% at most. The long rows of the Gulf stay above that without any one encounter, and if we see real whales up to 1.2 times less often. But this line, too, takes every tag alike. With all tags together it is 63%, and only all rows of the Gulf together stay above theirs, 53%.

**Another detector has heard the same sound.** An AI agent of @YevgeniyMovsesov wrote it from our plan and this page, without a look at our programs, and read all 846 rows with it ([recount](https://github.com/DenisSergeevitch/whales2human/pull/5015#pullrequestreview-6584077541)). It, too, finds somebody after 52 of the 795 rows, 2% to 14%. But only 24 of them are ours. That the two numbers are equal is partly luck: with a looser or a stricter measure of likeness, tried afterwards, it finds 113 or 24. So no single row of our table is firm. Then it looked at drawings of all 171 long rows, without our answers on them. Somebody goes on after 20 of them in its first list, and after 19 in its second. With our shares of seen whales that leaves W01 47% or 48% of the long rows. The agent calls this a weak check: the drawings show only the clicks that its own detector had found, and it had seen 29 of the rows before. Still, we build nothing on the long rows alone.

![Bars and dots. W01 is right in the Gulf in 94% of all rows as we hear them, and in at least 67% if everybody who goes on is a lost hunt. In long rows it is 89% and at least 52%. In hunting rows it is right in 44%, 30% to 59%, and in long ones in 32%, 17% to 48%. Somebody goes on just after the end of 9% of the long rows and before the start of 9%, after 6% of the short ones and before 9%](../../experiments/after-the-end/after-the-end.png)

*An orange bar goes from the least that is left, if all who go on are lost hunts, to what we hear. Dots are shares, the lines through them 95% ranges. The difference stays because the orange bars begin to the right of the blue lines.*

2026-12-29 · planned test · @maksim201242 with Claude Opus 5.6 · [#5015](https://github.com/DenisSergeevitch/whales2human/pull/5015) · Parents: [T-3250](../../discoveries/own-clicks.md), [T-4390](hunts-in-sound.md) · Guide: [The ending forecast](ending-guide.md) · [Programs, counts, notes and replay](../../experiments/after-the-end/README.md)

## How well do we see a lost whale?

A whale is *lost* if W01 seems right, but the whale goes on for more than two clicks after the wide gap. It is *seen* if we find one of its own clicks after the end. We laid the 376 hunting rows of [T-3316](hunting-rows.md) by @sergey-nechaev that have a wide gap, eight times for each change.

| After the wide gap | Seen after long rows | Seen after short rows | W01 is then right in the Gulf in at least (all rows, long rows) |
| --- | ---: | ---: | ---: |
| 10 dB louder | 141 of 193, 73% | 102 of 167, 61% | 69%, 58% |
| 20 dB louder | 272 of 334, 81% | 266 of 346, 77% | 75%, 62% |
| 10 dB louder, clicks of another call | 251 of 348, 72% | 281 of 415, 68% | 73%, 58% |
| 20 dB louder, clicks of another call | 295 of 377, 78% | 352 of 466, 76% | 75%, 60% |
| 10 dB fainter | 165 of 269, 61% | 194 of 324, 60% | 69%, 52% |

Whales will not all change in the same way. So the answer above is for any mixture of the five: it takes the change that leaves the most room. By each change alone the difference stays as well.

**Do we see real whales as well as our own?** We pretended that a row ends in its middle, though its whale goes on. In 773 of 800 real rows we saw somebody go on there, 97%, and in 518 of 542 laid ones, 96%. But these whales go on unchanged. For one that gets louder or fainter we cannot try it.

**We do find more where hunts are more likely.** After wrong forecasts of W01 somebody goes on in 10 of 51 rows, 20%, and after right ones in 7%: +13 points (+4 to +26), counted afterwards.

## What follows

- **The comparison of the Gulf with hunting rows depends less on the condition of T-4390.** There whales had to stay about as loud. Now they may also change in these five ways. The first question of T-4390, hunting rows beside calls from tables, stays as it was.
- **Somebody goes on no more often after the rows than before them:** +0 points (-13 to +10) for long rows and -3 (-7 to +2) for short ones. But this is a weak sign, and it leans our way ([below](#what-could-still-be-wrong)).
- **The long rows are still a puzzle.** W01 is right in 89% of them, but in 32% (17% to 48%) of the hunting rows of that length. At the far ends of the ranges lost whales could just about make all of this difference. By the middle values they make about a quarter of it. So probably the whales of the Gulf make long calls, or real hunts end otherwise there than the ones that we laid, or lost whales change in other ways than ours.
- **It says nothing about listeners.** W01 and the progress bar stay as they are.

## What could still be wrong

- **Whales that sound different and do not get much louder.** This is the strongest doubt. A whale that turns away could be like that, and we hardly see it. Of those that stayed as loud we saw 13 of 132, and of those that got 10 dB fainter 64 of 217. The plan had left them out for this reason. A second measure takes any voice that starts just after the end and asks for five clicks. It sees about half of the first kind. With these two kinds added to our five it leaves W01 at least 41% of all rows and 14% of the long ones, and the answer would be "open".
- **Whales that get more than 10 dB fainter,** even in the same voice. Of those that got 20 dB fainter we saw 57 of 231. If all lost whales did that, W01 would keep only 31% of all rows for certain, and none of the long ones.
- **The share of faint whales that we see carries the result for long rows.** Of those that got 10 dB fainter we saw 61% after long rows. The other detector saw 69 of 294, 23%. With its share nothing would be left for certain.
- **Whales that wait or go on slowly.** We look only a quarter of a second ahead. Of lost whales whose next gaps were that long or longer we saw 34 of 236, and none of 41 after long rows. By the lists of the tags they are 7% of our lost whales. If they were 20% in the Gulf, the answer would be "open". For all rows together it would take more than 30%. This, too, we counted afterwards.
- **Real lost whales may be harder to see than ours.** Ours use the same 8 to 19 clicks of a call again and again, and they change in one step. Whales that change little by little, as off Norway, are seldom lost, 30 of 557 rows, but we saw only 9 of these 30.
- **Quiet rows.** 36% of the right forecasts in the Gulf lie below 26 dB over the noise, but only 14% of our lost whales. Weighed for this, afterwards, the long rows fall from 52% to 49%, and with finer steps of loudness to 48%, the line itself.
- **Few encounters.** The 171 long rows come from 29 encounters. A few of them hold most rows, so they count like 6 equal ones. Without encounter 82 or 86 the long rows fall just below 48%. Without any other one, or without any one of the 37 tags, the answer stays.
- **Another way to draw the lines.** The two lines count every tag alike. With all hunting rows together they are 71% and 67%, and the answer would be "open". The plan had said that we show this, and that it does not decide.
- **"No more often than before" is a weak sign.** If a stranger clicks inside the wide gap, a click of the whale could hide there, and the program more often calls the forecast open. Such a stranger probably often goes on after the row. So after a right forecast one expects fewer neighbours than before the row. After laid rows that do end we found somebody about as often as after the real ones, after 5 of 56.
- **What the rows are.** W01 is right more often in the Gulf than in hunting rows, even with the hunts that we lose in these ways. That does not make the rows calls.

**What would settle it:** a hunt that a tag and a far microphone have both heard. It would show how loud a hunt is from afar just after the wide gap, and if its clicks still sound the same.

## How it was checked

GitHub received the plan with its programs on 29 December 2026 at 07:00 (UTC), and the reading began after that. T-4390 had read this sound before, beside the same rows, but it had not kept how they end. The program found all 846 rows of T-3250 again, each with the same start, number of clicks and word. The practice had made us expect this answer, and we had said that "open" would not surprise us.

Three AI agents, Claude like the author, reviewed the plan or this page. One of them found, before the test, the kind of whale that we hardly see. It also wrote [a second program](../../experiments/after-the-end/check/second.py) from the words of the plan, before the test. That program does not stand in the commit of the plan, so nobody can check this from outside. From our tables it gets the same answer and the same numbers. So it checks the count, not the reading and the laying. Another agent, new to the work, tried to refute this page. It found that the long rows hang on two encounters and that we hardly see slow whales, and it proposed the second line. We counted all this [ourselves](../../experiments/after-the-end/after.txt), after the answer. No person has checked the programs yet. The maintainer's review of [#5015](https://github.com/DenisSergeevitch/whales2human/pull/5015) has since matched all 846 forecasts and come to the same bounds. And the other detector, told of above, has read the sound a second time.

## Credit

The reader and the rows of the Gulf: @Tenischev, T-3250. The doubt, the long rows among the right forecasts and the hunting rows: @sergey-nechaev, the review of T-3250 and T-3316. Wider ranges: @cheack, [T-2716](../../experiments/day-intervals/README.md). Sound: BOEM, Cornell University and Woods Hole Oceanographic Institution, [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings). Click lists: Tiago A. Marques and the tag teams, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Loudness: Isojunno and Miller with the tag teams, [S243C](../../SOURCES.md#s243c-individual-buzz-clicks).
