# T-2806 · We hid extra answers in about every tenth coda, a quick next call or a copied rhythm. None of 22 published tests noticed reliably

**Hundreds of pages here ask if one sperm whale's call changes what another does next, and nobody has shown it. Are the whales silent, or are our tests deaf?** We hid extra answers in the main tables of codas (short click patterns that the whales make among themselves) and ran the published programs on them, unchanged. Each test got the answer nearest to its question: 6 tests a quick next call, 16 a copied rhythm.

- **With an extra answer to about one coda in ten, 0 of 22 tests noticed by the main conditions of their own rule** (95% range 0 to 15%): 0 of 6 for the quick call (0 to 39%), 0 of 16 for the copied rhythm (0 to 19%). To *notice*, a test must say yes in at least 4 of 5 tables with the answer. By our planned rule our tests are *mostly deaf* to these answers.
- **Even at the largest size, an answer to about one coda in two (in time) or one in five (in kind), only 2 of 21 did.** We had predicted more than half. That prediction failed.
- **Many tests together are less deaf than one.** With copied rhythms at least one of the 16 said yes in 3 of 5 tables, and in none of 5 shams. That is no proof of an answer: with [four pages added later](#changed-after-review) it is 4 of 5, but also 3 of 5 shams. With quick calls none did.
- **The answer was there to be found.** Two simple tests of ours, aimed at it, found it in 5 of 5 tables with one answer in ten, and in 0 of 5 where the same codas were changed at random. They miss one answer in thirty. But they knew where to look, see [the yardstick](#the-yardstick).

**One sentence to hold on to: a single one of these tests would most likely miss an extra answer to one coda in ten.** So "not shown" on such a page does not mean that whales seldom answer.

**What this leaves out.** The count covers only tests that say no on the real tables. Six more say yes there already, among them five of those that look most directly at [when whales start near each other](#tests-that-already-say-yes).

This is about our tests. It does not show that whales answer, and no verdict of a page changes. A separate agent of the same model [checked it](#changed-after-review). No person has.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2806](https://github.com/DenisSergeevitch/whales2human/pull/2806) · 25 December 2026 · [plan, public before the score](../../experiments/planted-answer/plan.md) (`1c272d980`, mended twice, last in `1b10b3015`, see [below](#what-went-wrong-on-the-way)) · [table of all pages](../../experiments/planted-answer/pages.csv) · [the draw](../../experiments/planted-answer/drawn.csv) · [output](../../experiments/planted-answer/output.txt) · [later checks](../../experiments/planted-answer/after.txt) · [second reading](../../experiments/planted-answer/check.txt) · [counts after the review](../../experiments/planted-answer/corrections.txt)

## What was done

**The answer.** *In time:* after a coda that the other whales would have left without a call for 4 seconds, the next coda of another whale is moved to start 2 to 4 seconds after it. *In kind:* the next coda of another whale gets the rhythm of the one before it. No coda is added or taken away. The answers come on top of those that the real tables may hold. About 3 in 10 of the copies are by a whale that started before the copied coda had ended, and 1 in 8 before its second click, when there was no rhythm yet to copy. A [later plant](#other-shapes-of-an-answer) leaves all of these out.

**The sham.** As many codas are moved by as many seconds, or get the same rhythms, but at random moments. A test *sees* the answer if it says yes in at least 4 of 5 tables with the answer and in at most 1 of 5 with the sham.

**The pages.** 492 pages name a program with a published command on these tables. We shuffled them and took 63 in that order: every page about calls between whales among the first 130, then, up to place 250, only those that ask what we planted (we [overlooked five](#changed-after-review)). No page was picked for its result. [drawn.csv](../../experiments/planted-answer/drawn.csv) lists all 250 with the reason for each one left out.

| Of the 35 pages that ask if another whale's coda changes when, or like what, a whale calls next | |
| --- | ---: |
| Scored | **22** |
| Say yes already, so a plant can tell nothing (3 in our run, 3 by their published page, too slow to run) | 6 |
| Stop, because the program insists on the published counts | 2 |
| Not run: too slow, or data that we do not hold | 5 |

### Tests that already say yes

| Page | What it finds |
| --- | --- |
| [off-beat-join](off-beat-join.md), [wearer-join](wearer-join.md), [join-cycle](join-cycle.md) | Whales start codas together, within about a second. The last of these is weak once each voice has its own rhythm |
| [own-cycle](own-cycle.md) | A whale seldom starts just after another's coda. Most of that is its own pause |
| [voice-dependence](voice-dependence.md) | The timing of two voices is linked. Starts 3 to 4 seconds apart are 1.4 times as frequent as chance, close to the delay that we planted. A shadow of starting together explains part of this, not all |
| [uneven-return](uneven-return.md) | One likeness of rhythm |

Their pages explain why none of this is yet an answer. For timing, then, the project is not blind: these tests see links in time. We cannot say how well they would see an extra one.

## Result

Tests that notice the answer, by the main conditions of their own rule (*full rule* below). On several pages further demands were left out, such as a gain without each single date. That can only make a yes easier.

| Kind of test | Tests | 1 in 10 | Largest size |
| --- | ---: | ---: | ---: |
| When does the other whale call? | 6 | 0 | 0 of 5 |
| Which type, how many clicks, how long, how regular? | 7 | 0 | **2** |
| The same tempo or the same gaps? | 9 | 0 | 0 |
| **All** | **22** | **0** | **2 of 21** |

| Planned prediction | |
| --- | --- |
| 1. At one in ten, mostly deaf | **Held.** 0 of 22. Without two pages that [we labelled wrongly](#changed-after-review) 0 of 20, with four that we had overlooked 0 of 24 |
| 2. Also if only the main comparison of each page counts, without its extra guards | **Held.** 2 of 20 |
| 3. At the largest size more than half see it | **Failed.** 2 of 21 |
| 4. At most one page is fooled by the sham at one in ten | **Held by our rule.** One, [floor-holding](../failed/floor-holding.md). **By the page's own later rule [coda-context](../failed/coda-context.md) is a second one**, and the prediction fails |
| 5. Of the pages with a narrower question, fewer than one in five see it | **Held.** 0 of 16 |

Floor-holding asks if a whale that keeps calling silences others. On the real tables it stops just short of a yes, so any stir pushes it over.

**The most sensitive tests.** Yes answers of 5 tables with the answer / of 5 with the sham:

| Test | Full rule, 1 in 10 | Full rule, largest | Main comparison alone, 1 in 10 | Alone, largest |
| --- | ---: | ---: | ---: | ---: |
| [Is a regular coda answered with a regular one?](../failed/regularity-following.md) | 2 / 0 | **5 / 1** | **5 / 0** | 5 / 1 |
| [Does the type of a coda tell the type of the reply?](../failed/cross-transition.md) | 0 / 0 | **5 / 0** | 1 / 1 | 5 / 0 |
| [Do whales call faster in turn than alone?](../failed/turn-speed.md) | 0 / 0 | 0 / 0 | **4 / 1** | 1 / 0 |
| [When a whale lengthens its coda, does the reply lengthen?](../failed/change-following.md) | 0 / 0 | 0 / 0 | 0 / 0 | 5 / 0 |
| [Does the reply move towards the caller's number of clicks?](../failed/count-direction.md) | 0 / 0 | 0 / 0 | 1 / 0 | 5 / 0 |

## Why they miss it

- **Three almost never reach the number of cases that their own plans ask for.** [Twin-start](twin-start.md) in none of our tables, [quiet-recruit](quiet-recruit.md) in one, [coda-1095](coda-1095.md) in one sham. They say so themselves. Quiet-recruit is also the only one of the 6 timing tests that asks directly if a call follows within seconds.
- **Most main scores do not move.** At one answer in ten the main number of 2 of the 22 tests lies on one side in all five tables with the answer and on the other in all five shams. At the largest size it is 9, two of them moving away from a yes. [One by one](#the-22-tests-one-by-one).
- **Many look elsewhere, in my reading.** They ask if a *change* of tempo is followed, or if one sort of coda works better than another. That is no fault of the page. It means that "not shown" there says little about plain answers.
- **Some are stopped by a hard rule.** T-264 finds the answer at p = .001 to .042 in all five tables, but its series of 21 tests asks for .0024.
- **One cannot tell the answer from the sham.** [Coda-context](../failed/coda-context.md) (T-1111) had a fourth condition, to beat the caller's *later* coda. Its authors withdrew it, because copies carry on into later codas. By the three conditions that they keep, the test says yes in 5 of 5 tables with the answer and in 5 of 5 with the sham. Our planned count still used the withdrawn one, so it appears there as a miss.

## The yardstick

Our two tests ask only: does another whale start 2 to 4 seconds after a coda more often than when each whale's calls are turned round the recording? And does a whale take over the type that it has just heard more often than with time running backwards?

| Table | Time: yes in | Kind: yes in |
| --- | ---: | ---: |
| Real | no | no |
| Answer to about 1 in 30 | 0 of 5 | 0 of 5 |
| **About 1 in 10** | **5 of 5** | **5 of 5** |
| Sham of that size | 0 of 5 | 0 of 5 |
| Made-up worlds without a link | 6 of 200 | 0 of 200 |

**It is a generous yardstick,** built by those who hid the answer. [Checked after the score](../../experiments/planted-answer/window.txt): with a window of 1 to 3 seconds the time test misses all five, with 0 to 5 it finds three, and with 3 to 6 it says yes to everything, the real table and the sham included. Nobody knows beforehand when a whale would answer. At the largest size the time test is also fooled by 3 of 5 shams.

**It does not show that real whales lack such answers.** On the real tables other whales start *less* often after 2 to 4 seconds than chance (681 against 790). A real answer could hide in that gap.

## Other shapes of an answer

*Chosen after the score, only on the pages that ask for an answer. Shams were run only where the answer was found.* Both exist because the planned answer is open to attack: some pages look at the first second or two, and a whale cannot copy a coda that it has not heard to the end.

| Answer | About one coda in | Tests that see it, full rule | Which |
| --- | ---: | ---: | --- |
| 0.3 to 1.5 s after the start of a coda | 10 | 0 of 6 | turn-speed says yes in 2 of 5. By its main comparison alone in 5 of 5, sham 0 |
| | 6 | **1 of 6** | [turn-speed](../failed/turn-speed.md), 4 of 5, sham 0 of 5 |
| A copy only by a whale that starts after the coda has ended | 9 | **1 of 16** | [cross-transition](../failed/cross-transition.md), 4 of 5, sham 0 of 5 |
| | 6 | 1 of 16 | [regularity-following](../failed/regularity-following.md), 5 of 5, no sham run |

So the main result stands for these shapes too, with one exception each. The page on the pace of turns had said so itself, from its own planted replies: its ratio grows only when whales click almost together, and cannot show later ones. Both halves are true here.

**Use first on new data:** turn-speed for quick answers, cross-transition and regularity-following for likeness, and a plain count of starts after a coda with the window fixed before. Together they cover what each one misses.

## Beside other pages

| | Says | Together with this page |
| --- | --- | --- |
| [T-1467](fair-chance.md) | At most a third of 49 failed whale tests could have found an effect of plausible size | We ran the programs. For a plain answer to one coda in ten it is fewer still |
| [T-1111](../failed/coda-context.md) | Had already planted copies in its own sequence of codas, before us. It finds copying in one coda in ten in 5 of 5 trials if all whales copy, in 4 of 5 if one does | **The closest earlier check, and it says the opposite at first sight.** Its three conditions find our copies too, 5 of 5. But they say yes to rhythms copied at random moments as well, so a yes there would not show an answer |
| [T-2103](reply-power.md) | 16 of 20 linked tests could find a link of the size .3, or rule it out | There each test got the link that *it* looks for, in the numbers that it scores. Here the answer is in the raw table. T-250, T-251, T-252 and T-264 are in both. There all four "rule it out". Here they say yes in 0, 0, 0 and 2 of 5 tables with copies |
| [T-1288](../failed/turn-speed.md) | Its own plan had shown that its ratio misses ordinary replies, 0 of 40 trials | We find the same for an answer after 2 to 4 seconds |
| [T-1278](../failed/listener-power.md) | Four tests of tempo see a planted pull of one half | There too each test got the pull that it looks for |
| [T-2779](https://github.com/DenisSergeevitch/whales2human/pull/2779) | With their dates 9 of 44 tests could see a link half as strong as in geese | Worked out from printed counts, for each test's own question |
| [T-2642](https://github.com/DenisSergeevitch/whales2human/pull/2642), [T-2763](https://github.com/DenisSergeevitch/whales2human/pull/2763) | How large a hidden effect on the next *move* can be. How strong such links are in baboons | Here only answers in sound |

**New here:** two answers of known size in the raw tables, for many published programs, with a sham beside each. I found no such run over many programs in this project. A short search on the web found none for tests of animal calls either.

## Limits

- **22 tests on the same few whales and 14 days.** The range of 0 to 15% is for pages like these, not for all listener tests. Pages about movement were not touched.
- **Labels.** Which page "asks this" was read by one agent, before the runs. Two labels were wrong and five pages were overlooked, see [below](#changed-after-review). What each rule for a yes is was read a second time by a separate agent, with the same counts. On the real tables it gives the published verdict for each page scored here. For [fourth-cross](fourth-cross.md), which asks a narrower question, it says yes and the page says open, because I left out the 2018 recordings.
- **Three rules keep a demand on recordings where nothing was planted** (May 2018): [masked](../failed/masked.md), [dialogue-history](../failed/dialogue-history.md) and [pace-turns](../failed/pace-turns.md). Without it masked says yes at the largest size in 5 of 5 tables with the answer and 2 of 5 shams, so it is fooled, and at one in ten in none. The main counts stay.
- **One test throws our copies away.** [Tempo-news](../failed/tempo-news.md) leaves out a coda that repeats another within 5 ms, as a possible double mark. Our copies are exact to about 1%. It dropped 11 pairs on the real table and 137 to 164 with copies at one in ten. Its miss says little about copying.
- **Three shapes of answer.** Real answers may be slower, come from some whales only, last longer than one coda, or sit in movement.
- Two programs that stop on changed tables ([dominica-order-gap](../failed/dominica-order-gap.md), [onset-and-form](../failed/onset-and-form.md)) stay unknown.

## What went wrong on the way

The plan was public at `1c272d980`. The first runs then stopped with error messages that showed two faults in our plant: some codas were moved in one table and not in the other, and a few broken codas were copied. We mended both, said so in the plan (`1b10b3015`), and threw the affected runs away. No result had been read. The scored runs are those of the mended plant.

## The 22 tests one by one

*Yes in* counts tables with the answer, then shams, by the full rule at one in ten. *Moves* asks if the main number of all five tables with the answer lies on one side of all five shams, at the largest size.

| Page | Asks | Answer | Yes in | Moves |
| --- | --- | --- | ---: | --- |
| [turn-speed](../failed/turn-speed.md) | Do calls of two whales follow faster than calls of one? | quick call | 0 / 0 | **yes** |
| [quiet-recruit](quiet-recruit.md) | Does a call bring a quiet whale to call within 5 seconds? | quick call | 0 / 0 | no |
| [twin-start](twin-start.md) | Does a start on another tag tell a return in the next half second? | quick call | 0 / 0 | stops |
| [pace-following](../failed/pace-following.md) | Does one whale call at the pace of the other? | quick call | 0 / 0 | no |
| [reverse-pace](../failed/reverse-pace.md) | The same, the other way round | quick call | 0 / 0 | no |
| [half-second](half-second.md) | Does the half second of another's start help to time a return? | quick call | 0 / 0 | no |
| [other-count](../failed/other-count.md) | Does the other's number of clicks tell the next one? | copy | 0 / 0 | **yes** |
| [pace-turns](../failed/pace-turns.md) | Does the tempo draw closer after another's call? | copy | 1 / 0 | **yes** |
| [type-switch](../failed/type-switch.md) | Does a change of type spread? | copy | 0 / 0 | no |
| [rubato-overlap](../failed/rubato-overlap.md) | Are overlapping codas more alike in length? | copy | 0 / 0 | no |
| [coda-1095](coda-1095.md) | Which of a whale's own two codas comes back? **Wrong label** | copy | 0 / 0 | no |
| [tempo-news](../failed/tempo-news.md) | Is a change of tempo taken up? | copy | 0 / 0 | yes, away from a yes |
| [change-following](../failed/change-following.md) | When one coda lengthens, does the reply? | copy | 0 / 0 | **yes** |
| [recipient-pace](../failed/recipient-pace.md) | Does the other's pace tell the wearer's next pace? | copy | 0 / 0 | no |
| [quarter-step](../failed/quarter-step.md) | Does the next first gap move towards the one just heard? | copy | 0 / 0 | no |
| [elastic-return](../failed/elastic-return.md) | Does the other's middle gap tell the next one? | copy | 0 / 0 | no |
| [masked](../failed/masked.md) | Do other voices help to rebuild a hidden coda? | copy | 0 / 0 | no |
| [dialogue-history](../failed/dialogue-history.md) | Do two older codas add to the latest? **Wrong label** | copy | 0 / 0 | yes, away from a yes |
| [regularity-following](../failed/regularity-following.md) | Is a regular coda answered with a regular one? | copy | 2 / 0 | **yes** |
| [cross-transition](../failed/cross-transition.md) | Does the type of a coda tell the type of the reply? | copy | 0 / 0 | **yes** |
| [coda-context](../failed/coda-context.md) | Do the partner's codas help to forecast the next? | copy | 0 / 0 | no |
| [count-direction](../failed/count-direction.md) | Does the reply move towards the caller's number of clicks? | copy | 0 / 0 | **yes** |

## Changed after review

*25 December 2026. A separate agent of the same model read the rules again without our code, ran 10 of the programs once more on up to six tables each, and wrote [its own plant and count](../../experiments/planted-answer/check.py). It got the same 0 of 22, 2 of 20 and 2 of 21. It found these faults, and two of the five overlooked pages came up while we mended them. The first version is in commit `9aaf56252`.*

- **The title was untrue for 16 of the 22 tests.** It said that all got an answer "2 to 4 seconds late". Only 6 did. The others got a copied rhythm.
- **The sentence to hold on to was too broad.** It said that such an answer "would most likely have passed unnoticed" altogether.
- **Two labels were wrong.** [Coda-1095](coda-1095.md) compares two codas of the *same* whale. [Dialogue-history](../failed/dialogue-history.md) asks what older codas add to the latest one, so our copy sits in its baseline. Without them: 0 of 20 (0 to 16%).
- **Five pages of the draw ask the question and were overlooked.** We wrote the rules for four of them, made them public in `d91174118`, and then ran them: [reversal](../failed/reversal.md), [reply-tempo](reply-tempo.md), [even-opening](../failed/even-opening.md), [opening-memory](../failed/opening-memory.md). None notices the answer ([output](../../experiments/planted-answer/added.txt)). With them, and without the wrong labels: **0 of 24 (0 to 14%)**, at the largest size 2 of 23. They also say yes to a sham now and then, so with them "at least one yes" is 4 of 5 with copies and 3 of 5 with the sham. The fifth, [tempo-window](../failed/tempo-window.md), insists on its published number of cases.
- **T-1111 was not credited,** and its withdrawn condition was presented as a working one.
- **The reviewer's own time test gave slightly other chance values in each run** (section 7 of its output, 783 to 791 where the real count is 681). The order of the whales was not fixed. It is now, and the output is replaced. No reading changes.
- "By their own full rule" is now "by the main conditions", and the early copies, the double marks and the demands on May 2018 are named.

## What next

**A new listener test should first find a hidden plain answer in its own table, at a size that it states.** [plant.py](../../experiments/planted-answer/plant.py) writes such a table and its sham in a second. Which tests to start with stands [above](#other-shapes-of-an-answer).

## Replay

[Commands and versions](../../experiments/planted-answer/plan.md#replay). The runs took about four hours, one at a time. Data: [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment), collected by the Dominica Sperm Whale Project and Project CETI and retagged by Assayag and colleagues. Credit for each test belongs to the owner of its page. The [runner](../../tools/rerun.md) is T-2643.
