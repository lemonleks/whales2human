# Sixth plan · Does a sperm whale turn towards a neighbour that has just closed in on prey?

Written on 27 December 2026 by @lemonleks with Claude Code (Claude Opus 5.6), before the way of any neighbour after a buzz was looked at. A continuation of [T-1444](../../theories/current/s09-buzz-approach.md) by @meowfield, which asked the same and found no case that could be scored.

## Why

Female sperm whales eat about four times as well in groups of four or five units as in one. Why? "It seems most plausible that individuals receive valuable information about patchy prey distributions from foraging group members over scales of 100 to 1000 m" ([Whitehead and others 2026](https://doi.org/10.1098/rsbl.2026.0129)). Males off Japan may stay near each other for the same reason, "hearing buzzes of nearby whales" ([2023](https://doi.org/10.3389/fmars.2023.1150308)). Neither measured it. Risso's dolphins "approached the foraging" sounds of others when these were played to them, in six of seven trials ([Barluet de Beauchesne and others 2021](https://doi.org/10.1007/s10071-021-01535-y)). **The simplest use of such news is to go there.**

A buzz is a whale closing in on prey. We now [hear buzzes from the sea floor](README.md) and know from which side they come. At Blake Escarpment, off the south-eastern USA, small whales hunt in company over a recorder in 868 m of water, and it follows several of them at once. **So: when A has buzzed, does B turn towards A?**

## The cases

[buzz-sides.csv](buzz-sides.csv): 1,336 of the 1,337 rows that [way.py](way.py) calls a buzz, each with its side and the whale on that side ([buzz_sides.py](buzz_sides.py)). A buzz of A counts if its whale is known. Rows less than 15 s apart are one. B is any other whale followed at that time, seen 15 to 120 degrees away from A, with 12 clicks or more that span 50 s, both from 95 to 5 s before the start of the buzz and from 5 to 95 s after it. All recorders off the south-eastern USA.

**387 buzzes with 808 neighbours on 48 days,** 94% at Blake Escarpment ([who, when, which side](towards-cases.csv)). Where both distances are known A and B are 1,870 m apart in the middle, a tenth of them less than 800 m.

**Are they buzzes?** The two blind readers of the [fifth plan](plan-look.md) judged pictures of them by the same words, mixed with 100 others. Both call 225 of 386 certain and 10 none. Of 40 moments at which the program finds nothing both call one certain, and that one lies inside a buzz of another beam ([output](look-south-said.txt)).

## The measure ([towards.py](towards.py))

The bearing of B, from each of its clicks, before the buzz and after it, in degrees a minute, positive towards A. It is read in two ways, and **both must agree:**

1. **After less before.** A whale that was on its way to A anyway, and goes on, gives nothing
2. **After, less the third of the way before that is kept in calm minutes.** Less noise, but a whale on its way to A would look like a turn, as our adviser found

**Against calm minutes:** the same for all A and B every 30 s, while A clicks on, if no whale at all buzzes from 190 s before to 100 s after, also none that only [T-3287](../../theories/current/buzz-ends-in-sound.md) lists. 4,782 of them on 58 days. A case is held against calm minutes of its kind: from the first 210 s of a recording or later, and with A and B 45 degrees apart or less, or more.

**What a turn would look like:** in every calm minute we let B turn after 10 s and swim straight to A at 1.4 m/s, from the distances of T-2986. That adds 1.63 degrees a minute. So the result is a share of that: **as if so many of the neighbours had turned straight to A, on balance.** Some may turn to A and as many away, that would read as none.

Days are drawn whole, 95%, and the interval is made 1.28 times wider, because a few days hold most of the cases ([T-2716](../day-intervals/README.md)).

- Lower end over 0 in both ways, and more than 0 in both among the 273 cases with no buzz of any whale in the 95 s before, and among the 304 whose buzz both readers call certain while A's usual clicks stop: **on balance they turn towards it**
- The same under 0: **on balance they turn away from it**
- Otherwise, upper end under 20% in both ways: **no prompt turning towards it on balance**
- Else it cannot be told

**Would we see it?** Made-up buzzes in calm minutes, 200 times each, as many on each day as there are real ones:

| Neighbours that turn | "towards it" | "no prompt turning" | "cannot be told" |
| --- | ---: | ---: | ---: |
| none | 0% | 64% | 36% |
| 10% | 30% | 28% | 42% |
| 15% | 80% | 4% | 15% |
| 20% | 96% | 0% | 4% |
| 30% | 100% | 0% | 0% |
| none, but all were on their way to A before | 0% | 48% | 52% |

And where A falls silent for 10 to 40 s without any buzz (867 cases) the measure reads −5% (−13 to 2) and −1% (−7 to 4): a silent A does not shift it much.

Without a vote: all that `count` prints besides, that is certain buzzes, pairs close and far, known to be 1,000 m apart or less (82) or more, Blake Escarpment and the other places, B's way before the buzz, the scatter, and the result without any one visit.

**We expect** 3%, no turning.

**What was changed before this was public:** our adviser, GPT-6.3 Astra, attacked it for a quarter of an hour. From him are the first way of reading, the calm minutes without any whale's buzz, the kinds of minutes, the wider interval and the purest cases. An earlier version of the program worked out the ways after real buzzes in the rehearsal and threw them away, unprinted. That was stopped before anything was seen.

**It is counted once.** SHA-256 of towards.py `e3838ca209751d2b94695799b70c5371f8ce83bd3bc141ed7dd35a5710ef7ea4`, of buzz_sides.py `530b1063f2460c60e14ba129bc4073d1d60b010d1f1d8b0567e7fbd2dbc9ebda`, of buzz-sides.csv `bc02eac581f665ee46f9bf24767ff234306c5ca79cdcb95837b8d9c28de551d6`, of look-south.csv `b194627e45d249d66770de39d521b32988456030f5116d6b9773778b9cd2e289`.

## What it cannot say

- **That they do not listen.** B may stay longer, dive to the depth of A, hunt more, or turn later
- **A late or slow answer reads as a small one.** If every B turned after 45 s and not after 10, it would read as 56%, after 60 s as 31%, and at half the speed after 45 s as 26%
- **That B heard it.** We hear the buzz at the recorder, mostly 1.5 to 4 km away. B is about as far from A
- **At 100 to 1,000 m,** the distance that Whitehead has in mind, only few of the pairs are
- Turns straight to or from the recorder are not seen, only what goes across. The planted turns have the same loss
- It is mostly one place, two winters, and the same whales on many of its days
