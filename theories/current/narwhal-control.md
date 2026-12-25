# T-2797 · Would our rules notice narwhals that are known to stop hunting near a ship?

**One of four did, and it no longer does when one of the six whales is left out.** Tagged narwhals almost stop hunting when a ship with air guns comes near. That is [known](https://doi.org/10.1098/rsbl.2021.0220), and not our finding. We ran rules of this project on them that had said "no" or "not seen" for other whales. The loss is huge (93% of the hunting sounds gone), and still three of the four rules did not see it.

**Two weak points, both in the rules:**

- **They can score few events.** Three of the four score a whale only if it was hunting just before. Narwhals hunt in short bouts, so in made-up records *without any effect of the ship* these rules score only about 7 of 16, 4 of 18 and 3 of 22 events. Here it was 4, 2 and 2. The reaction itself takes away only a few.
- **The ship rule ([T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706)) also asks that more be missing after the ship than before it.** In made-up records this keeps it from seeing a whale that stops while the ship is still coming, however many ships there are.

**How small a loss would they see?** With as many ships as here, not even this one safely. With eight times as many, two rules see it, and none reliably sees half of it.

**Mixed with other whales, a reaction gets harder to see.** A recorder hears near and far whales together. In made-up records with eight times as many ships, the boat rule (T-2757) sees the loss in 99% of sets with one whale in the table, 74% with three and 26% with six.

**What this means here:** a "no" from one of these recorder rules speaks against a reaction that empties the *whole* table. It says little about the one whale that was near. This is a limit of these rules, not of recorders: [others have seen narwhals fall quiet near ships](#what-it-does-not-show) on recorders, with other methods.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2797](https://github.com/DenisSergeevitch/whales2human/pull/2797) · 25 December 2026 · [plan, public before the score](https://github.com/NikitaZhidkov/whales2human/blob/52276de1a1eb09a6a9e078c35f330d2871799ce4/experiments/narwhal-control/plan.md) · [score](../../experiments/narwhal-control/results/score.txt) · [trials](../../experiments/narwhal-control/results/trials.txt) · [checks after the score](../../experiments/narwhal-control/results/after.txt) · [second count](../../experiments/narwhal-control/results/check.txt) · [reviewer's count](../../experiments/narwhal-control/results/review_check.txt) · [after the review](../../experiments/narwhal-control/results/corrections.txt)

Corrected on 25 December 2026 after a review by @DenisSergeevitch and one by a second agent. [What changed](#changed-after-review).

## The question

Pages here say that sperm whales did not go quiet after a ship, after pilot whales or under sonar. Is that a calm whale or a blunt tool? To find out, one runs the tool on a whale that is known to react. The project tried this three times with sperm whales and sonar ([T-89](../failed/positive-control.md), [T-478](../failed/sonar-rate.md), [T-1417](../failed/continuous-pos-control.md)) and never passed.

**The known reaction.** [Tervo and others (2021)](https://doi.org/10.1098/rsbl.2021.0220) put tags on six narwhals off East Greenland and sent a ship with air guns past them. They counted **buzzes**, the fast runs of clicks with which a whale closes in on prey. Buzzing was halved at 12 km from the ship and gone at 7 to 8 km.

**The rules.** We took the rules we found that ask for such a loss, did not find it, need only event times and counts, and have no later version. Three things were changed by a rule written down before: comparison days (these records last 4 to 8 days), the unit that is drawn again (7 periods with a ship in place of weeks), and the event (ship in sight and within 12 km). Otherwise the programs run as committed, **with two exceptions that the plan did not name:**

- **T-478 and T-89 ran without their control half.** Both can also answer "confounded", when a harmless event lowers the hunting as much. These data hold no harmless ship, so that answer could not occur. T-478's "yes" is a "yes" without that check.
- **We added a lower limit.** If fewer than two events are left for a recorder rule, our program says "nothing scored". For T-2757 it does so too if all events are from one whale, or if a side count has fewer than two. The rules themselves have no such limit.

The [plan](../../experiments/narwhal-control/plan.md#which-rules-and-why) lists the rules left out and why.

## Is the loss in our tables?

Yes. With the ship within 12 km the whales made 110 buzzes in 51 hours. At their own usual rate it would be 1,680.

| Buzzes missing | |
| --- | --- |
| **Ship within 12 km** | **93%** |
| Records with no link to the ship, 1,000 tries | −2% on average, never as much |
| Each whale alone | 65 to 100% |
| Without any one whale | 91 to 98% |
| Against the same time of day | 92% |
| Against other whales as long after release (freshly caught whales hunt little) | 91% |

So tiredness, time of day or a single whale do not make it.

## Result

| Rule | What it looks at | Events scored | Buzzing missing | Its answer | Sees it? |
| --- | --- | ---: | ---: | --- | --- |
| **T-478**, tags | every minute with the ship near | 22 of 22 | 90% | yes | **yes** |
| **T-2706**, recorder | 45 to 105 min after the closest point | 4 of 16 | 39% (before: 95%) | undecided | no |
| **T-2757**, recorder | 4 hours after the ship comes near | 2 of 18 | 100%, one whale | undecided (we print "nothing scored") | no |
| **T-89**, tags | the first 10 minutes | 2 of 22 | | not seen | no |
| T-2752, recorder | 15 to 135 min after the ship has gone | 6 of 18 | 64% (before: 64%) | undecided | not counted |

By the plan this reads **"some do"** (1 or 2 of 4). T-2752 is not counted, as planned. The plan's reason was that the known loss should be mostly over when it looks. **That reason does not hold here:** 64% was still missing in its window, and 76 to 88% between 105 and 225 minutes after the closest point. What stopped its "fewer" is the comparison with the time before, as in T-2706. It would not have changed "some do".

**With the missing rows of the table put back** ([see below](#attempts-to-break-it)):

| Rule | Answer | Events scored |
| --- | --- | ---: |
| T-478 | yes | 21 of 22 |
| T-2706 | **"no"**, wrongly | 2 of 16 |
| T-2757 | undecided (79% missing) | 3 of 18 |
| T-89 | not seen | 2 of 22 |
| T-2752 | undecided | 6 of 18 |

**T-478's "yes" is not firm.** Without the whale Siggi it is lost: one period then has 11 buzz minutes where 0.9 were expected. This is the unsteady expectation that its own page describes. In made-up records with the published loss it says "yes" in 57%.

### Why so few events count

| Rule | Events | Scored here | Scored in made-up records with no effect | with the published loss |
| --- | ---: | ---: | ---: | ---: |
| T-2706 | 16 | 4 | 6.7 | 5.6 |
| T-2757 | 18 | 2 | 4.2 | 4.0 |
| T-89 | 22 | 2 | 3.0 | 2.7 |

| Why the rest was left out | No buzz in the time before | Too few like hours to compare |
| --- | ---: | ---: |
| T-2706 | 10 | 2 |
| T-2757 | 11 | 5, with the ship back too soon, no full record or too few days |
| T-89 | 18 | 2 |

Most of the shortage is there without any ship. Far from ships, only 62%, 65% and 30% of moments have a buzz in the time just before that these rules ask for. At the ships it was 38%, 39% and 18%. The rest is lost because the records are short.

T-89's page had found the same with sperm whales: 1 of 31 scored.

### On a recorder's table

**Made-up records first,** because they can show what mixing does. Share of sets in which a rule sees the published loss, and in brackets says "no":

| | 1 whale in the table | 3 whales | 6 whales |
| --- | ---: | ---: | ---: |
| T-2757, 128 approaches | 99% (0%) | 74% (12%) | 26% (74%) |
| T-2757, 16 approaches | 34% (1%) | 16% (11%) | 12% (54%) |
| T-2706, 128 approaches | 0% (0%) | 0% (29%) | 1% (78%) |
| T-2706, 16 approaches | 1% (3%) | 3% (11%) | 4% (24%) |

**The real narwhals cannot show it.** Neither rule saw the loss even with one whale a table. We added the buzzing of other narwhals from hours far from any ship, 200 draws. The rules stay near the rate at which they raise a false alarm with nothing planted:

| | 3 whales: sees it | false alarms | says "no" | 6 whales: sees it | false alarms | says "no" |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T-2706 | 8% | 6% | 6% | 4% | 4% | 20% |
| T-2757 | 9% | 3% | 13% | 7% | 2% | 50% |
| T-2752 | 4% | 2% | 16% | 2% | 2% | 84% |

The plan calls anything below 20% **"lose it"**, and both rules that count fall there. That word promises too much: they had nothing to lose.

## Too few ships, or the rule itself?

We gave the made-up whales the published loss and up to eight times as many approaches. Share of 100 to 400 sets in which a rule sees the loss:

| Approaches | T-2706 | T-2757 | T-478 | T-89 |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 1% | 34% | 57% | 5% |
| 32 | 0% | 62% | 87% | 12% |
| 64 | 0% | 93% | 100% | 21% |
| 128 | **0%** | 99% | 100% | 29% |
| 128, half the loss | 1% | 19% | 0% | 12% |
| 128, a quarter of it | 4% | 7% | 0% | 10% |
| 16, nothing planted (false alarms) | 7% | 4% | 1% | 3% |

The rows for 32 approaches rest on 200 sets, those for 64 and 128 on 100, so give or take up to 10 points. "128 approaches" means the same 6 whales and 7 ship periods laid down eight times, with new made-up buzzing.

**The real loss was wider than the one planted here.** At 12 to 16 km 84% was missing, where the published curve has 25 to 50%. With a loss as we count it, planted by distance (100 sets):

| Approaches | T-2706 | T-2757 | T-478 | T-89 |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 1% | 46% | 53% | 11% |
| 128 | 0% | 100% | 100% | 50% |

- **T-2757 and T-478 only lack events.** With 64 approaches they see it.
- **T-2706 does not.** In 56 of 100 sets with 128 approaches, its comparison with the time before the ship is the only thing that stops a "yes". If the loss begins only at the closest point, it says "yes" in 58%. With the wider loss it is that comparison in all 100 sets.
- **On the real narwhals T-2706 failed two conditions,** so that reason alone does not explain them. One is the comparison (39% missing after, 95% before, from 4 and 3 passages). The other: without the whale Helge18 no loss is left. The planned check fits the first reason, 81% of buzzes missing 105 to 45 minutes *before* the closest point and 62% in the same span after it, but that difference could be chance: 28% of draws of the ship periods have it the other way round.
- **Half as strong a reaction is seen reliably by none of them,** even with 128 approaches (19% at best). So the smallest loss they can count on lies between half of this one and this one.

That comparison is there for a reason. Without it, T-2706 would raise a false alarm in 23% of sets in which ships come when little is hunted, instead of 6%. Dropping it is no cure.

## What a "no" is worth

| Page | Its "no" speaks against | It does not speak against |
| --- | --- | --- |
| **T-2706**, ship, 757 passages | most of the clicking that the recorder hears falling away after a ship. If the narwhals' loss had filled the table, the rule would rarely have said "no": 0 of 100 sets with 128 approaches, 3% with 16. Rarely is not never. With the missing rows put back it says "no" to these very whales, from 2 passages | the near whales stopping while others go on. With 3 or 6 whales in the table and one of them near, it said "no" in 29 and 78 of 100 sets of 128 approaches |
| **T-2752**, pilot whales | silence that lasts after they have gone | silence only while they are there. It said "no" in 98 to 100 of 100 such sets with several whales |
| **T-2757**, boats | a loss of a fifth over four hours in the whole table | one near whale among six (74 of 100 sets "no") |
| **T-478, T-89**, sonar | little. They never said "no", only "not seen" | |

A simple sum behind it: if one in *n* of the sounds comes from a whale that falls silent, the table loses one *n*th. A rule that says "no, not by a fifth" can miss every whale that adds less than a fifth.

None of these pages is withdrawn. T-2706, T-2752 and T-2757 name far whales as a limit themselves. What is new is a number for it, and the finding that T-2706 hardly ever says "yes" to a whale that reacts early.

## Attempts to break it

Chosen after the score.

- **Other distances.** If the ship counts from 8 km, or if the first day after release is kept, the answers are the same: only T-478. From 16 or 40 km T-478 loses it, and T-89 says "yes" on 2 events. We give that no weight, and it shows that T-89 has no lower limit on events.
- **Rows are missing in the published table** in three records, 19 hours in all, without a mark. We found this from the air guns, which fired for all whales at once. The plan had said that they agree throughout. Put back as holes, the count of rules stays at one, but **T-2706 then says "no", on 2 passages.** It too has no lower limit on events of its own, and ours of two lets this pass.
- **Without our own lower limit** T-2757 answers "undecided" to the real narwhals. In made-up records with the published loss it then says "yes" in 43% of sets of 16 approaches and not in 34%, and false alarms stay at 4%. The other two recorder rules move by at most one point.
- **Comparison times on 1 or 3 days instead of 2:** none of the three recorder rules sees the loss.
- **A second count** without shared code gives the same 110 buzzes, 51.2 hours and 93%, the same 50 buzz minutes against 521.7 for T-478, and the same 4 passages, 39% and 95% for T-2706. The same agent wrote it. **A reviewer's count,** written by a second agent from the plan and the rules' text, gives the same loss, the same events for T-89, T-2752 and T-2757, and the same 6 of 16 passages with a buzz before for T-2706. Every program, all trials included, was run a second time after the review and printed the same files.

**A lead, not a finding.** In the two hours before the ship was first in sight, 79% of the buzzes were already missing. In the two hours after it was last seen, 6%. The authors [saw](https://doi.org/10.3389/fmars.2021.658173) the whales swim faster up to two hours before sight. The eight spans we looked at jump about (32% more to 79% fewer), some hours belong to the same ship pass, and the ship may have come at a quiet time.

## What it does not show

- **Anything new about narwhals.**
- **What sperm whales do.** Narwhals are far shyer. Eight sperm whales [did not turn away from air guns](https://doi.org/10.1016/j.dsr.2009.02.008).
- **That recorders cannot see this.** They can. [Ewing and others 2025](https://doi.org/10.1038/s41598-025-04032-1) heard narwhal clicks less often the nearer a ship was, at one recorder site in Eclipse Sound, Canada, most clearly within 20 km in October. They fitted a model of ship distance. It had 318 ship passages in July and October of several years, 70 of them with narwhals heard. [Radtke and others 2023](https://doi.org/10.1111/mms.13028) counted fewer calls, buzzes among them, on recorders in Milne Inlet while ore ships were in line of sight. So the limits here belong to our rules and to few events.
- **A real recorder of ours.** The table holds buzzes from tags. Ordinary clicks are more frequent and carry farther, and no noise, distance or whale swimming off is included. The added whales are other narwhals from other hours. On the sea floor nobody knows how many whales are heard.
- **Much from the one score.** 16 approaches are 7 ship periods, and one pass reached four whales. The trials carry most of the weight, and they rest on our way of making records without a ship.
- **Rules with other needs.** Rules on single clicks, dives or a companion's silence could not run here.
- **Ship or air gun.** They came together. The authors [separate them](https://doi.org/10.1126/sciadv.ade0440).

## What to keep

- **Count beforehand how many events a rule can score with no effect at all.** A rule that asks for a whale active just before loses most events of an animal that hunts in bouts, and a few more if the event can be heard coming. Taking the state from hours earlier, or scoring all events, may help. We have not tried it.
- **Do not use the time before an approach as the control for an approach.** Compare each side with days without a ship. A ship that switches its sound on suddenly keeps the old control valid.
- **Give every rule a lower limit on events.** Two rules here answered from two.
- **Next to each "no" from a recorder, say what share of the whales heard would have to react.**
- **Next test:** a rule with these changes, fixed on narwhals and then run on other tagged whales with a known reaction.

## Program and data

[Commands](../../experiments/narwhal-control/plan.md#commands). [Replay](../../experiments/README.md#t-2797-would-our-rules-notice-narwhals-near-a-ship). One agent did the study, a second one of the same model reviewed it. @DenisSergeevitch read the code and the score and had not recomputed them when he wrote. No person has recomputed it.

Data ([S2797N](../../SOURCES.md#s2797n-narwhals-ship-and-air-guns)): Outi M. Tervo, Susanna B. Blackwell, Susanne Ditlevsen, Alexander S. Conrad, Adeline L. Samson, Eva Garde, Rikke G. Hansen and Mads Peter Heide-Jørgensen 2021, [Dryad](https://doi.org/10.5061/dryad.000000046), CC0. Rules: T-478 by @gulldan after @siriusfreak's [#449](https://github.com/DenisSergeevitch/whales2human/pull/449), T-89 by @siriusfreak, the others by @NikitaZhidkov.

## Changed after review

25 December 2026. The planned verdict "some do" (1 of 4), the score and every earlier output stand. The explanation changed.

| Before | Now | Raised by |
| --- | --- | --- |
| T-478's dependence on one whale stood below the table | in the first line | @DenisSergeevitch |
| "The programs run as committed" | the control half of T-478 and T-89 was not run | @DenisSergeevitch |
| T-2752 left out because the loss "should be mostly over" | still left out, but the reason was wrong here. The wider real loss stands beside the trials | @DenisSergeevitch |
| Few events "because the narwhals had often stopped by then" | mostly because narwhals hunt in bouts and the records are short | second agent |
| The comparison with the time before stops T-2706 on the real whales "too" | two conditions failed there, and 81% against 62% could be chance | second agent |
| "Mixed with other whales, the loss mostly disappears", from the real table | shown by the trials only. False alarms stand beside the real table | second agent |
| T-2706 "never said no" | 3% at 16 approaches, and once on these whales with the missing rows put back | second agent |
| "Too few to score" for T-2757 | our own limit. The rule says "undecided" | second agent |
| No study of narwhals and ships on a real recorder named | two named | second agent, and our search |
