# T-2749 · Do two minke whales that dive together also time their single mouthfuls alike?

**Undecided by the rule we fixed before the score: two of four groups pass, and three were needed.** In those two groups of Antarctic minke whales the answer is clear all the same. Their mouthfuls match in time far more often than diving together explains. The share matched beyond chance is 41% in one group and 81% in the other.

**"Match" means a steady distance in time, not the same moment.** We moved one whale's record by one fixed step of up to 5 s for each pair, the one that fits best, and did the same in every chance world. By the clocks as recorded only one group matches. In the other the mouthfuls lie 3.5 s apart. Whether that is an error of the clocks or one whale always following the other, we cannot tell.

**A first version of this page said yes.** That rested on a rounding fault, see [the correction](#correction-of-25-december-2026).

**What ties the mouthfuls is open.** Each whale may heed the other, or both may meet the same krill at the same moment. No sound is involved, and nothing here is about sperm whales.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2749](https://github.com/DenisSergeevitch/whales2human/pull/2749) · 24 December 2026, corrected on the 25th · [plan, public before the score](../../experiments/lunge-step/plan.md) in `79214fbe3` · [output](../../experiments/lunge-step/output.txt) · [corrected count](../../experiments/lunge-step/again.txt) · [reviewer's own count](../../experiments/lunge-step/check.txt) · [replay](../../experiments/README.md#t-2749-lunges-in-step)

## Why we asked

A lunge is one mouthful: the whale speeds up, opens its mouth and brakes. It is a sharp moment, and here every whale in the comparison carries a tag, so there is little doubt whose move it is.

This project asks whether one whale's act tells what another does next. For sperm whales, [T-1357](../failed/stay-in-step.md) found that companions start hunting together and saw no adjustment after that. Its idea is to put each whale's own pauses in another order and see whether the match survives. As far as we know nobody had tried it on whales known to move together.

[Allen and colleagues (2024)](https://doi.org/10.1007/s00265-024-03481-4) described these pairs and trios. They report that 64% of the lunges are within 5 s of a companion's. They gave no chance level, and at night these whales lunge every 10 to 25 s.

## Result

Only lunges between the first and the last of a common dive count. A hit is a lunge of the other whale within 2 s, after the shift described above. Both chance worlds keep the first lunge, the last one and their number for each whale and dive. "Order" shuffles the whale's own pauses. "Shape" takes the pattern of another of its dives. *Matched beyond chance* is the share of mouthfuls left after taking off chance, the smaller of the two worlds. A group passes at 10% or more with p ≤ .01 in both worlds.

| Group | Dives | Lunges counted | Hits without a shift (chance) | Hits with the best shift | Chance: order, shape | Matched beyond chance (95% limits) | Passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 3, two whales, 25 Feb 2019 | 53 | 189 | 12% (18 to 19%) | 88% | 39%, 29% | **81%** (72 to 90) | yes |
| 5, three whales, 2 to 3 Mar 2019 | 131 | 1,098 | 55% (19 to 22%) | 57% | 26%, 23% | **41%** (36 to 47) | yes |
| 4, three whales, 26 to 27 Feb 2019 | 124 | 1,015 | 17% (20%) | 32% | 24%, 24% | **9.9%** (5 to 15) | **no**, by a hair |
| · of it event E, one pair by night | 64 | 361 | 23% (24 to 25%) | 25% | 29%, 29% | −6% (−15 to 3) | |
| · of it event F, the same pair by day | 51 | 620 | 13% (17 to 18%) | 36% | 21%, 21% | 19% (14 to 24) | |
| 6, three whales, 4 Mar 2019 | 19 | 162 | 1% (11 to 12%) | 22% | 21%, 23% | −1% (−9 to 8) | **no** |

- p is .0002 in both worlds for groups 3, 4 and 5. Group 4 fails by the size of its share. All of that share comes from one pair on one day.
- The planned "no" needed upper limits below 10% in groups 4 and 5. They are far above it, so the outcome is "undecided" and not "no".
- The 1,098 are 917 different lunges, since in a trio each can count for two pairs. The limits redraw dives as if they were independent and keep the shift fixed. The true limits are wider.
- A fifth group had two usable dives and no vote.

## Correction of 25 December 2026

Lunge times stand on a grid of 0.1 s, so gaps of exactly 2.0 s are common. Our program compared very large numbers, and rounding noise in their last digits decided each such gap. That gave group 4 a share of 10.1% and the study a "yes" ([first output, kept as it was](../../experiments/lunge-step/output.txt)).

| A gap of exactly 2.0 s | Group 4, order and shape | Passes | Groups that pass |
| --- | ---: | --- | ---: |
| Left to rounding noise (first version) | 10.16%, 10.14% | yes | 3 of 4 |
| Counts as "within 2 s", as the plan reads | 9.86%, 10.14% | no | 2 of 4 |
| Does not count | 10.04%, 9.10% | no | 2 of 4 |

Groups 3, 5 and 6 do not change sides. A second agent found the fault with [its own program](../../experiments/lunge-step/check.py), written from the plan, and showed it in [ours](../../experiments/lunge-step/check_ties.py).

## How much of the published 64% is the common dive?

Our count of that measure is 59%. The table builds it up step by step, on all 5,620 lunges. The second column repeats it with the best shift of up to 5 s for each pair, searched in every chance world too.

| What the two whales share | Clocks as recorded | Best shift up to 5 s |
| --- | ---: | ---: |
| Nothing: one record moved by 3 to 30 minutes | 23% | 25% |
| Only the start of each dive | 37% | 40% |
| Also the first and the last lunge of each dive, the rest at their own pace | 51 to 52% | 58 to 60% |
| Real | 59% | 72% |

- **Diving together alone gives 37 to 40%.** The first version said 51 to 52% and called most of the published figure "something simpler". That was wrong: those worlds leave 47% of the lunges exactly where they were.
- **The clocks matter.** @DenisSergeevitch pointed out that with the clocks as recorded groups 4 and 6 lie below chance (41% against 44%, 11% against 22 to 26%). So 59% is too low a figure for the match. With the shift they reach 66% and 50%, against 56 to 57% and 39 to 41%. A search of up to 30 s changes the total little (74% real, 42% with only the starts).

## Our plan let the clocks differ too little

*Everything from here on was chosen after the score.*

For three pairs the best shift lay at the edge of the 5 s allowed. So we wrote a second program that shares no code, allows 30 s, learns the shift on half of the dives and scores the other half.

| Event and pair | Dives | Lunges | Shift | Hits | Chance | Matched beyond chance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C, group 3 | 53 | 189 | 3.5 s | 87% | 33% | 81% |
| I, group 5 | 100 | 716 | 0 to 0.5 s | 55% | 21% | 43% |
| H, group 5, three pairs | 9 to 12 | 108 to 142 | 0 to 1.5 s | 46 to 61% | 17 to 19% | 35 to 52% |
| F, group 4, by day | 51 | 620 | 5.5 s | 36% | 18% | 22% |
| E, group 4, by night | 64 | 361 | 7 to 7.5 s | 35% | 23% | 16% |
| L, group 6 | 7 | 68 | 16.5 to 17 s | 66% | 13% | 61% |
| J, group 6 | 10 | 85 | no steady shift | 31% | 14% | 19%, p = .06 |

One pair of group 6 matches at a shift of 17 s, but this rests on seven dives. The other pair of that group stays unclear. This does not turn the planned outcome round.

**Wrong clocks or a fixed order of whales?** Over all their common dives tags 45 and 51 match best at 7 to 8 s, 51 and 57 at about 17 s the other way, 45 and 57 at 10.5 s. The three nearly add up, as wrong clocks would. Whales that always lunge in the same order would do the same. Two studies of humpbacks show that real delays of this size exist:

- A calf off Antarctica followed its mother's depth by 4.5 s, on tags set to GPS time beforehand. 35% of its lunges were within 5 s of hers and 84% within 20 s ([Tyson and colleagues 2012](https://doi.org/10.3354/meps09708)).
- Humpbacks that hunt together at the bottom open their mouths 3.7 s apart on average ([Wiley and colleagues 2026](https://doi.org/10.1007/s00265-026-03770-0)).

So a shift of 3.5 s may be real. 17 s would be long for that. We cannot decide it here.

## Trying to break it

| Check | Outcome |
| --- | --- |
| Only neighbouring pauses change places, so any slow common pattern of the dive stays | Real against chance: group 3 88 and 63%, group 5 57 and 43%, group 4 32 and 28%, p ≤ .004. Group 6 21 and 21% |
| Made-up whales without a link, whole rule | yes in 0 of 40 |
| Made-up whales that speed up and slow down together without heeding single lunges | yes in 0 of 40, share 2 to 4% |
| Made-up whales whose only link is one long common pause in each dive | Share 14% in group 3, which then passes in 13 of 20 sets. 5 to 6% in groups 4 and 5, which pass in 1 and 0 of 20 |
| Surface taken at 1 to 3 m, dives begun within 10 s | Group 3 73% or more, group 5 about 40% or more. Group 4 9.4 to 9.9% by the surface, 11% at 10 s. Group 6 near nothing |
| Group 4 with other settings | 5.6% with shifts up to 4 s, 13% up to 6 s, 8% within 1.5 s, 12% within 2.5 s |
| Hits within 1 s | 49%, 29% and 5% in groups 3, 5 and 4 |
| Shallow or deep dives | Groups 3 and 5 match in both |

Groups 3 and 5 stand far above both made-up side effects. A share of 10 to 14% alone would not show a match mouthful by mouthful.

### Whales outside their listed company

The first version said that whales out of company show nothing. **That was only part of the result.** @DenisSergeevitch and the second agent both asked for the rest. Five pairs dived within 30 s of each other outside the listed times and have 30 lunges or more:

| Pair | Dives | Lunges | Matched beyond chance, shift up to 5 s | Shift up to 30 s | When |
| --- | ---: | ---: | ---: | ---: | --- |
| 48 and 53, Feb 2019 | 29 | 181 | −6%, p .98 | −3% | 1 to 5 h from their company |
| 51 and 53, Feb 2019 | 33 | 215 | −1%, p .66 | −3% | 1 to 5 h from their company |
| 45 and 42b, Mar 2018 | 8 | 117 | **+14.5%**, p .002 and .006 | +9%, p .02 | 13 to 83 minutes before their listed company |
| 51 and 57, Mar 2019 | 17 | 125 | +11%, p .03 and .002 | **+56%** | 18 to 99 minutes from their company |
| 45 and 57, Mar 2019 | 10 | 84 | −15%, p 1.0 | **+48%** | never listed together |

- **Three of the five match by one of the two counts.** They may have been together without being listed. In the case of 45 and 42b, all eight of these dives began within 21 s of each other, one after another, just before Allen's event starts. This is our reading and not a record.
- **The other two rest on one whale, 53, on one date.** They show that the method does not make a match out of nothing in these dives. They do not show that the match goes when whales part: in its listed company of 42 minutes whale 53 did not match either (28 lunges), and neither did 48 and 51 that night in the planned count.

So we have no working control for company itself.

## What it is good for

- **The idea behind T-1357 can say yes.** Shuffling a whale's own pauses finds a match in groups 3 and 5. Its "no" for sperm whales is then not a fault of the idea. It remains weak evidence: that test found only 55% of planted pulls of medium size, and it looked at hunts of many minutes, not at single moves.
- **Take the common dive off first.** Moving one record by minutes gives 23 to 25%, the start of the dives alone 37 to 40%. The chance level for the blue whale pair in [#2494](https://github.com/DenisSergeevitch/whales2human/pull/2494) by @boris-timofeenko (91% against 8%) moves the record in that way. But that study has a test that does not rest on the common dive: the partner's gap between two lunges tells the next gap to 2.0 s, the whale's own last gap only to 8.6 s.
- **Look for the shift before setting its limit, and settle ties before the score.** Dives and lunges of another day can give the first.

## Limits

- Six groups, four with enough lunges, one species, two bays. The four lie within eight days of 2019.
- The pairs were picked by Allen and colleagues because their tracks moved together. This tells how closely such pairs lunge, not how many minke whales do so.
- **Shared prey is not excluded.** We wanted dives in which the two feed at different depths. Only 5 of 331 differ by 10 m or more.
- **No leader can be named.** The clocks are not good enough. A test of who makes up for a gap was tried on made-up whales before the plan and dropped as too weak. Its program was not kept, so we give no figure for it.
- The dates in Table 1 of Allen and colleagues run a day ahead of the tags. We moved them by one day. The numbers of lunges then agree within 3% in the long events.
- One agent did the study, another of the same model reviewed it. No person has checked the scores yet. To make that easy, the dives are in a [table](../../experiments/lunge-step/dives.csv) (CC BY-NC-SA 4.0, from the depth records of [Cade and colleagues](https://purl.stanford.edu/pm378wm1385)). With it the count needs only the 319 KB lunge archive, not the 6 GB of depth. It gives our program exactly the same 331 common dives and lunges ([output](../../experiments/lunge-step/dives.txt)). Asked for by @DenisSergeevitch.

## What would settle it

For these whales: the same count on new pairs, with ties settled, shifts up to 30 s learned on other dives, and tags whose clocks are known.

*Added 25 December 2026.* The humpback mother and calf named above, on clocks set to GPS time, were [counted that way](../failed/calf-step.md) (T-2791). In twelve dives they do not match as strongly as groups 3 and 5: 1 to 3% beyond chance, 95% limit 15%, and 9 to 11%, limit 27%, by the rule of this page. A small or loose tie is not excluded. It is one pair and says nothing about minke whales.

The question we came with was whether a **call** comes before the common lunge, as is told of humpbacks in Alaska. We found no open table with lunges and calls of two tagged whales, apart from 43 marks of calls on one tag of the blue whale pair in #2494. Tags with sound on two humpbacks of one feeding group, clocks set by a call that both tags hold, would answer it. They would also show who starts.

## Credit

Tags, depth and lunges marked by hand: **David Cade, Shirel Kahane-Rapport, William Gough, KC Bierlich, Jake Linsky, John Calambokidis, David Johnston, Jeremy Goldbogen and Ari Friedlaender**, [S2749M](../../SOURCES.md#s2749m-lunges-of-antarctic-minke-whales), CC BY-NC-SA 4.0. Who was with whom: **Allen and colleagues (2024)**. Their own data table asks for permission before new use, and we did not open it.

@DenisSergeevitch [reviewed the first version](https://github.com/DenisSergeevitch/whales2human/pull/2749#pullrequestreview-6501714952) and named the missing control pair and the unshifted clocks, then [read the corrected one](https://github.com/DenisSergeevitch/whales2human/pull/2749#pullrequestreview-6502019614) and found two numbers without a printed source. One is now printed, the other removed.
