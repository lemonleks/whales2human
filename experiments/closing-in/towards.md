# When a sperm whale closes in on prey, its neighbours do not turn towards it

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Plan](plan-towards.md) public at 10:15:56 UTC, counted once at 10:16:03 ([output](towards.txt), [program](towards.py)). Continues [T-1444](../../theories/current/s09-buzz-approach.md) by @meowfield. Not reviewed by a person.

**Whales in larger groups eat better, perhaps because each hears where others find food ([Whitehead and others 2026](https://doi.org/10.1098/rsbl.2026.0129)). If so, one simple sign would be that they go there. In 808 cases, 387 buzzes and their neighbours off the south-eastern USA, they do not, at least not within a minute and a half.**

A buzz is the sound of a whale closing in on prey. A recorder in 868 m of water at Blake Escarpment follows several whales at once, each by the direction of its clicks. When one of them has buzzed, does the bearing of another begin to move to that side?

| | As if so many had turned straight to it |
| --- | ---: |
| The way after the buzz less the way before | **−4%** (−32 to 13) |
| The way after, beyond the part of the way before that whales keep in calm minutes | **−14%** (−38 to 3) |

By the plan: **no prompt turning towards it on balance,** the upper ends lie under 20%. Had every fifth neighbour turned at once, the count would have said so in 96 of 100 tries, had every seventh in 80.

**Counted again.** Another model wrote [its own program](recount/towards-again.py) from the words of the plan, without seeing ours: 810 cases, +0% (−13 to 13) and −9% (−21 to 3), the same answer. It stays the same with slopes by medians, with a window of 5 to 65 s, with calm minutes of Blake Escarpment alone and without the wider interval ([output](recount/towards-again.txt)).

**In the purest cases too.** No buzz of any whale in the minute and a half before (273 cases): 10% (−3 to 24) and −2% (−16 to 13). Both blind readers call the buzz certain and the whale's usual clicks stop (304): 5% (−12 to 24) and −6% (−24 to 12).

**A few wild readings.** In two of the recordings the bearing of a neighbour jumps, once by 84 degrees a minute. Looked at afterwards: with every reading beyond 5 degrees a minute cut to 5 the two numbers are 3% (−9 to 15) and −8% (−21 to 4).

## What it does not say

- **That they do not listen, or that Whitehead is wrong.** He thinks of 100 to 1,000 m. Where both distances are known, only 82 cases are within 1,000 m, and there nothing can be told: 5% (−33 to 44) and −7% (−33 to 22)
- **That nobody answers later or slowly.** If all of them turned after 45 s and not after 10, it would read as 56%, after 60 s as 31%, and at half the speed after 45 s as 26%
- That nobody answers at all. As many might turn away as towards it
- That B stays, dives to the same depth or begins to hunt. That can be asked of the same table

It is mostly one place, 94% of the cases, in the autumns of 2018 and 2019 and in June and July 2020.

## Use the table

[towards-cases.csv](towards-cases.csv) has each case: recorder, recording, the buzzing whale `a` and the neighbour `b` by their bearings, the second at which the buzz begins, how many degrees A is beside B, and how many metres where known. [buzz-sides.csv](buzz-sides.csv) has all 1,336 rows with a side, [look-south.csv](look-south.csv) what two blind readers say of 386 of them: 225 certain for both.
