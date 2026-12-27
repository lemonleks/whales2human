# Plan · The same tagged whales, sorted as the authors of the method do it

Written on 27 December 2026, 05:37 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), after [test 6](plan-tags.md) was counted and before rows of windows were.

## Why

Test 6 gave every window of five minutes a class. **The people who made the method are more careful.** They read whole stretches by eye and give a class only where it stays: “indecisive (less than 5 consecutive windows with a consistent ICI)” ([Solsona-Berga and others 2022](https://doi.org/10.1002/rse2.278)). They also write that the time between clicks changes within a dive. So a male that is fast for five minutes may well be no error of theirs. Our adviser (GPT-6.3 Astra) pointed that out. **The question is whether a male is fast for 25 minutes on end.**

## The test

The same [17 large males and 38 females](plan-tags.md#the-whales), the same windows of five minutes from the first click on. As in their paper the gaps go from 0.3 to 1.4 s in steps of 0.1 s, and the fullest step counts: up to 0.6 s “social group”, from 0.8 s “adult male”, between “midsize”. **A window gets a class only if it lies in a row of five or more windows of that class.** A window with fewer than 15 gaps breaks a row. All others are undecided.

Each whale with a class somewhere has one vote: the share of its decided windows in each class. 95% by drawing days whole.

1. **Does the method find the males?** Share of “adult male” among the decided windows of the males. Lower end above 50%: yes. Upper end below 50%: no
2. **Does it take males for a social group?** Share of “social group” there. Lower end above 10%: yes. Upper end below 10%: no
3. **Does it take females for adult males?** Share of “adult male” among the decided windows of the females, the same limits of 10%

Without a vote: how much is decided at all, how many whales have a row of each class, how many males have rows of both.

**What we know already:** the shares of single windows for each of these whales ([tags.csv](tags.csv)). Males with many fast windows can have rows of them. Whether they come in a row we have not looked at.

**We expect** 1 cannot be told, 2 yes (25%), 3 no.

**It is counted once.** SHA-256 of runs.py `be5132cb531ba650bbcd56b13ada481d72531a36744baf84a2604aa8f39b3a33`, of tags.py `97efabbee1a8ec4812d0bc419e9e2d09ea12c998ee66257919a9b135f7232e08`, inputs as in test 6.

## What it cannot say

- The authors decide by eye and see the clicks of all whales at once. This is a program that sees one whale
- They work at stations where most clicks are from groups. A single male with a recorder says how he clicks, not how often such a male is there

**After the count, 27 December, 06:00 UTC:** “As in their paper” above is not right for the bands. Solsona-Berga and others centre them on 0.4, 0.5 ... 1.4 s, ours begin at 0.3, 0.4 s. Found by our adviser. [again.py](again.py) counts with their bands and with the limits of both studies: 7 or 9 of 17 grown males as a social group, 6 as an adult male, no female. Eight of the 29 tags off Dominica are second or third ones of six females.

Six of the 17 are different males for certain, those off Kaikōura ([Guerra and others 2017](https://doi.org/10.1016/j.dsr.2017.08.012)): five pass as a social group, none as an adult male. Without them question 2 would have stayed open: 3 of 11, 24% (0 to 50).
