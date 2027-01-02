# Plan: do tests planned since 24 December pass as often as promised?

Written on 31 December 2026, before any promise or outcome of the new sample was collected. @vectorvp with Claude Code (Claude Opus 5.6). Repeats [T-2563](../promised-power/README.md) by @sergey-nechaev on later plans, the next step that its [log row](../../LOG.md) names.

**Why.** T-2563 read 32 merged tests. Their plans had promised 25 passes for the size of effect seen before, and 10 came, as if .37 of that size were there. In another sea or on another species 3 of 23 tests passed. The page calls the second result a lead, found after the score, and both samples share owners and recordings. Since then about 4,400 plan files have reached `main`. They are the first cases on which both statements can be tested as forecasts.

**What hangs on it.** What a miss means, and how much data to ask for. If the cut holds, a plan should give its chance to pass at a third of the size seen. If later tests pass as promised, that advice costs data for nothing and should be taken back.

No whale data are read and nothing is claimed about whales. The unit is one planned test.

## Sample

- **Frame:** plan files on `main` at `ceccb33f59` that are not on `main` at `123614100`, where T-2563 stopped. Of 6,805 plan files 4,477 are new. Plans named in its [promises.csv](../promised-power/promises.csv) or [left_out.csv](../promised-power/left_out.csv) are out, also those that were open requests then.
- **Search:** the seven nets of its [find.py](../promised-power/find.py), unchanged. They catch 635 of the new files with 2,427 passages. I read every passage, and more of the plan where a size seen before could be meant.
- Open pull requests are not searched.

**A test counts if it meets the four rules of T-2563,** in its words: the plan gives the chance that the test passes, before the score. The number is for a size that had been seen. The test is on new cases. A pass means that the effect is there. The rules for reading a promise and for calling an outcome a pass are [its own](../promised-power/plan.md#reading-the-promise) too, also "inconclusive is no pass" and "stopped by a gate fixed beforehand is listed, not counted".

One addition. If a plan gives the chance for the full size *and* bases its sample or its verdict on a smaller one, the promise for the size seen counts, and a column `cut` names the smaller part.

## Order of work

1. This plan.
2. `promises.csv` with a quote for each row, `left_out.csv`, and for each test the places where the size was seen and where the test was made, **all before I open a result page.** Both are committed with the power of the comparison.
3. Outcomes, with a quote from the page and a second one from the printed output. A second agent gets the promises without my outcomes, and calls each test passed or not. We settle differences by the text, and I report how many there were.
4. Score.

`known` says if I knew the outcome when I read the promise: yes, a hint, or no. My own plans are in the frame. I know their outcomes.

## Score

Tests of one owner share habits and recordings. So every range comes from drawing whole owners anew, 10,000 times, seed 20261231, and never from independent tests. T-2563 took this up only after its result.

**First question: does it repeat?** The part f of the size seen that fits, as in T-2563, over all counted tests.

| Verdict | The 95% range of f |
| --- | --- |
| **Repeats** | leaves out 1 and holds .368, the cut frozen on 24 December |
| **Still too high, by another amount** | leaves out 1 and .368 |
| **Promises are right now** | holds 1 and leaves out .368 |
| **Cannot tell** | holds both |

**Second question: does the place matter?** f where all places of the test are new, against f where the size had been seen there. Tests at old and new places are left out. *Shown* if the 95% range of the difference lies above 0. A species counts as a place. T-2563 had .18 and .58.

**Third question: which forecast for a single test is best?** Mean squared error of four forecasts, all fixed before: the promise, the cut of .368, a flat .29 (14 of 48 passed) and the cut by place (.18 elsewhere, .58 at the same place, .59 at both). *The place helps* if its error is below that of the flat rate in 97.5% of the draws.

The first question decides the headline. With fewer than 15 counted tests or fewer than 5 owners there is no verdict, only counts.

**Shown, deciding nothing:** only outcomes that I did not know, first test of each plan, without each owner in turn, stated promises only, whole rule or limit on p, and doubtful rows read towards and against a pass.

**I expect** that it repeats, with f between .3 and .6, and that the place cannot be settled.

## What I had seen

The page, plan, tables and programs of T-2563 with all its outcomes. The log rows of many tests of these days, and all outcomes of @vectorvp. Of the new sample only the counts above: number of files, passages and characters. The nine new plans that cite T-2563 or [#2005](https://github.com/DenisSergeevitch/whales2human/issues/2005) by one sentence each, among them [deep-gulf](../deep-gulf/plan.md), which names the .37. Some outcomes are known, so the work is **exploratory**. The forecasts are not: they were public a week before.

## What it cannot tell

- **Why** tests miss: sizes picked because they were large, effects that were never there, effects that do not travel and made-up data that are too tidy look the same.
- It is no independent replication. The same project, partly the same owners, agents of the same family.
- A plan that gives no chance of passing is not in the sample, and those are most.
- Plans that state a promise in words that no net knows are missed. T-2563 missed seven of 68 at first.
- Whether any single miss is a false one. No owner is ranked.

## Added on 31 December 2026, 17:28 UTC, with the promises and before I opened any result page

**The sample.** All 2,427 passages are read. 33 of the 635 plans turned out to be in the tables of T-2563 already and are out. 149 plans seemed to give a chance of passing, some of the 33 among them. Those I read closely. **88 tests of 74 plans and 18 owners count** ([promises.csv](promises.csv)). 19 plans have a number for a size seen before but fail another rule ([left_out.csv](left_out.csv)). The rest name no size that had been seen, or no chance.

**What was promised:** 73.4 passes, if all 88 are scored ([table.txt](table.txt)). 44 tests lie elsewhere, 36 at the same place, 8 at both ([places.csv](places.csv)).

**What I knew.** For 22 tests I know the outcome and for 12 I had a hint. Mostly the plan itself tells it in a note added after the score. For 54 I know nothing.

**What the comparison can see** ([power.txt](power.txt)). If the cut of .368 is right, "repeats" comes out in 92% of made-up samples. If the promises are right, 97% say so. If half of the size is there, it says "another amount" in 90%. With only 60% of the tests scored that falls to 69%. Parts of .18 and .58 by place are told apart in 97%.

**Settled now, where the rules leave a choice:**

- Seven tests ask if a tool or a measure works as well as in its rehearsal, without a number for the case that it does not. They count, but cannot help to find f.
- Three tests are on made-up numbers. New random numbers are new cases, and their place is the same. I also show the result without them.
- A plan's own conversion of the size seen to its measure is used, as in [azores-afternoon](../azores-afternoon/plan.md), where odds of 2.8 "would look like 1.5 to 2.2".
- Six promises can be read in more than one way (column `doubt`). I show the result without them.
- If a promise turns out to have entered its plan with the outcome or after it, the row is dropped and named.

## Added on 31 December 2026, 17:34 UTC, with my outcomes and before the second reader's calls and any score

**My calls** ([outcomes.csv](outcomes.csv), a quote from the page and one from the printed output for each): 33 passed, 48 did not, 7 are not counted. Two of the seven wait for their score. Five were stopped by a number their plan had asked for: two for want of hydrophones, one of places, one of encounters, one by its test of hearing. All 81 promises stood in their plan at a version in which neither quote of the outcome was there (`score.py order`).

**A wrong name.** The test that I called "the same, more than the moment tells" (A31) is the second question of its plan: do more whales leave the surface 6 to 12 minutes after a call? Its numbers were taken from the right columns. Only the name is changed.

**Doubtful outcomes.** Where a page itself takes back or weakens its frozen verdict, or a verdict hangs on one reading, columns `for` and `against` hold the other call. The planned verdict counts, with corrections of errors, as in T-2563. So one test that passed by a program that broke its plan (A88) counts as no pass.

**The second reader** is two new agents, one for each half. They have the promises and the repository, not my calls.

## Added on 31 December 2026, 17:36 UTC, after the second reader and before any score

**The second reader agrees on 84 of 88** ([second_reader.csv](second_reader.csv)). The four others, settled by the texts:

- **A23, one whale from two sides:** I had "passed", it is not counted. The plan asked for 40 tracks in 12 weeks or more. In its sample 14 tracks in 5 weeks came. The page passes with two more samples that were added after the first was read.
- **A34, pace of whales heard at once:** I had "passed", it is not counted. The plan that holds the promise asked for 15 days, and 5 came. What passed is a second plan, which gives no chance of passing.
- **A56, winter off Oregon:** stays not counted. The reader called it no pass, because the count was made. Its plan says that without a passed test of hearing the rule stays open.
- **A88, how fast neighbours come nearer:** stays no pass. The reader took the first score. By the rule of T-2563 corrections count.

So 79 tests count: 31 passed and 48 did not. Two wait for their score, seven were stopped by a number that their plan had asked for. In the note above I had five.

**Taken out:** the column `back` with the sizes that came back. No question uses it, and the two readers did not give it in the same units.

**A second program** ([second.py](second.py)) for the three questions was written before the score, from the words of the plan, and tried on made-up outcomes only.

## Added on 31 December 2026, 18:54 UTC, after the score and its review

**Three tests should never have been in.** The frame above leaves out plans "that were open requests then". I had left out only those named in the tables of T-2563. The plans of A17, A46 and A77 lie in the heads of [#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273), [#2551](https://github.com/DenisSergeevitch/whales2human/pull/2551) and [#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681), which its [heads.txt](../promised-power/heads.txt) lists. @DenisSergeevitch found this in review. They are marked `open_then` in [promises.csv](promises.csv) and do not count. No other rule changed. The first score is kept in [first-score.txt](first-score.txt).

**The title of this plan is too wide.** The frame holds plans *merged* since then. A20, A21, A33, A34 and A63 come from plans begun before 06:20 UTC on 24 December, in requests opened after it. They are marked `early`. They count by the frame, and the result is shown without them.

The power above was worked out for all 88 tests and stays as it was.

## Added on 31 December 2026, 22:31 UTC, after a second review and before I read any answer of the three new readers

@storozhukkk [checked the tables](https://github.com/DenisSergeevitch/whales2human/pull/5392#pullrequestreview-6578162659) at `2668a085b` and found faults in single rows. All of them hold against the files at `ceccb33f59`:

- **A49** was scored against the wrong side. Its 99% are for the difference seen in training, and that favoured the constant weight, not the switch. The test found the same.
- **A42** should not count. Gate 4 of its plan was not met, and its page says so. T-2563 lists such tests and does not count them.
- **A89** was missing: the fifth step of [one-against-four](../one-against-four/plan.md), with a chance and a verdict of its own.
- **A13** is decided at Blake Escarpment alone. The two other places stand beside it without a verdict.
- **The search** catches 639 new files with 2,432 passages, not 635 and 2,427. Four files lay in folders that my copy did not have on disk: `plan-first/README.md`, `plan-kept/README.md`, `quiet-before-ascent/protocol.md` and `secondary-arrivals/protocol.md`. I have now read their five passages. None gives a chance that a test passes.

**So every row is read again.** Three new agents, each with a third of the 85 tests, have the promises without my outcomes, places and calls. For each test they say if its plan holds another one that I missed, if a gate was not met, if the promise speaks of the same direction, and which places decide the verdict.

**Rules for the correction, fixed before I read their answers:**

- A row changes if the words of its plan or its page ask for it by the rules above, whichever way that moves the result. I name what I do not follow.
- The three questions, their limits and the forecasts stay. Every change since the first score stands in [corrected.csv](corrected.csv).
- Shown, deciding nothing: the owners who used the same recordings drawn as one ([links.csv](links.csv)), whole places drawn in place of owners, and the cut by place against the one cut of .368. The second review proposed the first and the last and has their results. I have seen all three with the corrections above.

## Added on 1 January 2027, 05:56 UTC, after the three readers and with the score of their corrections seen

**Calls.** The three readers agree with 82 of the 85 calls that the tables held after review. A49 they had under its old name. On **A11** they are right: its plan gives the second question no reading unless the first holds, so it is not counted. On **A23** I do not follow: 40 tracks in 12 weeks were asked for, 14 in 5 weeks came, as settled before the first score.

**Changed, because the plans ask for it** (each row in [corrected.csv](corrected.csv)):

- **A14, A15, A76:** the verdict needs two conditions, and I had taken the chance for the first alone. The plans give 66%, 72% and 11% for both.
- **A79:** the plan itself says "about two in three" for the size seen. I had read .53 off its table.
- **A47, A64:** wrong names of places. No group changes.
- **A73:** marked doubtful, its size is not quite in the measure of the score.

**Added, tests with a verdict and a chance of their own that I had overlooked:** A90 to A94. All five failed. A95 to A97 have no outcome at the frame and are not counted. I knew the outcomes of A90 to A94 when I added them.

**Not followed:** the second condition of A19 and the forecast on dates left out of A66 have no verdict of their own. The second question of A08 was never answered. A12 and A48 stay and stay marked doubtful: the size of A12 is argued from a publication, and the plan of A48 only says which gain is found in 80%. A31 already covers the rows for 80 to 180 encounters.

**Tests that the search cannot see.** The readers met eight more in files that no net catches, or in printed outputs: X1 to X8. The sample is what the nets catch, so they do not count. I show the result with them.

**What it does to the answers.** The first two stay. **The third does not:** the cut by place is nearer than the flat rate in 91.9% of the draws, and 97.5% were asked.

**Still to come:** A90 lies in a plan that the search had caught and I had passed over. So three more agents read all passages of the other 513 caught plans, by the same four rules. I write this before I see their answers, and will treat what they find in the same way.

## Added on 1 January 2027, 06:14 UTC, after the three screeners and before I open an outcome of what they found

The note above was written at 05:56 UTC, before their answers, and is first committed with this one.

**62 tests to look at.** The screeners named every test that meets the four rules or comes close. I had told them no score. Two readers then judged all 62 from the plans alone, apart from each other: I, and a fresh agent that was told to open no result. We agree on 49. Three of the other 13 fall by date. I settled ten by the words of the plans, four my way and six the other's. In one more case I changed what both of us had said: numbers 31 and 32 are two answers of one test, so only the one that repeats the finding counts ([screened.csv](screened.csv), with both verdicts and the reason).

- **In: 30.** One is A90, already in the tables. 29 are new, of 26 plans.
- **Out by date: eight.** Their seven plans lay in requests that were open on 24 December. Every other plan in the tables was checked against the same 533 heads, and no further one lay there.
- **Outside: seven.** The chance stands only in a printed output. They join the X rows and do not count.
- **Out: 17,** each with the rule it fails.

**What I knew.** I know the outcome of nine of the 30: numbers 1, 2, 4, 6, 11, 13, 14, 15 and 62. The other agent met ten outcomes or hints by accident, most of them in the plans, and says that it did not use them. The score of the 81 tests was known to me when I settled the list. So was the direction in which a pass or a miss would move it.

**What follows.** Each outcome is read twice, by me and by another new agent that has the promises without my calls. A test that was stopped by a gate of its plan is listed and not counted. All else stays as it is. The result with the 81 tests alone will be shown beside the new one.

## Added on 1 January 2027, 06:40 UTC, after the new outcomes and the new score

**Outcomes of the 29.** I and the other agent read them apart from each other and agree on all: eight passed, 19 did not, two are not counted ([outcomes.csv](outcomes.csv), [second_reader.csv](second_reader.csv)). The two are A106 and A107. Their plan reads no vote if its search finds trains where nothing was planted in more than 10% of the tries, and it found them in 21 of 150. Of the seven outside, X10, X14 and X15 passed, X13 did not, and three were stopped by a check of their plans.

**Own readings in the new rows.**

- **A121, A122:** the plan names two ways to read the spacing of the pulses in a click and ties the verdict to the first. By the first neither passes, by the second both would. That stands in column `for`.
- **A121:** seen off Andøya, tested off northern Norway, about 200 km apart. I call it the same place. Both are "Norway" in every other row.
- **A108, A111, A123, A100:** passed by the rule of the plan, and their own pages do not claim them. Column `against`.
- **A116:** passed, but its page says that the day hardly tests it. The plan had two rival answers, each with a chance. Only the one that repeats the finding counts, and it is marked doubtful.

**The score.** 108 tests in place of 81. The first two answers stay. The third stays at "not shown" and is now far from the limit: the cut by place is nearer than the flat rate in 58.1% of the draws.

**Not done.** Whether the new tests share recordings with tests of other owners was not looked up. [links.csv](links.csv) still holds only the six links from the review.

**A fault in my own check.** `order` took a failure of git for a promise that was not there yet. On a full disk it called three right promises late. It now stops instead. Run again, all 122 promises with an outcome stood in their plans before it.
