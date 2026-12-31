# T-5080 · The report of the second count

30 December 2026. A second agent (Claude Code, Fable 5.2) got the [plan](plan.md), the plans of [T-5027](../onset-planted-state/plan.md), [T-4582](../onset-shared-state/plan.md) and [T-4217](../onset-bench/plan.md), the nine tables, the second program of T-5027 with its report, and, for check 2 only, the kept output of T-5027. It wrote [`recount.py`](recount.py) and [`recount.txt`](recount.txt). No person recounted.

It did not open the first program of this plan, the tool, its tests, any output of the first program or the result page. The plan was read before its notes were added. The eleven notes were read after every run here was finished. None of them changes a rule that this program had chosen, and note 2 gives a number that confirms one (see check 3).

Counts are of 2,000 studies with nothing there and of 5,000 with a response. Where two numbers stand together, the first is with the seeds of the plan and the one in brackets with the seeds of this program.

## What was run

| Command | Studies | Wall time |
| --- | --- | ---: |
| `recount.py --jobs 8`, the seeds of the plan | 8 worlds × 2,000 with nothing there, 24 cells × 5,000 with a response: 136,000 | 1,800 s |
| `recount.py --own-seeds --jobs 8`: 700,000 onward with nothing there, 800,000 onward with a response | the same 32 cells, 136,000 | 1,527 s |
| `recount.py --g2-by-name --responses "" --jobs 8`, the seeds of the plan | 8 worlds × 2,000 with nothing there: 16,000 | 134 s |
| `recount.py --worlds U --responses silence5 --jobs 8`, to see that the final program prints the blocks of the first run again | 7,000 | 66 s |

Eight processes on a machine that another run shared. `recount.txt` holds the first three, each under its command. The first two were printed by the program as it stood before `--g2-by-name` was added (see below). The two long runs also had `--dump` with a scratch file, which changes no output. Nothing of the plan was left out.

Before the long runs the program was tried with 40 studies a cell in four worlds (10 s) and with 2,000 studies with nothing there in R and Q+ (45 s). At every start it checks H and H2 on made-up records: two sets of three and four seconds where the least squares are done by hand in the comments, and a made-up recording of 293 s with three listeners, where B, Q and C are counted from the clicks as the plan words them and the line and the plane are solved in whole fractions. G2 and G3 are checked there against the seconds counted from the plan's words.

## What changed in the program after a run, and what the numbers were before

1. *Between the trial runs and the first long run.* Check 2 was made able to compare some cells only, and the section "every whole second" was added. The part that makes a study was not touched.
2. *After the two long runs.* The option `--g2-by-name` was added for the other reading of one sentence of the plan (see [unclear place 1](#where-the-plan-was-silent-or-unclear)). Without the option the program prints the blocks of U with nothing there and with the silence at 5% as the first long run did, line for line (the fourth command of the table, compared with `diff`).

No count changed after a run, and no reading of the plan was chosen after a run. The trial with 40 studies showed G2 found in 23 of 40 and 29 of 40 studies with nothing there. That was taken for an error first. Over 60 studies of U the score of G2 lay 2.55 standard deviations of its own sets below their mean, on average, where B, D, F, G and G3 lay between −0.21 and +0.27. The seconds that G2 draws from give the counts that the plan prints for 2023, so the program was left as it was. The reason is under [A](#what-is-weak-or-wrong-in-the-design).

## The three checks

All three came out.

1. The tables as they are: 1,047 cases at 512 beginnings in 54 weeks and −0.0099, C −0.1029, D 275 listeners and 0.7127, E 611 cases at 246 beginnings in 47 weeks and −0.0124, E2 514 cases and −0.0292.
2. All twelve lines in all 32 cells equal the kept output of T-5027: 384 of 384 counts. C with the silence at 5% in Q+ is 1,939 and "a drop is seen" 1,850, as kept. The second program of T-5027 had 1,938 and 1,849 there. The plan of T-5027 names the rule that makes the difference under "Found after the run": of two bouts placed on the same second, the one that ends first comes first. This program takes that rule, which is the only change to the copied part that can move a count. So here no count is left open between the two.
3. In the 794 recordings with a listener of the three years the largest sum is 9.75 × 10⁻¹¹ (the residuals of H times B). S<sub>BB</sub> is 0 in 2 recordings and D in 3. Note 2 of the plan prints 794 recordings and 9.7 × 10⁻¹¹.

The four fitted strengths come out as the plan prints them: −0.596, +0.511, −0.396, +0.411.

Two more kept numbers come out, and they are the only ones that reach a new comparison. On the tables of 2023 G2 keeps 299 of 559 cases at 119 of 210 beginnings, 7 of the 40 in the short recordings. For G3 the median beginning has 15 seconds and 60 of 210 have 5 or fewer.

## The expectations

| | Verdict | Numbers |
| --- | --- | --- |
| 1 | **Does not come out** (does not) | H in R 137 (146), in U 134 (119). H2 137 (150) and 130 (106). G2 1,203 (1,242) and 1,197 (1,142). G3 104 (102) and 99 (86). With the seeds of the plan only G2 is outside 80 to 140. With the other seeds H and H2 in R are outside as well. |
| 2 | **Does not come out** (does not) | None of the twelve differs from U, with either seeds. H in M− 131 (120), in M+ 127 (116). H2 in M− 142 (129), M+ 131 (112), Q− 139 (125), Q+ 132 (103). G2 in M− 1,213 (1,178), M+ 1,156 (1,122). G3 119 (106), 115 (96), 112 (98), 116 (98). Above 140: G2 twice in both runs, and H2 in M− with the seeds of the plan only. |
| 3 | **Comes out** (comes out) | All twelve are within 54 studies of U. Silence at 5%: H in M− 2,266 against 2,225 (2,159 against 2,127), in M+ 2,241 (2,164). H2 2,225, 2,180, 2,191 and 2,209 against 2,183 (2,070, 2,084, 2,079 and 2,101 against 2,047). Silence at 10%: H 4,619 and 4,617 against 4,602 (4,621 and 4,630 against 4,630). H2 4,568, 4,559, 4,550 and 4,565 against 4,575 (4,597, 4,583, 4,586 and 4,604 against 4,571). None of the twelve differs study by study either. |
| 4 | **Comes out** (comes out) | In U with the silence at 5%: H 2,225 (2,127), H2 2,183 (2,047), G 1,541 (1,505), D 1,302 (1,282). Found by H alone 904 and by G alone 220 (845 and 223). By H alone 1,488 and by D alone 565 (1,377 and 532). By H2 alone 918 and by G alone 276 (827 and 285). By H2 alone 1,472 and by D alone 591 (1,338 and 573). All four differ. |
| 5 | **Does not come out** (does not) | G2 finds the exchange in 2,734 to 3,207 studies (2,659 to 3,138), which is its count with nothing there. H 290 to 365 (296 to 341), H2 302 to 323 (276 to 310), G3 220 to 262 (214 to 253). |
| 6 | **Does not come out** (does not) | G2 in M−1 1,252 (1,244), in M+1 1,105 (1,096), and it differs from U in M+1 (in M−1). G3 108 and 109 (104 and 85), no difference. |

Every failure with the seeds of the plan is G2, but one: H2 in M− with 142 where 140 is the limit.

## The rule "Usable" and the reading

| | Seeds of the plan | Other seeds |
| --- | --- | --- |
| H | usable | **not usable**: 146 in R against expectation 1 |
| H2 | **not usable**: 142 in M− against expectation 2 | **not usable**: 150 in R against expectation 1 |
| G2 | not usable | not usable |
| G3 | usable | usable |

The rule reads the run with the seeds of the plan. There H2 is not usable and H is, so H is read in its place. H2 was not run on the tables as they are.

| | Score | 95% range of weeks | p | Cases | Beginnings with a listener | Weeks |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Test set, H | −0.0079 | −0.0207 to +0.0022 | 0.130 | 1,047 | 449 | 54 |
| 2023, H | −0.0078 | −0.0167 to +0.0043 | 0.182 | 559 | 210 | 25 |
| Test set, A by the same lines | −0.0099 | −0.0272 to +0.0043 | 0.178 | 1,047 | 449 | 54 |
| 2023, A by the same lines | −0.0113 | −0.0295 to +0.0118 | 0.318 | 559 | 210 | 25 |

The score is a share of active steps, so −0.0079 is −0.79 points.

What H could have seen on the test set, of 5,000 studies:

| | U | M− | M+ | Q− | Q+ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Silence at 5% | 2,225 (44.5%) | 2,266 (45.3%) | 2,241 (44.8%) | 2,602 (52.0%) | 1,900 (38.0%) |
| Silence at 10% | 4,602 (92.0%) | 4,619 (92.4%) | 4,617 (92.3%) | 4,731 (94.6%) | 4,480 (89.6%) |

p is above .05 on the test set, so by the plan the page says that the reading also finds nothing. Three things belong beside that sentence: the reading was allowed by a margin of three studies and is not allowed with other seeds ([B](#what-is-weak-or-wrong-in-the-design)), H is moved by a state of the 15 s ([C](#what-is-weak-or-wrong-in-the-design)), and about a tenth of the score is there with moved bouts and nobody responding ([H](#what-is-weak-or-wrong-in-the-design)).

## Where the plan was silent or unclear

"Confirmed" means that a kept number depends on the reading and comes out. Four counts below were made with scratch scripts that call this program and are not printed in `recount.txt`: the 200 studies of place 1, the three other readings of place 2, the 800,000 draws of place 4, the 60 studies of U under "What changed", and the split after a silent minute under A.

1. **"Every beginning of that recording in the study" in G2, when a week is drawn twice.** Chosen: the copy. A recording in a week drawn twice is two recordings of the study, each with its own bouts and its own response, and a second is kept out only by the beginnings of its own copy. Not confirmed, and it moves G2 a good deal. With the other reading (`--g2-by-name`) G2 keeps 43.4% of the cases in U where it keeps 58.5% here, and is found with nothing there in 1,262 studies in R and 1,231 in U where it has 1,203 and 1,197 here. In 200 studies of U, 23.0% of the beginnings get other seconds and 14.8% lose every second. If the two programs differ in G2, the share of cases kept says which reading the first one took. The verdict on G2 is the same either way.
2. **Which bouts keep seconds out of G2.** The beginnings that A reads, and no other bout. Confirmed by the plan's counts for 2023: with every bout it would be 297 cases at 117 beginnings, with 24 steps 314 at 123, with 26 steps 292 at 117.
3. **Two bouts placed on the same second.** The one that ends first comes first, as the plan of T-5027 now names it. Confirmed by check 2. Two with the same begin and the same end stay in the order of their old `begin`. The plan names no rule for that, and only C could read it.
4. **Where the 10⁻⁹ of H is applied.** To the sum of the residuals of a draw of weeks, in steps, before it is divided by 12 × the cases. Of 800,000 draws in 400 studies none came within 1.3 × 10⁻⁵ of zero, so the other reading gives the same counts there.
5. **The weeks of the range of H.** The weeks of the study with a case of A, with the draws of T-4217 for that number of weeks. No kept number.
6. **"Every recording" in check 3.** Every recording with a listener: 794. One without a listener has no B and no C. Confirmed by note 2 of the plan.
7. **D = 0 with S<sub>BB</sub> = 0 and S<sub>QQ</sub> above 0.** The plan then gives the forecast of H, which is the mean of C. That is not the least squares on Q, and check 3 would fail on such a recording. None of the 794 is one. A record with a response in it could be, and that was not counted.
8. **A beginning with one second to draw from** still takes its `randrange`, in G2 and in G3, as in G. Leaving the call out would move G3 seed for seed and not its rate. No kept number.
9. **A recording drawn twice, in H and H2.** Each copy has its own line, fitted on its own records with its own response.
10. **The share of cases left for G2** is printed for all studies of a cell together. Note 9 of the plan defines it for one study.
11. **80, 140, 250 and 400.** 80 and 140 are inside, 250 apart counts against, 400 is inside. With fewer studies the limits are taken as shares.
12. **"Does not differ" in 2 and 6** is the count study by study over the 2,000 pairs with nothing there.
13. **G and D in expectation 4** are the bands with the score as one more set, the reading of record of T-5027. Confirmed: 1,541 and 1,302 are in check 2.
14. **"Usable".** Read as: expectations 4, 5 and 6 are not in the rule; G2 and G3 are judged on 1 and 2 alone, because 3 does not name them; H does not depend on H2. The plan's sentence on `quarter` speaks of H2 failing there only. With the seeds of the plan H2 fails in `minute`, so by the letter H is read with no note on the 15 s. The table of what H could have seen prints Q− and Q+ all the same.
15. **Which run allows the reading.** The run with the seeds of the plan and every cell. The run with other seeds prints the rule and reads nothing.
16. **The reading.** "Beginnings" are those with a listener, 449 and 210, where check 1 counts 512 with those without one. A draw of the range is its sum over 12 × its own cases, and p is taken as in a study. Note 10 of the plan says the same.
17. **The score is printed as a share,** as T-5027 printed the score of A. Note 4 of the plan prints points.
18. **G3 in R.** A moved bout does not begin on a whole second. Its step is among the seconds that G3 draws from.

## What is weak or wrong in the design

**A. G2 is no fair comparison, by its own making.** With nothing there it is found in 55 to 63% of studies in every world, with either seeds. It needs no simulation to see why. Take every whole second of every recording of the test set in turn as the only beginning of its recording, read no real beginning, and compare C at that second with the mean of C over the seconds that the band may draw for it. For G, G3, H and H2 the sum is zero, as it must be. For G2 it is −0.0085 in the unit of the score, over the 66.9% of seconds that it keeps. A silence at 5% moves the score of A by −0.0132. The draw is even over the far seconds of one beginning, but a second that is far from many beginnings and shares its level with few is drawn more often than it is itself a beginning. Those are the seconds where a long stretch at one level ends. After a silent minute, the second taken as a beginning has C = +1.59 on average and its far moments +2.32, in steps summed over the listeners; such seconds are 15% of those kept and carry about half of the −0.0085. So what G2 "finds" of a silence (83 to 90% at 5%) is this difference with the response on top, and its count for the exchange is its count with nothing there. Expectations 1, 2, 5 and 6 fail on G2 alone or nearly. A fair version would have to weigh the far seconds, or pair them.

**B. "Usable" turns on a limit that lies inside the noise, and it turned.** H and H2 take their p from the range of weeks, as A does, and are as generous: 6.1 to 7.1% for H and 5.9 to 7.2% for H2 in every one of the eight worlds, both runs together, with every lower Wilson limit above 5% (5.19 to 6.42%). By the rule of T-4217 that is "too generous". The plan's window ends at 140, which is the count of A in R, and a count near 135 of 2,000 moves by about 11 from one set of seeds to the next. With the seeds of the plan H passes with 137 and 134, and H2 fails with 142 in M−. With other seeds H has 146 and H2 150 in R and neither is usable, while H2 has 129 in M−. So which of the two is read, and whether anything is read, was decided by two or three studies. Nothing in either run says that H2 is worse than H under a state of the minute. Read at the world's own 5%, the cut-off of H and H2 is p ≤ .028 to .046, and H finds the silence at 5% in 40.0% (39.6%) of studies in U, not 44.5% (42.5%).

**C. H is moved by a state of the 15 s, and the rule lets it be read without saying so.** With nothing there the mean score of H is −0.0011 in Q− and +0.0012 in Q+ (−0.0012 and +0.0011), and of the studies found 93 of 135 lie below zero in Q− and 47 of 143 in Q+. With the silence at 5% H finds 2,602 in Q− and 1,900 in Q+ against 2,225 in U (2,515 and 1,795 against 2,127), and both differ study by study: +7.5 and −6.5 points, the other way round than A (1,519 and 3,242). The plan has no expectation there, so nothing failed. But the sentence that the plan lays down for p above .05, "a reading which a state of the size the tables allow does not move", is true of H for a state of the minute only. H2 does not move in `quarter` (2,191 and 2,209 against 2,183), and it is the one that was not read.

**D. The line takes up a quarter of the response.** The silence at 5% moves the mean score of A in U from −0.0025 to −0.0157 and that of H from −0.0000 to −0.0101: H keeps 76% of the change and H2 72% (−0.0095). With the silence at 10% it is 76% and 72% again, and with the other seeds 76% and 71% for both silences. The line is fitted on all seconds of the recording with the response in them, the onset among them, as the plan says. G gave away 48% in T-5027. H still finds about as much as A in U (2,225 against 2,313) because its range is narrower.

**E. G3 keeps its rate and loses half the sight of G.** With nothing there it has 4.6 to 5.6% in every world, both runs together. On the test set 45.9% of the seconds that it may draw for a beginning lie in the onset step itself and 75.2% within a minute, and 114 of 449 beginnings have nothing but their own step. It finds the silence at 5% in 840 studies in U where G finds 1,541 (816 and 1,505), and the silence at 10% in 2,503 against 4,082. The rule calls it usable, because the rule asks for a rate and for no sight.

**F. "Does not differ" says little with nothing there.** With about 130 studies found of 2,000, three times √(gained + lost) is 25 to 36 studies. A rate would have to rise by a quarter or more to be seen. G2 at 60% "does not differ" from U in M− and M+. In expectation 2 the limit of 140 does all the work, and B says what that limit is worth.

**G. M− and M+ are the best case for H.** The chance of a second in `minute` is a function of B, and B is what the line is drawn against. So H in M−, M+ and at ±1 (132 and 125, 120 and 120) measures only whether C bends against B inside a recording. `quarter` is the one world here whose state the line does not read, and there H moves (C). The plan names this under "What this cannot show", but the sentence of the reading does not carry it.

**H. In R the score of H is not zero with nothing there.** Moved bouts at their own times give a mean of −0.0008 (−0.0010), with 93 of 137 (103 of 146) of the studies found below zero, and the highest rate of the eight worlds, 7.07% of 4,000. The argument "the residuals sum to 0 over the seconds" holds for a second drawn evenly, and a bout's own time is not one. The real beginnings are like R in this. About a tenth of the −0.0079 read on the test set is there with nobody responding.

**I. The line is no forecast in the sense of the house rules.** It is fitted on the whole recording, the minute after the onset and everything later included. That is what makes the residuals sum to zero, and it is also why D happens.

**J. No arithmetic check reaches H or H2 in a study.** Check 3 cannot fail for a correct least squares and reads no beginning. The plan's counts of seconds for 2023 fix G2 and G3 on the tables as they are, not in a study (see unclear place 1). Two programs on the same seeds are the only check of the 32 cells for the four new comparisons.

## Files read

- `experiments/onset-lean/plan.md`: in full at the start, and its notes after the runs, through `git diff`.
- The plans of T-5027, T-4582 and T-4217.
- `experiments/onset-planted-state/recount.py` in full, copied from, and `second-count.md`.
- The nine tables in `experiments/slow-listeners/`, with their checksums.
- `experiments/onset-planted-state/output.txt`, for check 2. More than the check needs was on the screen while its layout was looked up: the head with the tables as they are and the two excesses, the cut-offs of a true 5% of T-5027, and the summary of shares found at p ≤ .05, which are the counts of check 2 in per cent. The program reads the counts of the twelve lines and nothing else.
- `AGENTS.md`.
- Not opened: `lean.py`, `test_lean.py`, `extra.py` and any output in this folder, `tools/onset-lean.md`, `tools/onset_bench.py` and its tests, the first programs and result pages of the earlier plans. Their names were seen in listings. The second programs and reports of T-4582 and T-4217 were allowed and not needed. No file was opened by accident.
