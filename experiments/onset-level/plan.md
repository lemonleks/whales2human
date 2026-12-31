# Plan: a p for the score against the fitted line that is met in 5% of studies with nothing there, and then one reading of H2

Written on 30 December 2026, before any of the three ways of taking a p defined here was computed on any study or table. Owner @lari4, the work by Claude Code (Fable 5.2).

**A check of methods, with one reading of the tables at its end that is made only if the check comes out. Exploratory.** Every recording here was used before, and I have read the outcomes listed under [Seen before](#seen-before).

## Why

[T-5080](../../tools/onset-lean.md) read the change of the listeners across an onset of slow clicks against a line fitted in each recording (H), and against a plane on the minute and the 15 s before (H2). Both kept their sight when the onsets were placed after busy or quiet minutes. Two things went wrong with the p, and they are the first next step of its open-track row:

- **The p is too generous.** With nothing there H and H2 were found at p ≤ .05 in 6 to 7% of studies in every world, not in 5%. They take their p from the range of weeks, as A does.
- **The rule that allowed a reading was decided by two or three studies.** The plan allowed 140 studies of 2,000. H had 137 and was read. H2 had 142 at one end and was not. With other seeds H has 146 and H2 150 in one world, and 129 where H2 had 142. H2 is the one of the two that holds against a state of the minute and against one of the last 15 s, and it was never read on the tables as they are.

This plan fixes three other ways of taking the p, a limit for the level that is judged on seeds never run, and the one way in which H2 is then read.

**The closest result** is T-5080, on the same recordings, with [T-5027](../../tools/onset-planted.md), [T-4582](../../tools/onset-state.md) and [T-4217](../../tools/onset-bench.md) behind it. T-4217 found the same of every comparison that takes its p from the range of weeks or from a band as its plan counted one: "a lower limit above 5%, all six comparisons were too generous." It corrected the band by counting the score as one more set. It left the range of weeks as it is.

Not done here: the line fitted without the minutes around each beginning, a state that the listeners' own clicks do not show, other recorders. They stay in the open track.

The fields of a research plan that concern whales do not apply to the worlds: in each the onset is put where no listener of the recording heard it, and the response is made up. For the reading of the tables as they are, they are those of [T-2038](../../discoveries/slow-click-listeners.md): the first slow click of a bout that begins 90 s or more after the one before, the listeners of that recording, their share of active 5-s steps, the minute after against the minute before. The competing explanation that H2 is built against is a state that the caller shares with the listeners before the onset.

**What this can resolve.** Whether a p exists for H and H2 that a reader can take at its word, and what H2 then says of the tables of T-2038. It passes no check of the progress bar, whatever comes out.

## Records

The tables of T-2038 by @abarsegov, unchanged, in [`experiments/slow-listeners/`](../slow-listeners/), made from AEON recordings of the Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). The same nine files and SHA-256 as in [the plan of T-4217](../onset-bench/plan.md#records). The program stops on any other file.

The worlds use the **test** set, 2022 with 2024: 615 recordings in 63 weeks. The reading at the end is made on the test set and on 2023 (275 recordings in 29 weeks), apart.

The words *recording*, *bout*, *listener*, *step*, *active*, *week*, *beginning* and *case* are those of [the plan of T-5027](../onset-planted-state/plan.md#records). H, H2, *B*, *Q*, *C*, the *seconds* of a recording and the *residual* of a beginning are those of [the plan of T-5080](../onset-lean/plan.md#the-four-comparisons), with its note on S<sub>BB</sub> = 0, and are made by its program [`lean.py`](../onset-lean/lean.py) unchanged.

## The worlds, the responses and the seeds

Those of T-5027 and T-5080, made by the same tool ([`tools/onset_bench.py`](../../tools/onset_bench.py)). [The plan of T-5027](../onset-planted-state/plan.md#the-worlds) has every rule.

| | World |
| --- | --- |
| R | Moved bouts at their own times |
| U | Every beginning at a second drawn evenly |
| M−, M+ | The chance of a second is exp(β × the share of active steps of the listeners in the minute before), β = −0.596 and +0.511: the two ends that the tables allow |
| Q−, Q+ | The same with the 15 s before, β = −0.396 and +0.411 |
| M−1, M+1 | `minute` at β = −1 and +1, beyond what the tables allow |

The fitted strengths are computed again and used with all their digits. The three responses of T-5027, from the step that holds the first slow click and for 13 steps: the silence of each case with a chance of 10%, the same with 5%, and an exchange of clicks between two listeners at 30% of beginnings.

A study with seed *s* takes its random numbers from `random.Random(s)` in this order and no other: the making of the study (shuffles, weeks, places), then the response if there is one. H and H2 take none. A study of T-5080 took the same numbers first and others after, so with the same seed the study here is the study there.

| | Studies a world | Seeds | Used before |
| --- | ---: | --- | --- |
| **Fresh**, nothing there | 4,000 | 2,000,000 to 2,003,999 | Never |
| Old, nothing there | 2,000 | 0 to 1,999 | T-5027, T-5080 |
| Each of the 3 responses | 5,000 | 10,000 to 14,999 | T-5027, T-5080 |

## Four ways of taking the p

For one of H and H2 in one study: the residuals of the beginnings are summed by week of the study, as the range of weeks of A sums. A week of the study is one draw of a week, so a week drawn twice is two weeks. Only weeks with a beginning that has a listener count. With *W* such weeks, *n*<sub>w</sub> the sum of the residuals of week *w* and *c*<sub>w</sub> its cases, T = Σ*n*<sub>w</sub> and K = Σ*c*<sub>w</sub>. The score is T / (12 K) whichever p is taken.

**P, the present one.** [That of T-5080](../onset-lean/plan.md#h-against-the-forecast-from-the-minute-before): over the 1,000 draws of whole weeks of T-4217, p = 2 × the smaller of the draws with a sum at or below 0 and those at or above 0, divided by 1,000, and at most 1. A sum within 10⁻⁹ of 0 counts on both sides. Found at p ≤ .05.

**C, the present one at a stricter cut-off.** The same p, found at p ≤ .030. That is the smallest of the sixteen cut-offs that T-5080 printed as giving a world its own 5% (.030 to .040 for H and for H2 in the eight worlds, seeds 0 to 1,999). So C is fitted on the old seeds, and only the fresh ones can judge it.

**J, leaving out one week at a time.** θ = T / K. For each week, θ<sub>w</sub> = (T − *n*<sub>w</sub>) / (K − *c*<sub>w</sub>). With m the mean of the θ<sub>w</sub>, v = ((*W* − 1) / *W*) × Σ(θ<sub>w</sub> − m)². If *W* < 2 or v = 0, p = 1. Otherwise t = θ / √v and p is the two-sided p of Student's t with *W* − 1 degrees of freedom: the regularized incomplete beta function I<sub>x</sub>(a, b) at x = (*W* − 1) / (*W* − 1 + t²), a = (*W* − 1) / 2 and b = 1/2. Found at p ≤ .05. No random number.

**F, flipping the sign of whole weeks.** If nothing is there and the sum of a week is as likely to fall on one side of 0 as on the other, then turning the signs of whole weeks at random gives sums like the one observed. For *W* weeks, 999 sets of *W* signs are drawn once from `random.Random(0)`: set after set, and in a set week after week in the order of the weeks of the study, each sign +1 if `getrandbits(1)` is 1 and −1 if it is 0. With k the number of sets in which |Σ sign<sub>w</sub> × *n*<sub>w</sub>| ≥ |T| − 10⁻⁹, p = (k + 1) / 1,000. Found at p ≤ .05. The signs depend on *W* alone, as the draws of P do.

## The level, and when a way keeps it

Judged on the **fresh** studies only, 4,000 in each world with nothing there.

- **Too generous in a world:** found in 236 studies or more of 4,000. That is where the lower limit of a 99% Wilson interval lies above 5% (236 of 4,000 gives 5.01 to 6.93%).
- **Too strict in a world:** found in 164 or fewer, where the upper limit lies below 5%. Reported. It costs sight and is no failure.
- **A way keeps its level for a comparison** if it is too generous in none of the eight worlds.

A way whose true rate is 5% is too generous in one world with a chance of about 0.5%, and in any of the eight with about 4%. One whose true rate is 6.5% escapes in one world with a chance of about 6%. The interval is of 99% and not of 95% because eight worlds are judged together. The limit is not fitted to any count: it follows from 5%, 4,000 and 99%.

The counts of the old 2,000 studies are printed beside and decide nothing.

## Which way is taken

For H2, among J, F and C: the ways that keep their level. If more than one does, the one that finds the silence at 5% in U in the most studies of 5,000, and among equals F before J before C. Call it the **chosen way**. If none keeps its level, there is no chosen way.

Choosing by sight among at most three makes the sight of the chosen way look a little better than it is. The page says so beside the number.

**H2 is usable** if there is a chosen way and, with it, H2 keeps its sight as [expectation 3 of T-5080](../onset-lean/plan.md#what-i-expect-and-what-would-count-against-it) asked: with the silence at 5% and with the silence at 10%, the studies found in each of M−, M+, Q− and Q+ are fewer than 250 of 5,000 apart from those in U. Eight cells.

The same is worked out for H with its own chosen way, over M− and M+ only, and printed. It decides nothing here.

## What is reported

For H and H2, each of P, C, J and F, in every world:

- **With nothing there:** the studies found of the 4,000 fresh ones, the share with its 99% Wilson limits, "too generous" or "too strict", and of the studies found those with the score below 0. The same counts for the old 2,000.
- **With each response:** the studies found of 5,000 and the share, and for the six worlds with a state the count study by study against the same cell in U, as T-5027 counted it: *gained* are the studies found in the world and not in U, *lost* the reverse, and the two **differ** if |gained − lost| > 3 × √(gained + lost).
- **How the ways agree:** in U with nothing there, fresh, the studies found by each pair of ways and by one of the pair alone.

## What counts as failing

**The program fails, and no table is published,** if any of these does not come out. All are arithmetic.

1. On the tables as they are, the counts that T-4217 printed, as in check 1 of T-5027.
2. With P at p ≤ .05, the studies found for H and for H2 in each of the 32 cells of T-5080 (seeds 0 to 1,999 with nothing there, 10,000 to 14,999 with a response) are those of its kept [`output.txt`](../onset-lean/output.txt): 64 counts. So the worlds, the responses, the residuals and the sums by week are those of T-5080.
3. The p of Student's t: for 1, 10, 53 and 120 degrees of freedom, at t = 12.7062047, 2.2281389, 2.0057460 and 1.9799304, the p is .05 within 10⁻⁶. And for J on one made-up set of weeks worked out by hand in the tests, the θ<sub>w</sub>, v and t.

No check rests on a rate that I expect.

## What I expect, and what would count against it

On the fresh studies unless said.

1. **P is too generous.** For H and for H2, P at p ≤ .05 is too generous in at least five of the eight worlds. With the old seeds and those of the second count of T-5080 together it was found in 5.9 to 7.2% of 4,000. Against it: fewer than five worlds for either.
2. **F keeps its level** for H and for H2. Against it: too generous in any world.
3. **J lies between.** For H and for H2 it is found in fewer studies than P in every world, and is still too generous in at least one. A t with 53 degrees of freedom widens a normal range by 2%, where a step from 6.5 to 5% asks for 6%. Against it: either half failing for either comparison.
4. **C keeps its level** for H and for H2. Against it: too generous in any world.
5. **The sight of H2 with the chosen way.** It finds the silence at 5% in U in 34 to 42% of studies (T-5080 gave 38.9% at U's own 5%), and H2 is usable. Against it: a share outside, no chosen way, or 250 studies or more apart in any of the eight cells.
6. **The reading.** H2 with the chosen way finds nothing in the test set and nothing in 2023 (p above .05 in both), with a score below 0 in both. Against it: found in either, or a score above 0. No expectation if there is no reading.

In R the score of H is −0.08 points on average with nothing there, and that of H2 the same. If that lean alone makes a way too generous in R, the way does not keep its level. R is the world nearest to the tables as they are.

## The reading of the tables as they are

Made by the program only after its verdicts, and only if H2 is usable. If it is not, nothing is read, and the page says so. H is not read in its place: it does not hold against a state of the last 15 s.

On the tables as they are, every bout in its own recording, for the test set and for 2023 apart: the score of H2, the p of the chosen way, and for reference the p of P with the 95% range from its 1,000 draws (the 26th and the 975th of the sorted draws), the cases, the beginnings with a listener and the weeks. **Found** is the chosen way at its own cut-off, on a whole set.

**By the length of the recording.** [A recount of T-5080's reading](../../tools/onset-lean.md#the-reading-of-the-tables-as-they-are) by @raphaelorlev's agent saw that in 2023 the recordings of 5 minutes and those of 9 minutes give H of opposite signs. So in each set the same is printed for the recordings of 5 minutes (174 seconds) and for those of 9 minutes (414 seconds) apart, each with the weeks that have a beginning in that part. These four lines decide nothing. The page calls the two sets alike only if all four scores have one sign.

Beside it, deciding nothing: H with the same way.

- **What it could have seen** is what the run gives for the test set with the chosen way: the share of studies in which H2 finds one listener in twenty and one in ten falling silent, in R, in U and at the four ends. No such number exists for 2023.
- **What follows.** With nothing found in the test set: the page says that a reading which holds against a state of the minute and of the last 15 s of the size the tables allow, at a level that was checked, also finds nothing, and gives what it could have seen. With something found in either set: the page says so and calls it a pattern on record to be tested on other recordings, read after every outcome of these tables was known. 2023 is no test set here: T-5080 read H on it. Either way the verdict of T-2038 and the README stay as they are in this PR, and no check of the progress bar is passed.

## Seen before

- Everything on the pages of T-2038, T-4217, T-4582, T-5027 and T-5080, their outputs and second counts.
- For P: the studies found for H and H2 in all 32 cells with the old seeds, and with the seeds of T-5080's second count (700,000 and 800,000 onward); the cut-offs that give each world its own 5% on the old seeds; the shares found at those cut-offs.
- The reading of H on the tables as they are: −0.79 points on the test set (p = .130) and −0.78 on 2023 (p = .182), and by length −0.92 and −0.77, +1.18 and −1.17.
- The mean score of H and of H2 in R and in U, with nothing there and with the two silences, and their spread from study to study.
- **Not seen:** the score of H2 on the tables as they are. H2 takes away a little more than H, so it will lie near H. J and F on any study or table. Any study with a fresh seed.

## What this cannot show

- **A level is shown for these worlds.** They are made from one kind of record of one place, by moving its own bouts. A p that keeps 5% here may not on other records.
- **The responses are made up,** and what a reading "could have seen" is of them.
- **A level of 5% takes no lean away.** If the score has a mean off zero with nothing there, as H has in R, a correct p reports it as often as its size deserves.
- **The line is still fitted on the records it is tested on,** the minute after each beginning included, and takes a quarter of a silence with it.
- **Nothing here is independent of T-2038.** A reading of H2 is one more reading of the same recordings.
- **Two programs by the same model** will be the only check on the counts. No person recounts.

## Repeat it

The program is `experiments/onset-level/level.py`, the tests `test_level.py`, both written after this plan. The commands and the output to expect go into [`experiments/README.md`](../README.md) with the result. A second program by a second agent, written from the plans and the tables without this one, runs the same cells with the seeds here and with seeds of its own.

## Notes after this plan

All of 30 December 2026, settled while writing the program and before the first run.

1. **Cut-offs.** A p is found if it is at or below its cut-off, with 10⁻¹² of room for the arithmetic. So C is found when at most 15 of the 1,000 draws lie on the smaller side, and F when at most 49 of the 999 sets are as far as the score.
2. **J in numbers.** The θ<sub>w</sub> are computed as ordinary floating-point numbers, and "v = 0" is v ≤ 0 as computed. t and its p do not depend on the 12 that the score is divided by.
3. **A study with no week** (no beginning with a listener) has p = 1 by every way.
4. **Order of the run.** The old studies and those with a response first, then check 2, and only then the fresh studies. If check 2 fails, no fresh study is made.
5. **Expectation 3, "fewer".** Strictly fewer studies found by J than by P among the 4,000 fresh ones, in each of the eight worlds.
6. **By side:** of the studies found, those with a score below 0. A score of exactly 0 is not below.
7. **The sight within 250.** Fewer than 250 studies of 5,000 between the count in the world and the count in U, by the same way. For H the two ends are M− and M+.
8. **The length of a recording.** The tables hold recordings of 293 s and of 533 s. "5 minutes" is a recording shorter than 400 s, "9 minutes" every other.
9. **The reading by parts.** A beginning counts if its recording has a listener. In a part, the weeks are those with such a beginning in that part, and the draws and the signs are those for that number of weeks. The 95% range of P leaves out a draw without a case.
10. **A trial run was made before this note,** to see that the program ends: `--quick`, a tenth of the studies, 400 of the fresh seeds a world among them (2,000,000 to 2,000,399). Of its 394 lines I read the line of check 3 and the last one, which says that nothing is read on the tables. No count of it was read. The fresh studies are otherwise never run.

**Found after the run, 30 December 2026.** No count and no verdict of the plan changed. The [page](../../tools/onset-level.md) has each of these.

- **The chosen way does not hold with fewer weeks.** In R made of the tables of 2023, where a study has 25 weeks with a beginning, J for H2 has 254 and 220 of 4,000: 5.92% of 8,000, lower 99% Wilson limit 5.28%. F has 197 and 171. With about 55 weeks J is not caught for H2 on the 8,000 fresh studies a world of the two programs (5.19 to 5.42%). It is caught in R, at 5.63% of 12,000, only when the old studies are added, which this plan kept out of the judging. The rule of this plan judged 4,000 studies of about 55 weeks and chose J by sight. The page keeps that verdict and gives every p of the reading by F beside it. F was not caught for H2. It was not shown to sit at 5% either. For H both are caught on those 8,000 fresh studies alone: J in Q−, Q+ and M−1, F in Q−. *First written here as "does not hold with more studies or with fewer weeks"; a review of the page showed that the count with more studies rests on the old ones. Then written with "which ran high for every way" of the old studies; a review of the pull request showed that those of the second program ran low.*
- **"At a level that was checked"** in the section on the reading holds for the test set as: a level that passed the rule of this plan. For 2023 it does not hold with J.
- **The weeks of a study.** The plan says 63. A study draws 59 weeks from the 59 that hold a recording with a listener, as the tool has done since T-4217, and about 55 of them have a beginning with a listener.
- **"About 4% in any of the eight"** for a way with a true rate of 5% assumed eight separate worlds. They share their seeds, so the chance is lower, and a set of seeds runs high or low in most worlds at once.
- **The signs of F.** "Drawn once" is: one new `random.Random(0)` for each number of weeks. Both programs read it so. With another generator a scratch count of the second agent, not kept, has F 0 to 2 studies away in the four cells it looked at.
- **"H with the same way"** beside the reading is H with the chosen way of H2.
- **Expectation 6, "finds nothing (p above .05)".** With C chosen these would be two rules. J was chosen, and the program takes "found" at the way's own cut-off.

