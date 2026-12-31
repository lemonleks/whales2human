# Second reading of the 30 December update of `theories/current/chance-summary.md` (T-2805)

@lari4 · [#5185](https://github.com/DenisSergeevitch/whales2human/pull/5185) · 30 December 2026 · by a Claude agent (Fable 5.2) that had the draft of the update, the plan and the linked pages, and not the first reader's notes. It read the draft as it stood in the working tree on `0a9ec2fce7`, before any correction; the line numbers and quotes of the guide are of that draft. Every page linked by an added or changed sentence was read in full (13 pages added, plus `theories/failed/positive-control.md`), and where a row's number needed its source, the experiment notes behind it. `count.py` and `tools/check_guide_numbers.py` were run with `python3 -I -B`; both reproduced the saved `count.txt` and `lookup.txt` of the draft. All twenty points were taken up afterwards, three caveats of points 1, 9 and 17 only after the review of the pull request; where a caveat stands in words and without its number, the plan says why.

Result in one line: no number is copied wrongly from its page. Three statements are wrong (one unit, one stale pointer, one date in the bookkeeping), one is too sure, five are unclear, eleven need a caveat that the linked page states.

Counts: WRONG 3 · TOO SURE 1 · UNCLEAR 5 · NEEDS CAVEAT 11 · RIGHT see the list at the end.

---

## Points, most serious first

### 1. WRONG (unit) — bullet "A Brier gain over training frequency can come solely from empty dates"

Guide: "With **all five departures** on one of six dates (March 2, 112 rows)…"

Page, `theories/failed/departure-calibration.md`, "What was predictable at click five?": "261 slower ones with **five positive rows**. The outcomes and **the two dives behind them** were already known." And under "Can a nonzero forecast break the tie?": "On lines 932 and 935 … and on 938 and 940 … **All four point to one crossing** after the wearer had already tilted downward."

The five are openings followed by a departure, not five departures: two dives stand behind them, and four of the five rows are one crossing. The bullet sits under "What is one observation?", so the unit is the point of it. The other numbers of the bullet (.007440476, .007722798, .007628587, .007660001, 0.881798, 112 rows, six dates) and the verdict sentence are right.

Also missing: the 0.881798 was worked out "**After scoring** … This is a hindsight identity."

Suggested: "With all five positive rows on one of six dates (March 2, 112 rows; two dives stand behind the five, and four of them are one crossing), … Scaling training frequency by 0.881798, worked out after scoring, matched the cue score without separating any two openings on the same day."

### 2. NEEDS CAVEAT (denominator) — row "use a calibration or detector that reads later samples", T-4442

Guide: "**112/112 pre-cut cases** (38 distinct earlier peaks on 7 dates) disappeared from a single later edit alone".

Page, `theories/current/slow-inserts.md`, "Can an edit after a peak alone remove it?": "**Post hoc.** For each **rescued peak that preceded the nearest cut**, I removed every other edit. … Every case repeated." Table row "Slow, 400 ms | 112/112 | 38 | 7". And under "Same sound, different threshold": "Slow, 400 ms | **223 (1.57%)** distant losses out of 14,244", "The 14,244 opportunities are repeated placements of 446 peaks. They cannot be treated as independent observations."

The 112 are cases already selected as lost and brought back with the clean noise estimate; the check asks whether the loss repeats with only the one later cut. A reader of the guide takes "112/112" as "every earlier peak disappears". The base rate is 0.2 to 1.6% of distant peaks, the check is post hoc, it is the 400 ms row of four, and May 13 carries 141 of the 223. The page also bounds the reach: "This one-second mechanism cannot reach a baseline ending 20 s earlier."

Suggested: "… (11.84 to 11.73 dB against an 11.8 dB cutoff). Such losses were rare: 223 of 14,244 distant peaks (1.57%) with 400 ms cuts, repeated placements of 446 peaks. Post hoc, all 112 of those that lay before the nearest cut were lost again with that one later cut alone (38 distinct peaks, 7 host dates). The mechanism reaches one second back, not a baseline ending 20 s earlier."

### 3. UNCLEAR — advice cell of the row "treat excerpts of two clocks as independent", T-4035

Guide: "Count independent phase resets before sizing the test. With unknown dependence inside dates **the conservative upper bound is 1**."

Page, `theories/current/clock-direction.md`, "What survived on the tags?": "Even assuming independent phase choices for each block the tail missed the planned .05 requirement. … With unknown dependence inside dates the conservative upper bound is 1. **This is an uninformative bound.**" `experiments/clock-direction/README.md`: "Both conservative bounds are 1. An upper bound of 1 gives no useful exclusion."

On the page the bound is on the two-sided tail (the p-value) of the 14-date tag comparison. In the guide it follows "Count independent phase resets" and reads as "at most one independent reset", a different and much stronger statement.

Suggested: "Count independent phase resets before sizing the test. On the 14 Dominica dates, with dependence inside dates unknown, the conservative bound on the tail is 1, which the page calls uninformative."

Same row, second sentence, NEEDS CAVEAT (minor): "moved false alarms from 0% to 100%". Page: "makes the false alarm rate **range** all the way from 0% to 100%. … **These extremes are constructions, with no claim that real clocks have those joint phases.**" Suggested: "… changing only the dependence between excerpts made the false alarm rate range from 0% to 100% in constructed examples."

### 4. NEEDS CAVEAT — row "Requiring two gates, or after minus before", T-4416

Guide: "the 4 s gate alone saw it in 80% of studies while both gates together saw it in only 24%".

Page, `theories/failed/diving-answer.md`, "How strong was the test": "None (false alarms) | **7%** | **1%**" and "None, but more calls on both sides of diving calls | **99%** | **2%**".

The row presents the second gate only as a loss of power. The same table shows what the second gate was for: with no answer and more calls on both sides, gate 1 alone "finds" in 99% of studies and both gates in 2%, and gate 1 alone has 7% false alarms where both have 1%. A reader who drops the second gate on the strength of this row gets that.

Suggested addition: "The second gate is not free to drop: with no answer and more calls on both sides of diving calls, the 4 s gate alone fired in 99% of studies and both gates in 2% (7% and 1% with nothing there)."

### 5. WRONG (stale pointer) — lead of "Which comparison are you planning?"

Guide (unchanged sentence): "**In the last row a planned check caught it in time.**"

That sentence was written for the row "search many rules and keep the best" ([T-3509]: "That last check was planned and stopped the claim"). The update appends seven rows after it, so the last row is now T-3903 with T-4442, where nothing was caught in time (both of its checks are simulated edits, one post hoc). It was already one row off at `HEAD` (the T-3974 row by another author); the update makes it eight rows off.

Suggested: "In the row on searching many rules a planned check caught it in time."

### 6. TOO SURE — row "trust a log-loss gain over shuffles alone", T-4279

Guide: "**Because** average log loss penalizes low probabilities, a forecast that varies with order can beat its shuffled versions while losing to one that ignores the cue. Matching the oldest position alone gained .00576 bits against shuffling and lost .01555 against ignoring older order on the same predictions".

Page, `theories/current/last-fixed.md`, "Why include the blind forecast?": the log-loss argument is for "our main rule", where "its mean probability equals the blind forecast". The numbers come from the next paragraph: "**In a follow-up** we gave extra weight for matching only one older position at a time. **Then even the average probability can move. In the Pacific catalogue**, matching the oldest position alone gained .00576 bits against shuffling and lost .01555". `experiments/last-fixed/README.md`, "Position checks after seeing the main scores": S02, position 1: B −0.01555, P −0.00545, shuffle +0.00576; opening: "In an **exploratory** one-position check". Page, "Scope": "The Pacific numbers have no clock here."

So the example is not a pure case of the stated cause: about .010 of the .01555 lost to the blind forecast is the averaged forecast itself being worse (P against B), which the main-rule argument excludes. The numbers are from an exploratory follow-up, on a catalogue in list order (the guide's own row on T-4159 warns about list order). "Ignores the cue" should be "ignores the older order", as the page has it: the blind forecast still uses the latest call and the counts.

Suggested: "A forecast that varies with order can beat its shuffled versions and still lose to one that ignores the older order: average log loss punishes the low probabilities among the shuffles. In an exploratory follow-up on the Pacific catalogue (list order, no clock), where the average probability moved as well, matching the oldest position alone gained .00576 bits against shuffling and lost .01555 against ignoring older order on the same predictions." Advice cell: "order-blind forecast" for "cue-blind forecast".

### 7. NEEDS CAVEAT — row "shuffle role labels without keeping call durations or separate voices", T-4275

Guide: "Allowing a single caller to overlap itself **inflated** an apparent switching excess: … removing 47% of the excess (72% for two roles on surviving pieces)".

Page, `theories/current/role-intervals.md`, opening: "A restriction on one role removes 47% of the excess changes. **The planned half failed**, even though removing the largest date gives 52%." Third paragraph: "the two-role restriction removes 72%. **The latter assumption is hard to defend for a pool of callers.**" Last paragraph: "The exact comparison says how the reference moves under an occupancy rule. It does not show real turn-taking." `experiments/role-intervals/README.md`: "**The predicted reduction of at least half failed.** … Neither rule fits a caller's resting time."

Numbers right (2,393; 760 → 851 against 954; 47%; 72%; 1,544; 536 → 518). Left out: the plan predicted at least half and that failed (47.12%), and the page itself calls the two-role assumption hard to defend. "Inflated" says the free shuffle was wrong by that much; the page only says how far the reference moves.

Suggested: "A shuffle that lets one caller have two codas in progress sets the reference lower: on 2,393 screened starts, forbidding overlap for one role moved expected switches from 760 to 851 against 954 observed. That removes 47% of the excess, short of the half the plan predicted (72% if both labels are single callers, which the page calls hard to defend for a pool of callers), and it shifted even the 1,544 non-overlapping pairs from 536 to 518."

### 8. NEEDS CAVEAT — row "shuffle a table whose rows are not in time order", T-4159

Guide: "lag-1 click-count persistence was 0.517 in catalogue list order against 0.257 by the clock of S19A".

Page, `theories/current/cross-ocean-seq-nclicks-lag1-perm.md`, "By the clock (added 29 December 2026, #4716)": "the score is `0.257` by the clock of `S19A` and `0.517` in list order. **It stays above zero by the clock (exact sign flips, p = 0.0007).** We have no clock for the earlier years." `experiments/s01-clock-neighbors/README.md`: "The pages keep their status: they claim likeness in the list, and that stands."

The row reads as if time order might remove the pattern. The page says it halves and stays. Also say that the 3,071 calls are those of 2014 to 2016, one tag per date, and that the number is the excess over within-date shuffles.

Suggested: "… the excess lag-1 likeness of click counts was 0.517 in list order and 0.257 by the clock of S19A, still above zero (p = 0.0007). 63 of the 80 dates are from 2005 to 2010, where rows are sorted by click count and no clock exists; they scored 0.764."

### 9. NEEDS CAVEAT — row "give equal weight to sparse strata", T-3882

Guide: "With ordinary weights on the same shared directions, the review check gave 0 false shifts and 95–100 detections per 100".

Page, `theories/current/lander-shift.md`, "After review": "Shared directions with ordinary weights gave 0 false shifts and 95–100 detections per 100. Equal cell weights caused the failure. **With both recorders noisy the 705-only fit failed even under ordinary weights.**" `experiments/lander-shift/README.md`: "Equal tracks, both recorders noisy: 12 / 94 … 14 / 95", "**Every AMAR705 observation, arrival difference and clock error is generated.**", "This noise model is illustrative", and the review arms are "Post hoc".

Numbers and the causal clause are right ("Five late rows in three sparse cells therefore carry 60% of the late weight"; "Giving equal weight to rare cells causes the failure here"). Left out: ordinary weights were clean only with one recorder taken as exact, and one side of the pair is simulated throughout.

Suggested addition: "… (post hoc review check). With both recorders noisy, one of the two ordinary fits still gave 12 and 14 false shifts per 100. One recorder's observations are generated throughout."

The advice cell ("Check how many rows carry each stratum's weight, and test the weighting rule on simulated null and step records") is what the page did, not what it proposes; its own next check is a simulated change of range scale from 1.08 to 0.82. Acceptable under the column head "What the page did or proposes".

### 10. NEEDS CAVEAT — advice cell of the row "gate on earlier activity…", T-4217

Guide: "Read a gated score against moved bouts: 5.0% there."

Page, `tools/onset-bench.md`, "Limits": "**Moved bouts share nothing with the listeners.** No hour, noise or company in common. A real beginning has all three, so real false alarms can be higher. … *Note of 28 December 2026: T-4582 made one. … at the ends of what they allow A, B, C and F for the score of A are found one and a half to three times as often.*"

All numbers of the row are right and current (43.9 and 19.4%; 13.8 and 6.6%; 6.2 to 8.5%; 3.6 to 3.8% where 2.5% is meant; 12 in 201, 6.0%, 6.2%; 10 in 201; 4.5 to 5.0% and 5.1 to 5.3%; "its plan's stopping check failed as written"). The advice gives the 5.0% without the limit the page puts first, although the guide's own row "forget a state that both sides share" has 20 and 18% against moved bouts with a shared state. The 5.0% is 2022 with 2024; 2023 gives 4.8%.

Suggested: "Read a gated score against moved bouts: 5.0% there (4.8% on the third season). Moved bouts share no hour, noise or company with the listeners, so real false alarms can be higher (see the row on a shared state)."

The same holds for the new sentence in step 1 of "Before you score", which is otherwise right.

### 11. NEEDS CAVEAT — row "use a calibration or detector that reads later samples", T-3903

Guide: "across 52 windows a 20° later turn reversed continuation sign in 26 cases and a 5° turn in 7".

Page, `theories/current/prior-orientation.md`: "A **simulated** change of mounting tests dependence of the estimate on later data. **It does not show that the tag actually moved.** … We did not re-estimate those forecasts or attribute any gain to leakage." Counting rule: "For each window take the largest absolute change over the positive and negative turns about each tag axis … Count a reversal if either direction of a sign change occurs". "Post hoc · one later change per tag": "Hold each original frequency fixed when refitting the changed past. Reversal counts for P drop **from 26 to 6 at 20° and from 7 to zero at 5°**. Choosing the frequency anew accounts for much of the sensitivity of P."

Numbers right (6,200; −25.18° to −11.69°; −8.53° to +4.92°; 52; 26; 7). The first pair of numbers is one window ("the first qualifying window of sw15_090a"). The 26 and 7 are a union over both directions about three axes, and the page's own post hoc check puts most of it down to re-choosing the frequency.

Suggested: "On one window, keeping the first 6,200 sensor samples identical … Across 52 windows a simulated later turn of 20° about some tag axis reversed the continuation sign in 26 and one of 5° in 7 (6 and 0 with the fitted frequency held fixed, post hoc). The page does not show that a tag moved and attributes no gain to leakage."

### 12. WRONG (bookkeeping) — new point "Update of 30 December 2026", last sentence

Guide: "Passages **merged after 28 December** by other authors (`descent-partners.md`, `third-click.md`, `switch-margin.md`, `listener-gain-coverage.md`, `coda-imprint.md`, `galapagos-clock.md`, `answer-budget.md`, `paired-date-listener-selection.md`, `return-tag-off`, `tempo-support.md` and `role-audit.md`)".

`git log` on `main`: #3793 (`answer-budget.md`) merged 2026-12-28 08:37 +01:00, #3798 (`galapagos-clock.md`) 08:46, #3810 (`tempo-support.md`) 08:50, #4003 (`coda-imprint.md`) 10:10, #4290 (`listener-gain-coverage.md`) 17:09, all on 28 December. Only #4380, #3974 and #4686 are of 29 December. What the eleven share is that they came after the second merge of 28 December (`2b0d7aba3`, 07:32 +01:00), the last one the plan records.

Suggested: "Passages that reached `main` after the second merge of 28 December (`2b0d7aba3`) …". The same in point 3 of the plan's new section.

The neighbouring "six already cited in passages merged after 27 December" has the same weakness: #3807 (`exact-returns.md`) and #3817 (`clock-cutoff.md`) were merged at 23:27 and 23:53 +01:00 on 27 December, which is 28 December only in Moscow time. Safer: "that came with the merges of 28 December or later".

### 13. UNCLEAR — same point: "Of the 120 files this page linked before this update, 26 had changed or were newly linked since the last update"

Not reproducible as written, because "the last update" names no commit and "files linked before" cannot contain files "newly linked". At `HEAD` the guide links 126 paths, 120 of them `.md`. Against the merge of #4213 (`bb1b381f54`) I get 9 newly linked and 9 changed, 18. Against the last commit of the earlier update branch (`4038f97b38`) 14 and 10, 24. Against the merge before it (`14eb325180`), `.md` only, 15 and 11, 26, but that set contains `experiments/chance-summary/plan.md` and the passage on T-3587 that the writer added himself. The 27 December point says "26" for its own set as well.

This is the same kind of place that the review of the last pull request named ("the set of files that the 26 belongs to").

Suggested: name the base commit and the kind of file, for example "Of the 120 `.md` files this page linked at `<commit>`, N had changed since `<commit>` and M were linked by passages merged since then", with the two lists in the plan. I could not confirm 26.

### 14. NEEDS CAVEAT — "(counts, …)", the link to `count.txt`, in the new point and in the 27 December point

Guide, new point: "marked 51 as mainly about method, 28 as partly and 33 as not … ([counts](../../experiments/chance-summary/count.txt)". 27 December point (unchanged): "The 124 new pages … marked 32 … 67 … 25 ([counts]…".

`count.txt` no longer prints either set. `count.py` is unchanged and lumps readers 6 to 10: "update: 236 more pages listed: 219 by opening, 17 by links an anchor page; readers: 6, 7, 8, 9, 10 / update marked: 83 yes, 95 partly, 58 no; marked yes or partly: 178". The numbers of the guide are right by subtraction and by a direct count of `pages.csv` (reader 10: 112 rows, 51 yes, 28 partly, 33 no, 109 by opening, 3 by link), but the linked file shows neither 112/51/28/33 nor, any more, 124/32/67/25. The docstring of `count.py` still says "readers from 6 on the update of 27 December 2026".

Suggested: have `count.py` print readers 6 to 9 and reader 10 on separate lines, or say on the page "by subtraction from the counts".

### 15. UNCLEAR — advice cell of the same row, for T-4442

Guide: "Truncate the raw sensor **or audio** input at the prediction time, including calibration **and noise-estimation** steps; changing future processed pitch alone cannot catch upstream leakage."

`prior-orientation.md`, "How to use this", supports the sensor half word for word ("truncating the **sensor input**, including the steps that select calibration intervals"; "changing future *pitch* samples as a control cannot test the use of future *sensor* samples"). `slow-inserts.md` has no prediction time and proposes something else, "Next test": "score both the usual detector and one whose noise estimate uses only past samples. **First measure its false positives on unedited sound.** The clean host power used here is available in a software experiment only."

Suggested: "For a forecast, truncate the raw sensor input at the prediction time, calibration included; changing future processed pitch alone cannot catch it. For a detector, T-4442 proposes to score one whose noise estimate uses only past samples beside the usual one, after measuring its false positives on unedited sound."

### 16. NEEDS CAVEAT — step 3 of "Before you score", T-4061

Guide: "That tool also checks five pre-score questions that accounted for the main remark in 93 of 193 open works **recounted by two readers** (agreement on 145 of 193, kappa 0.67)."

Page, `tools/five-questions.md`, "How we counted": "They are **not a random sample, and these are not error rates of the project**." "Each work has one code for the main point of our comment. The first reader is the agent that ran the checks, the second a fresh agent of the same model that saw only the comments. **No person sorted them.**" Opening: "In 93 of 193, two readers agreed that our main remark was one of these five. The first four can be answered before the score is opened. For the fifth … the answer comes with the score."

Numbers right (93 = 21+37+11+5+19; 145 of 193; 0.67; 95% and 51%). Two readers coded the comments; they did not recount the works. Without "not a random sample" the 93 of 193 reads as a rate for the archive, which the guide's opening is careful not to give. The first sentence: the check with 95% and 51% is of T-2800 (#4010), told on the page of T-4061, not "in T-4061".

Suggested: "… as T-4061 (linked) tells of its authors' own check for upside-down echoes: it found 95% of perfect planted copies and said 51% on real echoes with known delay, the same as a coin. That tool asks five questions, four of them before the score. In 93 of 193 open works that its authors recounted, two agents coding the comments agreed that the main remark was one of the five (they agreed on 145 of 193, kappa 0.67). The 193 are no random sample and give no error rate."

### 17. NEEDS CAVEAT (minor) — second half of the role row, T-4407

Guide: "two non-overlapping assignments with the same call counts per speaker gave 1,061 or 1,420 changes against a common shuffle mean of 1,061.44".

Page, `theories/current/hidden-callers.md`: same numbers, and "These are model limits. They do not establish who called". `experiments/hidden-callers/README.md`: "These are **hypothetical identity assignments**. No bit is edited."; the changes are "individual changes" of identity on 2,368 starts, not the role switches (954) of the first half of the row; and "Ending the whole affected recording" (a follow-up after @egbred withdrew advice the first roster had followed): "**1,057 or 1,414** changes against the same 1,057.21 … Both scales still allow opposite signs". The theory page still prints the first numbers, so the guide's are on the page, but a later reading exists beside them.

Suggested: "two hypothetical assignments of the other voices, with the same number of calls per speaker and no speaker overlapping itself, gave 1,061 or 1,420 changes of speaker against a common shuffle mean of 1,061.44 (1,057 or 1,414 against 1,057.21 in a later roster)".

### 18. NEEDS CAVEAT (minor) — row "Planting isolated trials or the wrong pulse shape", T-4034

Guide: "When the planted pulse started halfway through the five-second window …, the original template gave the wrong sign on all six shared schedules … recovering both signs in 0 of 10,000 pooled draws against 10,000 with the late template".

Page, `theories/failed/overlap-background.md`, "A late movement reverses the estimate…": "**After seeing the primary scores** we planned a second injection." "Over the pooled draws the original fit recovered both signs **0, 1 and 1 times in the three designs**." "Duration and latency changed together. Neither template has been established on whales. **Keep this constructed counterexample separate from the primary prediction.**"

Numbers right (8,048; 8,294; 9,321; 12.73 points; "prediction failed"; all six; 0 and 10,000). Left out: the late-pulse check was planned after the primary scores, and isolated trials failed with the wrong template as well (1 and 1 of 10,000), so the 0 is not a cost of the shared trace.

Suggested: "In a second injection planned after the primary scores, the pulse started halfway … recovering both signs in 0 of 10,000 pooled draws (1 of 10,000 with isolated trials) against 10,000 with the late template. A constructed counterexample, which the page keeps apart from the prediction."

### 19. UNCLEAR (minor) — the same T-4416 row

Guide: "An initial planting bug that spilled answers from 24 empty stretches had overstated power as 90 to 96%."

Page, "How strong was the test", "Corrected": "They gave 90 to 96% **for one in four** and 43 to 49% for one in ten, and we did not say here that this was **gate 1 alone**. The same error put back into the new program gives 89% and 40%."

The guide does not say for which case, so the 90 to 96% cannot be set beside the 80% it replaces.

Suggested: "A first version that moved answers planted in 24 stretches without a call of another whale had given 90 to 96% for one in four, gate 1 alone, where the corrected count gives 80%."

### 20. UNCLEAR (bookkeeping, small) — header and new point

- Header and plan still carry the placeholders "(#PR, @OWNER)" and "@OWNER (#PR)".
- The header lost "for `main` at `5b9dbeb7d`" of the 27 December update, and neither the new point nor the plan's new section names the commit of `main` at which the rule lists 502 pages. Every earlier point names its commit. `HEAD` here is `0a9ec2fce7`.
- "adding 112 unread pages to the 393 already in the table (including the 21 left unread on 28 December)": the bracket hangs on the 393, but the 21 are among the 112 (checked: all 21 are rows of reader 10). Suggested: "adding 112 unread pages, among them the 21 left unread on 28 December, to the 393 already in the table".
- "13 added in this update (seven new rows on comparisons, two on power, one bullet …, and links to the onset bench and five-questions tool)": the seven rows cite nine pages, the onset bench among them, so the list counts it twice and still sums to 13 only by pages (9 + 2 + 1 + 1). Suggested: "13 added in this update: nine in seven new rows on comparisons, two in rows on power, one in a bullet on Brier scores, and the five-questions tool under 'Before you score'".
- "no second reading has checked this update yet": this report is one. It read the draft as it stood before any correction.

---

## Checked and found right

- **Title and last bullet:** 392 = pages marked yes or partly (135 yes + 257 partly of 505). `count.py` prints it.
- **New point, counts:** 502 listed (475 by the opening, 27 by a link); 393 + 112 = 505 rows; reader 10 has 112 rows, 51 yes, 28 partly, 33 no; all 393 earlier rows have readers 1 to 9; no duplicate page, no missing file; "listed now but not in the table: none"; three pages in the table no longer listed. Nineteen of the 112 are linked (the 13 + the 6 named), each marked `on_the_guide`.
- **"What is here":** 91 pages of the table linked; 301 marked yes or partly and not linked; 21 study pages linked outside the table = 18 with a row + 2 named only (`injected-response.md`, `human-control.md`) + the lookup tool. The split of the 18 (2 + 2 + 2 + 12) matches the names `count.py` prints.
- **Lookup:** rerun, same output: 621 numbers, 618 found, 2 found rounded, 1 not found (80% on `galapagos-clock.md`, which prints 80.01% at 67 pairs and 79.56% at 66, as the point says). None of the numbers added by this update is missing.
- **T-89 qualification:** "20 of the 31 starts belonged to two sound types with no foraging drop found in the source paper, leaving eleven" stands on the note about T-5074 on `positive-control.md` (16 of an unknown sonar of 2005 and four of 6–7 kHz sonar; the other eleven are six of 1–2 kHz sonar and five of killer whale sounds). "Inconclusive" kept. Optional, from the page that note links (`experiments/papers-again/README.md`): the one start T-89 could score was of the 6–7 kHz sonar, one of the twenty, "so the known reaction was never put to its test". That sharpens the row more than the split does.
- **T-4217 row, numbers:** all right and current, see point 10. The row label fits what the page shows.
- **Step 1 sentence on the onset bench:** right (with the caveat of point 10).
- **T-4035, numbers:** 16 excerpts, 1,798 of 1,901, 94.58%, .4 s, 0.00000626 against 0.47291.
- **T-4279, numbers:** .00576 and .01555, "on the same predictions"; the advice is the page's own last paragraph.
- **T-4275 and T-4407, numbers:** all on their pages.
- **T-3882, numbers and cause:** 41 to 58, 55 to 68, 60%, 0 and 95–100, "planned simulation failed".
- **T-4159, numbers:** 3,071, 14 dates, 0.517, 0.257, 63 of 80, 0.764. The advice is supported.
- **T-3903 and T-4442, numbers:** all on their pages (243.964 s, 243.084 s, 11.84, 11.73, 11.8 dB, 112/112, 38, 7).
- **T-4416, numbers and verdict:** 80%, 24%, 31%, 7%, 46%, 99%, 24 stretches, 90 to 96%; "Verdict by the plan: none seen" is the page's wording.
- **T-4034, numbers and verdict:** see point 18; the page lies in `theories/failed/` and says "Where the prediction failed".
- **`departure-calibration.md`, verdict:** "The forecast fails its planned comparisons. Whether a whale responds remains inconclusive" is the page's sentence.
- **Verdict words overall:** no page is called failed that does not say so; "inconclusive", "open" and "none seen" are kept as their pages have them. T-4279's "We retire the joint prediction" and T-4159's "Exploratory" are not mentioned, which is acceptable for rows about the comparison.

## Not checked

- The other 99 pages that reader 10 read, and whether its marks (yes, partly, no, kinds) are right. Only the counts of the marks were checked.
- Whether reader 10 read each page in full, and whether the 13 are the clearest cases among the 79 marked yes or partly.
- The "26 changed or newly linked files" one by one. I could not rebuild the set (point 13) and read only `positive-control.md` of it.
- Passages by other authors and earlier passages of the guide, except the one sentence of point 5.
- The studies themselves: no program of a linked page was run, and no number was recomputed from data. `experiments/` notes were read only where a row's number or caveat needed them (`hidden-callers`, `role-intervals`, `lander-shift`, `s01-clock-neighbors`, `last-fixed`, `clock-direction`, `papers-again`).
- `SOURCES.md`, `LOG.md`, `DISCOVERY_REVIEWS.md` and the README: the working tree has no change to them, so the three records every pull request needs are still to be written.
