# T-5027 · What do the onset comparisons of hunting records find of a response when the caller shares a state with the listeners?

**A state at the edge of what the tables allow decides whether a difference of after and before finds a response that was put in.** One listener in twenty was made silent for 65 s from the first slow click. After minus before, read against zero, finds that in 46% of studies when the onsets are placed evenly. It finds it in 16% when the onsets follow minutes that were as much quieter as the tables allow, where it says "found" in 14% with nobody responding. It finds it in 78% when they follow minutes as much busier. The rule "a reaction" of [T-2038](../discoveries/slow-click-listeners.md) goes from 35% to 9 and 69%, and at the quiet end it is called less often with the response (8.7%) than without one (12.6%): the response and the state cancel. Both shares count a drop and a rise alike. The rises that the state makes go, and more drops are found ([by side](#one-listener-in-twenty-falls-silent)).

**By the rule of the plan, none of the five comparisons that kept their rate in [T-4582](onset-state.md) kept its sight.** Two of the six expectations failed, both about them. Held to a true 5%, 24 of the 48 pairs of E, G and F for the scores of E and E2 differ from the same response with the onsets placed evenly, and D in 8 of its 12. A second program with other seeds finds 24 of 48 again, and not the same 24: the cut-off of a true 5% comes from 2,000 studies and moves with them. At p ≤ .05 the differences repeat, and they are small beside what happens to a difference. D, E and F for the scores of E and E2 find fewer responses after a quiet stretch and more after a busy one, by 1 to 4.5 points where they differ by the plan's rule. The gate on the steps just before (D) finds the silence of one in twenty in 24 to 28% of studies in all five worlds and an exchange of roles in 46 to 51%. The band of equally busy moments (G) is fair against a state of the minute by construction, and finds the silence in 31% there as it does with the onsets placed evenly. Against a state of the last 15 s it finds 37.4 and 25.0%.

This is a check of methods. The responses are made up, no whale is tested and no published result was rescored. A comparison that a shared state can fool or blind does not make a finding wrong.

@lari4 · [#5027](https://github.com/DenisSergeevitch/whales2human/pull/5027) · by Claude Code (Fable 5.2) · [plan](../experiments/onset-planted-state/plan.md), public in `69d2e4c722` before any response was put into a world with a state, with ten notes in `9ff0f926f7` before the first run ([times](#the-order-of-things)) · exploratory: every recording was used before · follows [T-4582](onset-state.md) and [T-4217](onset-bench.md), whose limit "no response was put in" it takes up · [replay](../experiments/README.md#onset-bench-a-response-under-a-shared-state)

An *onset test* asks whether a hunting whale's clicks change after another whale begins to make slow clicks. T-4217 measured what six such comparisons find of a response put into the listeners' records, with the bouts moved to other recordings. T-4582 put the moved onsets where the listeners had been busier or quieter, changed no click, and measured false alarms. Here both are done at once: the onset gets its place from the records as they were, and then a response is put in.

**Words.** A *step* is 5 s of a listener's record, *active* with two clicks or more. *Points* are points of the share of active steps. The *excess* before an onset is that share among the listeners just before a beginning, minus the same at every second of the recording. A *study* is one made-up set of records: the bouts moved to other recordings, and as many weeks as the set has drawn anew with replacement (*weeks redrawn*). A study is *found* by a comparison at p ≤ .05, which is what a page would call a finding. The *rate* of a comparison is the share of studies found with nobody responding. Its *sight* is the share found when a response was put in. *Equally busy* moments are the seconds of the same recording at which its listeners had as many active steps in the minute before.

## The worlds and the responses

All on the tables of T-2038 for 2022 and 2024. A bout is moved to another recording, so no listener heard it begin.

| | World | The excess before the onset that it has, with nobody responding (T-4582) |
| --- | --- | --- |
| R | Moved bouts at their own times, the world of T-4217 | −0.07 points in the minute |
| U | Every beginning at a second drawn evenly. The reference of the four below | +0.02 in the minute |
| M− | The chance of a second is exp(β × the share of active steps of the listeners in the minute before), β = −0.596: the low end of what the tables allow | −0.93 in the minute |
| M+ | The same at the high end, β = +0.511 | +0.85 in the minute |
| Q− | The same with the 15 s before, β = −0.396: the low end of what the tables allow for the 15 s | −1.54 in the 15 s, −0.53 in the minute |
| Q+ | The same at the high end, β = +0.411 | +1.67 in the 15 s, +0.61 in the minute |

The tables themselves show −0.09 points for the minute, with a 95% range from −0.94 to +0.82, and +0.17 (−1.53 to +1.68) for the 15 s ([T-4582](onset-state.md#what-the-tables-show-of-a-state)). So M− and Q− are worlds where the onsets follow quiet stretches, M+ and Q+ busy ones, each at the edge of what the tables do not exclude. Two more worlds, `minute` at β = −1 and +1, go beyond that and are in the [output](../experiments/onset-planted-state/output.txt) only.

Three responses, by the rules of T-4217, from the step that holds the first slow click and for 65 s:

- **Silence at 10%:** each listener at a beginning, with a chance of 10%, has no clicks.
- **Silence at 5%:** the same with 5%. New here.
- **Exchange at 30%:** at each beginning with two listeners 30 degrees apart or more, with a chance of 30%, one such pair exchanges its clicks. The listeners together then click as before in every step.

5,000 studies for each response in each world, with seeds 10,000 to 14,999, so a share has 95% limits of at most 1.4 points either way. 2,000 studies with nothing there, with seeds 0 to 1,999.

**With nothing there,** studies found of 2,000. These are the counts of T-4582, which the program gave again number for number.

| | Comparison | U | M− | M+ | Q− | Q+ |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | After minus before, range of weeks against zero | 171 | 281 | 495 | 149 | 300 |
| B | The same score, band of random moments | 104 | 348 | 332 | 143 | 177 |
| | *"A reaction" of T-2038: A and B* | 90 | 251 | 328 | 105 | 173 |
| C | Clicks after over before, against other start times | 135 | 209 | 207 | 261 | 304 |
| | *"A drop is seen" of T-3274, 50 meant* | 59 | 15 | 176 | 8 | 274 |
| F:A | Score of A, band of moved bouts | 134 | 398 | 357 | 167 | 204 |
| D | Gate on the steps just before, band of random moments | 95 | 97 | 102 | 91 | 80 |
| G | Score of A, band of equally busy moments | 101 | 122 | 106 | 112 | 115 |
| E | Change against the same listener a minute earlier, against zero | 124 | 110 | 128 | 127 | 124 |
| F:E | Score of E, band of moved bouts | 94 | 91 | 109 | 106 | 101 |
| F:E2 | Score of E2, band of moved bouts | 85 | 80 | 101 | 85 | 105 |

100 of 2,000 is 5%. The 122 of G in M− is the cell that T-4582 called too generous, in a world where G is fair by construction.

## One listener in twenty falls silent

Per cent of 5,000 studies found. **Bold: differs from U study by study,** the rule of the plan: with *gained* the studies found in the world and not in U, and *lost* the reverse, |gained − lost| > 3 × √(gained + lost).

| | Comparison | U | M−, quiet minute | M+, busy minute | Q−, quiet 15 s | Q+, busy 15 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | After minus before, against zero | 46.3 | **15.5** | **77.9** | **30.4** | **64.8** |
| B | The same score, band of random moments | 34.9 | **8.7** | **68.6** | **19.9** | **54.5** |
| | *"A reaction" of T-2038* | 35.3 | **8.7** | **69.3** | **20.5** | **54.7** |
| C | Clicks after over before | 15.5 | **7.6** | **29.2** | **6.4** | **38.8** |
| | *"A drop is seen" of T-3274* | 14.1 | **5.4** | **27.9** | **4.0** | **37.0** |
| F:A | Score of A, band of moved bouts | 37.7 | **10.2** | **71.2** | **22.1** | **56.1** |
| D | Gate on the steps just before | 26.0 | **23.9** | 27.6 | **23.6** | **28.2** |
| G | Score of A, band of equally busy moments | 30.8 | 31.1 | 31.1 | **37.4** | **25.0** |
| E | Change against the same listener a minute earlier | 8.2 | 7.4 | 8.9 | 7.8 | 8.5 |
| F:E | Score of E, band of moved bouts | 8.3 | 7.2 | **9.4** | 7.5 | 8.5 |
| F:E2 | Score of E2, band of moved bouts | 10.0 | **7.5** | **11.3** | **8.6** | 10.2 |

At the quiet end of the minute A is found about as often with the response (15.5%) as without (281 of 2,000, 14.1%). B, "a reaction", C and F:A are found less often with it than without. "A drop is seen", which names one side, is found more often with it (5.4%, and 15 of 2,000 without).

**"Less often" is not blind to the drop.** @abarsegov split "a reaction" in M− by the side of the score, with the weeks, places, draws and random moments of seeds 10,000 to 14,999 held the same in all three rows ([count](https://github.com/abarsegov/whales2human/blob/68115344db22d5d7da357afe236cf08f6514f015/experiments/quiet-onset-sign/README.md), [comment](https://github.com/DenisSergeevitch/whales2human/pull/5027)). Of 5,000 studies:

| M− | A drop | A rise | Either |
| --- | ---: | ---: | ---: |
| Nobody silent | 11 | 601 | 612 (12.2%) |
| One in twenty silent | 415 | 20 | 435 (8.7%) |
| One in ten silent | 2,691 | 0 | 2,691 (53.8%) |

From the first row to the second 581 rises go and 404 drops come. So 415 of the 435 lie on the side of the response. The 12.6% of the lead is 251 of the 2,000 studies with other seeds. A script of our own gave every number of this table again on 30 December 2026; no kept program here prints them.

E2, the change for listeners with 30 clicks before the onset, is left out of these tables. It is found in 37 to 44% of studies with nothing there and less often with any response (7 to 28%).

## One listener in ten falls silent

| | Comparison | U | M− | M+ | Q− | Q+ |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | After minus before, against zero | 90.9 | **64.8** | **98.2** | **82.0** | **96.2** |
| B | The same score, band of random moments | 85.8 | **53.4** | **97.4** | **74.5** | **94.3** |
| | *"A reaction" of T-2038* | 86.2 | **53.8** | **97.6** | **74.7** | **94.1** |
| C | Clicks after over before | 42.1 | **22.8** | **60.9** | **18.7** | **69.6** |
| | *"A drop is seen" of T-3274* | 41.5 | **22.1** | **60.1** | **18.0** | **68.9** |
| F:A | Score of A, band of moved bouts | 86.8 | **56.1** | **97.8** | **75.6** | **94.7** |
| D | Gate on the steps just before | 71.3 | **68.8** | **74.4** | **67.4** | **75.3** |
| G | Score of A, band of equally busy moments | 81.6 | 81.4 | 81.6 | **85.5** | **76.2** |
| E | Change against the same listener a minute earlier | 12.1 | **10.0** | **13.9** | 11.4 | 13.0 |
| F:E | Score of E, band of moved bouts | 13.8 | **10.7** | **16.1** | **12.4** | 14.8 |
| F:E2 | Score of E2, band of moved bouts | 19.2 | **14.7** | **22.9** | **17.2** | 20.5 |

## Listeners exchange roles at 30% of beginnings

| | Comparison | U | M− | M+ | Q− | Q+ |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | After minus before, against zero | 7.5 | **13.8** | **24.5** | 6.7 | **14.7** |
| B | The same score, band of random moments | 4.9 | **16.9** | **15.3** | **6.4** | **8.1** |
| C | Clicks after over before | 6.3 | **10.0** | **9.4** | **12.4** | **14.2** |
| F:A | Score of A, band of moved bouts | 5.6 | **19.1** | **16.8** | **7.6** | **9.0** |
| D | Gate on the steps just before | 48.9 | **46.4** | 50.7 | 47.5 | 50.6 |
| G | Score of A, band of equally busy moments | 4.5 | 4.6 | 4.6 | 4.9 | 5.0 |
| E | Change against the same listener a minute earlier | 37.0 | **34.5** | **38.7** | **35.3** | 37.8 |
| F:E | Score of E, band of moved bouts | 43.9 | **41.9** | 45.5 | 43.1 | **45.6** |
| F:E2 | Score of E2, band of moved bouts | 35.6 | **31.7** | **38.8** | **33.8** | 37.1 |

An exchange leaves every mean as it was. What A, B, C and F:A find here is the state: each of the 20 shares lies 0.3 to 1.3 points below its rate with nothing there, which comes from other seeds.

## Held to a true 5%

For each world the cut-off of p is the largest at which at most 5% of its own 2,000 studies with nothing there are found. That takes the state as known, which no page can. The plan said it would show "how much of what is found is sight and not the state". For a comparison that the state fools it shows less, as [the second count](#the-second-count) pointed out: the cut-off makes a p stricter that is still measured from zero, while the state has moved where the score lies with nobody responding.

**These shares repeat less well than the others.** The second program ran every cell with seeds of its own. Of 186 shares at a true 5%, 79 lie more than two standard errors from those here and 49 more than three, counted as separate draws. Of the 384 shares at p ≤ .05, 14 and none do, where about 17 and 1 are expected (`extra.py agree`). The cut-off comes from 2,000 studies and is then used as if it were known.

- **Knowing the state does not make up for it at the quiet end.** A finds the silence at 10% in 84.9% of studies in U and in 37.2% in M−, the silence at 5% in 35.5% and in 4.8%. Its cut-off in M− is p ≤ .006. With nobody responding its score there is +0.62 points on average. One listener in twenty falling silent takes it to −0.71, about as far from zero on the other side, and one in ten to −2.02. At the busy end A finds 79.1 and 32.4%. A two-sided p with a cut-off is a blunt way to allow for a state. A score read against the lean that the level before predicts might do better, and was not tried. *Note of 30 December 2026: [T-5080](onset-lean.md) tried it. Read against a line fitted in each recording, the score finds the silence at 5% in 44.5% of studies in U and in 45.3 and 44.8% in M− and M+, with 134, 131 and 127 studies of 2,000 found and nobody responding. Against a state of the 15 s that line does not hold its sight.*
- **B and F:A have no such cut-off in M− and M+.** More than 5% of the studies with nothing there already have the smallest p that a band of 200 sets can give.
- **D:** for the silence at 5%, 26.0% in U and then 23.9, 24.3, 23.6 and 31.4%. For the silence at 10%, 71.3% and then 68.8, 71.2, 67.4 and 77.8%. For the exchange, 48.9% and then 46.4, 46.7, 47.5 and 53.8%. In Q+ its cut-off is p ≤ .06 where it is .05 in U, because only 80 of 2,000 studies are found there with nothing there. As a page would call it, D finds 28.2, 75.3 and 50.6% in Q+.
- **G:** for the silence at 5%, 27.5% in U and then 27.7, 27.6, 33.5 and 22.1%. For the silence at 10%, 79.0% and then 78.6, 78.9, 83.0 and 73.1%. The exchange in 3.6 to 3.9%.
- **E, F:E and F:E2** find the silence at 10% in 9 to 20% and the exchange in 32 to 44%. [Every number](../experiments/onset-planted-state/output.txt).

## What it shows

1. **A state hides a response from a difference, or stands in for one.** After a quiet stretch a listener is on average busier next with no onset at all, and after a busy one less busy. A silence pulls the same scores down. So one sign of the state cancels a silence and the other adds to it. For the silence at 5% the four readings of a difference (A, B, C, F:A) lose 8 to 31 points at the quiet end of the minute and gain 14 to 34 at the busy end. All eight differ, as the plan expected.
2. **Neither random moments nor moved bouts protect the sight of a difference,** as they did not protect its rate in T-4582. B and F:A move as A does.
3. **What a difference could have seen depends on the level before the onset.** The page of T-2038 put made-up silences into its records and concluded that its test "speaks against a net silence of about one listener in ten or more": one in ten met its rule in 86 to 91% of trials and one in twenty in about a third. Both come out here without a state (86.2 and 35.3% in U). Its tables put the excess of the minute before at −0.09 points, with a 95% range from −0.94 to +0.82. At −0.09 T-4582 found no rate moved, and no response was put in there. At the low edge of the range the rule finds one in ten in 53.8% of studies and one in twenty in 8.7%. At the high edge it finds them in 97.6 and 69.3%, and says "a reaction" in 328 of 2,000 studies with nobody responding. So the 86% stands near the measured level and falls towards a half at one edge of what is not excluded. The verdict of T-2038, that nothing was found, and its −1.0 points are as they were. Its interval for the net share of clicking time lost (−1.9 to 9.8%, [`power.txt`](../experiments/slow-listeners/power.txt)) was not examined here.
4. **D keeps its rate, sees both responses, and its sight moves with the state by a few points.** More is found after a busy stretch, the direction the plan gave: as a page would call it, between 67.4 and 75.3% for the silence at 10% where U has 71.3%. At a true 5% D differs from U in 8 of 12 pairs, and by 6.5 and 5.4 points in Q+ with the two silences, where part comes from the looser cut-off. Without a state it finds a silence less often than A does: 26.0 against 35.5% and 71.3 against 84.9% at a true 5%. On the tables as they are it reads 275 listeners where A reads 1,047 cases.
5. **G is fair against a state of the minute before by construction, and there its sight does not move.** The placing depends on the listeners only through the sum that G is matched on. The test of G is the state of the last 15 s. There it keeps its rate (112 and 115 of 2,000) and not its sight: 37.4 and 25.0% for the silence at 5% where it finds 30.8% in U. The direction is the reverse of A's. [After the first run](#after-the-first-run) the offset behind it was counted: with nobody responding the score lies 0.1 point above the middle of G's band after a busy 15 s, and 0.1 below after a quiet one.
6. **With the onsets placed evenly G finds a silence about 4 points less often than a band of random moments does, and with the bouts at their own times it does not.** In U 30.8 against 34.9% for one in twenty and 81.6 against 85.8% for one in ten. In R 39.1 against 34.1% and 85.9 against 85.9%. Neither world has a state, so which of the two finds more is no property of G alone. In U its band is a little more than half as wide, and the response moves the score about half as far against it ([below](#after-the-first-run)).
7. **G sees no exchange,** as no mean can. E, F:E and F:E2 see an exchange (32 to 46%) and little of a silence (7 to 23%). So against both kinds of response and both kinds of state, no single comparison here does everything. D comes nearest.
8. **Beyond what the tables allow** the same goes further. In `minute` at β = −1 and +1 the silence at 5% is found by A in 6.6 and 94.6% of studies, by "a reaction" in 4.1 and 91.7%, by G in 31.0 and 30.0%, by D in 22.3 and 30.1%.

## What the plan expected

The program prints the same verdicts at the end of its [output](../experiments/onset-planted-state/output.txt).

| | Expected | What came out |
| --- | --- | --- |
| 1 | Silence at 5% in `minute`: A, B, C and F:A found less at the low end and more at the high end, all eight differing | **Yes.** 35 to 41 standard errors study by study, 16 and 24 for C |
| 2 | The same for C in `quarter` | **Yes.** 15.5% to 6.4 and 38.8% |
| 3 | At a true 5%, E, G, F:E and F:E2 do not differ from U at either end, with any response (48 pairs). D differs by less than 5 points, and not the other way | **No.** 24 of the 48 differ: E in 4, F:E in 8, F:E2 in 8, G in 4, all four of G in `quarter`. The widest are G with the silence at 5% in Q− (27.5 to 33.5%) and F:E with the exchange in Q− (43.9 to 39.4%). D differs by 6.5 and 5.4 points in Q+ with a silence, and never the other way |
| 4 | G finds the silence at 10% in R in 80 to 92% and the exchange in at most 7%. In every world it finds a silence more often than D | **No, by its last clause.** 85.9% and 5.2% in R. Above D in 14 of 16 cells, below it in Q+ with both silences (73.1 against 77.8%, 22.1 against 31.4%) |
| 5 | With an exchange, D and F:E each find more than E in every world | **Yes** |
| 6 | `minute` at β = ±1: the directions of 1, further out | **Yes.** The program judges the directions only. "Further out" was judged by the second program (6b in [its output](../experiments/onset-planted-state/recount.txt)): all eight lie further from U than at the fitted end of the same side, the closest C at the quiet end (6.6 against 7.6%, where U has 15.5%) |

**Expectation 3 failed, and the plan said what follows from that:** a comparison for which it fails "keeps its false alarms under a state and not its sight". That is so for all five. How far:

- **Which pairs differ at a true 5% does not repeat.** With its own seeds the second program finds 24 of the 48 again (E 6, G 3, F:E 7, F:E2 8) and D against the expectation in 5 of 12 where it is 2 here. Of all 60 pairs, 32 differ here and 34 there. Only 16 are the same pair on the same side, and 6 differ on opposite sides in the two runs, all of F:E or F:E2 ([its report](../experiments/onset-planted-state/second-count.md#what-is-weak-or-wrong-in-the-design)).
- **At p ≤ .05 it repeats:** 32 and 34 differ, 27 are the same pair on the same side and none is opposite. There D, E, F:E and F:E2 find fewer after a quiet stretch and more after a busy one in all 48 pairs, by 1.1 to 4.4 points in the 28 that differ. Of the other 20, 11 move by less than 1 point, the least by 0.2. F:E2 in M− goes from 19.2 to 14.7% with the silence at 10%, from 10.0 to 7.5% with the silence at 5% and from 35.6 to 31.7% with the exchange. That is up to a quarter of what it finds.
- **7 of the 24 here come from a cut-off that fell by one step of a band,** to .04 where U has .05, on 101 to 109 studies of 2,000 with nothing there: F:E in Q− and in Q+ with the silence at 5% and with the exchange, F:E in M+ with the exchange, and F:E2 in Q+ with the silence at 5% and with the exchange. None of the seven differs that way at p ≤ .05. The widest pair of F:E in the table is one of them.
- **The rule sees about 1 to 2 points.** Three times √(gained + lost) is 42 to 113 studies of 5,000 for these pairs. "Does not differ" in the plan meant, in effect, "by less than about 2 points".
- **What the plan would have said had it come out,** that G finds a silence "at its own rate and about as often as a band of moved bouts does without a state", is not what came out. Under a state of the minute G finds 27.7 and 78.6% at a true 5% in M−. Moved bouts without a state find 29.6 and 82.1% in U, and 34.7 and 85.3% in R.

All three checks that stop the program came out: the counts of the pages on the tables as they are; in each of the eight worlds with nothing there the studies at p ≤ .05 of T-4582's kept outputs, all 96 numbers; and in R with the silence at 10% and with the exchange every line of T-4217's output.

## After the first run

Three counts that the plan does not have, and the two programs side by side ([`extra.py`](../experiments/onset-planted-state/extra.py), [output](../experiments/onset-planted-state/extra.txt)). The bands are drawn anew for the counts, so no p of the first run is counted twice.

**Where the score of A lies against its two bands,** in points, 2,000 studies a line (`extra.py bands`). *Offset* is the score minus the middle of the band, averaged over the studies. Its standard error is 0.02 for random moments and 0.01 for equally busy ones. *Spread* is the standard deviation of the 200 sets.

| | Random moments (B): offset with nothing there | with the silence at 5% | spread | Equally busy moments (G): offset with nothing there | with the silence at 5% | spread |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R | +0.00 | −1.28 | 0.80 | −0.10 | −0.78 | 0.45 |
| U | −0.03 | −1.29 | 0.81 | +0.00 | −0.69 | 0.46 |
| M− | +0.84 | −0.44 | 0.81 | −0.00 | −0.71 | 0.46 |
| M+ | −0.79 | −2.05 | 0.81 | +0.01 | −0.69 | 0.46 |
| Q− | +0.36 | −0.92 | 0.81 | −0.09 | −0.79 | 0.46 |
| Q+ | −0.44 | −1.71 | 0.81 | +0.11 | −0.60 | 0.46 |

- **The state moves the band of random moments off centre by two thirds of what the response moves the score.** +0.84 and −0.79 points at the ends of the minute with nobody responding, against 1.26 to 1.28 points for one listener in twenty falling silent.
- **The band of G stays centred under a state of the minute.** Under a state of the 15 s the score lies 0.11 above its middle after a busy 15 s and 0.09 below after a quiet one. That is a fifth of its spread: too little to show in its rate in 2,000 studies, and enough to move its sight by 6 points.
- **The response moves the score 0.69 points against the band of G where it moves it 1.26 against random moments,** in U.
- **In R the score lies 0.10 below the band of G with nobody responding.** That goes with G finding a silence more often in R than in U (39.1 against 30.8% for one in twenty). Why the bouts at their own times lie there was not looked into. The rate of G in R is 97 of 2,000.

**Why the band of G goes down with a silence** (`extra.py split`, asked by [the review](#the-review)). For 2,000 studies of U with the silence at 5%, the middle of the band of every beginning was counted exactly, as the mean over the seconds that G can draw.

| | Points |
| --- | ---: |
| The score moves | −1.32 |
| The middle of the band of G moves | −0.63 |
| of that, with the seconds to draw from held as they were before the silence | −0.51 |
| of that, because the seconds to draw from change | −0.12 |

The −0.51 by where the drawn step lies: the onset step itself −0.27 (17.4% of draws), 1 to 12 steps before it −0.20 (22.4%), 1 to 6 steps after it −0.13 (16.6%), 7 to 24 steps after it +0.09 (13.0%), further away 0.00 (30.6%).

**So G draws near the onset, and a moment near the onset has the silence in its own minute after.** It draws from a median of 41 of the 414 seconds of a long recording (`extra.py alike`, 200 studies with nothing there). The first page gave another reading, that moments after the silence are no longer equally busy and drop out. That is the smaller part, 0.12 of 0.63. A real silence of this kind would do the same to G.

## The order of things

On 29 December 2026, Moscow time.

| | |
| --- | --- |
| 20:37 | The plan is committed and pushed (`69d2e4c722`), and the draft of #5027 is opened with it. |
| 20:38 to 20:41 | Two runs with 8 and 40 studies without a response a cell, to see that the program ends. Their output was not read. The first stopped on an error in the verdict lines, [note 1](../experiments/onset-planted-state/plan.md#notes-after-this-plan). |
| 20:41 | The program, three tests and ten notes on rules settled while coding (`9ff0f926f7`), pushed. |
| 20:42 to 21:05 | The first run, 32 cells, on eighteen cores. The second agent works meanwhile. |
| After | `extra.py bands` and `alike`, the first page, a review of it by a third agent, `extra.py split`, both programs run again in full with no line changed, the second count, and the two programs side by side (`extra.py agree`). |

## The second count

A second agent, Claude Code with the same model, got the three plans, the tables, the two earlier second programs with their outputs, and for the checks the three kept outputs that they name. It did not get the program of this page, the tool or any output of this page. It wrote [`recount.py`](../experiments/onset-planted-state/recount.py), ran every cell twice, with the seeds of the plan and with seeds of its own, and wrote [a report](../experiments/onset-planted-state/second-count.md). [Its output](../experiments/onset-planted-state/recount.txt). No person recounted, so this is a second count and not an independent one. Its three files are as it left them, but for one dated note in the report.

- **With the seeds of the plan the two programs give the same counts in 382 of 384 places** (`extra.py agree`): the studies found at p ≤ .05 for twelve lines in 32 cells. All 186 counts at a true 5% are the same, and 346 of 348 pairs of gained and lost.
- **The two that differ are one study, and one rule that the plan does not have.** In Q+ with the silence at 5%, C is found in 1,939 studies here and 1,938 there, and "a drop is seen" in 1,850 and 1,849. It is the study with seed 14,839: p = .050 here and .052 there. The plan does not say which of two bouts comes first when both are placed on the same second. This program takes the one that ends first, the second keeps the order of their old `begin`. It decides whose gap C reads, and no other comparison reads a gap. In that cell 11 of 5,000 studies have another p for C. With the order of the second program, this one gives its p in all 5,000. The tables above keep the counts of this program, and 1,938 and 1,849 are the counts under the other reading. *The seed, its two p, the 11 studies and the run with the other order are not printed by any kept program. They were counted again on 30 December 2026, with the same result: in this cell, sort the bouts in `beginnings` of the tool by their begin alone, which leaves ties in the order of the old `begin`, and set the p of C beside those that `recount.py --plan-seeds --dump` writes.*
- **All three checks came out there too,** the second after one change: it first drew the moments of G with another call of the random numbers, and G alone then missed the kept counts of T-4582 (106 for 97 in R). The plan does not name the call.
- **Its verdicts on the six expectations are those here,** with both sets of seeds.
- **With its own seeds** the shares at p ≤ .05 agree as separate draws do, and those at a true 5% do not ([above](#held-to-a-true-5)).
- **Sixteen places where the plan was silent or unclear,** each with the reading it chose, are in its report. Three can change counts and have no kept number to settle them: the order above, where a response goes when two placed bouts merge, and that G reads the records after the response.
- **What it found weak in the design** is taken up above: that a true 5% is not one rate and does not repeat, that for a fooled comparison it is still a p measured from zero, that G in `minute` cannot differ by construction, and that the rule of expectation 3 sees 1 to 2 points. It counted in its own way that 48% of a silence at 10% goes into the band of G, which is the 0.63 of 1.32 points [above](#after-the-first-run). From its record of single studies, and not printed in its output: of the 281 studies that A finds in M− with nothing there, 271 have the score above zero, and with the silence at 5% it is 24 of 776. So at the quiet end most of what A finds without a response lies on the other side from a silence.

## The review

A third agent, Claude Code with the same model, read the first page against the outputs, the plan and the programs. It found every bold cell of the three tables right, and no difference between the program and the plan. It found ten statements too strong or wrong, seven numbers off and six things missing, all taken up above. The ones that changed what the page says:

- **The opening said that D and G "keep their rate and still see".** By the plan's own rule for a failed expectation 3 they keep their rate and not their sight. The opening now says so, and gives D's 8 of 12.
- **The reading of why G's band goes down was the smaller part.** The reviewer counted 300 studies. `extra.py split` counts 2,000 and is above.
- **"Expectation 3 was too strong for 5,000 studies"** was a rescue in part. The passage now splits the 24 pairs into 17 and 7 and says that the plan's sentence about G did not come out.
- **The passage on T-2038** gave only the quiet end and no word that its verdict stands. It now gives both ends and says what was not examined.
- **G "about as well as a band of random moments"** was 4 points less often in U, more than four standard errors.
- **Numbers:** the rate of G in U is 101 of 2,000 and not 5.1%; the response moves the score 1.26 points against random moments and not 1.29; E2 is found in 37 to 44% with nothing there over the five worlds and not 41%; "a drop is seen" is found more often with the response at the quiet end and not less. The tables with nothing there now give counts.

One note of the plan was wrong and stays as written, with a correction under it: 8 studies without a response give 4 with one, not 2.

**A second review, 30 December 2026,** by four agents (three Claude Opus 5.6, one GPT-6.2) on the open PR. No count and no verdict changed. It found that finding 6 held in U and not in R, that "1 to 4.5 points" was the range of the pairs that differ and not of all 48, that the program leaves "further out" of expectation 6 unjudged, and that the count of the one differing study was not in any kept output. In the code, `false_alarm` now refuses `share` without `how`, where it gave back the rate with nobody responding, and expectation 3 reads "5 points or more" in whole numbers, where a difference of exactly 5 could pass as less. The nearest here is 4.96, and the full run gives every line of its output again.

## Limits

- **The responses are made up and are the strongest of their kind.** A whole 65 s of silence, a whole 65 s exchanged, with the same chance after a busy minute as after a quiet one. A shorter, later or state-dependent response was not put in.
- **Only a loss of clicks was put in.** A response that makes listeners click more would be hidden from a difference at the busy end and added to at the quiet end.
- **A state that begins with the onset and shows in the listeners only afterwards** looks like a response in these tables. No world here has it.
- **Two windows and one curve,** exp(β*z*), read from the listeners' own clicks. A real state can have another shape, and G holds its sight only against the one it is matched on.
- **The ends of a range are not what the tables show.** They are the edge of a 95% range, and not as likely as its middle. At the measured excess, −0.09 points, T-4582 found no rate moved, and no response was put in there.
- **Every p is two-sided,** so a study found with its score on the wrong side counts as found. With an exchange in a world with a state that is all that A, B and C find.
- **"A true 5%" is at most 5%, from 2,000 studies, and is then taken as known.** The count study by study does not allow for that, and with other seeds other pairs differ. A band of 200 sets gives p in steps of about .01, so two worlds can have cut-offs of .04 and .06 for the same comparison: 7 of the 24 differing pairs of expectation 3 are of that kind, and so is part of D's gain in Q+. For A in M+ the cut-off is p = 0 of 1,000 draws.
- **A share with a response and a rate with nothing there come from different seeds,** 5,000 and 2,000 studies.
- **No kept number reaches the new cells.** The checks cover the worlds with nothing there and R with two responses. For a response in a world with a state, for the silence at 5% and for G with a response, two programs on the same seeds are the only check, and they are by the same model.
- **Only 2022 with 2024.** 2023 was not run. One place, one detector, 5-s steps, recordings of 5 and 9 minutes, and weeks redrawn from the 59 we have.
- **Exploratory.** I had every output of T-4217 and T-4582 before the plan.

## Test your own comparison

```python
import sys; sys.path.insert(0, "tools")
from onset_bench import false_alarm

print(false_alarm(my_test, state=("minute", -0.596), studies=200))                                  # its rate, nobody responding
print(false_alarm(my_test, state=("minute", -0.596), how="silence", share=0.05, studies=200))       # what it finds of a response
```

`my_test(study, rng)` is as in [T-4217](onset-bench.md#test-your-own-comparison). The four strengths are −0.596 and +0.511 for `"minute"`, −0.396 and +0.411 for `"quarter"`. `how="exchange"` puts the exchange in, and `share` is the chance of a response. `share` without `how` is refused.

## Repeat it

```sh
python3 -I experiments/onset-planted-state/planted.py | diff experiments/onset-planted-state/output.txt -     # 23 minutes on eighteen cores
python3 -I experiments/onset-planted-state/planted.py --worlds                                                # the eight worlds and their strengths, seconds
python3 -I tools/test_onset_bench.py                                                                          # 37 tests
python3 -I experiments/onset-planted-state/extra.py | diff experiments/onset-planted-state/extra.txt -        # the counts after the first run, 4 minutes on ten cores
python3 -I experiments/onset-planted-state/recount.py --plan-seeds --jobs 8                                   # the second program, 23 minutes
```

Standard library only, tested with Python 3.13. Seeds are fixed, and the output does not depend on the number of processes. The tables are checked by SHA-256 before anything runs.

Sound: University of New Hampshire and JASCO Applied Sciences, [AEON](https://doi.org/10.25921/3xxc-dy12), [S-AEONL](../SOURCES.md#s-aeonl-aeon-slow-clicks). Tables: @abarsegov, T-2038. The rules of the comparisons belong to their pages.
