# T-2686 · The pulses inside the clicks tell which of two sperm whales we hear, checked by direction

**Two whales click at once. The spacing of the pulses inside a click tells which of them we hear.**

- **Hunting males off northern Norway.** At hydrophones kilometres away it is right in 851 of 922 cases (92%, chance 50%). In one of the next three minutes it is right again in 2,078 of 2,473 (84%), where his pace gets 59% and his loudness 58%. Where at least 60 seconds lie between the clicks it is 79%.
- **[Codas off Hawaii](#codas-off-hawaii),** the short calls whales make to each other. The spacing is right for 41 of 46 codas (89%), loudness for 25 of 45, the spectrum of the click for 35. **But guessing that the whale whose call we read last calls again is right for 41 of 46 too.** After the score we saw that in 15 of the 46 the "other whale" may be the same whale. In the other 31 the spacing is right in 29, that guess in 26.

Both rules were public before we read any spacing in the recordings of the test.

**It holds for two whales that can be read and differ by .1 ms or more,** for up to three minutes off Norway. Off Hawaii it is shown for some seconds: in 38 of the 46 cases the whale's own earlier call had ended less than ten seconds before.
Off Norway we call all clicks of one whale in one minute a train, and 38% of the trains can be read. Three nights give most of the cases there.
In the Atlantic, where another person had measured the spacing, a first look finds the right whale again in 40 of 48 (83%), on 8 encounters. His pace does so in 34, so there the voice is not shown to be the better sign.

**It says who clicks, not what another whale does next.** Whether two males fall silent together stays undecided: 14 of 84 pairs, against 11% expected.

## Why it matters here

A test of what a listener does next has to know who called. We found [no open collection](../experiments/caller-truth-screen.md) in which the callers of codas are known for sure, and labels from one tag [behave like loudness](../theories/current/caller-audio.md).
Here two different properties of the same clicks check each other.

- **Voice.** A sperm whale's click is a row of pulses, because the sound runs back and forth in his head. The time between them grows with the head ([Growcott et al. 2011](../SOURCES.md#s-pub-published-findings)). It comes only from the sound inside the click.
- **Direction.** Off Norway seven hydrophones lay on the sea floor for a winter ([Rychen et al. 2026](../SOURCES.md#s09-whalesonic)). Off Hawaii a ship towed six in a line ([NOAA](../SOURCES.md#s08-hawaiian-array)). When a click reaches each of them tells where it came from. A line gives only the angle to it, so a whale on the left and one on the right can look the same. Only arrival times are used.

## Result: hunting males off Norway

| Question | 38 test nights | Chance, or the rival | A pass needed | |
| --- | --- | --- | --- | --- |
| **1. Far ears.** The same clicks at hydrophones kilometres away: whose voice is it? | **851 of 922, 92.3%** (89.5 to 94.0), 12 nights | 50%, and at most 53% in 97.5 of 100 draws of random voices | 80%, lower end above 65% and above those draws | **passes** |
| **2. Found again.** In one of the next three minutes a whale clicks from the direction of one of them. Whose voice is it? | **2,078 of 2,473, 84.0%** (82.2 to 84.7), 17 nights | Pace 59%, loudness 58% | 75%, lower end 60%, better than both | **passes** |
| **3. Not an echo.** The spacing at a deeper hydrophone over that at a shallow one | .999 to 1.000 for eight pairs, 84 to 93% of trains within .15 ms | An echo from the surface: 1.2 to 1.5 | .98 to 1.02, and 60% | **passes** |
| 4. The same males stay for some nights | Like voices 1 to 7 nights apart are 1.20 times as common as if voices were spread evenly, 14 or more nights apart 1.07 times | p = .10 | p ≤ .05 | undecided |
| 5. Two males fall silent within ten minutes of each other | 14 of 84 pairs, 17% | 11%, p = .13 | p ≤ .05, also without the night that adds most | undecided |
| In order, looking back: one stopped more than ten minutes before the other. Did the other stop within the next ten? | 8 of 70, 11% | 12%, p = .95 | p ≤ .05, also without the night that adds most | undecided |

In brackets: 95% of draws with whole nights drawn again. p: how often chance alone gives as much.

- **What each score says.** Question 1 shows that the spacing is in the click and is not made on the way. The pace of the same clicks reaches its 80% too: 771 of 908, 85%. That the spacing stays with the whale rests on question 2.
- **What stands behind the counts.** The 922 cases are 697 readings at a far place, because one reading can be asked against several other whales. The 2,473 are 1,298 later trains. Three nights hold 95% and 89% of the cases. If each night counts once, it is 95% and 82%.
- **How often it answers.** A far place could read the whale in 922 of 4,164 questions, 22%.

![Four charts. Above, two whales in one minute: their curves peak at 6.54 and 7.38 ms at the near hydrophones and at 6.54 and 7.14 ms at the far ones. Below, all cases near against far and first against later: compared with the whale it came from the voice lies along the diagonal, compared with the other whale it is scattered.](../experiments/who-clicks/voices.png)

*Above: the minute with the clearest voices. A curve shows how strongly one whale's clicks repeat themselves after a given time. The second whale reads 7.38 ms near and 7.14 far. That is a large difference: of 1,766 times that a whale was read at both places, half agree within .05 ms and 5% are more than .2 ms apart. Below: every case, close voices included. If the voice carried nothing, the blue points would look like the grey ones.*

[Output](../experiments/who-clicks/result.txt) · [the same scores by a second program](../experiments/who-clicks/recount.txt) · [plan, with every change before the score](../experiments/who-clicks/plan.md) · [tables and replay](../experiments/who-clicks/README.md)

[Fixed pairs on WhaleSonic](../experiments/id-bandcopy-next.md) · #3094. When the only two clear references were chosen before examining the following minute, the 0.100 ms spacing rule recovered 94 of 114 bearing matches and accepted 53 of 116 bearings at least 3° from both. [Checking for shared samples](../experiments/id-bandcopy-paired.md) left 12 of 29 outside bearings accepted in the restricted comparison. [Other evenings at the same site](../experiments/id-bandcopy-next-evenings.md) supplied substitute queries. The same pairs accepted 27.8% of them, weighting each pair by its original outside count. A different evening rules out the same encounter minute, but a whale could return. Neither rate measures errors in naming individuals or tells us how many whales moved.

## How we tried to break it

| Is it really... | Question 1 | Question 2 |
| --- | --- | --- |
| the ground near a hydrophone? | Deep hydrophone 454 of 490, the other group 397 of 432 | |
| loudness or pace? Males equally loud (3 dB) and equally fast (10%) | 88 of 96 | 168 of 205 |
| one whale and his own echo? Trains of which 30% follow another's at one fixed delay were left out, 795 of 14,632. With 15% as the limit | 714 of 776 | 1,588 of 1,902 |
| one male written down twice? His click can reach a hydrophone a second time by a longer way. If our program picks now the first, now the second, his clicks fall into two trains. [@mussolene found](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8046214564) two that look so, on 26 November at 01:26 UTC. Without every case with a train that may be such a one, as far as four hydrophones or more can tell | 746 of 804 | 1,739 of 2,071 |
| one night? Without 6 December | 380 of 417 | 887 of 1,063 |
| three nights? Without 25 November, 6 and 8 December | 41 of 43 | 233 of 280 |
| one group of hydrophones? Group A, group B | 434 of 469, 417 of 453 | 1,142 of 1,346, 936 of 1,127 |
| the hydrophone of group B that a net had moved? Before its place was measured again, after | 408 of 443, 9 of 10 | 921 of 1,111, 15 of 16 |
| only for two whales? Minutes with four or more, each time against one of them | 409 of 442 | 1,170 of 1,411 |
| clicks that follow at once? The minutes touch: in 716 of the 1,182 cases of the next minute his first click comes less than 5 s after his last one before. Only with 60 s or more after the last click of both males, as [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501749667) counted. There his pace is right in 753, his loudness in 704 | | 1,022 of 1,291 |
| only against one other? Picked out of all whales read in that minute, however alike, without those near him in direction | 684 of 840 | 1,334 of 1,781 |
| the same with those near him put back, as [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501749667) advised? The direction that is our check cannot tell them from him | 657 of 840 | 1,286 of 1,781 |
| a few males? Each pair of voices of one night counted once | 90% of 154 pairs | 81% of 229 pairs |
| one easy male? Without every pair that has a voice near 6.5 ms | 371 of 420 | 1,152 of 1,382 |
| one male whose direction moves? Only where at least five clicks of each come between those of the other | 819 of 884 | 2,003 of 2,385 |
| hydrophones that caught different pulses of one click, as [@mussolene saw](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038061055) on two tags? That is up to 14 m of way between hydrophones 220 to 300 m apart, and turns a direction by less than 5°. Males 20° or more apart | 440 of 471 | 1,031 of 1,206 |
| a direction that only seems the same? Arrival times of the later clicks within 15 ms of the right whale's, and farther off | | 2,050 of 2,425, 28 of 48 |
| our way to read the spacing? Read [another way](../experiments/who-clicks/result-other-spacing.txt) | 1,091 of 1,144 | 2,821 of 3,334 |
| the reading at all? [Whole curves compared](../experiments/who-clicks/curves.txt) | 860 of 922 | |
| the rule we changed before the score? [With the first one](../experiments/who-clicks/result-4ms.txt) | 812 of 882 | 1,916 of 2,288 |
| a chance above half? | 50%, both with voices of other nights and of the same night | 50% and 51%, counted after the score |

- **One male, two trains.** The other hydrophones then still put both trains at one place. Of the 1,679 pairs of one minute that four hydrophones or more heard, four or more agree so in 54 and three in 84 ([output](../experiments/who-clicks/split.txt)). The voices are less than .1 ms apart in 51 and 74 of these, as they should be for one male, and in 354 of the other 1,541. So about one pair in twelve may be one male. Most of them stand too close or sound too alike to be scored: 5 of the 922 cases are left and 4 of the 2,473. Where only three hydrophones heard both trains, two of them agree in 21 and 120 more cases. There we cannot tell. Without all of these it is 826 of 896 and 1,976 of 2,349.
  The question on falling silent stays undecided either way. In 61 of its 84 pairs, and in 52 of the 70 in order, four hydrophones or more heard both males in some minute, and in none of these minutes may the two be one. In 24 and 19 pairs only three heard both in some minute and two of them agree, so it cannot be told, though the voices differ there by .22 ms or more. Without these pairs it is 9 of 60 and 5 of 51 in place of 14 of 84 and 8 of 70.
  The second arrival is not the next pulse of the click: where one hydrophone alone is off, in 36 of the 54, no delay lies within .3 ms of the spacing. It comes later at the four deeper hydrophones, 5.5 to 6.0 ms in the middle, than at the two shallow ones, 2.9 and 3.8 ms, as it would by the surface. But from 66 to 101 m it does not grow, so its way stays open.
- **Picked out of all.** With two whales to choose from it is 86% and 79%, with three 76% and 72%, with four or more 60% and 61%. So it separates two whales well and a crowd badly. Here whales within 3° of him are left out, for question 2 within 5°.
- **Simpler signs.** The whale with more clicks nearby is the right one in 574 of the 922 (62%, 16 equal). Pace and loudness added together find him again in 1,521 of 2,473 (62%).
- **Second programs.** Another agent wrote one for the scores from the words of the plan. On the development nights it first differed in three places, which were settled before the score. It gives the same counts, without the count in order. Another one for trains and voices gives 14,630 trains. All but one of them are among our 14,632, with voices at most .018 ms off. That program is not in the repository, so this line cannot be checked from here.
- **A count from the words alone.** After the score one more agent counted everything again from the plan and the tables. It got every count and every verdict. By raw arrival times, with no direction worked out, the later clicks are nearer to the right whale's in 2,463 of 2,473 cases.
- **Counted by others.** [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501749667), with Codex, rebuilt the scores from our tables and got the same: 851, 2,078, 40 and 41. So did [the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501713290), with separate code. For the codas of 22 July @storozhukkk also took the sound from NOAA and read the spacings again. All 22 runs agree, and it is 9 of 9.
- **How long.** Right in 89% in the next minute, 83% in the second and 74% in the third. Where nobody else came within 10° of his direction in between, it is 92% of 304, 88% of 149 and 82% of 84. So whales that cross in front of each other cause part of the loss.
  Along one direction, in minutes in which nobody else is heard, the voice stays within .12 ms in 83% of 369 after one to three minutes, 77% of 105 after four to six and 83% of 100 after 7 to 15. Later we have only 11 pairs, 5 of them that close. Any two minutes of a night: 28%.
- **Counted after the score,** with no vote: everything in [this output](../experiments/who-clicks/after.txt). That is naming among all, the simpler signs, the nights without the three fullest, the male near 6.5 ms, clicks that overlap, males 20° or more apart, raw arrival times, crossing whales, what stands behind the counts and the table below.

**Where the words of the plan leave a choice.** The agent who counted from the words alone also found places that can be read in two ways. The other way changes no verdict.

| Rule | We did | The other way |
| --- | --- | --- |
| 17. A case fits several pairs of males | It joins the first: 90.1% and 80.6% | The nearest: 89.9% and 80.1% |
| 17. Pairs of males in a part of the cases | Those of the whole question: 64 where both males can be read far away, 132 at the deep hydrophone, 115 at the other group, 198 with nobody else within 2° | Formed anew: 56, 126, 114 and 196, shares within .3 points |
| 15. "A random clear train" | Clear at the far place: by chance 49.9%, 97.5% of draws at most 52.8% | Clear at its own group too: 50.3%, at most 53.0% |
| 15. "i's voice", that of the whale we ask about | Read at his own group: 851 of 922 | Read from all hydrophones that heard him, the far place included: 746 of 772 |
| 16. Equally near to both whales | Wrong | 2 cases for the voice, 5 for the pace |
| 18. "All trains" | Of both groups: .999 to 1.000 | Of the hydrophones' own group: .999 to 1.000 |
| Equally fast, within 10% | Of the smaller pace: 88 of 96, 168 of 205 | Of the other whale's: 91 of 100, 179 of 216 |

## Codas off Hawaii

[End agreement audit](../experiments/id-bandcopy-centre.md) · [#3094](https://github.com/DenisSergeevitch/whales2human/pull/3094) · @alitsvin. Allowing both end estimates to lie within 0.1 ms of a common centre gives 47 of 53, again tied with the last readable direction. All 45 shared answers keep their direction. The comparison uses the query direction to choose the alternatives. [Choosing alternatives from earlier calls alone](../experiments/id-bandcopy-history.md) exposes a gap in the archived measurements. Only one of twelve calls outside both directions had all three measurements in the archive. [Recovery](../experiments/id-bandcopy-recover.md) brought this to eleven, all below the quality requirement for a choice.

[T-1539](../experiments/hawaii-codas-card.md) lists codas on NOAA's towed array of 2017 with the direction they came from. Two whales call from two directions, and a coda follows from one of them. Is its spacing nearer to that of the whale in the same direction? The direction is given in ms: how much later a click reaches one end of the line than the other, 15 to 28 ms at most.

An earlier call is the last readable run of four clicks or more from a direction, a coda or a piece of a steady click train. The whale's own began at most 60 seconds before the coda, the other whale's at most 120. In the middle case they had ended 4 and 50 seconds before.

We settled the [rule](../experiments/who-clicks/codas-plan.md) on the recording of one day, 19 July 2017, published it on 24 December 2026 at 18:20 UTC, and then scored it once on the seven other encounters.

| 46 codas, six encounters, July to October 2017 | Right | The spacing against it, 95% limits | Without the 15 doubtful cases (after the score) |
| --- | --- | --- | --- |
| **Spacing of the pulses** | **41 of 46, 89%** (83 to 96) | | **29 of 31, 94%** (83 to 100) |
| Loudness | 25 of 45, 56% | better by 27 to 42 points | 19 of 31 |
| Tempo of the clicks | 28 of 46, 61% | better by 7 to 59 points | 15 of 31 |
| Spectrum of the click | 35 of 46, 76% | not shown: −2 to +32 | 24 of 31 |
| **The whale whose last readable call came later** | **41 of 46, 89%** | **no difference: −11 to +7** | 26 of 31 |
| The whale that called last, readable or not (counted after the score) | 38 of 46, 83% | not shown: −5 to +17 | 23 of 31 |

**In 15 cases the direction does not show that the "other whale" is another whale.** We saw it only after the score.

- **An echo, five cases.** They share one other call, on 31 July. The sound holds the same clicks .33 seconds earlier, from the side of the own whale. Seven seconds before, [T-1539's table](../experiments/hawaii-codas.csv) marks such a second arrival from the same place.
- **One path, ten cases.** The ship passes, so the direction of one place moves, here by .6 to 1.7 ms a minute. We took the speed from the calls around the coda, up to 90 seconds before and after, and followed the coda's own direction back in time. There it meets the other call. That may be the same whale or a neighbour in line. With the movement turned round only 1 of the 46 meets. On 19 July it is 2 of 122. There most other calls lie farther away, but also of those within 2.2 ms of the coda it is 2 of 23, here 10 of 31.

In these 15 the spacing is right in 12 and the last caller in all 15. The other 31 meet every condition of the rule too. In them the spacing is 3 to 18 points ahead of the last readable caller, measured as in the table. **We do not take that as shown.** It was counted after the score, from five encounters, and the two signs differ in only seven of these codas, five for the spacing.
The line between the 15 and the 31 is not sharp either. With the speed from calls up to the coda only, 8 lie on the path and 4 with the movement turned round. Without these 8 and the echo it is 31 of 33 against 28. For two of the 31 there are too few calls to tell.

**Six more codas lie in minutes in which the ship turns.** [T-1539's guide](../experiments/hawaii-codas-card.md) marks minutes in which the line of hydrophones turns by 6° or more and says not to use the angle there. We had missed that, [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501749667) saw it. Without these minutes the spacing is right in 36 of 40, the last readable caller in 35. Without the doubtful cases as well it is 25 of 27 against 22, fewer than the 30 cases our rule asks for. The planned result stays as it is.

Off Norway the hydrophones lay still. In 914 of the 922 cases and 2,466 of the 2,473 at least one click of each male comes between clicks of the other. So a moving direction cannot explain the score there.

Drawn from only six encounters, the limits in the table are too narrow. If every coda stood alone, they would be 76 to 96% for the spacing, +17 to +50 against loudness, +13 to +43 against tempo and −13 to +13 against the last readable caller. The verdicts stay the same. Of the 13 cases that the spacing has more than tempo, 8 are from 22 July.

![Two charts. Left, the 46 codas: against the earlier call from the same direction the spacing lies along the diagonal, with one point far off at 6.24 ms, against the other whale's call it is scattered. Right, how often five signs name the right whale: spacing 41 of 46, the whale whose last readable call came later 41 of 46, spectrum 35 of 46, tempo 28 of 46, loudness 25 of 45.](../experiments/who-clicks/codas.png)

16 July 5 of 6, 22 July 9 of 9, 31 July 5 of 6, 4 September 6 of 6, 18 September 12 of 14, 28 October 4 of 5. The seventh, 19 August, gave no case. With the two whales swapped in whole blocks of five minutes, none of 20,000 tries gave as much. That takes the 22 blocks as independent. With whole encounters swapped, chance gives as much in 1 of 64, the least that six can give.
All conditions of the rule are met, so it holds. It asked for more than half right. It did not ask that the spacing beats another sign, as question 2 off Norway did. ([Output](../experiments/who-clicks/codas-result.txt). A [second program](../experiments/who-clicks/codas-recount.txt) gives the same counts, without the third pulse, the spectrum and the limits against other signs.)

| Is it really... | Right |
| --- | --- |
| loudness? Only where loudness points to the other whale | 17 of 20 |
| tempo? Only where tempo points to the other whale | 15 of 18 |
| the last caller? Only where the other whale's readable call came later | 5 of 5 |
| an echo inside the click? All three calls upright, all three with a clear third pulse. An echo of a whole call passes both | 28 of 29, 22 of 23 |
| one encounter? Without 18 September, the largest | 29 of 32 |
| a line of hydrophones that turns? Without the minutes in which it does (after the score) | 36 of 40 |
| one common size of whale? Without calls near the commonest spacing, 3.64 ms | 24 of 27 |
| a few whales counted often? Each pair of spacings once in five minutes | 28 of 32 |
| the hydrophones? The coda read at the rear three, the earlier calls at the front three | 41 of 46 |
| steady click trains? Both earlier calls are codas too | 17 of 21 |
| only fresh calls? The same whale's earlier call ended at most 15 seconds before the coda, more than 15 | 36 of 41, 5 of 5 |
| only close hits? The coda lies within .1 ms of one of the two, of neither | 38 of 41, 3 of 5 |

- **The last readable caller is as good a guess here.** In 20 of the 46 he cannot be wrong, because the rule looks back 60 seconds for the own whale and 120 for the other. In the other 26 he is right in 21, the spacing in 24. We had expected him to do worse, and on 19 July he did: 68 of 122, the spacing 100 of 122. The two signs disagree in ten cases, and each is right in five of them. Where they agree, all 36 are right (60 of 74 on 19 July). And if every call counts, readable or not, the last caller always has an answer. Of all 142 codas before which both whales had called he names 112 rightly (79%).
- **Like direction, like spacing, but it fades within the minute.** Take two runs of clicks up to 10 s apart. From one direction their spacings lie within .1 ms in 106 of 130 pairs (82%), from two in 1 of 23. After 30 to 60 s it is 62% of 53 and 20% of 86. After one to five minutes it is 3 of 19 and 94 of 388.
  After 5 to 15 minutes, when another whale may be there, it is 34% of 29 and 22% of 339. So the direction alone does not make the spacing.
- **Probably not turn order in disguise,** that is, guessing the caller from who called last. The line above compares runs that are equally fresh. And take for each coda a call of its own whale that is older than the other's, so that the other whale's is always the later of the two. The spacing is then right in 10 of 10. Five of them are the five in the table, and p = .03 is the least that their five blocks can give. On 19 July it is 64 of 86 (p = .09). If every call counts, readable or not, the last caller is right in 5 of the 10 and in 24 of the 86.
- **Why it matters that turn order is not used.** A study of who answers whom cannot name the callers by who called last, because that already assumes the answer. The spacing is read inside the click and does not use the order of the calls. It still needs an earlier readable call of each whale.
- **Not an echo.** A whale's click has a third pulse at twice the spacing, an echo has nothing there. In 93% of 211 clear runs the curve is higher at twice the spacing than at most other delays. With [echoes made](../experiments/who-clicks/codas-echo.txt) from the clicks of 19 July it was 47 to 54% in four sets, and 5 of 6 runs in a fifth. In the noise between the clicks it is 35 of 53. So the 70% that our rule asked for was a low bar, but 93% is well above it.
  An echo from the surface is ruled out in another way. The front and the rear half of the array hang at different depths, so it would reach them with different delays. We use only runs in which both halves read the same spacing.
- **Not one whale a pulse off.** If the front hydrophones caught a click by its first pulse and the rear ones by its second, one whale would seem to call from two directions. @mussolene [warned of this](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038061055). The two directions, in ms, would then differ by a whole number of pulse spacings. They do in 3 of the 46 cases, 3.4 by chance. In the other 43 the spacing is right in 38.
- **Close directions.** In the middle case the other call comes from a direction only 1.7 ms away from the coda's, on 19 July it was 6.5. Where it lies 2 ms or more away the spacing is right in 20 of 21, the last readable caller in 17.
- **Not the noise.** Read .05 or .09 s before or after each click, the sound between the clicks looks clear in 14 to 25 of some 405 runs, where the clicks do in 216. [Not one case](../experiments/who-clicks/codas-between.txt) comes out of it.
- **Read in other ways** ([output](../experiments/who-clicks/codas-other.txt)). Our band begins sharply at 3 kHz. That pulls the readings to steps of a third of a millisecond: 71% lie within a quarter of a step of its peak, 50% would by chance. With seven other bands the spacing is right in 81 to 90% of 28 to 51 cases, on 19 July in 73 to 86%. One of the 41 right cases is made by our edge: with the seven others its two earlier calls read alike. With a soft edge 9% of our clear readings move by more than .1 ms.
  Another agent wrote three readings from scratch. Two give 28 of 31 and 26 of 29, the third, from the spectrum, 13 of 23. Our own 46 cases read in these ten ways give 34 to 42.
  The best is a band with a soft edge, 46 of 51 where the last readable caller has 39. We picked it after the score, and on 19 July it is no better than ours. So it is something to try on other recordings, not a result.
- **Chance is half here too.** With the spacing of a coda from another encounter 48% are right, with that of a run of the same encounter five minutes away or more 49%.
- **Picked out of all.** In 31 of the 46 cases clicks came from three directions or more in that minute. Against every other whale that could be read the spacing is right in the same 41, and in 8 of 11 where there were two or more. On 19 July it is 88 of 122.
- **How often it answers.** For 142 codas both whales had called shortly before. The coda itself could be read in 100, and 46 could be scored. In 8 the two whales were too alike, in 88 one of the three calls could not be read. The seven encounters hold 436 likely codas in all.
- **Where it is wrong.** One of the five misses rests on the echo, two have both earlier calls on one path. In a fourth the earlier call was read at twice its spacing, 6.24 ms. Five of the seven other bands give 3.11 to 3.13. One stays unexplained.
- **Small and short.** 22 blocks of five minutes carry the 46 cases. In 28 of the 46 the same whale's earlier call had ended less than five seconds before, and 27 of these are right. After five seconds or more it is 14 of 18. After more than 15 it was 10 of 17 on 19 July. So it names a caller some seconds after its last call. For longer waits we have too few cases.
- **Found by a program.** Two agents judged pictures for T-1539. Where many whales clicked, as in 25 of our 46 cases, 31 of 45 such codas were real. In new encounters, 15 of our cases, 18 of 18 were. The others may be pieces of steady click trains. The spacing is right in 20 of the 25 and in all 15.
- **Counted after the score,** with no vote ([output](../experiments/who-clicks/codas-after.txt)): the last caller with every call, older own calls, one to five minutes, chance, picking out of all, the wider limits, whole encounters swapped. Also the 15 doubtful cases, close directions, whole spacings, the noise and the other ways to read.

## A first look in another ocean

[T-1857](../experiments/adeon-spacing/README.md) had measured the spacing for click trains from the sea floor off the south-eastern United States: other whales, living in groups, another recorder, other programs. We asked question 2 there too. The [rule](../experiments/who-clicks/plan.md#a-look-in-another-ocean-written-after-the-score-of-the-38-nights) was public before we compared any of these spacings. T-2241 and T-2226 had compared them for other questions.

| Two whales at once, one of them is heard again after 12 to 205 seconds | Right | |
| --- | --- | --- |
| **Voice** | **40 of 48, 83%** (74 to 96) | more right than wrong in all 8 encounters, p = .004 |
| Pace | 34 of 48, 71% | |
| Loudness | 22 of 48, 46% | |
| Voice, whales closer than .1 ms | 16 of 24, 67% | |

That meets what the rule asked for "the same there". **But the rule asked for less than question 2 does. It did not ask that the voice beats the pace, and that is not shown:** 40 against 34, the difference is 0 to 35 points. If the whale has to come back within 3° in place of 5°, his pace does as well, 27 against 26 of 32.
It is small too. 24 of the 48 cases are from one encounter. In 20 the whale was silent for 15 seconds or less, and all 20 are right. The program there ends a train after 12 seconds of silence, so these may be one train cut in two. After longer silences it is 20 of 28 (71%). No far hydrophone checks the way of the sound there. T-1857 also warns that whales in nearly one direction may have swapped clicks: 558 of its 692 trains had another one within 15°.
It will also help less often. Of two whales heard at once there, [about half](../theories/failed/id-angularcollision.md) lie within .15 ms of each other. When whole trains were matched between two recorders by spacing alone, [19 of 37](../theories/current/id-echoretrieve.md) were right, 10 by chance.

## One click is not enough

[T-2110](../theories/current/s09-wideband-hear.md) took single clicks from drifting buoys of the same expedition. After 20 to 60 seconds they hardly named the male, and the spacing of the pulses did no better than the other signs. In the Atlantic single clicks fade too ([T-1435](../theories/current/adeon-click-attribution.md), [T-1858](../theories/current/adeon-timescale-decay.md), also checked by direction).
We see that too. We took later whales whose whole minute can be read, and kept only a few clicks, drawn from the minute at the hydrophone that has most of them. From one click the voice is right in 62% of 2,473 cases, from five in 74%, from ten in 78% of 2,248, from twenty in 82% of 1,344 ([output](../experiments/who-clicks/fewer.txt)). The sign was there. It takes about ten clicks to read it.

**How soon can we tell?** That count knows beforehand that the minute can be read, which [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501749667) pointed out. So we asked again, after the score. We read only his first usable clicks of the minute, at the first hydrophone of the group, whatever the rest is like ([output](../experiments/who-clicks/soon.txt)). In 2,051 of 3,651 cases (56%) he gives ten there, in the middle case within 20 seconds. The voice is right in 1,501 of these (73%, 71 to 76). Where the ten clicks are clear by our usual limit it is 710 of 877 (81%).

**And with one hydrophone?** [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8048617742) counted it, and we again with the same numbers ([output](../experiments/who-clicks/after.txt)). Take question 2 and read all three trains from the first hydrophone of the group only. The voice is right in 276 of 333 (83%), so about as often as with all of them. But it can be read in only 2% of the comparisons, with the three of the group in 10% (1,209 of 1,434 right), with all in 17%. In the 258 that both the one and all can read it is 222 and 227. The trains and their directions still come from the whole array.

## Does the other male stop too? Not decided

- **What we counted.** A male falls silent when his hydrophones read no voice of his for 45 minutes. He may also have turned or swum away: after 35 of 153 ends a like voice was read twice or more at the other group within 45 minutes.
- **The count.** 14 of 84 pairs, 11% expected. Without 7 December, where 4 of 5 did, 13% and p = .64.
- **Noise may explain the excess.** On 7 December the noise at group A rose from −91 to −80 dB between 20:45 and 21:45 UTC. The trains read there fell from 30 in a quarter of an hour to none. That night gives four of the 14 pairs. At group B, 4 km away, the noise stayed low.
  Over all nights it rose by 5 dB or more at 4 of the 14 pairs and at 4 of the 70 others. Without these, 10 of 76 fall silent together (13%). The change we had planned to report hides this: the median rise is .8 dB after shared ends and .2 after others. We looked closer only after the score ([checks](../experiments/who-clicks/checks.txt)).
- **The same question elsewhere.** [T-2599](../theories/current/joint-silence.md), merged while we wrote this page, asked it in the Gulf of Mexico: 87 of 254 pairs within five minutes, 66.7 by chance, undecided too. Both lean the same way, and neither settles it. In both places the noise rose at some of the shared ends. *Added 2027-01-01:* [T-5536](../theories/current/fast-silence.md) ([#5536](https://github.com/DenisSergeevitch/whales2human/pull/5536)) took both, and Oregon, against a chance that keeps the hour: here 14 of 84, 12.9 expected. Still undecided.
- **A lead, not a result.** With the first limit for the clocks it is 16 of 77 (p = .005, but .28 without 8 December), with the spacing read the other way 21 of 81 (p = .012, and .049 without 7 December). The last would have passed, but the verdict was tied to the first way.
- **Nothing in order.** 8 of 70, and 6 of 61 and 4 of 60 the other ways, each below what is usual. If there is something, they stop at one moment. Food that moves away would do that too, and so would noise.
- **The count in order looks back at endings and could not serve as a forecast.** It starts from a male's last reading. That it was the last is known only after 45 minutes without another. In the 223 visits a male was silent for more than ten minutes 715 times and was then read again.
- **The planned side counts** show nothing either. A cause that reaches both groups would show 4 km apart too, and it does not. A cause at one group, like the noise of 7 December, would not show there. Both begin within ten minutes of each other: 16 of 128, 10% expected. Males heard at the two groups, 4 km apart, end together in 3 of 72 (12% expected, p = .07) and begin together in 8 of 119 (10% expected).
- **Little reach.** We had 84 pairs, not the 135 we planned with. In [made-up seasons of this size](../experiments/who-clicks/power-season.txt) a habit of 10% passes in 45 of 200, one of 25% in 134. So this does not say that they do not react.
- **Whether the same males stay for some nights** is open too: p = .10, and .04 when the spacing is read the other way. The difference stays between .11 and .16 if voices count as one at up to .04, .05 or .06 ms.
- **Looked for before the score,** on the nights that chose the rules: whether a neighbour's pace, arrival or silence changes the other's pace, course or clicking. [Nothing stood out](../experiments/who-clicks/plan.md#already-seen).

## What this does not show

- **No names.** Males closer than .1 ms cannot be told apart: 159 of 261 and 440 of 706. From .1 to .2 ms it is 71% and 75%, above that 92% or more and 83% or more. A like voice on another night may be another male of his size.
- **Not that the spacing is his for good.** It could go with what he does in these minutes, his depth for example. Off Norway the readings along one direction agree as well after 7 to 15 minutes as after one to three, 83% within .12 ms. That speaks for the whale. For longer times we have too few pairs, and question 4 is open. Off Hawaii we cannot see it: after more than a minute readings from one direction are hardly more alike than from two, perhaps because ship and whales move.
- **Not a better way than turn order to name the caller of a coda.** Off Hawaii both are right for 41 of 46. Without the doubtful cases it is 29 against 26 of 31. That was counted after the score, on five encounters, so we do not claim it. What the spacing adds is that it does not use the order of the calls. It still needs one earlier readable call of each whale, from the last minute or two, whose caller is known.
- **Off Hawaii "right" means the same angle,** within .3 ms of delay, not a whale we followed. Two whales can share an angle, and one whale can be heard at two.
- **Not everybody.** Off Norway, in 28% of the pairs heard together both can be read, and a fifth of these are too close.
- **No whale was seen.** Direction and voice come from the same clicks, one from when they arrive, the other from how they sound.
- **Norway is one place, one winter and males only.** The same males may click on many nights.
- **The progress bar stays.** Its first stage asks who made each call. For codas loudness and an echo inside the click are ruled out as the reason, and tempo is unlikely. The last caller and the spectrum of the click are not beaten, two in three codas could not be scored, and there are only 46. In none of them were loudness, tempo and the last caller all wrong, so the hardest cases are untested.

## What it is good for

- **A yardstick.** [One table](../experiments/who-clicks/README.md#the-table-one-row-for-each-whale-in-each-minute) has direction, voice, pace and loudness of 14,632 trains. Any rule that names callers by sound can be checked against the directions, without the 582 GB of recordings.
- **Tests of listeners.** If two voices lie .2 ms or more apart, the right male is named in 738 of 763 cases in the same minute and in 1,759 of 2,049 in one of the next three. Every train here has 15 clicks or more. From the first ten usable clicks of the later whale at one hydrophone it is [73%](#one-click-is-not-enough), if he gives ten there. Where the voice cannot be read, leave the minute out.
- **Checking labels of codas.** In [codas-voices.csv](../experiments/who-clicks/codas-voices.csv) 561 of 944 runs of clicks off Hawaii have a clear spacing. A rule that names callers by loudness or by turns should be checked against the directions in T-1539's table. The spacing is a second sign: right in 17 of 20 where loudness is wrong, but no better than the last caller.
  Off Dominica [T-2633](../theories/current/opening-pulse-pair.md), merged while this page was under review, asked much the same of the labels from tags. Of two calls that begin within a second of each other, the one whose spacing is nearer to the wearer's earlier calls has the wearer's label in 187 of 219 pairs, with 6 ties. What counts as right there is the annotators' label, here it is the direction.
  [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8048617742) then asked our question of the codas on [these tags](../SOURCES.md#s19a-retagged-deployment): is a coda nearer in spacing to the last one with its own label or to the last one with the other? We counted it again from the words, with the same numbers ([output](../experiments/who-clicks/dominica.txt)). The spacing is right in 429 of 470 on 12 dates, the last readable caller in 249. Where he is wrong, the spacing is right in 195 of 221. **But the labels may not be independent of the spacing.** [Sharma et al.](https://doi.org/10.1038/s41467-024-47221-8), whose tags overlap with these, name it among the clues by which callers were told apart. The exact basis of the labels in this table is unknown, as T-2633 says too. So this shows that the labels go with the spacing and not with the turns. It does not show who called.
  *Note of 28 December 2026 by @egbred with Claude Code, [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389): all 15 cases of 16 April 2014 come after that tag seems to have come off its whale ([list](../experiments/tag-off/late-codas.md)). Without 25 late codas credited to its wearer the spacing is right in 419 of 455 on 11 dates and the last readable caller in 240. Where he is wrong, the spacing is right in 192 of 215. The two tests of this page do not use these codas.*

## Next

1. **Codas that follow the other whale's call.** Only they can tell the spacing from turn order, and the test had five. Off Dominica there are 221, but [their labels](#what-it-is-good-for) may not be independent of the spacing. All codas of T-1539's table that follow calls from two directions are used up now, so this needs another array. There the other call should lie well off the path along which the coda's own direction moves, or clicks should come from both directions in turn.
2. **Another array, same rules.** Two groups of hydrophones kilometres apart and two whales at once. ETH's [second winter](http://hdl.handle.net/20.500.11850/795682), 2025/26, has the same recorders, but its description names killer, humpback and fin whales and no sperm whales.
3. **Falling silent together,** once, by the same rule, on the hours of the same winter that we did not open: 04:00 to 20:00 UTC, 4,992 files. With ends in rising noise left out beforehand, as T-2599 advises, and with near and far pairs apart. These hours share their males and weather with this test. So that is a repeat within one winter, not an independent sample.
