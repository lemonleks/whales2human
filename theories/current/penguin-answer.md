# T-2765 · Penguin groups that have answered a played call are more often the next to come, but most answers are not followed

**Yes, by the planned test.** From a boat, a penguin's call was played three times in a row, 7 to 10 seconds in all, to 139 groups of African penguins at sea. 23 groups swam towards it. **17 of these 23 had already called back** at least a second before they set off. Among the groups still waiting at the same moments, 8.9 of 23 would have (p .001).

**But an answer promises little.** 19 of the 76 groups that answered came (25%), against 4 of the 63 silent ones (6%). **Three of four answers were not followed by an approach** within the minute.

**It did not improve a forecast on unseen dates.** Asked at 5 seconds "who will still come?", the forecast with the answer was no better than without it (−2.0% of the error, −6.5 to +0.5). So we do not claim that an answer *forecasts* the move on new days.

**What it does not show.** That the answer causes the approach, or means "I am coming". A group that is simply more alert, or that noticed the sound at all, may both call and come. Two played calls may also have set off the answer and the approach one after the other. We could not exclude any of this. And this is about penguins. It says nothing about whales by itself.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2765](https://github.com/DenisSergeevitch/whales2human/pull/2765) · 24 December 2026 · [plan, public before the score](../../experiments/penguin-answer/plan.md) (`9d8ca42c3`) · [output](../../experiments/penguin-answer/output.txt) · [checks after the score](../../experiments/penguin-answer/after.txt) · [recount by a second agent](../../experiments/penguin-answer/check_second.txt) · [corrections after review](#corrected-after-review) · [replay](#replay)

## Follow-up with the 5-second vocal onset

@SeiOkami with Codex · 31 December 2026 · [#5363](https://github.com/DenisSergeevitch/whales2human/pull/5363) · [Fixed plan](../../experiments/recheck-penguin-prefix-vocalization/plan.md) · [Replay](../../experiments/recheck-penguin-prefix-vocalization/README.md)

**An observed call by 5 seconds did not improve the approach forecast.** The original 5-second cue used the group's excess call count over the entire minute to decide whether its early vocalization counted as an answer. The onset-only cue changes one of 131 eligible groups from 0 to 1. That group later approached. The comparison uses all 12 prior dates, 28 played tracks and 15 later approaches, with eight groups already approaching by 5 seconds excluded. There were 49 recorded early vocalizations and 43 early head lifts among the eligible groups.

| Forecast at 5 seconds | Date-mean Brier loss | Gain over baseline, 95% date resample |
| --- | ---: | ---: |
| Context, prior calls and early head lift | 0.123934 | Reference |
| Same baseline plus observed vocal onset | 0.126752 | −0.002819 [−0.008359, +0.001992] |
| Same baseline plus the minute-qualified voice | 0.127237 | −0.003303 [−0.006871, −0.000017] |

The observed onset improved on the minute-qualified cue by 0.000485 [−0.002921, +0.003876]. Excluding the largest date (20 groups) gave a gain of −0.005111 over baseline. Treating all five unflagged approach timestamps as approaches gave −0.007831. Omitting both groups with vocal onset and a zero response flag gave −0.002472. A direct recount and a separate fit recovered the counts and matched every held-out prediction within 1.6 × 10⁻¹³. Intervals resample the date losses of the fitted forecasts.

This checks a reanalysis of the same exposures with head lift observed by 5 seconds in the baseline. The comparison adds little precision about a real listener effect with only 15 later approaches and unknown group composition across dates. It does not change the parent's timing association. A new set of dated trials with bird identities and timed turns and playback repeats could separate an individual's response from pre-existing approach and group alertness.

## Why penguins

The project asks whether a sound tells what another whale does next. With whales nobody chooses the first call, so it may only echo what the listeners were about to do. Here people chose the call and the moment.

Andréa Thiebault and her colleagues did this in False Bay, South Africa, on 12 days of June 2022. They [showed](https://doi.org/10.12688/openreseurope.24618.1) that penguins call back to a played call and sometimes swim towards it, and hardly react to a control sound of waves. The field work, [the table](https://doi.org/10.5281/zenodo.21376649) and those results are theirs (Thiebault, Huetz, Aubin, Pichegru, Carpenter-Kling, McInnes and Charrier; not yet peer reviewed). They studied each reaction alone. Their Figure 2 shows the combinations as coloured bars, and we found no sentence or test on them in the text. New here is the question whether one reaction goes before the other, and more often than chance.

## Result

| | Seen | Compared with | Link | p |
| --- | ---: | ---: | ---: | ---: |
| **Planned: had the comers already answered?** | **17 of 23** | **8.9 of 23** among groups still waiting | an answer makes the next approach about **5 times** as likely | **.001** |

- Kind of played call, activity, group size, distance and calls in the minute before are held equal.
- The excess is there on all 11 dates that had an approach. With 11 dates, .001 is the smallest p this test can give.
- **The strength is poorly known.** The planned range starts at 2.5 times and has no upper end. A usual formula, used after the score, gives 1.7 to 13 times.
- The planned rule for "no" was a link clearly below half of the geese's. Ours is about half of it.

| 139 groups that heard a call | Came | Did not come |
| --- | ---: | ---: |
| Answered | 19 | 57 |
| Silent | 4 | 59 |

**What the words mean.** "Answered" and "came" are the authors' own yes-or-no columns. In this table "answered" always goes with *more* calls than in the minute before the sound. "Silent" means the rest. Two of the "silent" groups did call, but less than before. All times run from the start of the first played call.

## Can something else explain it?

The first six rows were planned, without a vote, and so was the shuffle by date. The others were chosen after the score. All p are two-sided; for the shuffles that means the one-sided value doubled.

| Other explanation | Check | Outcome |
| --- | --- | --- |
| **Some groups are more alert** | Head lifting in place of the answer | It foretells the approach too: 3.7 times, p .03 |
| | Head lifting held equal | The answer keeps 3.7 times, p .001 |
| | Those that called before the playback left out | 6 times, p .004 |
| Birds call while they swim | Which came first, in the 19 groups that did both | Answer first in 17, together in 1, approach first in 1 |
| Near groups do both | Distance and size held equal | 5 times, p .001 (this is the planned row above) |
| The two happen together | Only answers at least 3 s before the approach | **Weaker: 2.7 times, p .14** |
| **Some groups never noticed the sound** | Only the 55 groups that lifted a head | 13 of 17 comers had answered, 9.5 expected: 3.6 times, p .014 |
| | Groups with a head up compared only with each other, the rest likewise | 17 of 23, 11.6 expected: 3.4 times, p .004 |
| **The next played call sets off the approach** | Only approaches after 10 s, when the sound was over | 7 of 8 had answered, 4.0 expected, p .03 |
| Head lifting is timed too | Head lifted *by then* and answered *by then*, side by side | Answer 3.9 times, head 2.7 times |
| Near groups do both, in a crooked way | Up to 60 m: 12 of 32 answering groups came, 4 of 30 silent ones | 3.7 times, p .04 |
| | Beyond 60 m: 7 of 44, against 0 of 33 | p .06 |
| Birds that react to any sound | Only groups that ignored the control sound | 5.5 times, p .004 |
| It is about the day | Answers shuffled among groups of the same date | p .014 |
| | The same, within date and activity | **p .06** |
| It is about the recording played | The same, within the played recording | p .04 |

**Alertness stays open.** We made up penguins with no link between answer and approach, but with a hidden alertness that drives both. A middling one gives an excess as large as ours in 13% of tries, a strong one in 92%. Head lifting is only a rough sign of it, so holding it equal does not settle the matter.

**Without the clock, the groups that noticed the sound differ little.** The authors read a lifted head as a sign that the sound was detected. The plain shares:

| | Answered, share that came | Silent, share that came | p |
| --- | ---: | ---: | ---: |
| Lifted a head at some time | 14 of 42 (33%) | 3 of 13 (23%) | .73 |
| Never lifted a head | 5 of 34 (15%) | 1 of 50 (2%) | .04 |

So part of the plain difference between 25% and 6% may only mean that many silent groups did not hear or notice the call. The rows above, which use the times, still show the link among groups that lifted a head. With 13 silent groups neither view is firm.

**Most of it happened during the sound or just after.** By 7 seconds 11 of the 23 approaches and 63 of the 76 answers had begun, by 10 seconds 15 and 73. A second or third played call could fall between an answer and an approach and set off the latter. The 8 later approaches speak against this as the whole story, but they are few.

**That the answer comes first is weak evidence by itself.** Penguins call sooner than they swim: half of all answers begin within 2.9 seconds, half of all approaches within 8. This is why the test compares with groups still waiting. The mirror test (does an approach foretell an answer?) has too few late answers to tell anything, as the plan said.

**The link is mostly quick** *(after the score)*. 9 of the 17 approaches began 1 to 5 seconds after the answer. That fits one burst of excitement that brings out both, as well as an answer followed by a move.

## Why did the forecast fail?

At 5 seconds many groups had not made up their minds. Of 83 still silent, 8 came later, close to the share of the 48 that had answered (7). Four of these 8 answered just after the mark and only then came. *After the score*, at 8 seconds, it is 2 of 69 against 9 of 58, and the forecast gains 3.5%. We chose that moment after seeing the data, so it counts as a lead, not a result.

**The failed forecast says little either way.** With a true link of this size it would have improved in 63% of made-up trials. A result as low as ours came up in 8% of trials with such a link and in 12% with no link ([output](../../experiments/penguin-answer/review.txt)). So it counts slightly against the link, and we have not shown a forecast.

## How this stands beside geese and whales

| | Did the move, after an answer | after silence | Error taken off on unseen dates |
| --- | ---: | ---: | ---: |
| [Geese](https://github.com/DenisSergeevitch/whales2human/pull/2755): neighbour flies along | 74% (17 of 23) | 16% (5 of 32) | +23% (−9 to +50) |
| Penguins: group comes, answered at any time *(after the score)* | 25% | 6% | +2.1% |
| Penguins: group still to come at 5 s *(planned)* | 15% | 10% | −2.0% (−6.5 to +0.5) |
| Sperm whales: did a companion just move? ([T-2544](../failed/companion-gain.md)) | | | +0.5% (−1.5 to +2.6) |

The geese are counted here without five neighbours that turned out to be mate or family. With them it was 79%, and the +23% is from that count. Our plan took its yardstick, "half the geese's link", from the older count. With the newer one, half would be 1.4 instead of 1.5 as a logarithm. That yardstick served only the rule for a "no", so the yes does not depend on it.

The whale line is about moves, not calls. **The lesson:** a link can be clear in a planned test and still add next to nothing to a forecast, when the move is rare. A whale study that looks only at forecast gain could miss a link like this one.

**How much data does it take?** *(After the score.)* If new dates were like these, 6 dates would give a yes in 40% of tries, 8 in 80%, 12 in 95%. This rests on our own 12 dates and is likely too rosy.

## Limits

- **The unit is the group.** The times belong to the first bird that called and the first that swam. These may be two birds. Of the 15 single birds 14 answered, 4 of them came, and the one silent bird stayed.
- "Came" means towards a boat with a loudspeaker, seen by eye on video. A faint answer far off could be missed by the microphone and count as silence.
- **Seven rows of the table contradict themselves.** We followed the authors' yes-or-no columns, which give their published 76 and 23. Read the other way, the link stays:

| Rows, by number of the experiment | Other reading | Had answered | Expected | Link | p |
| --- | --- | ---: | ---: | ---: | ---: |
| 25, 53, 129 (silent), 80, 130 (answered): "did not come", yet with a time of approach, duration and distance 0 | they came | 19 of 28 | 10.9 | 3.5 times | .004 |
| 160 (came), 136 (stayed): "no answer", yet with a time of answer, and fewer calls than before | they answered | 18 of 23 | 9.0 | 6.0 times | .001 |
| All seven | both | 20 of 28 | 11.1 | 4.0 times | .004 |

- We do not know whether the people who timed the answers knew which groups came.
- 23 approaches in one bay in one month. No group came to the control sound, so the link cannot be compared between call and control.
- Wind is not in the table. The authors went out only in light wind.

## What next

The authors' films of the 23 approaches could show whether **the bird that called is the bird that swam**, and whether it had turned towards the boat before it called. That would separate an answer from mere alertness. For whales: a played call to many listeners of known identity, with the answer and the next move timed for each animal.

## Checks

A second agent of the same model wrote [its own program](../../experiments/penguin-answer/check_second.py) from the words of the plan. It found the same 19, 57, 4 and 59, the same 17 against 8.9, p .001, and the same forecast. It also reran all programs with identical output and tried to break the result. The first author's [plain recount](../../experiments/penguin-answer/check.txt) agrees. **No person has checked this page.**

## Corrected after review

24 December 2026. The planned numbers and the verdict are unchanged. The first version of this page

- spoke of "a penguin's call" and did not say that it was played three times over 7 to 10 seconds;
- said that "silent" means no call was caught, which is wrong for two groups;
- did not mention the seven rows that contradict themselves. The plan says "no time is missing", which is true, but it missed these;
- did not show the plain shares by head lifting, nor name "did not notice the sound" as a rival;
- quoted only the friendly half of the trials about the failed forecast;
- gave three shuffles one-sided (.006, .025, .022). Two-sided, the one within date and activity is just above .05;
- used the count of geese from before that page's own correction.

## Replay

Download `Data02_AfricanPenguins_playbacks_data.csv` from [Zenodo 21376649](https://doi.org/10.5281/zenodo.21376649) ([S2765P](../../SOURCES.md#s2765p-african-penguins-and-played-calls), CC BY 4.0; the program checks the SHA-256). Python with numpy, seconds to two minutes each:

```sh
cd experiments/penguin-answer
python3 -I penguin.py Data02_AfricanPenguins_playbacks_data.csv score     # output.txt
python3 -I after.py Data02_AfricanPenguins_playbacks_data.csv penguin.py  # after.txt
python3 -I check.py Data02_AfricanPenguins_playbacks_data.csv             # check.txt
python3 -I check_second.py Data02_AfricanPenguins_playbacks_data.csv      # check_second.txt, needs scipy
python3 -I review.py Data02_AfricanPenguins_playbacks_data.csv penguin.py  # review.txt
python3 -I penguin.py Data02_AfricanPenguins_playbacks_data.csv trial 1000 # trial.txt
```
