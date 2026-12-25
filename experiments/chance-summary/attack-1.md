# Attack 1 on `theories/current/chance-summary.md`, lines 1 to 26

*A record of the second reading for [T-2805](../../theories/current/chance-summary.md), written by an agent (Claude Fable 5.2) on 25 December 2026 and kept as it was. Line numbers and quoted phrases are those of the first draft, which is not in the repository. The page was rewritten after this report, so most phrases quoted here are gone. Files named `out-1..5.jsonl` are the readers' notes, which are not public.*

Method: all 29 cited pages were opened and read in full (openings, Checks, Limits, Corrected, later dated notes). Every number in lines 1 to 26 was looked up on the page linked right after it.

**Overall:** no number is mis-copied. Every figure in lines 1 to 26 stands on the linked page, for the linked page (none belongs to a neighbour). The errors are of four kinds: (a) a general sentence that the table itself contradicts, (b) row headings that name as the fault something the cited page did not do or found fair, (c) "went wrong" used where the page says "not shown to fail" or where the control worked, (d) the third column stating as "did better" what the page only proposed or itself qualifies.

Counts: WRONG 4 · OVERSTATED 8 · UNCLEAR 5 · OK-BUT 14 (31 findings).

Also verified outside the pages: PR #2805 exists, is open, owner lari4, branch research/method-guide; `b580d8eb2` is the head merge on main; `count.txt` gives 214 read in full; the anchor `README.md#start-with-a-question` exists.

---

## Findings

### 1. WRONG · line 11 · "Most numbers come from made-up worlds without any effect"

The table contradicts this. Of the 28 page citations in rows 15 to 26, 11 give numbers from worlds without an effect (T-1674, T-477, T-1376, T-1930, T-1229, T-255, T-548, wait count, T-2592, T-2537, T-1522). 16 give numbers from the real recordings (T-465, turn speed, recipient clock, T-2462, T-536, T-1093, T-2557, T-1430, T-2076, T-914, T-857, T-1034, T-2358, T-612, T-2446, T-330). One (T-2357) is a planted world *with* answers, not without an effect. Rows 18, 19, 20, 22, 23 and 24 hold no null-world number at all except the 1.33.

Also, several of the "worlds" are not made up in the sense a reader expects. T-1674 calls five of its eight rows **real** worlds: "a caller from one exchange is set beside a voice from another date". The 15% in line 15 is from such a real world. T-1376 and T-1930 pair real whales tagged on different dates.

The second half ("found and false alarm mean p ≤ .05 there") is right for those two words, but the table mostly uses other words ("called support", "false passes", "said yes", "passed") whose rules are not p ≤ .05: T-255 "Support by the whole rule", wait count "at least 1% less mean squared error ... and a negative count slope in at least two thirds of fits", T-2537 a three-question rule.

Suggested: "About half the rows give rates from studies in which no whale could mind another: simulated ones, or real whales that never met set side by side. The other rows give numbers from the real recordings. *Found* and *false alarm* mean p ≤ .05. *Passed*, *support* and *said yes* mean the page's own rule."

### 2. OVERSTATED · line 7 · "**Often it was not fair, and in both directions.**"

Neither cited page measured how often the comparisons actually used in the archive were unfair.

- T-1674: "This is a check of methods. No published result was rescored." About the pages that use these comparisons: "Named only as users. Their scores differ from ours, and we did not test them." It also says "No plan was frozen: worlds and repairs were chosen while looking at the rates." The eight comparisons were picked by the author, not sampled.
- T-1467 uses the word *fair* for something else and reaches the opposite headline: "**Not settled. Ideas were rarely dropped without a caution**". Its row "Dropped without a fair chance" is "2 [pages], 4% (1 to 14%)". By T-1467's own meaning of fair, unfair was rare.
- "The comparison was not fair" and "the test could not see" are two different things. The bold sentence merges them under one word.
- T-1930 adds: "We tested simple versions of five scores, not the code of other pages. A page is not wrong because it uses a slide."

A careful owner of T-1467 would object to this sentence standing above their number.

Suggested: "**Where someone measured it, the usual comparison was often too generous. And in one sample, only about a third of the set-aside tests could have found an effect of plausible size.** Nobody has counted how many published comparisons here were unfair."

### 3. UNCLEAR · line 7 · "of 49 failed tests drawn at random, 35% (23 to 49%) could have found an effect of plausible size"

Numbers correct. Scope is off in four ways.

- 60 pages were drawn, not 49: "We drew 60 of 740 pages in `theories/failed/` at random. 49 of them test whales."
- Pages, not tests: "This is a share of pages, not of independent tests: many reuse the same recordings."
- The remaining 65% is not "could not". The page: "Of the 49, 17 could find the plausible size, 12 could not, 2 had a pass rule nobody could meet and 18 give too few numbers to calculate." So 14 of 49 are shown unable, 18 are unknown.
- The share is fragile by the page's own account: "The verdicts agree on 18 of 24, exactly the 75% the plan required ... **One more difference would have withdrawn every share above.**" Shares are "weighted by source group". "The plausible size is a choice."

Suggested: "T-1467 drew 60 set-aside pages at random. Of the 49 that test whales, 35% (23 to 49%) could have found an effect of the size the plan called plausible. The page calls this an upper bound. 12 could not, and 18 give too few numbers to tell. Two readers agreed just often enough for the plan."

### 4. OK-BUT · line 7 · "Seven of the eight usual comparisons that T-1674 tried found something in 8 to 57% of studies where nothing was there"

Verbatim from the opening of T-1674. Caveats worth one clause:

- Both ends of the range come from **made** worlds with assumed settings. 8% is "Turned pairs, 3 to 30 turns per file | made". 57% is "Sign test over dates, 25% of calls listed before and 80% after | made". Limits: "The listing rates of 25 and 80% are assumed." "Turned pairs and the sign test have no real world here." In the real worlds the range is 15 to 34%.
- "instead of 5%" is dropped. Without it 8% does not read as a fault.
- A ninth comparison was added on 24 December by @vectorvp (#2699): 10% with 20 events, 40% with 200.
- "No plan was frozen."

Suggested: "... found something in 8 to 57% of studies where nothing was there, instead of 5% (15 to 34% in its worlds built from real calls). No plan was frozen."

### 5. UNCLEAR · line 11 · "Each row is a way a comparison went wrong on these recordings."

- "these recordings": row 26 cites killer whales off Iceland (T-2592) and two pairs of dolphins in a lagoon (T-2537). T-2537: "nothing here is about sperm whales." Rows 15, 21, 25 cite purely synthetic cases.
- "went wrong": in several entries the comparison did not go wrong. It did its job (T-330, T-2446's placebo, T-612's rotation once read fully), or the page says it was "not shown to fail" (T-2357). See findings 25 and 26.

Suggested: "Each row is a way a comparison misled, or was shown to be able to mislead. Three pages are about other animals or made-up cases only, and say so."

### 6. OK-BUT · line 15 · "Leaving out shifts under 30 s gave 15% false alarms where 5% is meant" and third column "Allow every shift, the true one too."

Number correct ("Turn the caller's calls inside each exchange, shifts under 30 s left out | real | **15%** (21%)"; repaired 5%). Tested, not only proposed. But the page limits it:

- Rule 1 is for **short exchanges**: "An exchange here has about 15 slots of 5 s".
- Rule 5: "An exclusion band is right only for long files, and only to win power."
- Rule 6: "Turns do not remove a slow change that both whales share ... gives 11% with all turns ... No repair here reaches 5%."

So "Allow every shift" is not a general cure.

Suggested third column: "In short exchanges, allow every shift, the true one too (5% there). A slow change that both share still gave 11%."

### 7. OK-BUT · line 15 · "A rotation that never left a date as it was gave 0.0001 on a made-up case where the exact value is 1/32 (T-477)"

Correct: "On a made-up case of five dates with two bouts each it gave 0.0001 where the exact value is 1/32." Two caveats:

- T-477 rotates **noise labels along each date's bouts**, not calls. The row heading says "turn or shift calls".
- On the real data the fault was small and changed nothing: "The tails rose from 0.163 to 0.182 for overlap and from 0.120 to 0.146 for turns." "The verdict did not change."

Suggested addition: "On the real labels the tails moved from 0.163 to 0.182 and the verdict stayed."

### 8. WRONG · line 16 · heading "**shuffle a whale's own dives or hunts**"

The heading names as the fault the very thing T-1930 found fair, and that the row's own third column recommends.

- T-1930: "**Shuffling the whale's own hunts and pauses, with its first start kept, was fair or nearly fair for all five scores** (2 to 9%, once 11% in the checks)." What failed there was *scatter* ("each hunt to any time") and *slide*.
- T-1930: "**Not as expected:** the shuffle was not too easy for depth, although neighbouring dives are alike (T-1376)."
- T-1376 on hunts: "T-1229 and T-1328 shuffle the **lengths** of hunts, where we found no clear problem." Length gave 5.6%.

Only shuffled **depths** showed a measurable fault, and a small one.

Suggested heading: "**scatter or slide a whale's hunts, or shuffle its depths**".

### 9. OVERSTATED · line 16 · "Neighbouring dives are alike, so shuffled depths give 8.1% and the kept order of the day 6.5% (T-1376)"

Numbers correct (Depth: "Dives shuffled 8.1%", "Day turned round, order kept 6.5%"). But:

- The page calls the fault small: "**The damage we could measure is small:** a false alarm rate of 7 to 8% instead of 5%." And rough: "The studies reuse 31 tags, so these rates are rough."
- 6.5% is the page's better option ("For depth, compare with the neighbouring dives or keep the order of the day"), yet it sits in the "went wrong" column and reads as a second failure.
- "Neighbouring dives are alike" holds for depth and silence only: "For the length of the hunt this was not shown (p = .052)". And only in warm water: "Off Norway, 15 tags: not shown, p .09 ... p .26. So it is a warm-water result."

Suggested: "In warm water neighbouring dives are alike in depth and in the silence before them. Shuffled depths gave 8.1% where the kept order of the day gave 6.5%. The page calls the damage small and the rates rough."

### 10. OK-BUT · line 16 · "in 52% of studies (T-1930)" and third column "Reorder its hunts and pauses and keep the first start: 5 and 6% there."

Correct ("Scatter: each hunt to any time | **52, 52**"; "Shuffle: hunts and pauses reordered | 5, 6"). Caveats:

- "5 and 6%" are the first and second seed of one cell, not two scores. The reader cannot tell.
- "**The cells are rough.** ... the two seeds differ by up to 7 points. Read only the large numbers as findings."
- The fair chance costs power: "With the shuffle 'start within 2 min' finds that in 99% of studies, 'same minutes' in 57% and 'stop after stop' in 19%."
- "**A lower limit.** Strangers share no day."
- The slide (30%) is the comparison most pages use and is missing from the row.

Suggested third column: "Reorder its hunts and pauses and keep the first start: 5% and 6% in two runs there. It finds a planted link less often for some scores."

### 11. OK-BUT · line 17 · "the plan's test still gave p ≤ .05 in 7.5% of 2,000 worlds (T-1229)"

Correct, but it is one of four steps, and the next sentence on the page goes the other way: "The plan's own test gave p ≤ .05 in 7.5% of 2,000 such worlds. **It passed all four steps in 4% of them** and did as well as our result in 6%." The whole rule was not too generous. The check was "chosen after the score". The stronger statement on the page is about size: "the test still showed 0.3 minutes" of the 1.3.

Suggested: "... the first step of the plan's rule still gave p ≤ .05 in 7.5% of 2,000 worlds. The whole four-step rule passed in 4%. Chosen after the score."

### 12. OVERSTATED · line 17 · third column "Score each listener against its own other dives at the same minute."

The page proposes this under "What would settle it" and calls it one of "Two fairer comparisons". It never measured its false-alarm rate. It measured only its power ("finds a planted reaction in 39% of trials if one listener in ten follows"). Its answer also moved with which dives count: "Our first version wrongly left out three cases", and "With every complete dive still going, the maintainer's recount gives 0.8 minutes (p = .17)" against 1.2 (p = .08).

Suggested: "The page proposes to score each listener against its own other dives at the same minute. Its false-alarm rate was not measured."

### 13. WRONG · line 18 · "A ratio of 2.08, read elsewhere as turn-taking, is 2.047 with each voice's intervals shuffled (turn speed)" under "rotate the other voice ... That leaves the listener's own pause out"

Numbers correct. Placement is wrong: nobody rotated to get 2.08. The preprint read a raw ratio with no chance comparison. On this page rotation is a *different* null with a *different* answer: "Rotating each voice gives 2.01 (*p* = .049). Moving each voice by up to 10 seconds gives 1.98 (*p* = .004, but .033 over days, where the rule needs .025). Rhythm still makes 93 to 96% of the ln ratio. **A small extra part may be real.**"

The page's own numbers would fit the row, if used: under rotation the excess looked nominally significant, under a shuffle of each voice's own intervals it did not.

Also missing: the preprint (Andrew H. Bond) "itself warns that these gaps are not independent and asks for a stricter test". And the page has no T-number of its own in the title; the owner is @solucas1, #1288.

Suggested: "A ratio of 2.08, read in a preprint as turn-taking, was 2.01 with each voice rotated (p = .049) and 2.047 with each voice's own intervals shuffled (16% of shuffles higher). The page says a small extra part may be real."

### 14. OVERSTATED · line 18 · "Of 97 delayed pairs, shifts predicted 59.8 and the same time since the second voice's own last start 93.0 (recipient clock)"

Numbers correct. The page does not let this stand as a clean win for the own clock:

- Next sentence: "**The comparison itself matters.** Selecting the same intervals but looking at a random moment gave 76.1." So about half of the move from 59.8 to 93.0 is the choice of intervals. "Even the choice of eligible intervals depends on the observed elapsed time."
- "**The comparison can absorb genuine coordination too.**"
- "This retrospective comparison can use later intervals."
- These are the three later dates. On the seven earlier dates the own clock left a large residual: "630 observed vs 502.67 at the same elapsed time and 234.48 shifted."
- "These ranges ... cannot establish a fraction of behavior explained."

Suggested: "Of 97 delayed pairs on three dates, shifts predicted 59.8, a random moment in the same intervals 76.1 and the same time since the second voice's own last start 93.0. The page warns that this comparison can absorb real coordination. On seven earlier dates it left 630 against 502.7."

### 15. OVERSTATED · line 18 · third column "Compare at equal time since the listener's own last call."

Three cited or linked pages qualify it, and the draft cites one of them in line 21 without drawing the link.

- T-548 (line 21): an equal-own-time baseline **pooled per tag** returned "supported", HR 14.29, on voices that respond to nothing. "Only the per-voice baseline does" remove it.
- Recipient clock: "The comparison can absorb genuine coordination too."
- On the T-465 page, from T-1232: "In simulated recordings in which nobody responds, this measure gives a median of 1.14, not 1."
- "last call" hides a difference: T-465 uses time since the wearer's own last coda **ended**, recipient clock since the voice's last **start**.
- "listener": recipient clock says "No role is treated as a verified wearer."

Suggested: "Compare at equal time since that voice's own last call, with one baseline for each voice. It is not calibrated either: it can absorb a real answer, and one version gave 1.14 where 1 was true."

### 16. OK-BUT · line 18 · "It accounts for 135.3 of the 157.8 starts that seemed missing after another's coda (T-465)"

Correct and it is the part of T-465 that survived ("These data support only the first part of the result: most of the rotation shortage is the wearer's own pause"). Add scope: the 2 s after another whale's coda ends, on the S19A tags, "exploratory", "reused recordings". 82 of 135 cue starts come from one tag (sw061b).

### 17. UNCLEAR · line 19 · heading "**compare a gain with zero, or a share with a half**"

No cited page in the row compares a share with a half. T-2462 compares a **correlation** (rho) with zero, not a gain. T-536 and T-1093 are gains. The gap-shuffle null of T-2462 is "post hoc", and the page keeps an exploratory lead that does beat it ("−0.3876 against −0.2603 ± 0.0434 shuffled (p_shuf = .0010)").

Suggested heading: "**compare a gain or a correlation with zero**". Suggested T-2462 clause: "A correlation of −0.4088 was tested against zero. Shuffled gaps give −0.3975 (post hoc)."

### 18. UNCLEAR · line 19 · "A useless added column costs −.033347 where the real flag cost −.033440 (T-536)"

Numbers correct ("Observed gain −.033440 | Shuffle mean −.033347"). The wording inverts the sign: a "cost" of a negative number is a gain. These are **gains**, and −.033347 is the **mean** of 9,999 shuffles (central 95% −.057433 to −.001635). The shuffle was added after review ("post hoc check"). The page also reports a result the shuffle did flag as unusual, backwards in time ("Before A: +.083007", 34 of 10,000).

Suggested: "With the flag shuffled, the gain averaged −.033347. The real flag gave −.033440."

### 19. OVERSTATED · line 20 · "It may have had nothing to move." applied to T-2076 and T-914

- T-2076: there was something to move. "Only nine dates could change ..., covering 1,166 rows across nine units. The other 77 dates stayed fixed." 1,166 of 5,467 rows moved, and the null was not degenerate: "null median 0.16697", observed −0.0704, "one-sided p = 1.0000". "Of 86 dates 77 stayed fixed" is correct. "Nothing to move" is not. The page says "limited date support".
- T-914 is a different fault. No shuffle was starved. The frozen rule could not fail: "a randomly shuffled label also passes that rule in 198 of 199 shuffles", because "Most pairs of any kind are two sources". The page's reading: "'Survives' therefore shows only that no deficit was found."

Suggested lead: "It may have had little or nothing to move, or a rule that a random label passes." For T-2076: "Of 86 dates only 9 could change." For T-914: "A random label passed the frozen rule in 198 of 199 shuffles, so passing showed nothing."

### 20. OK-BUT · line 20 · third column "Count the cases the comparison can change, before the score."

Proposed, not tested. T-2557: "A new plan should specify a minimum number of variable trains before interpreting a comparison." The count there came from @sergey-nechaev's recount, after scoring. Say "proposed".

### 21. OK-BUT · line 21 · "A published rule called 'support' in 11% or 34% of tables made without any effect, and in none of 400 once the baseline knew when the marks began (T-255)"

Correct (33.5% and 11%; 0 of 400). Caveats from the same section:

- "published rule" reads as a rule from a paper. It is T-255's own frozen rule. On the real table it never said support: the verdict was "inconclusive".
- "**The two kinds differ threefold**, so neither rate is 'the' false-pass rate of the real table."
- "**Zero of 400** leaves up to 0.9% possible (95%). How well the repaired rule finds a real effect was not measured here."
- Credit: the cause was found by @lemonleks (#343); the null tables were added in #1761.

Suggested: "The page's own rule called 'support' in 11% or 34% of tables made without any effect, by kind of table, and in none of 400 once the baseline knew when the marks began. Whether the repaired rule can still find an effect was not measured."

### 22. OK-BUT · line 21 · "Voices on fixed clocks that respond to nothing came out **supported**, HR 14.29 (T-548)"

Correct ("HR 14.29, jackknife 13.47–15.15 ... p 0.05 with 19 rotations"). Caveats:

- It is a built counterexample of six synthetic tags, not a rate.
- The guard there is a **rotation** of the wearer's codas, not a shuffled cue. The heading says "shuffled cue".
- On the real data the repaired baseline did not remove the result: "One baseline per recipient voice gives HR **1.92 (jackknife 1.03–3.60)** on the real data, rotation p 0.002". A reader of the row will think the real finding fell.

Suggested: "In a built example, voices on fixed clocks that respond to nothing came out **supported**, HR 14.29, and passed the rotation. With one baseline for each voice the example gives 1.00 and the real data 1.92 (1.03 to 3.60)."

### 23. OK-BUT · line 22 · "The answer followed the choice." (T-857, T-1034, T-2358)

All numbers correct. The lead is stronger than two of the three pages.

- T-857: the second comparison was planned "After seeing that result". "The order is archival, not a verified timeline. The wraparound is artificial." "These are descriptions of two exchangeability assumptions. Neither shuffle is an experiment on whales."
- T-1034: the step from 0.019 to 0.029 did not move the answer: "The selection moved the null very little ... the reading under the frozen rule is the same with either repair." Only the date strata did (0.26), and the page adds: "this does not show the excess is absent within recordings. It shows it is not established there."
- T-2358: "The excess is at most 6%. The plan asked for 10% before calling phrases supported, so no reading supports them." The verdict could move from "not supported" to "unclear", not to "supported".

Suggested lead: "The p-value followed the choice, and once the verdict did."

### 24. OVERSTATED · line 24 · "A coda not yet heard still scored 1.33 in worlds with answers only (T-2357)"

Number correct (not yet heard: "**1.33 (1.12 to 1.57)**"). But the page's own verdict on the placebo is the opposite of "went wrong":

- "**By our rule the placebo is not shown to fail:** we asked for 1.5 and got 1.33."
- Opening: "**Our second prediction missed.** We expected that answers in both directions would make T-865's placebo fail clearly. They move it, but less than our limit."
- The reading the draft uses is marked "Read after the score".

Also unclear: "scored 1.33" has no unit (it is "How much likelier the wearer starts beside a coda"), and the placebo belongs to T-865 (@YevgeniyMovsesov), which the row does not name.

Suggested: "In worlds with answers only, the wearer was still 1.33 times (1.12 to 1.57) as likely to start beside a coda it had not yet heard. The page asked for 1.5 before calling T-865's placebo failed, so it is not shown to fail."

### 25. WRONG · line 24 · "Shifted clocks did as well as the real one in 20.27% of combinations (T-330)" under "use a placebo or a decoy ... went wrong"

Number correct. Nothing went wrong with the decoy. It is the page's planned screen and it did its job: "Shifting whole recordings by 30–300 seconds gives a score at least as high as the observed three in **20.27%** of the combinations. This fails the planned 5% screen for unusual support." What failed was the support for T-246, whose "six favorable comparisons ... reuse several of the same pursuits".

Also: 20.27% is no error rate. "The 1,910,641,056 combinations describe this control distribution, not independent trials or a significance test."

Suggested: move it to "What is one observation?" as: "Six favourable comparisons reused the same buzzes. Three could stand without sharing one, and shifted clocks scored as high in 20.27% of combinations (T-330)."

### 26. UNCLEAR · line 24 · "A forecast passed a circular shift at .0020 while its concurrent placebo gained +27.41% against +2.14% for the past cue (T-2446)" under "use a placebo or a decoy"

Numbers correct. Here the placebo is what **worked**: "Without the concurrent/future placebo, T-2446 would have passed every standard forecast gate". The comparison that misled is the circular shift. The entry belongs in line 21 ("let a shuffled cue guard a forecast") or the heading should change.

The page also limits its own placebo, which is the real lesson for this row: "Because both directions are pooled (so a reply from A to B could also make A_{k+2} informative) ... these placebos do not rule out every possible interaction".

Suggested: move to line 21, or write: "A placebo can speak for either side. One caught a forecast that had passed a circular shift at .0020 (concurrent +27.41% against +2.14%), yet with both directions pooled a reply could also make the later cue informative."

### 27. OK-BUT · line 24 · third column "Run the placebo on planted worlds first."

Only T-2357 did this, after the score, on another page's placebo. Its finding was a limit, not a cure: "a ratio near 1 cannot tell answers in both directions from starting together." Neither T-2446 nor T-330 planted anything. Say "proposed; one page did it".

### 28. OVERSTATED · line 25 · "One rule gave false passes in up to 12.50%, and its sign condition alone passed 36.75%–51.50% of the time under the null (wait count)"

Numbers correct. Four problems.

- It is a **simplified** rule: "**This is not the full #1327 test**: the direction is reversed and the permutation requirement omitted."
- 12.50% is the largest of 24 cells of 400 runs. The page: "All four intervals include 10%. Which cells cross that line can change with the random draws ... it does not prove that any particular underlying rate exceeds 10%." The independent recount "got 9.00% and 11.50% at 6 × 3 rather than 12.50%". The broader statement is safer: "In **15 of 24** combinations the rule passed more than 5% of the time."
- Heading mismatch. The page does not say that joining conditions caused the false passes. It says the sign votes are not independent ("the fits share most of their training rows. Negative slopes across folds are not independent votes"), and the simulation "redraws individual feature rows, not encounters".
- The label "wait count" reads as the parent page `failed/wait-count.md`. This page is T02 · #1586 by @IvanMihienko.

Suggested row: "**count agreeing folds as votes** · A simplified rule without its permutation step passed in more than 5% of empty runs in 15 of 24 settings, at most 12.50% (9.00 and 11.50% in a recount). Its sign condition alone passed in 36.75 to 51.50% ([wait-count power, #1586](wait-count-power.md)). · The page proposes to calibrate the complete rule on whole simulated encounters."

### 29. UNCLEAR · line 26 · heading "**count a few animals as many points**"

Only T-2592 is about that ("a few animals were counted as 24 data points"). T-2537 and T-1522 are about a hidden state that both sides share (a mood, a drifting common course), which is a different fault with a different cure. The third column already has two halves; the heading has one.

Suggested: split the row, or head it "**count a few animals as many points, or forget a state both sides share**".

### 30. OK-BUT · line 26 · "A plain test on 24 steps said yes in 13% ... and in 65% if the sounds started after slow spells (T-2592)"

Correct. The page's next sentence must come along, or the row reads as a verdict on the published paper: "**This is our own simple test, not the paper's model, whose error rate we did not measure.**" The made-up experiments were laid on "ordinary moments of the same records" of killer whales.

### 31. OK-BUT · line 26 · "A rule that was wrong in at most 0.3% said yes in 14% to 98% once a hidden mood drove both sides (T-2537)"

Correct ("at most 0.3% ... the rule says yes in 14% to 98% of sets"). Scope: the moods were built to be strong enough to reproduce the result ("we made up moods strong enough to give the link of question 1"), and the range is by how long the mood lasts (14% at 0.95 kept, 98% with "a new mood on every trial"). Dolphins, two pairs. No alternative "did better" here: "With question 2 withdrawn, nothing on this page separates the whistle from a mood."

Suggested: "... said yes in 14% to 98% of sets once a hidden mood, made strong enough to give the observed link, drove both sides: the shorter the mood, the more often."

### 32. OK-BUT · line 26 · "also passed in 40 of 100 runs of whales that ignore each other and share a drifting course (T-1522)"

Correct for one of four rows: "fixed for the whole day 4 of 100 · drifts away within about 3 hours 40 of 100 · about 1 hour 44 of 100 · about 20 minutes 64 of 100". Limits: "The pooled comparison and the simulation came after the score. The simulated whales are only roughly like real ones." Credit for the "one vote a day" half of the third column: @cheack, #2714, on that same page.

Suggested: "... also passed in 40 to 64 of 100 runs of whales that ignore each other and share a course that drifts within 3 hours to 20 minutes (4 of 100 with a fixed course). Simulated after the score."

### 33. OK-BUT · line 5 · "Every result belongs to the owner of its page." (missing credit)

Many of the faults quoted were found by a reviewer, not by the page owner, and the pages name them: @siriusfreak (T-612 "Of 696 joint shifts, 339"; T-2357 correction; T-1376/T-1930 sonar recheck), @RenatBogdanov (T-1034 selection in the shuffle; T-465 rotation), @DenisSergeevitch (T-1034 date strata; T-2358 two readings; T-2537 98%), @lemonleks (cause in T-255), @sergey-nechaev (variable trains in T-2557), the automated and maintainer reviews of #477 (the 1/32 case), @cheack (T-1522 equal days).

Suggested: "Every result belongs to the owner of its page, and many of the faults named here were found by its reviewers, whom the page credits."

---

## Notes outside the strict brief

- The label `T-548` is used for `join-cycle.md` in line 21 (correct: that page is T-548) and again for `one-whale-ranges.md` in line 36 (outside my lines). Worth a look by the other reader.
- Line 7 quotes T-1674 almost word for word ("A chance comparison that is too generous does not make a finding wrong"). Correct and credited by the link.

## Could not verify

- Nothing in lines 1 to 26 was left unverified against the linked pages. I did not open the linked `experiments/` outputs or re-run any program, so "on the page" means the page text only.
- T-1430 (`id-refine.md`) is 11 lines. "All 999 conditional shuffles reproduced the gain" and "no tie could exchange offsets across labels" are on it. The detail behind them is in `experiments/id-refine.md`, which I did not read.

## Checked and found fully correct (number, direction, unit, page)

- Line 15, T-1674: 15% with shifts under 30 s left out, 5% meant and 5% after repair.
- Line 15, T-477: 0.0001 against the exact 1/32, on a made-up case.
- Line 16, T-1376: 8.1% shuffled depths, 6.5% kept order (wording: finding 9).
- Line 16, T-1930: 52% for scatter, first hunts within 10 minutes, "same minutes"; 5 and 6% for the shuffle.
- Line 17, T-1229: 7.5% of 2,000 worlds (scope: finding 11).
- Line 18, T-465: 135.3 of 157.8.
- Line 18, turn speed: 2.08 and 2.047 (placement: finding 13).
- Line 18, recipient clock: 97, 59.8, 93.0 (scope: finding 14).
- Line 19, T-2462: −0.3975 shuffled, −0.4088 observed.
- Line 19, T-536: −.033347 and −.033440 (wording: finding 18).
- Line 19, T-1093: +0.0315 for the wrong-date cue, bar 0.02. Fully correct. The page adds a recount of +0.0226 under another reading.
- Line 20, T-2557: 78 against 78, 0 of 16 trains variable. Fully correct.
- Line 20, T-1430: all 999 shuffles reproduced the gain. Fully correct; the page says "inconclusive".
- Line 20, T-2076: 77 of 86 dates fixed (lead-in: finding 19).
- Line 20, T-914: 198 of 199 shuffles (lead-in: finding 19).
- Line 21, T-255: 11% or 34%, none of 400.
- Line 21, T-548: supported, HR 14.29.
- Line 22, T-857: 0.0001 and 0.0565.
- Line 22, T-1034: 0.019, 0.029, 0.26.
- Line 22, T-2358: .17 to .65 and .03 to .20.
- Line 23, T-612: 339 of 696 joint shifts. Fully correct, third column fits. Only the credit to @siriusfreak's review is missing.
- Line 24, T-2446: .0020, +27.41%, +2.14%.
- Line 24, T-2357: 1.33.
- Line 24, T-330: 20.27%.
- Line 25, wait-count power: 12.50%, 36.75%–51.50%.
- Line 26, T-2592: 24 steps, 13%, 65%.
- Line 26, T-2537: 0.3%, 14% to 98%.
- Line 26, T-1522: 40 of 100.
- Line 7, T-1674: seven of eight, 8 to 57%. T-1467: 49, 35% (23 to 49%), "upper bound".
