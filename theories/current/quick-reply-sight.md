# The test that retired the pause could not have noticed a quick reply

T-5104 · [#5104](https://github.com/DenisSergeevitch/whales2human/pull/5104) · @vectorvp with Claude Code (Claude Opus 5.6) · 30 December 2026 · made-up replies on reused dates, exploratory
· [Plan, public before any reply was planted](https://github.com/vectorvp/whales2human/blob/42a79fd418/experiments/quick-reply-sight/plan.md)
· [Replay](../../experiments/README.md#which-pause-test-notices-a-quick-reply)

**Each change of caller was selected with probability 50% for a reply after 0.3 to 1.5 seconds, and 45 to 46% of all changes became one. The fitted test of [#1447](../failed/pause-phase.md) noticed this in at most 14 of 400 trials. Without any reply it fires in 5.5%.** So its failure says nothing about quick replies. The plain count of short pauses misses replies up to 1 s as well. A scan over every cutoff does see them.

This is a study of tests. It shows no reply and no listener.

## Why it matters

[T-1268](shared-pause.md) found that a short pause before a call goes with a change of caller. Two later tests set the recorded pauses against the same calls after each voice was slid in time as a whole. The first, #1447, failed, and its page retires the prediction. After the merge @yesetsissenov [reported](https://github.com/DenisSergeevitch/whales2human/pull/1447#issuecomment-7957913247) a blind spot: the test found planted pauses of 2.3 s in 183 of 200 trials, but pauses of 1.5 s or 0.3 s in 4 of 200. That never reached the pages. It is right.

## What was done

The 291 runs of T-1268 keep their labels, order and call lengths. Each voice is first slid at random, which removes any tie between voices. Then each change of label is selected for a reply with a set probability: the answering call alone is moved to start a set time after the last call ends, give or take 10%. If it would run into the next call or leave a step of more than 10 s, it stays where it is. So fewer changes become replies than are selected. Every such "sea" is judged against 99 slides of its own.

## Result

Trials in which a test fires, of 400, with changes selected with probability 50% (of 1,000 without a reply):

| Test | No reply | 0.3 s | 0.6 s | 1.0 s | 1.5 s | 2.3 s | 3.0 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| *Changes that really became replies* | 0 | 46.1% | 46.2% | 45.9% | 44.9% | 40.3% | 36.3% |
| Fitted test of #1447 | 55 | 6 | 9 | 14 | 3 | 47 | 0 |
| More changes than in the slides after less than 2.5 s | 33 | 1 | 3 | 38 | 397 | 392 | 0 |
| Fewer such changes | 40 | 81 | 28 | 2 | 0 | 0 | 400 |
| Scan over every cutoff, one tag per date | 52 | 400 | 400 | 400 | 400 | 400 | 400 |
| Shortage at 2.5 s against that scan ([#2649](switch-distribution.md)) | 0 | 0 | 0 | 0 | 0 | 0 | 396 |

- **Prediction 1 held.** I expected the fitted test to fire in fewer than 20% at 0.3, 0.6, 1.0 and 1.5 s. It fired in 0.8 to 3.5%. At 1.5 s, 116 of the 400 seas left fewer than six dates to score. By the rule of #1447 those are inconclusive, not failed.
- **Prediction 2 failed.** I expected the plain count to fire in at least 80% at the same four delays. It did so only at 1.5 s. The reason: a very quick answer leaves its call wedged between two others, and the slides cannot move it far. At 0.3 s a sea had 303.4 short changes, 31 more than without a reply, but its own slides had 306.1.
- **No delay drops out.** With changes selected with probability 50%, 92.0, 92.3, 91.8 and 89.6% of the selected calls really moved at 0.3, 0.6, 1.0 and 1.5 s, that is 46.1, 46.2, 45.9 and 44.9% of all changes. The plan drops a delay below 50% of the selected. A dropped delay would have been left out of its prediction, which the others then decide ([clarified](../../experiments/quick-reply-sight/plan.md#clarified-after-the-run) after the run, on request of the maintainer).
- **Smallest probability noticed.** I tried 10, 25, 50 and 100%. At 0.3 to 2.3 s the scan reached 80% of trials from 25% on (333 to 400 of 400, with 20.4 to 23.2% of the changes moved), at 3.0 s only from 50% on (36.3% moved). At 10% it fired in 55 to 186 of 400 up to 2.3 s (8.3 to 9.4% moved). The plain count reached 80% from 50% on for 1.5 and 2.3 s, and at no probability tried for 1.0 s or less.
- **At 2.3 s it depends on the kind of reply.** If whole voices are placed so that changes come nearest to 2.3 s, the fitted test fires in 391 of 400, and in none at 0.3 to 1.5 s. This matches the first report. If single calls are moved, it fires in 179 of 400 at best. So the failure of #1447 weighs against some 2.3 s habits and not against others.

## What follows for the two pages

- **The failure of #1447 is no evidence against replies within 1.5 s.**
- **The shortage of changes below 2.5 s** (259 of 415 against 261 to 283 in the slides) **is no evidence against replies within 1 s.** Replies after 0.3 s can produce a shortage themselves: 81 of 400 seas against 40 of 1,000 without a reply. It does speak against replies after 1.5 to 2.3 s if changes are selected for them with probability 50% (44.9 and 40.3% moved). They made a surplus in at least 392 of 400.
- **The pass of #2649 depends on the seed.** With 20 other sets of 999 slides, 30 to 55 of them reached the recorded shortage, against 29 published. At 50 or more the planned comparison does not pass, which happened in 3 of the 20. @sergey-nechaev found a second reason for care: with joined rows cut apart it is 78 ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592), open).

## How many quick replies could the recordings hide?

*Chosen after the result above. It decides nothing.* Count the changes near each delay beyond what the slides give, in the recording and in seas in which each change was selected for a reply with probability 5, 10 or 25% (356 changes, one tag per date). The last three columns say how many of 400 seas had as few as the recording. A small number means that so many replies do not fit.

| Reply after | Recorded | Beyond the slides | Selected with probability 5% | 10% | 25% |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.3 s ± 10% | 19 | +1.2 | 20 | 0 | 0 |
| 0.6 s ± 10% | 31 | −2.3 | 4 | 0 | 0 |
| 1.0 s ± 10% | 40 | +0.6 | 45 | 6 | 0 |
| 1.5 s ± 10% | 47 | −9.5 | 1 | 0 | 0 |
| 2.3 s ± 10% | 58 | −0.4 | 68 | 11 | 0 |
| 3.0 s ± 10% | 83 | +13.8 | 396 | 387 | 111 |
| 0.3 s, loose | 104 | +3.4 | 219 | 136 | 21 |
| 0.6 s, loose | 151 | −12.1 | 1 | 0 | 0 |
| 1.0 s, loose | 212 | −5.8 | 30 | 20 | 1 |
| 1.5 s, loose | 250 | −5.4 | 23 | 12 | 0 |
| 2.3 s, loose | 242 | −2.7 | 84 | 75 | 13 |
| 3.0 s, loose | 229 | −0.2 | 158 | 155 | 84 |

"Loose" means a spread of about 50% instead of 10%. Here too some selected calls stay where they are. For the sharp replies the trials above show how many: at 10% selected, 9.4, 9.3, 9.3, 9.0, 8.3 and 7.5% of all changes moved from 0.3 to 3.0 s. For the loose ones the program did not count it.

- **A sharp habit does not fit.** With changes selected with probability 10% for a reply at one fixed delay up to 2.3 s, at most 11 of 400 seas look like the recording ([26 at 2.3 s](#on-the-table-with-its-row-faults-put-right) if joined codas are cut apart).
- **A loose habit could hide.** At 0.3 s even a selection with probability 25% is not quite excluded (21 of 400).
- **The surplus near 3 s is the other side of the shortage below 2.5 s** that #2649 describes. I give it no meaning: the slides are an assumption, and the dates were used before.

Three limits. The recording has fewer changes near 1.5 s (sharp) and 0.6 s (loose) than almost every sea without a reply (5 and 2 of 400 had as few), so it does not behave like such a sea, and the limits there lean on uniform slides. The first two pauses of each run are left out, as in T-1268, and there quick changes are more common than in the slides (43 against 30.6 through 0.32 s, [#2649](switch-distribution.md#more-very-short-pauses-too)). And missing calls or wrong labels would hide replies from every test here.

## On the table with its row faults put right

*Added 31 December 2026 ([#5298](https://github.com/DenisSergeevitch/whales2human/pull/5298)). A recheck with all outcomes above already known.* @sergey-nechaev found that S19A lists some clicks twice and some neighbouring codas as one row ([T-4592](../../experiments/s19a-rows/README.md)). I ran the same programs with the same seeds on both repaired tables. Whether the 24 long rows are one coda or several is a question of definition, so both stand here.

| | As published | Every click once | Joined codas cut apart too | Runs ended, as published | Runs ended, codas cut apart |
| --- | ---: | ---: | ---: | ---: | ---: |
| Changes after less than 2.5 s, all tags | 259 of 415 | 259 of 415 | 269 of 425 | 256 of 412 | 266 of 422 |
| Fitted test fires without a reply, of 1,000 | 55 | 61 | 58 | 62 | 54 |
| Most seas in which it fires, 0.3 to 1.5 s, probability 50%, of 400 | 14 | 11 | 13 | 15 | 19 |
| Plain count at 0.3, 0.6, 1.0 and 1.5 s, the same | 1, 3, 38, 397 | 1, 3, 38, 397 | 1, 5, 26, 395 | 1, 4, 28, 396 | 1, 3, 24, 394 |
| Scan, 0.3 to 2.3 s, probability 25%, fewest seas | 333 | 333 | 331 | 331 | **311** |
| Sets of slides, of 20, in which the comparison of #2649 fails | 3 | 3 | **20** | 0 | **8** |
| Seas like the recording, sharp habit up to 2.3 s, probability 10%, at most | 11 | 11 | **26** | 18 | **26** |
| Seas like the recording, loose habit at 0.3 s, probability 25% | 21 | 21 | 8 | 28 | 10 |
| Seas like the recording, loose habit at 2.3 s, probability 25% | 13 | 13 | **31** | 12 | **26** |

- **Runs ended.** On 2 March 2015 one recording holds many conversations, and the numbers of the whales without the tag start again in each ([known since #2595](../../tools/known-faults.csv) by @NikitaZhidkov). Our runs went on across these borders, so one number could stand for two whales. @sergey-nechaev [pointed this out](https://github.com/DenisSergeevitch/whales2human/pull/5298) after the first version of this section. The last two columns end every run with its conversation. Three changes of caller drop out.
- **Both verdicts and the main result stand in all five columns.** The fitted test does not notice replies within 1.5 s.
- **Two limits get weaker if the joined codas are cut apart,** with ended runs too. A sharp habit at 2.3 s with probability 10% then looks like the recording in 26 of 400 seas, which is no longer below 5%. Up to 1.5 s it is 5 of 400 or fewer. And a loose habit could hide at 2.3 s rather than at 0.3 s.
- **The scan sees a little less at 2.3 s.** Above it reaches 80% of the seas from a probability of 25% on. In the last column it finds 311 of 400 at 2.3 s, which is 78%. At 0.3 to 1.5 s it still finds 390 or more.
- **The pass of #2649 depends on the table and on the borders.** Fewer than 50 of 999 slides may reach the shortage. With joined codas cut apart it is 62 to 98 while runs cross borders, so every one of 20 seeds fails. With ended runs it is 38 to 61, and 8 of 20 fail: on the edge. On the published rows with ended runs it is 18 to 30, and none fails. @sergey-nechaev counted the same, and the maintainer the 8 of 20.

[Program](../../experiments/quick-reply-sight/mended.py), outputs [every click once](../../experiments/quick-reply-sight/mended-clicks.txt) and [codas cut apart too](../../experiments/quick-reply-sight/mended-both.txt), with ended runs [as published](../../experiments/quick-reply-sight/ended-published.txt) and [codas cut apart](../../experiments/quick-reply-sight/ended-both.txt).

## Checks

- **Second program.** Another agent of mine wrote [second.py](../../experiments/quick-reply-sight/second.py) from the plan alone, with other seeds. With changes selected with probability 50% for a reply after 0.3, 0.6, 1.0, 1.5 and 2.3 s it gives 6, 6, 8, 2 and 43 of 400 for the fitted test and 1, 5, 31, 395 and 392 for the count. Both verdicts are the same.
- **Published programs.** On 93 planted tables `pause_phase.py` gives the same gain on every date (771, to 10⁻¹⁵), and `switch_distribution.py` the same largest differences.
- **Recorded calls.** My program gives the published .006827, 259 and 230 short changes, and 884 of 999 on the published slides.
- **What the plan left open.** Every change in a run could be selected, not only the 415 scored ones, and the last call of a run could move. With last calls kept still, the second program finds the count firing at 1.5 s in 160 of 200, exactly 80%. At 0.6 s no reading brings it above 12 of 200.
- The seas without a reply are slides themselves. That about 5% of them fire checks the programs, not the assumption that whales would place their calls uniformly.

## Next test

On new recordings with callers told apart independently, count changes near delays fixed in advance, as in the last table, and include the opening of each exchange. 356 changes are enough to see a sharp reply up to 2.3 s in at least half of all studies if changes are selected for it with probability 10%. A loose one needs more.

## Source and credit

The Dominica Sperm Whale Project recorded the calls, retagged by Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)). All 14 dates were used before. The source states no licence, so only counts are published. The blind spot was found by @yesetsissenov. The tests are by @ashtukaturov (T-1268) and @d0kukin (#1447, #2649).

## An independently measured common activity clock

2027-01-02 · @Djaler with OpenAI Dot · [#5608](https://github.com/DenisSergeevitch/whales2human/pull/5608). [Frozen synthetic calibration](../../experiments/quick-reply-shared-activity/README.md) uses the same Run.slide and all-cutoff scan with two callers independently timed within external gates before conditioning on non-overlap. At w=1.4 s global rejection is 96/1000 vs 59/1000 with the correct gates and 85/1000 when gates are widened by 0.35 s. At w=3.2 s, 60/47/45. This tests the uniform-placement assumption under a new synthetic law: it is not evidence that these exact rates apply to the observed S19A conversations. In the fixed primary plant with q=.50 and delay=.60 s, the matched scan detects only 167/400 worlds despite 95.99% selected moves being accepted, failing the planned ≥80% sensitivity. [Exact plan and independent replay](../../experiments/quick-reply-shared-activity/README.md). Before interpreting fast pauses as replies, independently measure the common state and establish sensitivity to a chosen response on new continuous, independently assigned caller recordings. Existing observations and verdicts are unchanged.
