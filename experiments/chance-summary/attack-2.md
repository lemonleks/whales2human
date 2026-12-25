# Attack 2: theories/current/chance-summary.md, lines 28 to 81

*A record of the second reading for [T-2805](../../theories/current/chance-summary.md), written by an agent (Claude Fable 5.2) on 25 December 2026 and kept as it was. Line numbers and quoted phrases are those of the first draft, which is not in the repository. The page was rewritten after this report, so most phrases quoted here are gone. Files named `out-1..5.jsonl` are the readers' notes, which are not public.*

Method. Every page linked in lines 28 to 81 was opened and read in full (38 pages, plus tools/null-bench.md, classic.md, plan.md, select.py, count.py, count.txt, pages.csv). select.py and count.py were rerun (read only). The readers' notes in the scratchpad (out-1..5.jsonl) were compared with the draft. Two pull requests were looked up with `gh pr view` (read only).

Totals: 26 findings. WRONG 1, OVERSTATED 8, UNCLEAR 6, OK-BUT 11.

Paths are relative to the worktree root.

---

## Findings

### 1. Line 30 · OVERSTATED
Phrase: "**A range from leaving out one date was too narrow three times, and its repair is not calibrated either.**"

Pages: theories/current/wearer-join-interval.md, lead-placebo-interval.md, one-whale-ranges.md.

What they say:
- These are three audits by one owner (@vikzh) of the same 14 dates and the same tags. one-whale-ranges.md, Limits: "**The same 14 dates again.** They were also used for the T-737 and T-865 audits. No new encounter."
- The third page audits two ranges, not one: "T-465: the wearer starts within 2 s after another voice ends | 0.78 | 0.63–0.96 | **0.60–1.02**". So it is four ranges in three audits. The draft drops T-465.
- Only the T-737 page says "too narrow". The T-865 page says the opposite about the error: "Unlike [T-737], the published error is not below the independent one. The problem here is how often the rule raises a false alarm." And: "Its rule was a little too easy to pass."
- The narrowness hangs on one date. wearer-join-interval.md: "**Without 2 March 2015 the suspicion does not hold.** There the published method gives a wider error than independent starts, 0.151 against 0.113." And: "The likely reason is the uneven dates. One of them, 2 March 2015, holds 378 of the 959 starts."

So "three times" reads as three independent cases of a general fault. It is one data set with one dominant date, audited three times.

"its repair is not calibrated either" is supported by all three pages ("sensitivity range and not a calibrated 95% range").

Suggested: "**On one set of 14 dates, a range from leaving out one date was too narrow or too easy to pass in four audited results, and the wider range is not calibrated either.** All four come from the same tags, and one date holds 378 of 959 starts. Without that date the fault does not show in T-737."

### 2. Lines 32 to 36 · UNCLEAR
Phrases: "catches the truth in 89 to 91%", "said *directional* in 6.1%", "was wrong in 9.2%, the wider one in 7.2 to 8.2%".

The table never says what rate is meant. Line 11 of the draft tells the reader that false alarm means p ≤ .05, and line 15 says "where 5% is meant". A newcomer will set 6.1% beside 5% and see almost no fault.

Pages:
- wearer-join-interval.md: "It should be 95%."
- lead-placebo-interval.md: "A sound rule says *directional* in 2.5%." and "The plan allowed at most 2.5%."
- one-whale-ranges.md: "a sound range excludes 1 in the claimed direction in 2.5% of 2,000 studies."

Suggested: add the target in each cell. "catches the truth in 89 to 91% of studies where dates or whales differ. 95% is meant." "said *directional* in 6.1% where dates differ and 7.7% where whales differ. 2.5% is meant." "was wrong in 9.2% where dates differ, the wider one in 7.2 to 8.2%. 2.5% is meant."

### 3. Line 35 · OK-BUT
Phrase: "The published rule said *directional* in 6.1% where dates differ, with nothing there".

Page: lead-placebo-interval.md. The number is right. Two caveats.
- The draft picks the lower of two cells. The table has "Dates differ | **6.1% (5.1–7.2)**" and "Whales differ | **7.7% (6.6–8.9)**". Row 1 of the same draft table says "dates or whales differ", row 3 picks the higher cell. The choice is not even.
- "with nothing there" is not the page's world. "Both cues were set equally strong". There is no direction, but both cues act.

Suggested: "The published rule said *directional* in 6.1% (dates differ) and 7.7% (whales differ) of worlds where both cues are equally strong. 2.5% is meant."

### 4. Line 36 · OK-BUT
Phrase: "| 1.03–3.60 | 0.97–3.83 | The published rule was wrong in 9.2%, the wider one in 7.2 to 8.2% ([T-548](one-whale-ranges.md)) |"

Page: one-whale-ranges.md. All numbers are on the page for T-548. Caveats:
- A later dated note moves the range. "*Added 24 December 2026 ([T-2618]):* ... T-548 gives 2.01, and the ranges with Student t are 1.08–3.72 over dates and 1.12–3.61 over wearers. They no longer include 1. This was looked at after the score. ... So the caution of this page stays." The draft shows 0.97–3.83 as the last word.
- The page warns against the reading a newcomer will take from the row: "**This does not show that the effects are absent.**" and "**T-548 falls because of one day**, and without that day it excludes 1 clearly (1.81–3.88)."
- The label "T-548" links join-cycle.md on line 21 and one-whale-ranges.md here. One label, two pages, two owners. The audit is @vikzh's (#1935).
- 9.2% is the "Dates differ" cell. "All alike" gives 5.5%.

Suggested: label the link "audit of T-548 and T-465". Add: "A later note reads the caller numbers inside one conversation and gets 1.08–3.72, looked at after the score. The page keeps its caution. It does not say the effect is absent."

### 5. Line 38 · UNCLEAR
Phrase: "**Redraw the unit that repeats.** Over 52 segments a range was −.062 to +.157. Over the seven dates that hold them it is −.071 to +.321".

Page: theories/failed/turn-length.md. Numbers are right. Problems:
- "the unit that repeats" is not clear. The page's point is that segments sit inside dates: "That interval ignored the fact that the segments sit inside seven recording dates, and 14 of them (422 targets) come from 2015-03-02."
- The draft does not say what the range is a range of. It is the coefficient on `log L_A`.
- The page limits the corrected range: "*Corrected (post hoc, after review of PR #161).*" and "With only seven clusters, a percentile bootstrap is itself rough, so read these as approximate."

Suggested: "**Redraw the largest unit that shares a recording day, not the pieces inside it.** For one coefficient, a range over 52 segments was −.062 to +.157. Over the seven dates that hold them it is −.071 to +.321. The page calls this post hoc and rough, with seven dates."

### 6. Line 39 · OK-BUT
Phrases: "With 200 other draws one program said "undecided" 105 times and "no reaction of a tenth" 95 times ([T-2687])" and "Elsewhere 135 of 200 seeds put the upper limit below the cutoff ([W01])".

Pages: boing-answer.md, w01-prefix-rise.md. Both numbers are right.
- T-2687 is about minke whales. "This is about minke whales, not sperm whales." The draft does not say so.
- W01: the page shows the cure, which the bullet leaves out. "At 200,000 draws per seed, all five post hoc seeds (200–204) placed it below the cutoff". The 200 seeds are "post hoc".

Suggested: "With 200 other draws one program on minke whales said ... Elsewhere 135 of 200 seeds, tried afterwards, put the upper limit below the cutoff. With 200,000 draws all five seeds did. More draws settle this, not another seed."

### 7. Line 40 · OK-BUT
Phrase: "a power figure is no limit: "rules out 30%" was read off one ([T-1443])".

Page: theories/failed/wearer-heard-type.md. The quote is on the page: ""rules out 30%" was read off a power figure, which is not a limit." But under the heading "Ranges that were too narrow" a reader will conclude that the 30% was wrong. The page says the later direct limit confirms it and is tighter: "**The sentence "excludes 30%" stands by the planned rule,** also without any one group." and "copying above about 22% is excluded, or about 30% if the wearer's own habit is not taken out."

Suggested: add "A direct limit, made later, gave 22% by the planned rule and about 30% by the other. So the sentence stood, but the power figure could not have shown it."

### 8. Line 44 · OVERSTATED
Phrase: "**Mostly not, where anybody looked.**"

Pages: fair-chance.md, fair-chance-replay.md, reply-power.md, and the table below.

- T-1467's own headline is "**Not settled.**" Its count: "Of the 49, 17 could find the plausible size, 12 could not, 2 had a pass rule nobody could meet and 18 give too few numbers to calculate. This count was not planned." So 14 of 49 are shown unable. For 18 nobody can tell. "Mostly not" turns "cannot tell" into "not".
- The sample is 60 pages drawn from `theories/failed/` only. It says nothing about tests that passed or stayed open.
- The agreement of its readers sat on the limit: "exactly the 75% the plan required ... One more difference would have withdrawn every share above."
- The next sentence of the draft itself reports 16 of 20.
- Pages cited on this guide report tests that could see. joint-silence.md: "With 20% of whales following within three minutes, the first condition is met in 96% of planted tries". boing-answer.md: "found a planted 15% effect in at least 92% of runs". same-call.md: "84–98% of planted trials".
- Pages marked "yes" in pages.csv and left off the guide say the opposite of the lead. frog-control.md (T-2688): "It noticed them, with every night far above chance". content-loss.md (T-1533): "detected a planted type rule in **932/1,000**". listener-power.md (T-1278): "At w = 0.5 all four tests pass."

The lead is a generalisation from pages chosen because something went wrong.

Suggested: "**Often not, and often nobody can tell.** In a random sample of 49 failed tests, 17 could have found a plausible size by a generous count, 14 could not, and 18 give too few numbers. The audit reads "not settled". Some tests did keep their power when checked."

### 9. Line 44 · WRONG
Phrase: "Of the 17 tests counted there as able to find a plausible size, 9 had room for it with the values their own cue really had ([T-1488])".

Page: fair-chance-replay.md. The 9 is superseded on the page itself.
- Lead: "*Since 2026-12-24, with [three more tests run], it is 10 and 13.*"
- Section "The three open verdicts, settled": "**In the count, 13 of the 17 tests now keep their chance with any cue and 10 with their own.** That is 27% (17 to 41%) and 21% (12 to 35%) of the whale tests in T-1467".

The reader's note for this page records the change ("counts become 13 of 17 with any cue and 10 with their own"). The draft kept the old number.

Also missing: "Seven of those 12 could not fail, because a cue with a fitted weight may there be the answer itself." And the later part is by @vikzh (#2701), not by the page owner.

Suggested: "Of the 17 tests counted there as able to find a plausible size, 10 had room for it with the values their own cue really had (first 9, then 10 after three more were run)."

### 10. Line 44 · OVERSTATED
Phrase: "Tests of replies did better: a planted link of .3 would have been found or ruled out by 16 of 20 ([T-2103])."

Page: reply-power.md. "16 of 20 tests would have found it or rule it out" is on the page. "did better" is the draft's, and it does not hold as a comparison.
- Not the same count. T-1467's 35% is "Could have found it". Its "rules the size out" row is a separate 8%. In T-2103 only nine tests read "Could find it, and rules it out". Seven more read "Rules it out". Under the heading "Could the test have seen it?" the like-for-like number is 9 of 20.
- The page warns about the size: "The size .3 can be a very strong effect". For yes/no replies it needs "odds of a reply 2 to 4 times higher ... in eight tests, **5 to 7 times in three**, and more than 50 times in T-251, T-259 and T-260."
- The page warns about the planting: "The planted effect has the shape the model looks for and is equal on all dates. ... so real chances are lower."
- The two audits disagree on one of the two tests they share: "**T-251 has 149 cases and finds .3 in only 23 / 27 of 60 worlds.**" T-1467 had counted it as able.
- The 16 is narrow: "T-264 is the least sure of them. If it and one more test failed, the planned reading would be *mixed*."
- reply-witness.md, cited eight lines below, limits these 16: the figure "estimates sensitivity conditional on the observed cases". "A claim about detecting a change to the underlying stream of calls needs another check."
- All 20 tests are by one owner on "the same seven dates off Dominica".

Suggested: "For 20 reply tests on the same seven dates, a planted link of .3 would have been found by 9 and ruled out by the result in 7 more ([T-2103]). The page calls .3 a very strong effect for yes/no replies, and a later page reads the 16 as holding for the observed cases only ([T-2720])."

### 11. Line 48 · OK-BUT
Phrase: "The usual listener design could score 1 of 31 known exposures ([T-89])."

Page: theories/failed/positive-control.md. The count is right. The row sits under "Could the test have seen it? Mostly not", and the page refuses that reading: "The positive control therefore **failed to pass, and is inconclusive** about the design's sensitivity." And: "The frozen test cannot tell us how many cues a listener test needs; it scored one. What it shows is attrition."
The exposures are sonar and killer-whale playbacks off Norway, not codas. The same page's follow-up scored 14 of 31 and still was "**not a passed positive control**".

Suggested: "Under its frozen rules the usual listener design could score 1 of 31 exposures to sonar or killer-whale sound. The page reads this as attrition and as inconclusive about sensitivity."

### 12. Line 49 · OK-BUT
Phrase: "| The same test on other animals | It noticed a real human goodbye in 60 of 100 samples ([T-2499])."

Page: goodbye-control.md. 60 of 100 is right. Caveats:
- "It" has no antecedent. The test is T-1661 (closing word), by @kateryna-che.
- "real": "The calls are played by people in the roles of agent and customer, without a script. Real calls may close differently."
- The fairer figure by the page is lower: "With other silences mixed in, until they are as common as in whales, it noticed 33."
- "The samples show a spread and are not 100 trials."
- Planned verdict: "**partly**: neither blind nor reliable." And: "It does not show that the test can find a word that *silences* a listener."

Suggested: "The test for a closing word (T-1661), run on telephone calls played by people, noticed the goodbye in 60 of 100 samples, and in 33 with silence as common as in whales. The page's verdict is "partly"."

### 13. Line 49 · OK-BUT (missing credit, missing scope)
Phrase: "missed people who do nod by kind of remark in 94 of 100 samples ([T-1079])".

Page: theories/failed/same-call.md carries this only as a note: "**Added 2026-12-23 by @solucas1:** run on [people in meetings](../current/alike-control.md), this test misses listeners who do nod by kind of remark in 94 of 100 samples of this size ([#2469])."
- The study is T-2469, theories/current/alike-control.md, by @solucas1. The draft links only T-1079 (@gulldan). alike-control.md is not in pages.csv, so no reader read the page the number comes from.
- alike-control.md: "It said yes in 6 of 100 samples" and "**Corrected 2026-12-24** ... The first version said 1 of 100 where this one says 6." So 94 is the corrected value. It also says "The score works" on all 46 meetings: the miss is a matter of sample size ("about eight times as many calls as we have from whales").
- The draft drops "of this size".
- "84–98%" is p ≤ .05 only. "68–98% would have passed our whole rule."

Suggested: "A test that found a planted push in 84–98% of trials (68–98% by its whole rule) said yes for people who do nod in 6 of 100 samples of the whale's size ([T-2469] by @solucas1, on [T-1079])."

### 14. Line 49 · OVERSTATED
Phrase: "| The same test on other animals | ... With 100 calls of bats a planted reaction was found in 4% of tries ([T-1936]). |"

Page: bat-control.md.
- It is not "the same test". It is a new three-model test on bats: "control on another species, no whale result". The other two entries in the row are whale tests rerun on people. This one is not.
- The owner asks that the numbers not be reused: "**Take the warning, not the numbers.** They hold for this planted effect and this rare outcome." And: "**Do not copy the numbers.** Leaving is rare here, and two males supply most of it."
- 4% is the false alarm level there: "found in 4% of tries, no more than by chance". The planted effect is "odds of leaving by 1.65" per standard deviation, on an outcome seen in 8% of calls.
- "Plan, not public before the score".

Suggested: move it out of this row. "On captive bats, with a rare outcome, a planted reaction was not seen at 100 calls and was seen in 77% at 3,000 ([T-1936]). The page says to take the warning and not the numbers."

### 15. Line 51 · OK-BUT
Phrases: "Planted in the raw times with a range error of 10%, a 3% effect came back as 0.6% ([T-1255])" and "A sudden 20° step was found in 645/645 windows, the same rotation over four seconds in 4/645 ([T-904])".

Pages: neighbour-clicks.md, frame-qc.md. All four numbers are on the pages.
- T-1255: the page's own setting is 15%, not 10%: "with ranges that are wrong by 15%" and the main table has "**3% planted: 0.4% found, missed.**" The line the draft uses is "With exact positions the test finds 1.9 of 3%. With errors of 10, 15 and 20% it finds 0.6, 0.4 and 0.3%." So even exact positions return only 1.9.
- T-904: 645/645 and 4/645 are the early (development) panel and the plain jump score J. The page's headline is the held-apart later panel and the persistence check P: "detected 380/384 abrupt 20° rotations ... Spreading the same rotation over four one-second bins gave **1/384**". These are inserted copies ("Three axes per base"), 645 copies of 215 quiet windows, not 645 windows. This is a check of a tag sensor frame, not of a whale effect.
- The row label "Where the effect is planted" fits T-1255. T-904 is about the shape of the planted change, sudden or gradual.

Suggested: "Planted in the raw times, a 3% effect came back as 1.9% with exact positions and 0.4% with the page's range error of 15% ([T-1255]). A check of the tag frame found a sudden 20° step in 380 of 384 held-apart copies and the same rotation spread over four seconds in 1 of 384 ([T-904])." Rename the row "Where and how the effect is planted".

### 16. Line 52 · UNCLEAR
Phrase: "| Planting case by case | The simulated answers could not all happen together in 1,000 of 1,000 draws ([T-2720]). The power claims of that series were withdrawn, for example [T-254]. |"

Pages: reply-witness.md, fast-invites.md.
- The order of the two sentences says that T-2720 led to the withdrawals. It did not. T-254 withdrew on 2026-12-22 for its own reason: "The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set." T-2720 is dated 24 December and examines the generator of #2103, the audit that replaced those claims.
- T-2720 withdraws nothing: "We leave its 16/20 and 13/14 conditional readings and all original whale verdicts in place."
- Scope of 1,000 of 1,000: "Holding the whole list of eligible cues fixed, all nine timing tests". With free starts seven of the nine have "0" fails. And: "A failure somewhere in every draw can coexist with a small fraction of affected rows."

Suggested: "The power claims of one series were withdrawn because cases that share one later start were planted as independent, for example [T-254]. In the audit that replaced them, with the cues held fixed, the simulated answers of nine tests could not all happen together in 1,000 of 1,000 draws ([T-2720]). That page leaves the audit's readings in place, as readings for the observed cases."

### 17. Line 53 · UNCLEAR
Phrase: "| The ceiling before any score | The histories alone bound one test at 38.8% power ([phase clock]). Another would miss a real 5 ms avoidance 19 times in 20 ([T-451]). |"

Pages: phase-clock.md, click-avoidance.md.
- phase-clock.md: the number is an upper bound for one form of effect. "power at most **38.8%** against the specified adjustment toward the other voice." "The limit concerns a fixed set of histories, a six-second horizon and one way the second rhythm could matter." It was not made before a score: "This is a post hoc design result. A prior local forecast favoring halfway positions failed its support criteria."
- click-avoidance.md is not a ceiling. It is planted power from 20 trials, run with the frozen rule: "Power: avoidance of up to 5 ms planted | supported in 5% of 20". One trial in twenty passed. "19 times in 20" is the page's own sentence, but it rests on 20 trials.

Suggested: "| A bound from the histories alone | One proposed test could reach at most 38.8% power against the one adjustment it named. The bound was worked out after an earlier forecast failed ([phase clock]). | " and move T-451 to the row on planted power: "A planted 5 ms avoidance passed in 1 of 20 trials ([T-451])."

### 18. Line 57 · UNCLEAR
Phrase: "87 of 254 pairs against 66.7 is p .002 over pairs, and −0.7 to +16.9 over days".

Page: joint-silence.md. Numbers are right. "over pairs" is the draft's gloss and is not what the p is. The chance comparison deals hunts inside recordings: "the lengths of the hunts of a recording are dealt anew over their beginnings." The page: "The p says that the hunts of these recordings were not dealt at random. The range asks whether other days would show it too".
The range has a unit the draft drops: "+8.0 (-0.7 to +16.9)" is "More in 100 pairs". These are tracks in the Gulf of Mexico: "No whale was seen."

Suggested: "87 of 254 pairs against 66.7 is p .002 when hunts are dealt anew inside these recordings. Over days the excess is +8.0 in 100 pairs, range −0.7 to +16.9. The page stays undecided."

### 19. Line 58 · OK-BUT
Phrase: "A correlation of .688 was .693 with partners shuffled inside bouts ([T-2546])."

Page: theories/failed/late-tail.md. Right for files 15/19. The page has a second pair that does not behave so: "| 16/21 | 16 | .572 | .351 | .516 |" and "yet some association remains within bouts." One encounter, "Exploratory checks after review".

Suggested: "In one of two pairs of files a correlation of .688 was .693 with partners shuffled inside bouts. In the other, .572 fell to .351."

### 20. Lines 59 and 69 · OVERSTATED (and at odds with the draft's own bullet)
Phrases: "one buzz with 10% of the weight ([T-1176])" and step 4 "give dates or animals one vote".

Pages: theories/failed/last-buzz.md, dive-phase.md, path-profile-breaks.md, w01-prefix-rise.md, and theories/current/date-weights.md (an anchor page of select.py that is not in pages.csv).

- Line 59 joins two opposite faults as if they were one. In T-373 the pooled score let one date rule: "With squared error pooled over cases, **that one date carries 96.5% of the score**." In T-1176 the fault came from one vote per tag: "the frozen tag-equal score gave this one buzz 10 % of the weight. Its gain of −0.512 outweighs the other nine tags combined."
- So step 4 recommends the rule that failed in T-1176.
- Other cited pages show the same cost of equal votes. path-profile-breaks.md: "The six dates with at least ten returns supplied 139 of 164 scores and gained .005918 on average. The remaining ten supplied 25 and lost .016250." w01-prefix-rise.md: "Eighteen dates contribute one row each."
- date-weights.md (T-2251) says it outright: "Most tests here give every recording date one vote. That keeps one long day from deciding everything. But a date with few calls is mostly noise, and its vote is just as loud."

Suggested, line 59: "**One date or one case can carry the score, under either weighting.** Pooled over cases, one date carried 96.5% ([T-373]). With one vote per tag, a tag with a single buzz carried 10% and decided the verdict ([T-1176])."
Suggested, step 4: "Name the unit and fix its weight in the plan. Print the score with one vote per date or animal and with one vote per case. Say how much the largest and the smallest unit carry."

### 21. Line 60 · OK-BUT
Phrase: "**The unit can turn the sign.** A flag lost with each of 16 dates equal, −.007937, and gained with each of 164 returns equal, +.002988 ([T-1045])."

Page: path-profile-breaks.md. Both numbers are right. Neither sign is firm by the page: "a 95% date bootstrap interval of −.018257 to +.002017 ... The interval leaves uncertainty about the size and even the sign of the effect in other encounters." The second weighting is marked "exploratory".

Suggested: add "The range over dates includes zero, and the count by returns was exploratory."

### 22. Line 66 · OK-BUT
Phrase: "Run your whole rule on worlds without an effect that keep each animal's own rhythm, the order of its dives and the gaps in the record. [The null bench] does this for exchanges of codas."

Page and tool: tools/null-bench.md, tools/null_bench.py.
- The bench's worlds are `exchanges`, `tempo`, `files`, `dives`, `dated`. None keeps the order of a whale's dives. `dives` is "Calls before and after a whale leaves, unequal dives per date", with assumed listing rates.
- Its own limits: "Simple scores only: a covariance, a difference of means. A fitted forecast with many inputs can behave differently. Test yours." And: "Displaced whales share no mood, noise or company. Real pairs do, so real false alarms can be higher." That second limit is the very fault of line 26 of the draft (shared state).
- "No plan was frozen: worlds and repairs were chosen while looking at the rates."

Suggested: "[The null bench] does part of this for exchanges of codas: it keeps each voice's rhythm and drift, but its whales share no mood or noise, so real false alarms can be higher."

### 23. Line 74 · OVERSTATED
Phrase: "[before any was read](../../experiments/chance-summary/plan.md)".

File: experiments/chance-summary/plan.md says less: "Written 25 December 2026, when the candidates were listed and before any reader reported."
Timestamps (indirect evidence): the reader batches in the scratchpad are from 04:24:33, the plan commit a483215b1 is 04:26:24, the readers' first helper files are from 04:26:24 to 04:26:28 and their first notes from 04:26:57. So the readers were running when the plan was committed. None had reported. "before any was read" cannot be shown, and the same owner had worked with many of these pages for earlier guides.

Suggested: "before any reader reported".

### 24. Line 74 · UNCLEAR (claims more care than the files show)
Phrase: "Five agents read the openings. They marked 52 as mainly about method, 162 as partly and 55 as not, and read those 214 in full. [The table] holds every mark, and [a program counts them]."

Files: pages.csv, count.py, count.txt. The counts are right (269; 52, 162, 55; 214), and count.txt equals a fresh run of count.py.
- Nothing in the folder shows a full reading. pages.csv holds `scope`, `kinds`, `reader`. count.py prints "read in full" as the number of rows whose scope is not "no". The readers' quoted sentences are not in the repository.
- Each page has one reader (column `reader`, 53 or 54 pages each). No page was marked twice. There is no agreement figure. The draft cites T-1467, which reports one ("18 of 24 ... kappa .70") and says one more difference would have withdrawn its shares. The plan promises "What the readers disagreed on ... is listed on the page". With one reader per page there is nothing to list, and the page lists nothing.
- "the openings" is "the first 40 lines" in the plan.
- "those 214" can be read as all three groups. It means the 52 and the 162.
- Finding 9 shows a case where the full reading reached the reader's note and not the draft.

Suggested: "Five agents each took a fifth of the list. Each read the first 40 lines of its pages and marked 52 as mainly about method, 162 as partly and 55 as not. The 214 marked yes or partly were then to be read in full by the same agent. No page was marked twice, so there is no measure of agreement. The table holds the marks, and a program counts the marks."

### 25. Line 75 · OVERSTATED
Phrase: "The other 156 say similar things or smaller ones, and the table names their kind. A page that never names its chance comparison in the opening was not listed, so some are missing."

Files: pages.csv, select.py. 58 and 156 are right.
- "similar things or smaller ones" is not recorded anywhere. The table has kinds, not sizes or direction.
- 27 of the 52 pages marked "yes" are not on the guide. Some say the opposite of the guide's leads: frog-control.md ("It noticed them ... and said no when the link was broken"), content-loss.md ("**932/1,000** ... **910/1,000**"), listener-power.md ("At w = 0.5 all four tests pass").
- The stated gap is too small. Pages about what a test can see were missed too, not only pages that fail to name a chance comparison. Not in pages.csv: injected-response.md (T-891, "How large a listener response could our designs have detected?", named on null-bench.md as a neighbour), human-control.md (T-1419), alike-control.md (T-2469, source of the 94 of 100 on line 49), date-weights.md (T-2251, itself an anchor in select.py).

Suggested: "Rows from 58 pages, chosen as the clearest cases of a fault. The other 156 were not ranked. Some of them report a test that kept its power, for example [T-2688] and [T-1533]. The list misses pages whose opening has none of the words, among them [T-891], [T-1419], [T-2469] and [T-2251]."

### 26. Line 76 · OVERSTATED
Phrase: "**Numbers** were copied from sentences that the readers quoted word for word, and are looked up by [the tool of #2796]."

- Not every number is in a quoted sentence. In lines 28 to 62 these are on the linked page but not in the reader's quotes: "89 to 91%" (T-737), "1.12–2.19" (T-865), "79%" (T-2617). I checked each on its page, and they are right.
- The tool is not in this tree. #2796 is an open pull request (`gh pr view 2796`: state OPEN, files include tools/guide-numbers.md and tools/check_guide_numbers.py). plan.md links `../../tools/guide-numbers.md`, which does not exist at `b580d8eb2` or in the worktree, so that link is dead. experiments/chance-summary/ holds no output of the lookup.
- The plan promises two things the page does not have: "Each number it does not find is explained or removed." and "What the readers disagreed on, and what the attack changed, is listed on the page."
- A lookup of this kind finds a number on the linked page. It would have passed the superseded "9" of finding 9.

Suggested: "Most numbers were copied from sentences that the readers quoted word for word. The rest were taken from the page. All were looked up with a tool that is still in an open pull request (#2796). Its output is in [file]. The lookup shows that a number is on the page, not that it is the current one or means what the row says." Then add the list of what the attack changed, as the plan promises.

---

## Could not verify

- That each of the 214 pages was read in full by its reader. The notes quote from late sections and name later corrections, which supports it, but there is no record.
- That "No recording was opened" (line 81). Nothing in the folder opens one.
- That the lookup of #2796 was run on this page. No output found.
- Whether #2796's tool finds all numbers of lines 28 to 62. Not run: the tool is not in this tree.

## Checked and found fully correct

- Line 34: 2.24–2.87, 2.06–3.13, "89 to 91% of studies where dates or whales differ" (wearer-join-interval.md: 91.2, 90.6, 88.9). Target of 95% missing, see finding 2.
- Line 35: 1.12–2.19, 1.02–2.39 (lead-placebo-interval.md).
- Line 36: 1.03–3.60, 0.97–3.83, 9.2%, 7.2 to 8.2% (one-whale-ranges.md), for T-548 before the note of 24 December.
- Line 30, second half: "its repair is not calibrated either". All three pages: "sensitivity range and not a calibrated 95% range".
- Line 38: 52 segments, −.062 to +.157, seven dates, −.071 to +.321 (turn-length.md).
- Line 39: 200 draws, 105 and 95 (boing-answer.md); 135 of 200 seeds (w01-prefix-rise.md).
- Line 40: "A band of shuffles is no confidence interval" (contrast.md: "They are no confidence intervals for the effect. The plan and the first version of this page called them intervals, which was wrong.").
- Line 44: "one page of 49 states what size it could find" (fair-chance.md: "One of 49 states what size it could find."); "17 tests"; "16 of 20" as a count on reply-power.md.
- Line 48: "1 of 31" (positive-control.md); `FAIL_DETECTION` and the quote "No positive control has passed yet" (continuous-pos-control.md, verbatim).
- Line 49: 60 of 100 (goodbye-control.md); 84–98% and 94 of 100 (same-call.md); 4% at 100 calls (bat-control.md).
- Line 50: 54% from stand-in tags and 0 to 1% (next-move-again.md); 79% YES promised at .4 and 42% (day-style.md, "with the real spread").
- Line 51: 10%, 3%, 0.6% (neighbour-clicks.md); 645/645 and 4/645 (frame-qc.md, early panel, J).
- Line 52: 1,000 of 1,000 (reply-witness.md, cues held fixed); power claim withdrawn (fast-invites.md).
- Line 53: 38.8% (phase-clock.md, an upper bound); "19 times in 20" (click-avoidance.md, verbatim).
- Line 57: 87 of 254, 66.7, p .002, −0.7 to +16.9, "undecided" (joint-silence.md). The bold lead matches "The two measures of doubt answer different questions."
- Line 58: .688 and .693 (late-tail.md, files 15/19).
- Line 59: 96.5% (dive-phase.md); 10% of the weight (last-buzz.md).
- Line 60: 16 dates, −.007937, 164 returns, +.002988 (path-profile-breaks.md).
- Line 61: 267 scores, 38 distinct next starts (w01-listener-start.md: "The 267 scores point to **38** distinct next-start rows.").
- Line 62: 5 dates one-sided, 6 two-sided (null-bench.md, rule 8).
- Line 67 (step 2), line 70 (step 5): follow from pages cited on the guide (T-2557 and others in the other half; T-737 audit).
- Line 68 (step 3): classic.md has the section "What could this study detect?", the anchor resolves, and it asks for "one paragraph **before scoring**" and to "Repeat detection, selection, exclusions, splitting, fitting, scoring and the full decision rule". It is conditional: "If you plan to interpret an absent listener response".
- Line 74: 269 pages (261 by opening, 8 by a link), 52, 162, 55, 214. select.py and count.py rerun, count.txt identical.
- Line 75: 58 pages linked, 156 not. No page marked "no" is linked.
- Line 77: "No person has read the 214 pages." Consistent with the plan.
- Line 81: the anchor SOURCES.md#which-recordings-overlap exists.
- No instruction found inside any page that was meant for a reader agent.
