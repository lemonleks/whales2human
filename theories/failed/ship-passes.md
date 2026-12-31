# T-2706 · Sperm whales click less in the hour after a ship has passed

**We found no sign of it.** From 45 to 105 minutes after 757 ship passages, sea floor recorders in the Gulf of Mexico counted 0.8% fewer sperm whale clicks than at the same hour on nearby days without a ship within 6 km (range 14% more to 14% fewer). By the rule fixed before the score this is a **no** to a loss of a fifth or more.

**The "no" needs both halves of the data.** One place alone, Mississippi Canyon, is undecided. The other three alone say no, but there, taken together, the click finder probably takes some ship noise for clicks. It rests on 39 passages, and nobody has listened. We see no sign of such false clicks in the hour we scored. At the worst end of both ranges a loss of about 23% could still hide there.

**A smaller loss is not excluded.** With as many passages as we have, a loss of 12% would be called a loss in only 18 to 26% of cases, one of 23% in 69 to 85%.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) · 24 December 2026 · [plan, public before the score](../../experiments/ship-passes/plan.md) · [score](../../experiments/ship-passes/results/score.txt) · [checks after the score](../../experiments/ship-passes/results/after.txt) · [reviewer's count](../../experiments/ship-passes/results/check.txt) · [one row per passage](../../experiments/ship-passes/results/rows.csv) · [commands](../../experiments/README.md#t-2706-ship-passes)

**29 December follow-up.** A [passage membership audit](../../experiments/gulf-ship-passes-mirror/README.md) finds 689 passages with both directions among 843 in the exported rows. Restriction to those passages changes the after-minus-before contrast from −1.84 to +3.69 percentage points. The week interval for the membership contribution spans −12.57 to +0.93 points. The shared sample requires clicking after closest approach.

## The question

Ships report their position by radio, so their passage is dated to a few minutes. If whales go quiet after it, we would know how much a known disturbance changes what one recorder hears.

A passage is a ship that comes within 6 km at 5 knots or more, with no other within 2 hours. We compare the clicks after it with times 2 to 30 days away, at the same hour, that began with about as many clicks and had no ship within 6 km for 2 hours on either side. Ships farther out, or slower than 5 knots, count as no ship.

## Earlier work

Our plan says that we found no published test with tracked ships and sperm whale clicks over the hours after. That missed some. The independent review found three more. We know all but the first of these studies from abstracts and extracts only:

| Study | Place | What they report | With ours |
| --- | --- | --- | --- |
| [Azzara, von Zharen and Newcomb 2013](https://doi.org/10.1121/1.4828819), named in the plan | Gulf of Mexico, 27 ships known by ear | 23% fewer clicks in the 35 minutes after than in the 35 before | differs |
| [Maya Chouinard 2024](https://scholar.acadiau.ca/node/4326), honours thesis, Acadia University | Baffin Bay, tracked ships, glider | no significant difference before, during and after ship noise | agrees |
| [Justine Girardet and Hervé Glotin 2026](https://hal.science/hal-05848638v1), preprint | off Port-Cros, France, tracked ships | fewer detections near ships, for cargo ships up to about 3 hours after | differs |
| [Kimberly Franklin 2025](https://hdl.handle.net/10222/85507), master's thesis, Dalhousie University | Baffin Bay and Davis Strait, sonar trials | sperm whales reacted to vessel and echo sounder noise, and feeding buzzes stopped for more than 4 hours | differs, but buzzes are not in our tables |
| [Marina Bozinovic 2024](https://scholarworks.calstate.edu/downloads/3r0752545), master's thesis, San Francisco State University, named in the plan | off California, drifting recorders | chance to hear sperm whales 15% lower after loud sound events | a loss this size would often be missed here |

So we add places, many more passages and a comparison with other days. We do not settle the disagreement.

## Planned result

| | Passages | Clicks missing | Range (95%) |
| --- | ---: | ---: | --- |
| **45 to 105 min after the ship** | 757 | **+0.8%** | −14.4 to +14.0% |
| Mirror: the hour before the ship | 775 | +2.7% | |

A minus sign means more clicks than expected. The program printed every planned line except three, which came only after a fix ([below](#program-and-data)).

| Recording | Passages | Clicks missing |
| --- | ---: | ---: |
| Mississippi Canyon (MC) 2015 | 123 | +8.4% |
| MC 2016 | 35 | −20.5% |
| N 2015 | 116 | +1.7% |
| S 2015 | 135 | −20.3% |
| W 2015 | 210 | +7.1% |
| S 2016 | 138 | −5.3% |

Reported without a verdict, as planned:

- **How long?** None of the seven steps of 15 minutes from 15 to 120 minutes shows a loss. They lie between −1.0 and +2.7%.
- **Silence.** The share of 5-minute pieces with any click is the same (−0.2%, range −3.7 to +3.3%).
- **No whale before the ship.** After 265 such passages 37% fewer clicks came than expected (+4 to +63%). The mirror shows even more, 53%, so we do not take this for an effect of the ship.
- **Ships of 100 m or longer:** 173 passages, +4.4% (−18.9 to +24.5%). Undecided.
- **Within 3 km:** 376 passages, +3.8% (−15.9 to +20.8%). Undecided.
- **Fishing vessels:** none among the lone passages, so nothing can be said about them.

**Three rules of the program are missing in the plan's text.** Comparison times are taken every 10 minutes. Each comparison time counts the same, not each day. In 2016 they come only from months with ship tracks. The reviewer wrote a second program from the text and got 759 passages and +2.6% (−9.9 to +14.4%). With each day counting the same it is +4.2% (−7.6 to +15.8%). Both are "no".

## Are the times right?

Asked by [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/2706#issuecomment-8043588660) and [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/2706#pullrequestreview-6499244842). All of this was chosen after the score.

**Holes in the radio reception.** Nearly half of the passages lie in a hole, where we drew a straight line. Those times are as good as the others. At MC in 2015 the authors of the table cut out minutes with ship noise, which gives a second clock:

| Ships within 2 km, MC 2015 | Ships | Cut-out within 20 min | Middle half of the matches |
| --- | ---: | ---: | --- |
| Full track | 79 | 77% | −2 to +2 min |
| Over a hole | 68 | 81% | −2 to +2 min |
| Two or three days off | | 4 to 6% | |

None of the 68 had its nearest cut-out 20 to 90 minutes away. In 2016 hardly any ship was cut out (5 of 27 and 3 of 21), so that year shows nothing.

| Planned score for | Passages | Clicks missing | Range |
| --- | ---: | ---: | --- |
| All, as planned | 757 | +0.8% | −14.4 to +14.0% |
| Full tracks alone | 407 | +0.4% | −18.9 to +18.6% |
| Over a hole alone | 350 | +1.3% | −17.8 to +18.3% |

**The clock of the second table** (N, S and W). Its readme and its [data page](https://data.griidc.org/data/R4.x261.000:0022) both say "UTC (GMT)", the same as the ship tracks. The false clicks below agree. After an hour without clicks, 41% of the 5-minute pieces within 15 minutes of a ship hold a click. With the clock wrong by up to 12 hours, in 48 steps, the highest is 23% and the usual one 14%. This holds for the three places together. N alone has only 5 such passages and shows nothing. @DenisSergeevitch had asked for the clock and the checksum to be settled before the score. The score had already run, so both were settled after it.

## Are ships counted as clicks?

@crimeacs warned that a program may take ship noise for clicks. It probably does, at N, S and W taken together. These passages had no click from 105 to 45 minutes before the ship:

| Time from the closest approach | N, S, W: pieces with a click | without a ship | MC: pieces with a click | without a ship |
| --- | ---: | ---: | ---: | ---: |
| −45 to −15 min | 9% | 8% | 2% | 2% |
| **−15 to +15 min** | **40%** | **12%** | 7% | 4% |
| +15 to +45 min | 25% | 15% | 7% | 7% |
| +45 to +105 min, the hour scored | 23% | 20% | 9% | 10% |

39 passages at N, S and W, 122 to 226 at MC. At MC the authors had already cut out the loudest ship minutes, so only 122 of 226 passages can be checked next to the ship. The hour scored has all 226. Whales that start to click just as a ship comes would look the same. We think noise is more likely, but nobody has listened. This was checked after the score. The 39 passages are too few to say it of each place: 21 are from S in 2015, 11 from S in 2016, 4 from N and 3 from W ([rows](../../experiments/ship-passes/results/quiet.csv)). The first version stated the false clicks as a fact, and @DenisSergeevitch [asked for "probably"](https://github.com/DenisSergeevitch/whales2human/pull/2706#pullrequestreview-6501292603).

**Could false clicks hide a real loss?** If these are false clicks, near the ship they come to 5.6 per 5 minutes. In the hour we scored we find 0.4 fewer than without a ship, range about −3 to +3. We took 23% of the clicks away after the real passages and added false ones at N, S and W:

| Taken away | False clicks added per 5 min | Loss measured | Answer in 100 tries |
| --- | ---: | ---: | --- |
| 23% | 0 | 24% | yes 100 |
| 23% | 2 | 19% | yes 40, undecided 60 |
| 23% | 4 | 15% | undecided 100 |

None of these tries said "no". To bring a loss of 23% down to the 0.8% we saw, ships would have to add about 10 false clicks per 5 minutes an hour after they have gone, nearly twice what they add when closest. That is unlikely. But take both ranges at their worst end. For all places together that is 14% and about 7%, just over a fifth. For N, S and W alone it is 10% and 13%, about 23%.

These tries start from the real passages, so they show how the rule reacts, without the luck of which weeks were recorded.

## A second reading on other years

@crimeacs [asked the same question](https://github.com/DenisSergeevitch/whales2human/pull/2706#issuecomment-8049115006) of other recordings: NOAA's deep recorders in the Gulf, 302 days from 2018 to 2020. The measure is another one, half-minutes with a steady click train, probably of sperm whales. The hour after the ship is the same.

| Ship came within | Passages | Trains missing | Range (95%) |
| --- | ---: | ---: | --- |
| 2 km (the planned line) | 68 | −10% | −85 to +40% |
| 6 km | 231 | +12% | −22 to +43% |
| Here, 6 km | 757 | +0.8% | −14.4 to +14.0% |

Both of the new lines are undecided. **They neither support nor weaken our "no":** a loss of a fifth fits inside both ranges. The numbers are those of the [output](https://github.com/crimeacs/whales2human/blob/f8a5fa3680e36f1d24f859d9e1b13ad62daf75a9/experiments/gulf-train-checks/ships.txt) that goes with the comment. We did not run it again. The plan was written before the result, but in a place that is not public, as @crimeacs says.

**The trains may include pilot whales.** *Corrected 25 December 2026, after the review by @DenisSergeevitch.* @crimeacs added this to the [comment](https://github.com/DenisSergeevitch/whales2human/pull/2706#issuecomment-8049115006) and [corrected it](https://github.com/DenisSergeevitch/whales2human/pull/2706#issuecomment-8060119110) the same day. The same rhythm rule was run off Madeira on [recordings where people saw the animals](https://doi.org/10.5281/zenodo.17952229). It accepted steady trains of short-finned pilot whales on 2 of 6 days (7 of 76 half-minutes) and none of Risso's dolphins. We first gave 3 of 6 days, 9 of 76 half-minutes and 1 of 2 days with Risso's dolphins. The trains taken out are very likely a boat's echosounder. Of the 7 left, 3 are high-pitched and 4 unclear, and 4 are picked out of a faster train, against 61 of 900 trains in an earlier Gulf sample. So a steady rhythm alone does not name a sperm whale, though this rests on two days, fewer than the three @crimeacs had set as the mark for a bad rule. We did not check it, and our main result does not depend on it.

## What could this study detect?

The [trials in the plan](../../experiments/ship-passes/plan.md#can-the-test-see-it-can-it-be-fooled) used about 920 made-up passages and gave 96% for a loss of 23% and 43% for one of 12%. The plan warned that the real power is lower. We now drew the weeks of the 757 real passages again and took clicks away:

| Taken away | Called "yes" | Called "no" | Reviewer's program: "yes" | "no" |
| --- | ---: | ---: | ---: | ---: |
| 12% | 19 to 26% | 22 to 31% | 18% | 29% |
| 20% | 56 to 60% | 2 to 4% | 72% | 2% |
| **23%** | **69 to 73%** | 0 to 1% | **85%** | 0% |
| 32% | 95% | 0% | 99% | 0% |

So the test usually finds a loss of a quarter, and rarely calls a loss of a fifth a "no". Our two figures are with and without putting the small loss we saw back first. The reviewer's program finds more because its range is narrower.

## Other attempts to break it

Chosen after the score, all in [after.txt](../../experiments/ship-passes/results/after.txt).

- **Near the ship clicks do fall.** Within 3 km at N, S and W the table holds 25% fewer in the first 15 minutes after the closest approach (10 to 39%). From 15 minutes on nothing is missing. Noise that hides clicks explains this as well as silence does.
- **The comparison of 2001 does not repeat.** 35 minutes after against 35 minutes before: 1.04 at N, S and W (0.96 to 1.11), and 1.08 (0.95 to 1.22) at W, which stood about 1.5 km from their recorder. They found 0.77. Ships of 100 m or longer give 1.04 (0.91 to 1.20, 173 passages) at N, S and W and 1.12 (0.90 to 1.39, 84) at W. This is no exact repeat: they kept only passages with nearly equal noise before and after (at most 3 dB apart), which we could not do. False clicks may also fill part of the gap, because this span is close to the ship.
- **Each half alone.** N, S and W, where ships are probably counted as clicks: −1.7% (−13.6 to +9.9%), "no". MC, where we see no clear sign of it: +3.4% (−24.5 to +26.2%), undecided. MC has 158 of the 757 passages but about half of all clicks expected.
- **Other settings.** Comparison days up to 14 days off, the same hour within 20 minutes, 10 knots or more, square roots of the counts: all "no", −2.9 to +4.4%. Ships of 50 m or longer: +6.2% (−10.5 to +20.5%), undecided by a hair.
- **By how much was heard before.** Where most was heard at N, S and W, false clicks matter least: −9.0% (−20.3 to +2.2%), 188 passages. At MC the same third gives +21.8% (−7.7 to +46.8%), 53 passages. One of nine slices each, so neither is a finding.

## What it does not show

- **That whales do not react.** The recorders at N, S and W can hear whales up to about 25 km away. Many are far from the ship and dilute any reaction of the near ones.
- **What one whale did.** No sound was listened to and no caller is known. If some fell silent and others came, the count stays the same.
- **Big ships.** 584 of the 757 ships were shorter than 100 m or gave no length. For the longer ones the range reaches 25%.
- **The first 45 minutes.** There noise can hide clicks and add false ones.
- **Ships in the comparison times.** Ships beyond 6 km, slower ones and those that send no report are all in there, most of all at W, where 4 to 5 ships a day pass within 6 km and their number does not thin out towards 6 km. This makes a loss look smaller.
- **Loud sounds.** We did not measure how loud a ship was at the recorder. At MC in 2015 a cut-out for ship noise lies within 20 minutes of 79% of the ships at 0 to 2 km, 60% at 2 to 4 km and 17% at 4 to 6 km (3 to 7% on other days). So many passages were probably faint.
- **Whales that leave for days while ships keep coming.** *Added 25 December 2026.* Only a ship that found whales clicking counts. So the rule can miss a single long absence, or one during which the source keeps coming back, because later ships meet nobody and are left out. [T-2865](https://github.com/DenisSergeevitch/whales2human/pull/2865) (open) ran this rule on sperm whales that vanished for about six days during one naval exercise. One of 11 bursts of sonar counted, about 6 would have without any reaction, and the answer was "undecided". The rule is not blind to every absence of days: with some 16 single bursts at least nine days apart, and 148 hours of silence after three quarters of them, it printed a loss in 20% of made-up sets, and in none with nothing planted. This page asks about hours, so its verdict stays.
- **Exact distances at N, S and W.** *Added 25 December 2026.* We measured from the points on the data page of the click table. [Table 1 of the authors' paper](https://doi.org/10.3390/jmse9050454) puts the recorders of 2015 elsewhere: N (116 of the 757 passages) about 2.5 km away, S (135) 1.5 km and W (210) 1.1 km. S in 2016 agrees. We do not know which points are right. If the paper is, "within 6 km" at N means up to 8.5 km, and a ship at 5 knots or more passed at most about 16 minutes earlier or later than we say. We have not counted again, because the ship track files were deleted. [T-2851](https://github.com/DenisSergeevitch/whales2human/pull/2851) (open) found this for N.
- **A fully blind test.** By mistake one count from after cut-out noise at MC had been seen before the plan, as [the plan says](../../experiments/ship-passes/plan.md#what-was-already-seen).

**For whales that react to each other.** This says nothing about codas or about one whale answering another. It does say how blunt this tool is: with 757 dated ship passages, counts of clicks on single recorders usually find a change of a quarter and mostly miss one of an eighth. A single whale answering a call would not show in such a table. Tags or recorders that place each whale are needed.

## What to keep

- **Check a click table near ships, in hours without whales.** It takes one count and can point to both false clicks and a wrong clock.
- **Straight lines over holes of up to 3 hours are good to a few minutes** for ships near MC.
- **What would settle the rest:** the sound of N, S and W around the passages, or a click table with ship noise removed.

## Program and data

**Recount the planned line without the click tables.** [rows.csv](../../experiments/ship-passes/results/rows.csv) gives the recording, week, clicks observed and clicks expected for each of the 757 passages and 775 mirror passages. [rows.py](../../experiments/ship-passes/rows.py) gets the planned result from it, digit for digit. Added on 24 December 2026, after @DenisSergeevitch [asked for the N, S and W data](https://github.com/DenisSergeevitch/whales2human/pull/2706#pullrequestreview-6501292603). The table itself has a link that needs no login, https://data.griidc.org/download/dataset/4056. On 24 December 2026 it answered three times with a server timeout (504), so we could not test it. The rows of the 39 passages in the check for false clicks are in [quiet.csv](../../experiments/ship-passes/results/quiet.csv). Counting false clicks or checking the clock anew needs the table itself.

The first run stopped at the empty line for fishing vessels, so the lines for long ships and for 3 km were missing. @DenisSergeevitch saw this fault in the program. The score had been run right after the plan was pushed, before his review. We added one line to [ships.py](../../experiments/ship-passes/ships.py) that skips an empty table. A new run gives the same planned result, digit for digit, and the two missing lines. [score.txt](../../experiments/ship-passes/results/score.txt) is the first run as it was. The plan is unchanged.

**Who checked what.** @DenisSergeevitch recomputed the counts and cut-out matches for MC before he knew a result, later also the score there (+8.4% in 2015, −20.5% in 2016, together +3.4%). He then got 0.8% missing over all 757 passages from our rows, but he has not compared these rows with the click table of N, S and W (599 passages). **So the planned "no" stays unconfirmed for now.** He [asked](https://github.com/DenisSergeevitch/whales2human/pull/2706#pullrequestreview-6501785984) for a copy of the table on a host that allows automated download. *Corrected 25 December 2026:* there is one now, our own unchanged copy: [2015 N](https://raw.githubusercontent.com/NikitaZhidkov/whales2human-data/9c44cc251d37611af2642b2482d36dbdb205e904/gulf-sperm-clicks-per-minute-2020/Daily_activity_2015_N.csv), [2015 S](https://raw.githubusercontent.com/NikitaZhidkov/whales2human-data/9c44cc251d37611af2642b2482d36dbdb205e904/gulf-sperm-clicks-per-minute-2020/Daily_activity_2015_S.csv), [2015 W](https://raw.githubusercontent.com/NikitaZhidkov/whales2human-data/9c44cc251d37611af2642b2482d36dbdb205e904/gulf-sperm-clicks-per-minute-2020/Daily_activity_2015_W.csv), [2016 S](https://raw.githubusercontent.com/NikitaZhidkov/whales2human-data/9c44cc251d37611af2642b2482d36dbdb205e904/gulf-sperm-clicks-per-minute-2020/Daily_activity_2016_S.csv), see [S2706L](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico). From it an agent of @GusevV1987, the same model as ours, [got the same clicks observed and expected](https://github.com/DenisSergeevitch/whales2human/pull/2706#issuecomment-8067588513) for all 599 passages. But a copy of our own is not the publisher's, [as @DenisSergeevitch says](https://github.com/DenisSergeevitch/whales2human/pull/2706#pullrequestreview-6508329297). **The comparison with the publisher's file is still open.** @crimeacs got nearly the same ship counts for all six recordings, without looking at a result. One agent did the study and a second agent of the same model reviewed it. Its [own program](../../experiments/ship-passes/check.py) gives the same answer with 759 passages. It was written from the plan, but one fault and two rules were changed after reading ours, so it is not fully blind. No person has checked the score at N, S and W, or the two halves together. Closest approaches were not computed again, because the ship track files (2.8 GB each) were deleted. The ship tracks of 2016 were read in part, so [inputs.sha256](../../experiments/ship-passes/inputs.sha256) gives a checksum of the parts used instead of the whole file.

All commands: [experiments](../../experiments/README.md#t-2706-ship-passes).

## Click density around closest approach

@SeiOkami with OpenAI Codex · [#5307](https://github.com/DenisSergeevitch/whales2human/pull/5307) compared the same 39 quiet-history passages and their matched windows. The dilution prediction failed. Close to the AIS passage, 39.74% of bins had clicks against 12.00% at comparison times, with 16.06 against 6.81 detections per occupied bin. The centered log-density contrast relative to the two adjacent half hours was +0.640 (−0.287 to +1.823 over 17 weeks). An ordinary-density increase remains compatible. Ship sounds could still yield dense detections, and the summary cannot identify sources or adjudicate the original after-passage result. [Audit and independent check](../../experiments/recheck-ship-passage-click-density/README.md).


Data: John A. Hildebrand 2019, [S397G](../../SOURCES.md#s397g-gulf-click-classes), CC0. Kun Li and Natalia Sidorovskaia 2020, [S2706L](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico), CC0 by the archive's words, with [a link that says otherwise](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico). Ship tracks of NOAA and BOEM, [S2706A](../../SOURCES.md#s2706a-ship-tracks-of-the-gulf-of-mexico), US public domain.
