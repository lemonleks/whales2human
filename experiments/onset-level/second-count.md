# T-5134 · The report of the second count

30 December 2026. A second agent (Claude Code, Fable 5.2) got the [plan](plan.md), the plans of [T-5080](../onset-lean/plan.md), [T-5027](../onset-planted-state/plan.md), [T-4582](../onset-shared-state/plan.md) and [T-4217](../onset-bench/plan.md), the nine tables, the second program of T-5080 with its output and report, and, for check 2 only, the kept output of the first program of T-5080. It wrote [`recount.py`](recount.py) and [`recount.txt`](recount.txt). No person recounted.

It did not open the first program of this plan, its tests, its output, the programs that it calls or any result page. The two programs share the plans and nothing else. The making of a study is copied from the second program of T-5080. J, F, the p of Student's t, the level, the choice, the rule and the reading are written here.

Where two numbers stand together, the first is with the seeds of the plan and the one in brackets with the seeds of this program. "Found" is at the cut-off of the way: p ≤ .05 for P, J and F, p ≤ .030 for C.

## What was run

| Command | Studies | Wall time |
| --- | --- | ---: |
| `recount.py`, the seeds of the plan | 8 worlds × 4,000 fresh and 2,000 old with nothing there, 24 cells × 5,000 with a response: 168,000 | 121 s |
| `recount.py --own-seeds`: fresh 3,000,000 onward, old-sized 700,000 onward, responses 800,000 onward | the same cells, 168,000 | 120 s |
| `recount.py --beside-2023`, no rule of the plan (see [B](#what-is-weak-or-wrong-in-the-design)) | R and U made of 2023: twice 4,000 with nothing there, 5,000 with each silence: 36,000 | 11 s |

Six processes, about 700 s of processor time for a long run. `recount.txt` holds the three outputs, each under its command. Nothing of the plan was left out.

At every start the program checks itself on made-up records. H and H2 give the least squares done by hand and in whole fractions. The sums of a recording with a response in it are those of the full tables of a listener. F by the short way (twice the sum of the weeks with +1, minus T) gives the count of F as the plan words it, sign by sign, and three sets of weeks give the counts worked out by hand. P gives 1,000 draws on one side for one week.

## What changed in the program after a run

1. *After the first run with the seeds of the plan.* The reading prints the p of J with four digits in place of three, and a verdict reads "did not come out" in small letters. Both long runs were made again.
2. *After both long runs.* The option `--beside-2023` was added, and the head prints the weeks that hold a recording with a bout. I had seen the reading by then. All three runs were made again. From the first check on, the two long outputs are the same as before, line for line (`diff`).
3. *After the report was written.* Two functions and a constant that nothing called were taken out. The three commands were run once more, and their output is `recount.txt` byte for byte (`cmp`).

No count changed after a run. No reading of the plan was chosen after a run. Before the long runs the program was tried with 60, 40 and 40 studies a cell in R and U, and at full size in R and Q+ without fresh studies, where check 2 gave 8 of 8 counts.

## The three checks

All three came out, with both sets of seeds.

1. The tables as they are: 1,047 cases at 512 beginnings in 54 weeks and −0.0099, C −0.1029, D 275 listeners and 0.7127, E 611 cases at 246 beginnings in 47 weeks and −0.0124, E2 514 cases and −0.0292. The four fitted strengths are −0.596, +0.511, −0.396 and +0.411.
2. With P at p ≤ .05, H and H2 in the 32 cells of T-5080: 64 of 64 counts are those of its kept `output.txt`. With the seeds of this program the same 64 counts are those of `recount.txt` of T-5080 (700,000 and 800,000 onward), 64 of 64. So a study here is a study there, though it draws no band.
3. The p of Student's t is .05 within 4.1 × 10⁻⁹ at the four places of the plan (1, 10, 53 and 120 degrees of freedom). Simpson's rule on the density gives the same nine digits, and the closed forms for 1 and 2 degrees of freedom agree within 10⁻¹². J on three made-up weeks with sums 3, −1, 4 and cases 2, 1, 3: θ<sub>w</sub> = 3/4, 7/5, 2/3, v = 1741/8100, t = 90/√1741 = 2.15697, p = .16372, by hand and by the program. The hand-worked weeks of the first program are in its tests, which I did not open, so these are my own.

The plan's counts of the records come out: 615 recordings with a bout in 63 weeks, and 275 in 29 weeks for 2023.

## The level: studies found of 4,000 fresh ones with nothing there

**Bold** is "too generous": 236 or more. The program takes the limit from the 99% Wilson interval and prints that it is 236 and 164 of 4,000.

| | | R | U | M− | M+ | Q− | Q+ | M−1 | M+1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | P | **290** (**249**) | **239** (**262**) | **243** (**265**) | **252** (**255**) | **279** (**284**) | **271** (**289**) | **249** (**257**) | **250** (**263**) |
| H | C | 181 (150) | 151 (177) | 162 (176) | 152 (164) | 190 (193) | 181 (179) | 167 (168) | 171 (163) |
| H | J | 233 (203) | 190 (225) | 211 (227) | 211 (213) | 232 (**243**) | 227 (**237**) | 223 (228) | 215 (213) |
| H | F | 224 (203) | 186 (217) | 196 (224) | 196 (199) | 232 (233) | 218 (229) | 204 (206) | 202 (205) |
| H2 | P | **282** (**248**) | 235 (**264**) | **239** (**263**) | **249** (**258**) | **252** (**264**) | **263** (**268**) | **251** (**245**) | 234 (**261**) |
| H2 | C | 177 (154) | 155 (181) | 159 (173) | 166 (177) | 154 (170) | 166 (174) | 175 (162) | 166 (163) |
| H2 | J | 223 (211) | 194 (221) | 202 (227) | 213 (218) | 211 (220) | 206 (222) | 214 (208) | 209 (212) |
| H2 | F | 222 (187) | 191 (215) | 194 (219) | 205 (211) | 203 (208) | 209 (211) | 204 (199) | 199 (207) |

- **P does not keep its level:** too generous in 8 of 8 worlds for H (8) and in 6 of 8 for H2 (8).
- **C keeps it** and is too strict (164 or fewer) in three worlds for each comparison, with either seeds.
- **F keeps it** for H and for H2 (and does). It is too strict nowhere.
- **J keeps it for H2** (and does), with 223 the most (227). **For H it keeps it with the seeds of the plan,** with 233 in R and 232 in Q− against a limit of 236, **and not with the other seeds,** where it has 243 in Q− and 237 in Q+.

The old 2,000 studies, which decide nothing: H2 with J has 102 to 122 (83 to 130), with F 100 to 123 (80 to 119), with C 81 to 99 (70 to 104). `recount.txt` has every count, the 99% limits and the studies with the score below 0.

In U with nothing there, fresh, H2: J and F find 173 studies both, J alone 21 and F alone 18 (199, 22 and 16). P and J find 189 both, P alone 46 and J alone 5 (215, 49 and 6). C finds no study that P does not.

## The chosen way, and whether H2 is usable

| | Keep their level | Silence at 5% in U, of 5,000: J, F, C (P beside) | Chosen |
| --- | --- | --- | --- |
| H2 | F, J, C (F, J, C) | 2,060, 1,994, 1,827, P 2,183 (1,927, 1,871, 1,682, P 2,047) | **J** (J) |
| H | F, J, C (F, C) | 2,096, 2,059, 1,880, P 2,225 (2,012, 1,962, 1,773, P 2,127) | J (**F**) |

**H2 is usable** (and is). With J, of 5,000 studies:

| | U | M− | M+ | Q− | Q+ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Silence at 5% | 2,060 (1,927) | 2,087 (1,927) | 2,049 (1,974) | 2,042 (1,923) | 2,048 (1,966) |
| Silence at 10% | 4,510 (4,515) | 4,520 (4,538) | 4,515 (4,510) | 4,487 (4,526) | 4,529 (4,527) |

The farthest of the eight cells is 27 studies from U (47). The limit is 250. H with its own chosen way, over M− and M+: the farthest of four cells is 43 with J (30 with F).

Counted study by study against U, H2 differs in no cell with any way and any response, with either seeds. H differs in Q− and in Q+ with both silences and with every way: 2,470 and 1,746 against 2,096 with J and the silence at 5% (2,362 and 1,682 against 2,012). With the exchange H differs in Q+ with P, J and F, with the seeds of the plan only. That is the lean of H under a state of the 15 s that T-5080 found.

## The expectations

| | Verdict | Counts |
| --- | --- | --- |
| 1 | **came out** (came out) | P too generous for H in 8 worlds (8), for H2 in 6 (8). H2 has 235 in U and 234 in M+1 with the seeds of the plan. |
| 2 | **came out** (came out) | F too generous in no world. The most: H 232 in Q− (233), H2 222 in R (219 in M−). |
| 3 | **did not come out** (did not) | J is found in fewer studies than P in all 16 cells (16). It is too generous in no world for H2 (none), and in none for H (in Q− and Q+). The half "still too generous in at least one" fails for both comparisons with the seeds of the plan, and for H2 with the others. |
| 4 | **came out** (came out) | C too generous in no world. The most: H 190 in Q− (193), H2 177 in R (181 in U). |
| 5 | **came out** (came out) | The chosen way is J. It finds the silence at 5% in U in 2,060 of 5,000, 41.2% (1,927, 38.5%), inside 34 to 42%. H2 is usable. |
| 6 | **came out** (no reading with other seeds) | H2 with J: test set −0.66 points, p = .227, not found. 2023 −0.85 points, p = .126, not found. Both scores below 0. |

## The reading of the tables as they are

Made after the verdicts, because H2 is usable. The chosen way is J. Scores in points. The p of P and of F are beside it and decide nothing. C has the p of P at a cut-off of .030.

| | Part | Score | **p of J** | p of P | 95% range of P | p of F | Cases | Beginnings | Weeks |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| **H2**, test set | whole | −0.66 | **.227** | .156 | −1.84 to +0.32 | .201 | 1,047 | 449 | 54 |
| | 5 minutes | −0.95 | .416 | .390 | −3.44 to +1.08 | .393 | 147 | 75 | 34 |
| | 9 minutes | −0.62 | .317 | .270 | −1.88 to +0.43 | .287 | 900 | 374 | 53 |
| **H2**, 2023 | whole | −0.85 | **.126** | .124 | −1.68 to +0.28 | .185 | 559 | 210 | 25 |
| | 5 minutes | +0.32 | .791 | .794 | −2.03 to +2.38 | .786 | 93 | 40 | 16 |
| | 9 minutes | −1.08 | .0527 | .082 | −2.00 to +0.14 | .108 | 466 | 170 | 24 |
| H, test set | whole | −0.79 | .171 | .130 | −2.07 to +0.22 | .151 | 1,047 | 449 | 54 |
| | 5 minutes | −0.92 | .419 | .384 | −3.45 to +1.00 | .395 | 147 | 75 | 34 |
| | 9 minutes | −0.77 | .236 | .196 | −2.08 to +0.39 | .205 | 900 | 374 | 53 |
| H, 2023 | whole | −0.78 | .202 | .182 | −1.67 to +0.43 | .251 | 559 | 210 | 25 |
| | 5 minutes | +1.18 | .364 | .328 | −1.24 to +3.35 | .367 | 93 | 40 | 16 |
| | 9 minutes | −1.17 | .0496 | .076 | −2.12 to +0.22 | .106 | 466 | 170 | 24 |

- **Nothing is found** in the test set and nothing in 2023. No other way finds anything on a whole set either: F has .201 and .185, P .156 and .124, and C asks for .030. So the verdict does not turn on the choice of J.
- **The two sets may not be called alike.** The four scores of H2 by length are −0.95, −0.62, +0.32 and −1.08. The recordings of 5 minutes of 2023 have the other sign, as for H.
- H by P and by length gives the numbers that the plan lists as seen: −0.79 (p = .130), −0.78 (p = .182), and −0.92, −0.77, +1.18, −1.17.
- **What it could have seen** on the test set, H2 with J, of 5,000 studies: the silence at 5% in R 2,332 (46.6%), U 2,060 (41.2%), M− 2,087, M+ 2,049, Q− 2,042, Q+ 2,048 (40.8 to 41.7%). The silence at 10% in R 4,623 (92.5%), U 4,510 (90.2%), and 4,487 to 4,529 at the four ends (89.7 to 90.6%).

## Where the plan was silent or unclear

Three counts below were made with scratch scripts that call this program or read the numbers it kept of every study (`--dump`). They are not in `recount.txt`: F with another generator (place 2), the p of J nearest to .05 (place 4), and the pooled counts, the sight at an equal level and the overlap between worlds under [A](#what-is-weak-or-wrong-in-the-design) and [C](#what-is-weak-or-wrong-in-the-design).

1. **The weeks worked out by hand for check 3** are "in the tests", which the second analyst may not open. Chosen: my own three weeks. So no number in the plan fixes J or F. Check 2 fixes P only. The fresh counts of the two programs are the only comparison for J and F.
2. **"999 sets of W signs are drawn once from `random.Random(0)`."** Chosen: a new generator for each W, as the draws of P have one for each number of weeks. That is what "the signs depend on W alone" asks. With `random.Random(1)` F finds 223 in place of 224 for H in R, 222 and 222 for H2, 185 for 186 and 193 for 191 in U, and 12 to 27 studies go each way. So a program that drew its signs otherwise would differ by a few studies a cell and in no verdict here.
3. **"In the order of the weeks of the study."** Chosen: the order of the draws of weeks, with only the weeks that have a beginning with a listener. On the tables as they are: the order of time. Another order moves F study by study as another generator does.
4. **"v = 0" and "p ≤ .05" for J** are read on the numbers that the arithmetic gives. No study has fewer than two weeks or v = 0: W runs from 45 to 59, 55.5 on average. The p of J nearest to .05 in any study is 1.0 × 10⁻⁶ away, so no count turns on rounding.
5. **C at p ≤ .030** is counted in whole draws: the smaller side has 15 or fewer of 1,000.
6. **"Fewer studies than P" in expectation 3** is read on the two counts, with "fewer" strict. J is no part of P: for H2 it finds 5 studies alone in U (6).
7. **Expectation 6 says "finds nothing" and "(p above .05 in both)".** With C chosen those are two rules, since C finds at .030. Chosen: found at the way's own cut-off, as the section on the reading says. J was chosen, so both are the same here.
8. **"H with the same way"** beside the reading. Chosen: the chosen way of H2, on the whole sets and by length. With the other seeds H has its own chosen way, F. H is not found by either: J .171 and .202, F .151 and .251.
9. **The lines by length.** Each part has its own weeks, those with a beginning with a listener in that part (34 and 53, 16 and 24), its own draws of P and its own signs of F. "Alike" is read on the four scores of H2.
10. **Which studies judge the level.** Fresh only, as the plan says. Only C was fitted on the old seeds. For J and F the old studies are as good as the fresh ones, and with all of them the verdict on J changes (see A).
11. **The chosen way of H** is found by the same rule from H's own counts. The plan words the rule for H2.
12. **Which run allows the reading.** The run with the seeds of the plan and every cell. The run with other seeds prints the rule and reads nothing.
13. **"Too generous" and "too strict" with other numbers of studies** are taken from the Wilson limits. Of 4,000 that is 236 and 164.
14. **A score "below 0"** is a sum of residuals below 0. A beginning counts with its residual, whatever its cases.
15. **The weeks of the worlds.** The plan gives 63 weeks. A study draws from the 59 that hold a recording with a listener, as in T-4217, and 55.5 of its 59 draws have a beginning with a listener on average.

## What is weak or wrong in the design

**A. "Keeps its level" means "was not caught with 4,000 studies", and the chosen way is caught with more.** The limit of 236 is a rate of 5.9%. A way with a true rate of 5.5% passes one world with a chance of 86%, one with 5.8% with 60%. J for H2 is above 200 of 4,000 in 7 of 8 worlds (8 of 8), 5.2% (5.4%) over all eight. Put the fresh and the old studies of both sets of seeds together, 12,000 a world, which is fair for J because nothing of it was fitted. Then J for H2 is found in 676 studies in R, 5.63%, with 99% limits 5.12 to 6.20: too generous by the plan's own interval. It is above 5% in every world (5.15 to 5.63%). F for H2 has 4.99 to 5.35% and is caught nowhere. For H, J is caught in R, Q−, Q+ and M−1, and F in R, Q− and Q+. R is the world that the plan calls nearest to the tables. The excess there is on one side: of the fresh studies that J finds for H2 in R, 147 have the score below 0 and 76 above (157 and 54). That is the lean of −0.09 points, which no p takes away, and a score below 0 is what a reader of these tables looks for. With the 95% limits that T-4217 used (228 of 4,000), J and F for H2 are still caught nowhere in a single run.

**B. The level and the sight were checked for the test set, and the reading is made on 2023 as well.** A study of the worlds has about 55 weeks. 2023 has 25. The plan lays down the words "at a level that was checked" for both sets. Beside the plan I made R and U of the tables of 2023 (`--beside-2023`), twice 4,000 studies with nothing there:

| H2 | R, first set | R, second | U, first | U, second |
| --- | ---: | ---: | ---: | ---: |
| P | **343** | **319** | **290** | **299** |
| C | 217 | 200 | 207 | 220 |
| J | **254** | 220 | 202 | 232 |
| F | 197 | 171 | 176 | 194 |

J has 474 of 8,000 in R, 5.92% with 99% limits 5.28 to 6.64, and is too generous in the first set alone. P has 7.3 to 8.6%. C is no longer strict there, and neither C nor F is caught. And H2 with J finds the silence at 5% in 1,298 of 5,000 studies in U made of 2023 (26.0%), and the silence at 10% in 3,297 (65.9%). So for 2023 the chosen way has no checked level, and "nothing found" there had one chance in four to see one listener in twenty falling silent. The plan says that no such number exists for 2023. The verdict on 2023 is the same with F (p = .185), which holds on worlds of that size. The line that this touches most is one that decides nothing: the recordings of 9 minutes of 2023, where J gives .0527 for H2 and .0496 for H with 24 weeks, and F gives .108 and .106.

**C. The eight worlds are nearer to two, and the gate could hardly close.** The worlds share their seeds, so their shuffles, weeks and, in seven of them, the random numbers of the places. Of the 194 fresh studies that J finds for H2 in U, 128 to 148 are found in each of M−, M+, Q− and Q+ as well, and 103 and 108 at ±1. R shares 7. The number of worlds in which a seed is found has about four times the variance that eight separate worlds would give (3.9 and 4.2). So "in none of the eight" is about two tests, and a set of seeds runs high or low in seven worlds at once: H with J is caught in no world with the seeds of the plan and in two with the others. The plan's "about 4% in any of the eight" is too high for the same reason. The gate itself: C is the smallest of sixteen fitted cut-offs, so it was almost sure to keep its level, and then a chosen way exists. The sight within 250 studies was known from T-5080, where H2 lay within 54 on the same studies. So the reading was going to be made. What the run decided was the way.

**D. The choice by sight takes the most generous way that passes.** J finds more with nothing there than F in 15 of 16 cells for H2, and the rule then prefers it for finding more with a silence. Part of the lead is real: with each way cut to U's own 5% on the fresh studies, J finds the silence at 5% in 2,075 studies and F in 2,006 (1,798 and 1,762). The plan warns of a choice among three noisy numbers. It does not say that sight and rate go together. The 41.2% is the sight of a way that runs at 5.2 to 5.6% in these worlds when all 12,000 studies of a world are counted.

**E. The margin that the plan set out to remove is back for H.** T-5080 allowed 140 and H had 137. Here J for H has 233 and 232 where 236 is too generous, and 243 with other seeds. It decides nothing, since H is not read. But the page prints a chosen way for H, and it is J or F by the seeds.

**F. "Alike" turns on the smallest part.** The recordings of 5 minutes of 2023 have 40 beginnings and 93 cases, and a 95% range of −2.0 to +2.4 points. If all four parts had a true score of −0.8, that part would still come out above 0 about one time in four. Four signs agree by chance one time in eight when nothing is there. So "not alike" says little, and "alike" would have said little.

**G. Many lines, one rule.** The reading prints 12 scores and three p for each. Only two lines decide. A reader who looks for the smallest p finds .0496 for H in the long recordings of 2023 by J, a way that is too generous on worlds of that size (B), in a part chosen after its sign was seen in T-5080.

**H. What "holds against a state" covers.** The worlds place an onset by B or by Q, and H2 is the plane on B and Q. T-5080 named this for H. The sight is of one made-up response of 65 s, and the line takes about a quarter of it. The sight was counted on the old seeds of T-5027, and the choice was made on the same 5,000 studies.

**I. Two programs, one model.** The making of a study here is copied from the second program of T-5080, which check 2 holds to the first program of T-5080. J and F are new in both and meet only in the counts.

## Files read

- `experiments/onset-level/plan.md`, in full, before anything else. Its notes said "None yet".
- The plans of T-5080 and T-5027 in full. Of the plans of T-4217 and T-4582: the lines on the range of weeks, the 1,000 draws and "too generous", found with `grep`.
- `experiments/onset-lean/recount.py` in full, copied from, with `second-count.md` and the block heads of `recount.txt`. The program reads the counts of H and H2 with other seeds from `recount.txt`.
- `experiments/onset-lean/output.txt`, for check 2. More than the check needs was on the screen while its layout was looked up: the lines of H and H2 in every block with their shares, mean scores and counts against U, and the block with nothing there with the counts of the other comparisons, the sides and the cut-offs. The program reads the counts of H and H2 and nothing else.
- The nine tables, with their checksums. `AGENTS.md`.
- Not opened: `level.py`, `test_level.py`, `extra.py` and `output.txt` in this folder, `tools/onset-level.md`, `lean.py` and its tests, `tools/onset_bench.py` and its tests, the first programs and result pages of the earlier plans. Their names were seen in listings. A `__pycache__` folder appeared here while I worked. I removed it once without looking inside, taking it for mine. It came back holding the bytecode of the first program, and I left it.
