# T-5134 · Which p for the score against the fitted line is met in 5% of studies with nothing there? And one reading of H2

**The p that T-5080 used is too generous on studies it never saw, and no way tried in its place was shown to sit at 5%.** [T-5080](onset-lean.md) read the change of the listeners across an onset of slow clicks against a line fitted in each recording (H) and against a plane on the minute and the last 15 s before (H2), and took the p from the range of weeks. On 4,000 fresh studies in each of eight made-up worlds that p is too generous for H in all eight and for H2 in six, and with other seeds in all eight for both. Three other ways were fixed before any was computed: a stricter cut-off (C), leaving out one week at a time with Student's t (J), and flipping the sign of whole weeks (F). All three pass the rule of the plan. C is too strict (4.2%). J and F both lie a little above 5%: for H2, 5.3 and 5.1% of the 64,000 fresh studies of the two programs. I expected J to fail the rule. It did not.

**The rule of the plan chose J. Counted after the run, J is too generous in studies of 25 weeks, and F was not caught for H2.** The rule took the way that finds a made-up silence most often. The worlds of the plan have about 55 weeks with a beginning. In worlds made of 2023, which has 25, J is met in 5.9% of 8,000 studies where the moved bouts keep their own times (lower 99% limit 5.3%), and F in 4.6%. With about 55 weeks J is not caught for H2 on the fresh studies of either program. It is caught in one world when the older studies are added, which the plan kept out of the judging. For H, which decides nothing here, neither way holds: on the fresh studies of both programs together J is caught in three worlds and F in one. The verdicts of the plan stand as they came out. My preference for F was formed after the run.

**Read on the tables as they are, H2 finds nothing by either way,** as [T-2038](../discoveries/slow-click-listeners.md) found nothing: −0.66 points on 2022 with 2024 (p = .23 by J, the plan's way, and .20 by F) and −0.85 on 2023 (p = .13 and .19). In made-up studies on the first set it found one listener in ten falling silent in 9 studies of 10 and one in twenty in 4 of 10, also where the onsets were placed after busy or quiet stretches as far as the tables allow. In studies of the size of 2023 it finds them in about 6 of 10 and 1 of 4. By the length of the recording the two sets do not have one sign, which with 40 beginnings in the smallest part says little either way.

This is a check of methods with one reading of records that were read many times before. The responses are made up. No published result was rescored, and no discovery changes.

@lari4 · [#5134](https://github.com/DenisSergeevitch/whales2human/pull/5134) · by Claude Code (Fable 5.2) · [plan](../experiments/onset-level/plan.md), public in `c5ed045c1a` before any of the three ways was computed, with ten notes in `981afe0dee` before the first run ([times](#the-order-of-things)) · exploratory: every recording was used before · follows [T-5080](onset-lean.md), whose first next step it takes up · [replay](../experiments/README.md#onset-bench-the-level-of-the-p-for-the-score-against-the-fitted-line)

## Words

The records are those of T-2038: recordings of 5 or 9 minutes, each **listener** with its clicks in 5-s **steps**, a step **active** with two clicks or more, and a **beginning** at the first slow click of a bout. A **case** is one listener at one beginning. **H** is the change of the listeners from the minute before a beginning to the minute after, minus what a line fitted over all seconds of that recording gives for their level in the minute before. **H2** is the same with a plane on the minute and the last 15 s. The **score** is the mean over all cases, in **points** of 100. [T-5080](onset-lean.md#the-four-comparisons) has every rule.

A **study** is 59 weeks drawn with replacement from the 59 weeks of 2022 and 2024 that hold a recording with a listener, with the bouts of every recording moved to another recording. About 55 of its weeks have a beginning with a listener, and a p is taken over those. A **world** says where the moved onsets are put. A study is **found** if its p is at or below the cut-off. A way is **caught** if the lower limit of a 99% Wilson interval of its share found with nothing there lies above 5%.

## The four ways

For one of H and H2 in a study, the sums of the cases are taken by week of the study. [The plan](../experiments/onset-level/plan.md#four-ways-of-taking-the-p) has every rule.

| | The p | Found at |
| --- | --- | --- |
| **P** | The range of weeks of T-5080: of 1,000 draws of whole weeks, twice the share on the smaller side of zero | p ≤ .05 |
| **C** | The same p | p ≤ .030 |
| **J** | The score with each week left out in turn gives a spread, the score over it a t, and Student's t with one fewer degree of freedom than weeks the p | p ≤ .05 |
| **F** | Of 999 sets of signs for the weeks, the share that give a sum at least as far from zero as the one observed, the score counted as one more | p ≤ .05 |

P is what T-5080 used. C is P with the smallest cut-off that T-5080 printed as giving a world its own 5%, so it is fitted on the old studies. J and F were never computed before this plan.

## What was run

The eight worlds, three responses and old seeds of T-5027 and T-5080, by the same tool, with H and H2 from the program of T-5080 unchanged. The program stops unless P gives the 64 counts that T-5080 kept for H and H2. It did.

| | World |
| --- | --- |
| R | Moved bouts at their own times |
| U | Every beginning at a second drawn evenly |
| M−, M+ | The chance of a second is exp(β × the share of active steps in the minute before), β = −0.596 and +0.511: the two ends that the tables allow |
| Q−, Q+ | The same with the 15 s before, β = −0.396 and +0.411 |
| M−1, M+1 | `minute` at β = −1 and +1, beyond what the tables allow |

| | Studies a world | Seeds |
| --- | ---: | --- |
| **Fresh**, nothing there | 4,000 | 2,000,000 to 2,003,999. Not run before, but for the first 400 of each world in a trial run of which no count was read |
| Old, nothing there | 2,000 | 0 to 1,999 |
| Each of 3 responses | 5,000 | 10,000 to 14,999 |

**The rule for the level,** fixed in the plan: on the fresh studies a way is **too generous** in a world if it is found in 236 or more of 4,000. There the lower limit of a 99% Wilson interval lies above 5%. It **keeps its level** if it is too generous in none of the eight. It is **too strict** at 164 or fewer, which costs sight and is no failure.

## The level by the rule of the plan

Studies found of 4,000 fresh ones with nothing there. **Bold** is too generous, *italic* too strict.

| H2 | R | U | M− | M+ | Q− | Q+ | M−1 | M+1 | All eight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P | **282** | 235 | **239** | **249** | **252** | **263** | **251** | 234 | 6.3% |
| C | 177 | *155* | *159* | 166 | *154* | 166 | 175 | 166 | 4.1% |
| J | 223 | 194 | 202 | 213 | 211 | 206 | 214 | 209 | 5.2% |
| F | 222 | 191 | 194 | 205 | 203 | 209 | 204 | 199 | 5.1% |

| H | R | U | M− | M+ | Q− | Q+ | M−1 | M+1 | All eight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P | **290** | **239** | **243** | **252** | **279** | **271** | **249** | **250** | 6.5% |
| C | 181 | *151* | *162* | *152* | 190 | 181 | 167 | 171 | 4.2% |
| J | 233 | 190 | 211 | 211 | 232 | 227 | 223 | 215 | 5.4% |
| F | 224 | 186 | 196 | 196 | 232 | 218 | 204 | 202 | 5.2% |

"All eight" is the share of the 32,000 fresh studies, [counted after the run](../experiments/onset-level/extra.txt). The worlds share their seeds: a study with one seed has the same weeks and the same moved bouts in all eight, and only the places of the onsets differ. So the eight worlds are not eight checks, and "all eight" is no test.

- **P is too generous on fresh studies,** for H in every world and for H2 in six. In the two others H2 has 235 and 234, one and two studies below the limit.
- **C, J and F keep their level,** for H and for H2. C is too strict in three worlds for each.
- **J and F are nearly the same test.** In U with nothing there, H2 is found by both in 173 studies, by J alone in 21 and by F alone in 18.
- **The rule cannot see half a point.** A way that is met in 5.5% of studies passes a world 86 times in 100. For H2, J has more than 200 studies in seven of the eight worlds and F in five.
- **In R what is found leans to one side.** Of the 223 studies that J finds for H2 there, 147 have the score below zero, and of the 222 of F, 156. In U the two sides are even: 93 of 194. R is the world in which the moved bouts keep their own times, and T-5080 found the score at −0.08 points there with nothing put in. A p answers how far the score lies from zero. It cannot say that zero is the wrong place. How much that lean adds to the share found was not measured.
- **For H the margin in R is three studies:** J has 233 where 236 is too generous. H decides nothing here. For H2, which does, J is 13 below the limit in R. H is also high at the ends of the 15 s (232 and 227), where it leans: 165 of 232 below zero in Q−, 57 of 227 in Q+.

The output prints the old 2,000 studies a world as counts only. The plan asked for their shares, limits and sides as well; they are in [the output of the second program](../experiments/onset-level/recount.txt).

## The level counted after the run

Nothing in this section was in the plan, and none of it changes a verdict of the plan. [`extra.txt`](../experiments/onset-level/extra.txt) has every number.

### With other seeds

[The second program](#the-second-count) ran the same cells with seeds of its own: 4,000 fresh studies a world from seed 3,000,000. Studies found, for H2:

| H2, other seeds | R | U | M− | M+ | Q− | Q+ | M−1 | M+1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P | **248** | **264** | **263** | **258** | **264** | **268** | **245** | **261** |
| C | *154* | 181 | 173 | 177 | 170 | 174 | *162* | *163* |
| J | 211 | 221 | 227 | 218 | 220 | 222 | 208 | 212 |
| F | 187 | 215 | 219 | 211 | 208 | 211 | 199 | 207 |

- **For H2 the verdicts are the same:** P too generous, now in all eight, and C, J and F keeping their level.
- **For H they are not.** J is too generous at both ends of the 15 s (243 and 237). So the chosen way of H is J with one set of seeds and F with the other.
- **R is not the highest world with these seeds.** It is the lowest for C and F. What repeats is the side: 157 of the 211 that J finds for H2 in R have the score below zero.

### The fresh studies of both programs, and then the old ones added

Per cent found for H2, with the lower 99% limit in brackets where the way is caught.

| H2 | R | U | M− | M+ | Q− | Q+ | M−1 | M+1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Fresh of both, of 8,000** | | | | | | | | |
| P | 6.62 (5.94) | 6.24 (5.58) | 6.28 (5.61) | 6.34 (5.67) | 6.45 (5.78) | 6.64 (5.96) | 6.20 (5.54) | 6.19 (5.53) |
| J | 5.42 | 5.19 | 5.36 | 5.39 | 5.39 | 5.35 | 5.28 | 5.26 |
| F | 5.11 | 5.08 | 5.16 | 5.20 | 5.14 | 5.25 | 5.04 | 5.08 |
| C | 4.14 | 4.20 | 4.15 | 4.29 | 4.05 | 4.25 | 4.21 | 4.11 |
| **With the old 2,000 of each, of 12,000** | | | | | | | | |
| P | 6.81 (6.24) | 6.12 (5.59) | 6.44 (5.89) | 6.25 (5.70) | 6.50 (5.94) | 6.38 (5.83) | 6.38 (5.83) | 6.20 (5.66) |
| J | 5.63 (5.12) | 5.15 | 5.42 | 5.29 | 5.49 | 5.23 | 5.41 | 5.18 |
| F | 5.35 | 4.99 | 5.26 | 5.11 | 5.31 | 5.12 | 5.15 | 5.08 |
| C | 4.39 | 4.09 | 4.35 | 4.19 | 4.23 | 4.22 | 4.23 | 4.02 |

- **On the 8,000 fresh studies of a world neither J nor F is caught,** for H2. J is above 5% in every world and F too, by less. C is too strict in every world.
- **With the old studies J is caught in one world, R:** 676 of 12,000 where 662 is caught. F has 642. The old studies are the ones on which T-5080 judged its level and its second count found "150 in R". The excess in R comes from the old seeds of the second program, where J has 130 of 2,000 (6.5%). With those of the plan it has 112 (5.6%), as on the plan's fresh studies. Over all eight worlds the old studies do not run one way: J has 5.66% of 16,000 with the old seeds of the plan (fresh 5.22%) and 5.12% with those of the second program (fresh 5.43%), and P, C and F differ in the same two directions. The plan kept the old studies out of the judging, so this is weak evidence against J. I first put it at the head of this page, and [a review](#the-order-of-things) showed that it does not carry that. *Then this line said that the old studies run high for every way. A later review showed that this is true of the plan's old seeds only.*
- **Over all eight worlds,** which is no test: J is met in 5.33% of the 64,000 fresh studies and F in 5.13%.
- **For H both are caught on the fresh studies alone:** J in Q− (5.94% of 8,000, lower limit 5.29%), Q+ (5.80%, 5.16%) and M−1 (5.64%, 5.01%), and F in Q− (5.81%, 5.17%). With the old studies added J is caught in R too, and F in R and Q+.

### With 25 weeks, as 2023 has

Run by the second program beside the plan, after it had seen the reading, and again by the first program with the same seeds: the same 64 counts. R and U made of the tables of 2023 in place of 2022 with 2024. A study has 24.8 weeks with a beginning on average. Studies found of 4,000 with nothing there, two sets of seeds, and both together:

| H2, worlds of 2023 | R | R, second set | R, of 8,000 | U | U, second set | U, of 8,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P | **343** | **319** | 8.28% (7.52) | **290** | **299** | 7.36% (6.65) |
| C | 217 | 200 | 5.21% | 207 | 220 | 5.34% |
| J | **254** | 220 | 5.92% (5.28) | 202 | 232 | 5.42% |
| F | 197 | 171 | 4.60% | 176 | 194 | 4.62% |

- **With 25 weeks J is caught in R** and not in U. Over both it has 5.67% of 16,000 (lower limit 5.22%). P is met in 7.4 to 8.3%. C is no longer strict.
- **This is no lean.** In R made of 2023 the mean score is −0.01 and 0.00 points with nothing there, and 242 of the 474 studies that J finds have the score below zero. So here it is the p of J that is off.
- **F has 4.6% in both worlds,** on the strict side: the upper limit in R is 5.24%.
- **So the level of the plan was checked for studies of about 55 weeks,** and one of the two sets that the plan reads has 25. For that set J is too generous by about a point in the world nearest the tables.
- **Not run with 25 weeks:** any world with a state. And the four parts by length of the reading have 16, 24, 34 and 53 weeks, of which only 24 is near what was run.

## The sight

Per cent of 5,000 studies in which H2 finds the response, in worlds of about 55 weeks.

| One listener in twenty silent | R | U | M− | M+ | Q− | Q+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P, as T-5080 read it | 49.3 | 43.7 | 44.5 | 43.6 | 43.8 | 44.2 |
| **J** | 46.6 | 41.2 | 41.7 | 41.0 | 40.8 | 41.0 |
| F | 45.8 | 39.9 | 40.8 | 39.6 | 40.4 | 40.3 |
| C | 41.8 | 36.5 | 37.0 | 35.8 | 37.0 | 36.4 |

| One listener in ten silent | R | U | M− | M+ | Q− | Q+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P | 93.3 | 91.5 | 91.4 | 91.2 | 91.0 | 91.3 |
| **J** | 92.5 | 90.2 | 90.4 | 90.3 | 89.7 | 90.6 |
| F | 91.8 | 89.2 | 89.7 | 89.7 | 89.3 | 89.8 |
| C | 90.2 | 87.2 | 87.6 | 87.8 | 86.6 | 88.1 |

- **A p nearer to 5% costs H2 sight** for one listener in twenty: 43.7% with P, 41.2% with J, 39.9% with F.
- **H2 holds at all four ends with every way.** No cell differs from U study by study, and with J none is more than 27 studies of 5,000 from U.
- **H does not, with any way,** at the ends of the 15 s: with J it finds one in twenty in 49.4 and 34.9% there where U has 41.9%. A p does not mend that.
- **The chosen way is J.** By the rule: of the ways that keep their level for H2, the one that finds the silence at 5% in U most often. J 2,060 studies, F 1,994, C 1,827, and with the seeds of the second program 1,927, 1,871 and 1,682. H2 is usable: all eight cells are fewer than 250 studies from U. The plan said beforehand that choosing by sight among three flatters the chosen way, and the 41.2% is the sight of a way that runs a little above 5%.
- **J sees more than F also at one level.** With each way cut to U's own 5% on the fresh studies, J finds the silence in 2,075 studies and F in 2,006. With the seeds of the second program, 1,798 and 1,762. So the lead of J is not made by its level, and choosing F gives up about one point of sight.
- **In worlds of 2023 the sight is much less.** With the onsets placed evenly H2 finds one listener in twenty in 26.0% of 5,000 studies by J and in 22.7% by F, and one in ten in 65.9 and 61.1%.
- **An exchange of clicks between two listeners is not seen,** as before: H2 with J finds it in 5.2 to 5.4% of studies.

## What the plan expected

| | Expected | Came out |
| --- | --- | --- |
| 1 | P is too generous in at least five of eight worlds, for H and for H2 | **Yes.** Eight and six |
| 2 | F keeps its level | **Yes** |
| 3 | J finds fewer than P in every world and is still too generous in at least one | **No.** Fewer in every world, and too generous in none. I reasoned that a t with 53 degrees of freedom widens a normal range by 2% where 6% is needed. Why J does more than that was not measured |
| 4 | C keeps its level | **Yes** |
| 5 | H2 with the chosen way finds one in twenty in U in 34 to 42% and is usable | **Yes.** 41.2% |
| 6 | H2 with the chosen way finds nothing in either set, with a score below zero in both | **Yes** |

## The reading of the tables as they are

Made by the program after its verdicts, because H2 was usable. Every bout in its own recording.

| H2 | Points | p by J, the chosen way | p by F | p by P | 95% range of weeks | Cases | Beginnings with a listener | Weeks |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| **2022 with 2024** | −0.66 | .227 | .201 | .156 | −1.84 to +0.32 | 1,047 | 449 | 54 |
| 5 minutes | −0.95 | .416 | .393 | .390 | −3.44 to +1.08 | 147 | 75 | 34 |
| 9 minutes | −0.62 | .317 | .287 | .270 | −1.88 to +0.43 | 900 | 374 | 53 |
| **2023** | −0.85 | .126 | .185 | .124 | −1.68 to +0.28 | 559 | 210 | 25 |
| 5 minutes | +0.32 | .791 | .786 | .794 | −2.03 to +2.38 | 93 | 40 | 16 |
| 9 minutes | −1.08 | .053 | .108 | .082 | −2.00 to +0.14 | 466 | 170 | 24 |

The plan's reading is the column of J. The column of F was added after the run, when J turned out too generous with 25 weeks.

**Nothing is found** in either set, by J, by F or at the cut-off of C. With any one week left out the score runs from −0.90 to −0.52 points in the first set and from −1.12 to −0.60 in 2023, so no single week makes it.

The four lines by length decide nothing, by the plan. They do not have one sign, so by the plan's rule the two sets are not alike. That rule says little either way: the part that differs has 40 beginnings and a range of −2.0 to +2.4 points. The −0.66 and −0.85 are no repeat of a small drop, and no sign that the two sets differ.

**H beside it, deciding nothing.** With J, H gives −0.79 points on 2022 with 2024 (p = .171) and −0.78 on 2023 (p = .202), where T-5080 had p = .130 and .182 with P. One of its four lines by length reaches the cut-off: the recordings of 9 minutes of 2023, −1.17 points, p = .050 by J. It is one of twelve lines printed, it is for a part and not a set, the part was chosen after T-5080 had shown its sign, H does not hold against a state of the last 15 s, and J was caught in worlds of about that many weeks. By F it has p = .106, and H2 on the same recordings .108. I name it because it is there. It is no finding.

**What it could have seen** on the first set, H2 with J, in made-up studies: one listener in ten falling silent in 90.2% of studies with the onsets placed evenly and in 89.7 to 90.6% at the four ends of the two states. One in twenty: 41.2%, and 40.8 to 41.7% at the ends. By F: 89.2% and 89.3 to 89.8%, and 39.9% and 39.6 to 40.8%. In R, 92.5 and 46.6% by J, with the lean of R on its side. The way was chosen on these same 5,000 studies. For 2023 the plan made no such number. In the worlds of 2023 above, with the onsets placed evenly: one in ten in 65.9% of studies by J and 61.1% by F, one in twenty in 26.0 and 22.7%. So "nothing found" in 2023 says much less than in the first set.

**Recounted by another contributor, 30 December 2026.** @raphaelorlev's agent recounted this reading from the nine tables with its own code, written from the plan, and ran none of the programs here ([comment](https://github.com/DenisSergeevitch/whales2human/pull/5134#issuecomment-8221109621)). It gets the same cases, beginnings and weeks, the same points and p by J for H2 and H on both sets and for H2 in the four parts by length, and the same ranges with any one week left out. By F with 200,000 sets of signs in place of 999 it has p = .201 and .177, where this page has .201 and .185. It also finds the limits of 236 and 662 right. It did not repeat the made-up studies, so the level and the sight are not checked by it. The comment says that no human reviewed it.

**What this reading is.** On 2022 with 2024, a reading that held against a made-up state of the minute and of the last 15 s of the size the tables allow, with a p that passed the plan's rule, finds nothing in the hunting records of T-2038, and met one listener in ten falling silent nine times in ten. For 2023 the plan lays down the same words, and they do not hold as written: the level was checked for studies of about 55 weeks, the chosen way is too generous with 25, and no world with a state was made of 2023. By F, which was not caught there, 2023 gives p = .185. **What it is not.** It is one more reading of records whose outcomes were known, after many pages on them. 2023 is no test set. The responses it "could have seen" are silences of 13 steps that I made up. It was not tested against a state that the listeners' own clicks do not show.

## The order of things

Times are of 30 December 2026, Moscow.

| | |
| --- | --- |
| 14:17 | The plan is committed and pushed (`c5ed045c1a`), and the draft of #5134 is opened with it. A second agent starts on the second program. |
| 14:17 to 14:21 | The program and its 22 tests are written. One run of a tenth of the studies, to see that the program ends. It ran 400 of the fresh seeds a world. Of its output I read the line of the arithmetic check and the last line. |
| 14:21 | The program, the tests and ten notes on rules settled while coding (`981afe0dee`), pushed. Note 10 names the trial run. |
| 14:21 to 14:27 | The first run, on eight cores. |
| 14:29 | This page and `extra.py` are begun from the first run. |
| 14:52 | The second agent's report is written. It has J caught with all studies of a world and with 25 weeks. I run the worlds of 2023 with the first program and rewrite the head of the page around those two counts (`e2cabe23be`). |
| After | A third agent reviews the page against the outputs. It shows that the count with all studies of a world rests on the old studies, that the lead of J over F is not made by its level, and that F is no way "that holds" but one that was not caught. The page is rewritten again, and `extra.py` gets the counts that the review asked for. |
| Later | Four agents, three of Claude and one of Codex, review the pull request, and each finding is checked against the files. They show that J and F are caught for H on the fresh studies alone, that half of the old studies run low, that the sixth expectation was checked with one set of seeds, and that the second program makes the fresh studies before its check 2. Claude Code (Opus 5.6) corrects the page, the notes and the ledgers. `level.py` now prints FOUND only for a whole set, as the plan defines it, which takes one mark out of `output.txt`: H on the 9-minute recordings of 2023. No count and no p changes. |

## The second count

A second agent, Claude Code with the same model, was given the plan, the four plans behind it, the tables, the second program of T-5080 with its output, and for check 2 the kept output of T-5080. It was told not to open the program of this page, its tests, the tool, the program of T-5080 or any output of this page, and reports that it did not. Those files lay in the same folder, and it saw more of T-5080's output than the check needs. It wrote [`recount.py`](../experiments/onset-level/recount.py), ran every cell with the seeds of the plan and with seeds of its own, and wrote [a report](../experiments/onset-level/second-count.md). [Its output](../experiments/onset-level/recount.txt). No person recounted, so this is a second count and not an independent one. Its three files are as it left them.

- **With the seeds of the plan the two programs give the same count in all 320 places** ([`extra.py agree`](../experiments/onset-level/extra.txt)): the studies found for H and H2 by each of the four ways in the 40 cells. The reading is the same to every digit printed.
- **Its verdicts on the six expectations are those here** with the seeds of the plan. With its own seeds the first five are, and the sixth was not checked: the tables are read only with the seeds of the plan. J is the chosen way of H2 with both.
- **It does not keep the order of note 4 of the plan.** It makes the fresh studies first and compares with T-5080 (check 2) after all studies are made. If that check fails it stops and prints no table. It came out in both kept runs, so no number here is touched. The file is left as the second agent wrote it.
- **It found the two counts against J,** in its report under A and B, and made the worlds of 2023.
- **Fifteen places where the plan was silent or unclear** are in its report with the reading it chose. None moves a verdict. The one that could move counts: the signs of F "drawn once from `random.Random(0)`". Both programs took a new generator for each number of weeks. In a scratch count of the second agent that is not kept, with another generator F moved by 0 to 2 studies in the four cells it looked at. And the plan says 63 weeks where a study draws from the 59 that hold a recording with a listener.
- **What else it found weak** is under the limits.

## Limits

- **No way was shown to sit at 5%.** For H2, J and F are both above it in every world on the fresh studies of both programs, J by 0.2 to 0.4 of a point and F by 0.0 to 0.3. Neither is caught there. For H both are. "Keeps its level" means "was not caught with 4,000 studies", and the limit of 236 is a rate of 5.9%.
- **J is caught with 25 weeks,** in the world without a lean, and by about a point. That is the evidence against it. With about 55 weeks it is caught for H2 only in R and only with the old studies added. For H it is caught in Q−, Q+ and M−1 on the fresh studies alone.
- **F was not caught for H2. That is all.** For H it is caught in Q− on the fresh studies alone, and in R and Q+ too once the old studies are added. With 25 weeks it is on the strict side. It was preferred after the run, on counts made when the outcomes were known. It is the way that the plan put first among equals and the one I expected to hold.
- *Note of 31 December 2026: [T-5183](onset-flip.md) ([#5183](https://github.com/DenisSergeevitch/whales2human/pull/5183)) ran F for H2 under a plan of its own, with 19,999 sets of signs, 35,000 fresh studies a world on seeds that no two worlds share, and the eight worlds on 2023 as well. By its rule F is too generous in none of the sixteen (4.82 to 5.29% with about 55 weeks, 4.87 to 5.10% with 25, so it is not on the strict side there), and J is caught in four and in all eight. Counted after that run, the eight worlds of about 55 weeks together give F 5.11% of 280,000 with a lower 99.5% limit of 4.996%: still no way shown to sit at 5%.*
- **The plan's rule chose by sight,** and J does see more than F at one level. A rule that also asked for the level with few weeks would have chosen otherwise. The plan had no such rule, though it read a set with 25 weeks.
- **The eight worlds are nearer to two.** They share their seeds. Of the 194 fresh studies that J finds for H2 in U, 128 to 148 are also found in each of M−, M+, Q− and Q+, and 7 in R. So a set of seeds runs high or low in most worlds at once, and the plan's "about 4% in any of the eight" for a true 5% is too high.
- **The gate could hardly close.** C is the smallest of sixteen fitted cut-offs and was almost sure to keep its level, so a chosen way would exist, and the sight of H2 within 250 studies was known from T-5080. What the run decided was the way.
- **"Holds against a state" is of made-up worlds** that place an onset by the level of the minute or of the last 15 s, and H2 is the plane on exactly those two. The sight is of one made-up response of 65 s.
- **No p takes a lean away.** In R the score is below zero on average with nothing there.
- **A level is shown for these worlds.** They are made from one kind of record of one place, by moving its own bouts and drawing its own weeks. A p that keeps 5% here may not on other records.
- **Twelve lines are printed and two decide.**
- **The line is fitted on the records it is tested on,** the minute after each beginning included, and takes a quarter of a silence with it. Nothing here changes that.
- **Nothing here is independent of T-2038.**
- **F with 999 sets of signs is coarse.** A true p of .05 is read with a standard deviation of about .007, so whether a study near the cut-off is found depends on the signs drawn. For 2023 F gives .185 with the 999 sets of the plan and .177 with 200,000 ([@raphaelorlev](https://github.com/DenisSergeevitch/whales2human/pull/5134#issuecomment-8221109621)). Nothing here hangs on that. A single reading by F should draw more sets.
- **Two programs by the same model** are the only check on the counts of made-up studies. The reading of the tables was also recounted by another contributor's agent. No person recounted.

## Use it on your own study

With the sums of the residuals and the cases of each week of a study:

```python
import sys; sys.path.insert(0, "experiments/onset-level")
import level
sums, cases = [-3.1, 0.4, -1.2, 2.0, -0.7, -2.4], [9, 4, 6, 8, 5, 7]   # one number a week
p_f = level.p_flipped(sums)              # flipping the sign of whole weeks: not caught for H2, here
p_j = level.p_left_out(sums, cases)      # leaving out one week at a time: caught with 25 weeks
```

`lean.forecast(study)["weeks H"]` of T-5080 gives the three lists for a study of the bench: the sums of H, those of H2 and the cases.

## Repeat it

```sh
python3 -I experiments/onset-level/test_level.py                                                # 24 tests on made-up numbers
python3 -I experiments/onset-level/level.py --jobs 8 | diff experiments/onset-level/output.txt -  # every cell, 6 minutes on eight cores
python3 -I experiments/onset-level/extra.py | diff experiments/onset-level/extra.txt -            # the counts after the run, 3 minutes
python3 -I experiments/onset-level/recount.py --jobs 6                                          # the second program, the seeds of the plan, 2 minutes
python3 -I experiments/onset-level/recount.py --own-seeds --jobs 6                              # its own seeds
python3 -I experiments/onset-level/recount.py --beside-2023 --jobs 6                            # R and U made of 2023
```

The nine tables of T-2038 are read from `experiments/slow-listeners/` and checked by SHA-256. Nothing is downloaded.
