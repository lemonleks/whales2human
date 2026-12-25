# T-2822 · Do our visitor rules see porpoises give way to dolphins? Three do, the fourth cannot be trusted here

**Three of our four rules see it.** Bottlenose dolphins off northeast Scotland [kill harbour porpoises](https://doi.org/10.1098/rspb.1996.0043), and [a published study](https://doi.org/10.1111/mms.12839) hears fewer porpoises around the time dolphins come. We ran four rules of this project on that sea. They had mostly said "no" or "cannot tell" for whales. After dolphins had left, three rules heard porpoises in 44 to 56% fewer 5-minute pieces of time than expected.

**The fourth also printed "fewer" (35%), but only because of hours in which dolphins were clicking.** In its hours without dolphins 13% are missing, and the range includes zero. Porpoises may be hidden or misnamed while dolphins click.

**A loss this large is usually caught, a smaller one mostly not.** In seas like this one T-2769 would print a loss in about 90 of 100 cases, T-2752 in 80, the other two in 70 to 75. If only half of the visits matter, it is 24 to 32. Then they mostly say "undecided", and a wrong "no" is rare (at most 1 in 100).

**Does our mirror in time throw a true reaction away? Open.** We feared that porpoises hear dolphins hours before our recorder does and are gone too early for our rules. This sea does not test it: over the three hours before the first dolphin click 16% are missing, and the range includes zero (10% more to 37% fewer).

**This says nothing about sperm whales themselves.** It shows that the arithmetic can catch a strong loss between two toothed whales.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2822](https://github.com/DenisSergeevitch/whales2human/pull/2822) · 25 December 2026, corrected the same day after a review · [plan, public before the score, with later notes](../../experiments/porpoise-dolphins/plan.md) ([first version](https://github.com/NikitaZhidkov/whales2human/blob/f7851d3db/experiments/porpoise-dolphins/plan.md), f7851d3db) · [score](../../experiments/porpoise-dolphins/results/score.txt) · [replay](../../experiments/README.md#t-2822-porpoises-and-dolphins)

## Whose finding is what

- **Dolphins kill porpoises:** [Ross and Wilson (1996)](https://doi.org/10.1098/rspb.1996.0043). Of the porpoises found stranded around this firth, 63% had died of injuries that match dolphins.
- **Porpoises are rarer around dolphins:** [Williamson and others (2022)](https://doi.org/10.1111/mms.12839), same firth, summers 2009 to 2011. Porpoises became rarer from a day before dolphins were heard, most steeply two to three hours before, and were rarest one hour after. By our reading of their figure 4 they were back two to three hours later. The authors suggest that porpoises notice dolphins and avoid them. They do not prove it: the two species "may simply be independently responding to different dynamic habitat variables".
- **The recordings** are from 2013 and 2014, by [Graham and others (2017)](../../SOURCES.md#s2822g-porpoises-and-dolphins-in-the-moray-firth), who studied pile driving. They are free to use (CC0).
- **Close to our next step:** a Danish team counts porpoise minutes half an hour before, during and half an hour after dolphin clicks ([Filatova and others 2026](https://orbit.dtu.dk/en/publications/are-porpoises-sexist-effects-of-dolphin-sex-on-porpoise-avoidance/), an abstract without the result). An [abstract of 2024](https://orbit.dtu.dk/en/publications/harbour-porpoise-displacement-by-a-bottlenose-dolphin-in-southern/) says that porpoises avoided waters where one dolphin lived and came back after it left.

Ours is the test of the rules. [T-2797](https://github.com/DenisSergeevitch/whales2human/pull/2797) (open) did the same with narwhals near a ship: one of four rules saw a known loss. It found first that these rules miss animals that stop early. [T-2794](https://github.com/DenisSergeevitch/whales2human/pull/2794) (open) tried porpoises and ships and had no usable reaction.

## The data

29 click recorders on the sea floor, 233 dates, July to October, 06:00 to 18:00 only. A table lists when each species was heard. We cut time into pieces of 5 minutes. A piece has porpoises or not. One porpoise or ten count the same.

T-2752, T-2769, T-2672 and our own curve (question 2) score only time without dolphin clicks. **T-2757 does not.** It scores the two clock hours after the first hour with dolphins, whether they are still there or not.

## Question 1: do the rules see it?

"Missing" means: porpoises were heard in that much less of the scored time than at the same recorder and time of day on other days with a similar start. It is not a number of animals. "Mirror" is the same count with time turned round. A minus means more than expected.

| Rule | Visits scored | Missing | Range (95%) | Mirror | Answer of the rule |
| --- | ---: | ---: | --- | ---: | --- |
| [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752), 15 to 135 min after the last dolphin click | 89 | **47%** | 18 to 63% | −19% | fewer |
| [T-2769](https://github.com/DenisSergeevitch/whales2human/pull/2769), 15 to 75 min after it | 246 | **56%** | 37 to 72% | −8% | fewer |
| [T-2672](../failed/killer-whale-visits.md), first three hours without dolphins | 252 | **44%** | 28 to 57% | +12% | yes |
| [T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757), two hours after the **first** hour with dolphins | 97 | 35% | 10 to 57% | −40% | fewer, perhaps only hidden |

By the plan "the rules see it" needed two of four. That holds with the first two alone.

**Why T-2757 does not count here** ([output](../../experiments/porpoise-dolphins/results/after_review.txt)):

| T-2757 | Visits | Missing | Range (95%) |
| --- | ---: | ---: | --- |
| Only scored hours without dolphins | 90 | 13% | −16 to 39% |
| Visits with dolphins in a scored hour | 44 | 63% | 35 to 92% |
| Visits with none in either | 53 | 2% | −41 to 31% |

Its own answer, "perhaps only hidden", says the same. It does not prove that nothing happened: porpoises may well stay away just while dolphins are there. Without the three recorders whose encounters overlap in the table (1, 117 and 124) its loss is 17% (−29 to 56), and the other three rules still print a loss.

**What we changed in the rules.** T-2752 and T-2769 ran with their constants as they are (T-2769 without its second visitor). In T-2672 the pause that ends a visit went from 12 to 3 hours, in T-2757 the window from 4 to 2 hours, because a day here has only 12 recorded hours.

**Few visits meet the conditions.** T-2752 scores 89 of the 2,707 visits that last at least two pieces. Of the others, 1,467 lie too near the start or end of the recorded day, 1,075 had no porpoise in the two hours before, and 76 had too few days to compare with.

**T-2672 hangs on a choice.** We left out the 13 days with loud pile driving.

| Days used | T-2752 | T-2769 | T-2672 | T-2757 |
| --- | --- | --- | --- | --- |
| Planned: without 13 days | loss, 47% | loss, 56% | loss, 44% | loss, 35% |
| All days | loss, 47% | loss, 52% | **undecided**, 34% | loss, 29% |
| Without all 64 days with any pile driving | loss, 38% | loss, 51% | **undecided**, 39% | **undecided**, 40% |

Each "undecided" here comes from the mirror alone: the loss is there, but no longer surely larger than its mirror.

### How often would they catch it, and how small a loss?

**The full loss.** We drew the weeks of the real table again, 1,000 times, and ran each rule. This takes the loss we saw as the true one. We made this check after the review. The two numbers come from [our program](../../experiments/porpoise-dolphins/results/after_review.txt) and [the reviewer's](../../experiments/porpoise-dolphins/results/review_check.txt).

| | T-2752 | T-2769 | T-2672 | T-2757 |
| --- | --- | --- | --- | --- |
| Prints a loss | .77 / .82 | .89 / .92 | .68 / .70 | .76 / .74 |
| Stopped by the mirror alone | .04 / .01 | .11 / .08 | **.30 / .28** | .06 / .07 |

Our mark for "seen" was 80%. Only T-2769 is clearly above it.

**A smaller loss.** Real visits mixed with visits of nobody, same number scored, 200 draws ([output](../../experiments/porpoise-dolphins/results/mix.txt)). Share of draws with the answer "loss" / with "no":

| Share of real visits | T-2752 | T-2769 | T-2672 | T-2757 |
| --- | --- | --- | --- | --- |
| Three quarters | .63 / 0 | .74 / 0 | .55 / 0 | .50 / 0 |
| Half | .32 / 0 | .29 / 0 | .28 / .01 | .24 / .01 |
| A quarter | .10 / 0 | .05 / 0 | .07 / .04 | .07 / .05 |
| None | .04 / 0 | 0 / .01 | .01 / .35 | .03 / .08 |

**So with 90 to 250 visits a loss of about half is usually caught, a loss of a quarter mostly not.** Our whale pages scored 85 to 752 visits, but whales come in other patterns, so these shares cannot be carried over.

This second table was also made after the score. The [planned mixing](../../experiments/porpoise-dolphins/results/thin.txt) was faulty for three rules. It moved each visit twice, and the extra visits used up the comparison days of the real ones. It gave .03, .40, .07 and .07 at one half.

## Question 2: is a true reaction thrown away?

Here we count every arrival, 2,206 on 225 dates, whether porpoises were there before or not. The comparison has the same hour **and the same state of the tide**, since the two species may like different tides.

| Time | Missing | Range (95%) |
| --- | ---: | --- |
| 3 to 2 h before the first dolphin click | 8% | −26 to 34% |
| 2 to 1 h before | 8% | −19 to 30% |
| 1 h before | **30%** | 4 to 50% |
| 1st hour after the last click | **61%** | 49 to 72% |
| 2nd hour | **40%** | 21 to 57% |
| 3rd hour | 27% | −6 to 53% |
| **Planned: 3 h before** | 16% | −10 to 37% |
| Planned: the same hours a day earlier and later | 9% | −17 to 32% |
| **Planned: difference of the two** | 7% | −6 to 18% |
| **Planned: 2 h after** | **51%** | 38 to 63% |

- **The loss after dolphins is there.** That was the condition for question 1.
- **An early loss is not shown.** It needed a range above zero in the three hours before and more missing than a day away. Neither holds. A loss of a third is not ruled out, so this does not contradict Williamson and others. The ranges are wide, because porpoises come in bursts of days.
- **So the real data do not test the mirror or the choice of visits.** In the planned count the mirror stopped no rule. In both other choices of days it alone stopped T-2672. We cannot say if it was right to.

**Where dolphins were heard 1 to 5 km away but not here**, nothing clear is missing: −11% in the three hours before (−43 to +18%), 6% in the two hours after (−24 to +35%).

### Seen only after the score: the loss begins in the last half hour

In steps of 10 minutes, the share missing in the last hour before the first dolphin click is 20, 14, 16, 26, 37 and **63%**. In the first 10 minutes after the last click it is 83%. In the whole last hour, 22 points more are missing than in the same hour a day away (8 to 35).

So porpoises may leave before our recorder hears dolphins, but by minutes, not hours. **Two cautions.** We picked this window after seeing the table. And right beside dolphin clicks the sorting program itself may drop porpoises (next section). It needs new recordings.

### What made-up tables say

From before the score, 60 tables a row. Dolphin visits were moved to times without dolphins, and then all porpoises were taken away at half of them.

| Porpoises gone from | "Loss" printed by T-2752, T-2769, T-2672, T-2757 | Stopped by the mirror alone |
| --- | --- | --- |
| the first click | .43, .67, .53, .25 | .23, .23, .22, .23 |
| 1 h before | .18, .13, .28, .18 | .17, .23, .42, .13 |
| 3 h before | **.02, .02, .03, .18** | .08, 0, .15, .07 |
| never (nothing planted) | .03, .05, .03, .02 | .05, .02, .03, .05 |

**If a reaction did start three hours early, three of the four rules would miss it. The main cause is not the mirror but the choice of visits.** The rules use only visits with porpoises heard just before. If porpoises had left early, those visits are never looked at. The mirror costs something too: it is a rough number and stops about a fifth of tables even when the reaction starts on time. It also earns its place. When the two species only like different tides, it stops 10 to 20% of tables that would otherwise be false alarms.

## Attempts to break it

| Suspicion | Check | Result |
| --- | --- | --- |
| **The sorting program does not name both species in one minute** | time from one to two hours after the last dolphin click, T-2752 | still 48% missing (22 to 63) |
| Dolphin clicks taken for porpoises just before a visit | first version: only visits with porpoises more than 15 min before the first dolphin click | T-2752 45% (85 visits), T-2672 38% (167), T-2757 38% (90): same answers. **T-2769 becomes "undecided"**: 55% missing (36 to 73, 236 visits), but its mirror reads −138% (77 visits) and stops it. We think the choice of visits makes that mirror, see below |
| The same | second version: porpoise pieces within 15 min of dolphins struck out | T-2752 45%, T-2769 55%. Struck out only before dolphins: T-2672 44%, T-2757 35%. Same answers |
| Different tides | tide matched or not | 51% and 46% missing after |
| Pile driving | without all such days in 2014 | 47% |
| One summer | 2013, 2014 | 40% (17 to 58), 62% (48 to 77) |
| One recorder or week | each left out | 44 to 53%, 50 to 56% |
| Overlapping encounters | without recorders 1, 117 and 124 | 36%, 52%, 27%, 17%. T-2757 is no longer a loss |
| A slip in the program | [the reviewer's own program](../../experiments/porpoise-dolphins/review_check.py), no shared code | same visits and losses for all four rules and the own curve |

**Why the mirror of T-2769 fails in the first version.** The mirror looks at 15 to 75 minutes before the first dolphin click. The first version keeps only visits with porpoises 15 to 120 minutes before it. So at many mirrored visits porpoises are there only because we chose the visits that way. In 20 made-up tables without any reaction the mirror of T-2769 reads −5% with all visits and **−126%** (−202 to −83) with this choice, while the loss after dolphins stays at 0 to 1% ([output](../../experiments/porpoise-dolphins/results/mirror_choice.txt)). So the "undecided" says nothing against the loss. By the letter of the rule it stands. (First version added on 25 December 2026 after a review by @DenisSergeevitch; until then the table showed only the second.)

**The sorting program.** For the successor of this recorder [Cosentino and others (2024)](https://doi.org/10.1121/10.0025304) found "virtually no detections of both species" in the same minute, against 10% of minutes when the two species were searched one after the other. Whether the older C-POD used here does the same is not tested there. In our table 0.7% of porpoise encounters overlap a dolphin encounter, against 3.0% when the porpoise table is moved by some days. Real avoidance would do that too. This fault can explain T-2757. It cannot reach T-2752 and T-2769, which start 15 minutes after the last dolphin click, unless dolphins stay on unnoticed.

**What stays open:** something that changes within hours, such as fish, and suits one species and not the other. These recordings cannot tell that from fear. For question 1 it does not matter: the loss is in the table, and the rules find it.

## Predictions

| | Predicted | Came out |
| --- | --- | --- |
| 2 h after | 45% (30 to 60) | 51% |
| 3 h before | 25%, more than a day away | 16%, not shown to be more |
| Rules that print a loss | one of four | **four**, three of them in time without dolphins |
| Stopped by the mirror alone | none or one | none |
| Loss in the chosen visits | under half of the full loss | **about the same** |
| Dolphins 1 to 5 km away | range includes 0 | yes |

## What follows for our pages

- **A "no" gains a little weight, against strong reactions only.** On a table like this one a loss of half would not have been called "no".
- **An "undecided" is not a hint of calm.** It is the usual answer when half of the visits matter.
- **T-2757's answer is best read in its hours without boats,** which its program already prints.
- **A suggestion:** pages that use only visits with whales before should also show *all* visits, and the last hour before the visit in short steps. No page was changed. T-2672 gets no note, because the plan tied one to a clear answer to question 2.

## Limits

- Porpoises click almost always, flee fast and are heard within a few hundred metres. Sperm whales are heard over kilometres and dive for an hour.
- Missing can mean silent or gone.
- No nights. Encounters already under way at 06:00 are not in the table.
- How pauses were joined into one encounter is not in the main text of the paper. [A later paper of the group](https://doi.org/10.1038/s41598-019-38900-4) uses 10 minutes.
- The plan left out constants of the rules and described T-2672 wrongly. By its wording T-2672 scores 188 visits, not 252, and misses 40% (23 to 57). They are now [listed there](../../experiments/porpoise-dolphins/plan.md#notes-of-25-december-2026-after-the-score-and-an-independent-review).
- One agent did the study and another agent of the same model reviewed it. No person has checked plan, programs or page.

**Next test:** the same 10-minute steps on click recorders with nights, with the last half hour fixed in advance and porpoises and dolphins searched for one after the other. If the loss begins only at the first click there, the early start is refuted.

## Corrected on 25 December 2026, after the review

- **"All four rules see it" is now "three".** T-2757's loss comes from hours with dolphins in them.
- "We score only time without dolphin clicks" was wrong for T-2757.
- "Neither safety check did harm here" is gone. Without an early loss the real data cannot show that.
- "They catch a loss of this size" had no number behind it. Now it has.
- The rival of the sorting program, the study on killed porpoises, the Danish work and the doubts of Williamson and others were missing.
- "Fewer porpoises" is now "porpoises in fewer pieces of time". The last hour is compared with the same hour a day away (22 points), before with three hours (20 points).
- One check had two versions and the page showed one. The first, in which T-2769 becomes "undecided", now stands [in the table](#attempts-to-break-it). @DenisSergeevitch asked for it.

The planned score and its output did not change.
