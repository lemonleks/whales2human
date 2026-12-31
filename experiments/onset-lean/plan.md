# Plan: does a score read against what the level before predicts keep its rate and its sight when the caller shares a state with the listeners?

Written on 30 December 2026, before any of the four comparisons defined here was run on any record. Owner @lari4, the work by Claude Code (Fable 5.2).

**A check of methods, with one reading of the tables at its end that is made only if the check comes out. Exploratory.** Every recording here was used before, and I have read the outcomes listed under [Seen before](#seen-before).

## Why

[T-5027](../../tools/onset-planted.md) put a made-up response into the hunting records of [T-2038](../../discoveries/slow-click-listeners.md) while the onsets of slow clicks were placed after busy or quiet stretches of the listeners. A difference of after minus before then loses a response or reports one that is not there: one listener in twenty falling silent is found in 46.3% of studies with the onsets placed evenly, in 15.5% at the quiet end that the tables allow and in 77.9% at the busy end. Random moments and moved bouts do not protect it. The reason is the ordinary course of a listener: after a quiet minute it is on average busier next, with no onset at all.

Two things were left open there, and they are the open-track row of T-5027:

- "A score of after minus before read against the lean that the level before the onset predicts, instead of against zero: whether it gets the sight of A back at the quiet end."
- "A band of moments matched on the last 15 s as well as on the minute", and from [its second count](../onset-planted-state/second-count.md#what-is-weak-or-wrong-in-the-design): G "compares a beginning mostly with itself", so that about half of a silence goes into its own band, and "a G that left out the moments near the onset would be another comparison."

This plan defines those four comparisons and measures them in the worlds of T-5027.

**The closest result** is T-5027 with [T-4582](../../tools/onset-state.md) and [T-4217](../../tools/onset-bench.md), on the same recordings: every table of T-2038, the set of 2022 with 2024. What would separate a response from a shared state is a comparison that keeps its rate of false alarms when the onset depends on what the listeners were doing, and finds a response that was put in as often as it does without a state. T-5027 found none that does both by its rule. D came nearest and reads a quarter of the cases.

Other work near this, none of which gives these numbers:

- [T-3946](../../theories/current/quiet-baseline.md) by @raphaelorlev fits a forecast of a listener's clicks in the next 20 s from its recent counts, at control times away from bouts. Open [#5067](https://github.com/DenisSergeevitch/whales2human/pull/5067) by @ivan-magda finds that lowering that forecast helps almost as much at an earlier false start as at the slow-click start. Both score single forecasts of click counts. Neither asks how often a comparison says "found" when nothing is there, or with a state.
- A count by @abarsegov on [#5027](https://github.com/DenisSergeevitch/whales2human/pull/5027#issuecomment-8201818317): at the quiet end the rule of T-2038 with nobody silent flags 601 rises and 11 drops of 5,000, and with one in twenty silent 20 and 415. So reading one side only gives the sight no more than 8.3% there. A one-sided reading is not tried here.

The fields of a research plan that concern whales (acoustic distinction, caller, recipient, behaviour, horizon) do not apply to the worlds: in each the onset is put where no listener of the recording heard it, and the response is made up. For the one reading of the tables as they are, they are those of T-2038: the first slow click of a bout that begins 90 s or more after the one before, the listeners of that recording, their share of active 5-s steps, the minute after against the minute before.

**What this can resolve.** Whether a forecast from the listeners' own level before the onset takes away what a state of the size the tables allow does to a difference. It passes no check of the progress bar, whatever comes out.

## Records

The tables of T-2038 by @abarsegov, unchanged, in [`experiments/slow-listeners/`](../slow-listeners/), made from AEON recordings of the Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). The same nine files and SHA-256 as in [the plan of T-4217](../onset-bench/plan.md#records). The program stops on any other file.

The worlds use the **test** set, 2022 with 2024, as T-5027 did. The reading at the end is made on the test set and on 2023, apart.

The words *recording*, *bout*, *listener*, *step*, *active*, *week*, *beginning* and *case* are those of [the plan of T-5027](../onset-planted-state/plan.md#records).

## The worlds, the responses and the seeds

Those of T-5027, made by the same program ([`tools/onset_bench.py`](../../tools/onset_bench.py)) with the same seeds, so every study here is a study there. [Its plan](../onset-planted-state/plan.md#the-worlds) has every rule.

| | World |
| --- | --- |
| R | Moved bouts at their own times |
| U | Every beginning at a second drawn evenly. The reference of the six below |
| M−, M+ | The chance of a second is exp(β × the share of active steps of the listeners in the minute before), β = −0.596 and +0.511: the two ends that the tables allow |
| Q−, Q+ | The same with the 15 s before, β = −0.396 and +0.411 |
| M−1, M+1 | `minute` at β = −1 and +1, beyond what the tables allow |

The fitted strengths are computed again and used with all their digits. Three responses, from the step that holds the first slow click and for 13 steps: the silence of each case with a chance of 10%, the same with 5%, and an exchange of clicks between two listeners at 30% of beginnings. The place of an onset is read before the response is put in, and every comparison reads the records with the response in them.

| | Studies | Seeds |
| --- | ---: | --- |
| Nothing there, each of the 8 worlds | 2,000 | 0 to 1,999 |
| Each of the 3 responses in each of the 8 worlds | 5,000 | 10,000 to 14,999 |

## The four comparisons

All four read the score of A in another way. For a recording of a study with *n* listeners and a step *j*, with the records as they are when the comparison reads them:

- *B*(*j*) is the number of active steps among *j* − 12 to *j* − 1, summed over the listeners: the minute before.
- *Q*(*j*) is the same among *j* − 3 to *j* − 1: the 15 s before.
- *C*(*j*) is the number of active steps among *j* to *j* + 11, summed over the listeners, minus *B*(*j*): the change that A reads.

The **seconds** of a recording are the whole seconds *u* = 60, 61, … up to length − 60, each with the step `round(u / 5)`. *N* is their number, 174 or 414. A sum "over the seconds" takes each second once, so a step counts as often as it has seconds. The onset step of a beginning is *i* = `round(begin / 5)`, as A takes it.

### H: against the forecast from the minute before

In each recording, the line through *C* against *B* over its seconds, by least squares. With the sums Σ*B*, Σ*C*, Σ*B*², Σ*BC* over the seconds, all whole numbers:

- S<sub>BB</sub> = *N* Σ*B*² − (Σ*B*)², S<sub>BC</sub> = *N* Σ*BC* − Σ*B* Σ*C*.
- The forecast at step *j* is Σ*C* / *N* + (S<sub>BC</sub> / S<sub>BB</sub>) × (*B*(*j*) − Σ*B* / *N*). If S<sub>BB</sub> = 0 it is Σ*C* / *N*.

The **residual** of a beginning is *C*(*i*) minus the forecast at *i*. The score is the sum of the residuals over all beginnings, divided by 12 × the cases. p is the range of weeks of A: the residuals are summed by week of the study, and over the 1,000 draws of whole weeks of T-4217, p = 2 × the smaller of the draws with a sum at or below 0 and those at or above 0, divided by 1,000, and at most 1. A sum within 10⁻⁹ of 0 counts on both sides.

The line is fitted on all seconds of the recording, those at and beside its beginnings among them, and on the records with the response in them, as a study of real records would have to.

**Why it could work.** In a world here an onset is one of the seconds of its recording, drawn with a chance that depends on *B*. Over the seconds of a recording the residuals sum to 0, and so do the residuals times *B*. So if the chance is even, the expected residual is 0 exactly, and if it leans on *B* a little, it is 0 to the first order of the lean. Nothing says how much is left at β = ±0.5 or ±1. That is measured.

### H2: against the forecast from the minute and the 15 s before

The same with the plane through *C* against *B* and *Q*. With S<sub>QQ</sub>, S<sub>BQ</sub> and S<sub>QC</sub> formed like the two above, and D = S<sub>BB</sub> S<sub>QQ</sub> − S<sub>BQ</sub>²:

- If D > 0: b = (S<sub>BC</sub> S<sub>QQ</sub> − S<sub>QC</sub> S<sub>BQ</sub>) / D and q = (S<sub>QC</sub> S<sub>BB</sub> − S<sub>BC</sub> S<sub>BQ</sub>) / D, and the forecast at *j* is Σ*C* / *N* + b (*B*(*j*) − Σ*B* / *N*) + q (*Q*(*j*) − Σ*Q* / *N*).
- If D = 0: the forecast of H.

Score and p as for H.

### G2: equally busy moments away from every beginning

G of T-4582 compares the score of A with 200 sets in which every beginning stands at a second of its recording with the same *B*. In G2 a second may be drawn only if its step is 25 steps or more from the onset step of every beginning of that recording in the study. Then neither of its two minutes holds a step of the 13 that a response here covers.

A beginning with no such second is **left out** of G2, from the score and from every set. The score is the sum of *C*(*i*) over the beginnings that are left, and each set is the sum of *C* at the drawn steps. p counts the score as one more set: 2 × (the sets at least as far on the nearer side + 1) / 201, at most 1, with a set equal to the score on both sides. A study in which no beginning is left has p = 1. The share of cases left is reported.

On the tables of 2023 as they are, 299 of 559 cases at 119 of 210 beginnings are left, 7 of the 40 beginnings in the short recordings among them. This count was made for this plan and read no score.

### G3: moments equally busy in the minute and in the 15 s before

As G, with the seconds that have the same *B* and the same *Q* as the onset step. The second of the beginning is among them, so none is left out. p as for G2. On the tables of 2023 the median beginning has 15 seconds to draw from, and 60 of 210 have 5 or fewer.

### Order of random numbers in a study

Everything of [T-5027](../onset-planted-state/plan.md#the-comparisons) first and unchanged: the shuffles, the weeks, the places, the response, 200 sets of random moments, 200 moves, 200 sets of G. Then 200 sets of G2, then 200 sets of G3. In a set, the recordings in the order of the study (drawn week, then name), the beginnings of a recording in the order of `begin`, and for each beginning that has a second to draw from one `randrange` over those seconds in the order of the second. H and H2 take no random number.

## What is reported

For every world, response and each of H, H2, G2 and G3, with A, B, D and G of T-5027 beside them from the same studies:

- **Found as a page would call it:** the studies with p ≤ .05, the share with its 95% Wilson limits, and for H and H2 the mean score.
- **With nothing there:** the studies with p ≤ .05 of 2,000.
- **Against the beginnings placed evenly,** for the six worlds with a state: the same cell in U, study by study. *Gained* are the studies found in the world and not in U, *lost* the reverse, and the two **differ** if |gained − lost| > 3 × √(gained + lost). Nothing gained and nothing lost is no difference.
- **Found at the world's own 5%,** for H and H2 only: the share at the largest p among the 2,000 studies of the world with nothing there at which at most 5% of them are found. Their p moves in steps of .002, so this cut-off is finer than that of a band. T-5027 found that for a band it does not repeat, and it is not printed for G2 and G3.
- **By side,** for H and H2: of the studies found, those with the score below 0.

The reading of record throughout is p ≤ .05.

## What counts as failing

Decided now.

**The program fails, and no table is published,** if any of these does not come out. All are arithmetic.

1. On the tables as they are, the counts that T-4217 printed, as in check 1 of T-5027.
2. In every one of the 32 cells, the studies at p ≤ .05 for each of the twelve lines of T-5027 (A, B, C, D, E, E2, F three times, G and the two rules) are those of its kept [`output.txt`](../onset-planted-state/output.txt). So the worlds, the responses and the first random numbers are those of T-5027.
3. In every recording of the tables as they are, of all three years: the residuals of H over its seconds sum to 0 and so do the residuals times *B*, and for H2 also the residuals times *Q*, each within 10⁻⁶. This reads no beginning.

No check rests on a rate that I expect.

## What I expect, and what would count against it

"Found" is p ≤ .05. "Differs" is the count study by study against the same cell in U.

1. **The level.** With nothing there, each of the four is found in 80 to 140 of 2,000 studies in R and in U (4 to 7%). A and E, which take their p the same way, have 140 and 125 in R and 171 and 124 in U. Against it: a count outside for any of the four in R or U.
2. **H keeps its rate under a state of the minute.** With nothing there, H in M− and in M+ does not differ from U and has at most 140. A has 281 and 495 there. H2 the same in M−, M+, Q− and Q+. G2 the same in M− and M+, and G3 in all four, both as G does by its matching. No expectation for H in Q− and Q+, where the state is of the 15 s and H reads the minute, nor for G2 there. Against it: any of these differing from U, or above 140.
3. **H keeps its sight at both ends of the minute.** With the silence at 5% and with the silence at 10%, the studies in which H finds it in M− and in M+ are each within 5 points of those in U (fewer than 250 of 5,000 apart). A moves by −31 and +32 points with the silence at 5%. H2 the same in all four ends. Against it: 250 studies or more apart in any of the 4 cells of H or the 8 of H2.
4. **H sees a silence at least as well as the comparisons that kept their rate.** In U, H finds the silence at 5% in more studies than G does (30.8%) and than D does (26.0%), and both differ, counted study by study between the two comparisons in the same studies. H2 the same. Against it: either not differing, or fewer.
5. **None of the four sees an exchange.** In every world each finds the exchange in at most 8% of studies, as no mean of the listeners together can see it. Against it: more than 400 of 5,000 anywhere.
6. **Beyond what the tables allow** (M−1 and M+1): G2 and G3 keep their rate as in 2. No expectation for H and H2, whose reason holds to the first order only.

No expectation for the sight of G2 and of G3. G2 keeps the whole of a silence out of its band and reads about half the cases. G3 draws from fewer and nearer seconds than G. Which wins is what the run is for.

**Usable.** A comparison is called usable here if it comes out in 1, 2 and 3 as far as they name it. If 2 or 3 fails for H2 in `quarter` only and holds for H in `minute`, H is usable against a state of the minute and the page says that it was not shown against one of the 15 s.

## The reading of the tables as they are

Made by the program only after its verdicts, and only if H2 is usable. If H2 is not and H is, H is read in its place. If neither is, nothing is read, and the page says so.

On the tables as they are, every bout in its own recording, for the test set and for 2023 apart: the score, its 95% range from the 1,000 draws of weeks (the 26th and the 975th of the sorted draws, as T-4582 took a range), p, the cases, the beginnings and the weeks. The score of A is −0.010 on the test set, and T-2038 found nothing.

- **What it could have seen** is what the run gives for the test set: the share of studies in which the comparison finds one listener in twenty and one in ten falling silent, in U and at the four ends. No such number exists for 2023, which has 559 cases where the test set has 1,047.
- **What follows.** With p above .05 on the test set: the page says that a reading which a state of the size the tables allow does not move also finds nothing, and gives what it could have seen. T-5027 put a note on the page of T-2038 that its check of power holds without a state; this would be the answer with one. With p ≤ .05: the page says so and calls it a pattern on record to be tested on other recordings, read after every outcome of these tables was known. Either way the verdict of T-2038 and the README stay as they are in this PR, and no check of the progress bar is passed.

## Seen before

- Everything of T-4217, T-4582 and T-5027, my own pages: their outputs and programs, and with them what A, B, C, D, E, F and G give in every cell here.
- All outputs of T-2748, my own page, and the published scores of T-2038 and T-3274.
- For this plan: on the tables of 2023 as they are, how many seconds G2 and G3 can draw from. No score was read.
- Not seen, because never run: H, H2, G2 or G3 on any record, real or made.

## What this cannot show

- **A state that the forecast does not read.** H and H2 read the listeners' own active steps in the minute and the 15 s before. A state that shows elsewhere, or that begins with the onset, is not taken away.
- **A lean that is no line.** The forecast is a line, or a plane, in each recording.
- **Other responses.** A whole 65 s of silence or of exchanged clicks from the onset. A response that depends on the state, a shorter or a later one, and a rise were not put in.
- **Other records.** One place, one detector, 5-s steps, recordings of 5 and 9 minutes.
- **Whether a whale responds.** The reading at the end is one more reading of records that were read many times.

## Repeat it

```sh
python3 -I experiments/onset-lean/lean.py            # every cell, then the verdicts, then the reading if it is allowed
python3 -I experiments/onset-lean/test_lean.py       # offline tests on made-up records
```

Standard library only. The output goes to `experiments/onset-lean/output.txt`, the result page to `tools/onset-lean.md`. A second program is written from this plan, the earlier plans and the tables alone, by a second agent, before it sees the first program or any output.

## Notes after this plan

Rules settled while coding are added here with a date, before the first run.

**30 December 2026, with the program and its tests written and before the first run.**

1. **Nothing was scored yet.** The thirteen tests use made-up records and no table of the repository. To see that the program ends it was run once with 40 studies without a response a cell and 10 with one (`--studies 40`). The output went to a file that I did not open: I read the exit code, the number of lines, the number of verdict lines (6) and the line of check 3.
2. **Check 3 comes out:** in the 794 recordings with a listener of the three years the largest sum off zero is 9.7 × 10⁻¹¹. It reads every second of every recording and no beginning.
3. **Units.** B, Q and C are sums over the listeners of a recording, and a residual is one number for a beginning. The cases enter only in the divisor of the score, 12 × the cases, as for A.
4. **The score of H and H2 is printed in points** of active steps: 100 × the score.
5. **"Differs" between two comparisons** in expectation 4 is the count study by study with the two comparisons in the place of the two worlds: found by H and not by G, the reverse, and the same rule of three.
6. **Expectation 3 in whole numbers:** fewer than 250 of 5,000 studies apart.
7. **Expectation 6 and the no-expectation lines** are printed with the same count as expectation 2.
8. **By side** is printed for A, H and H2: of the studies found, those with the score below 0.
9. **G2 in a set:** the beginnings that are left are the same in the score and in all 200 sets, since which seconds may be drawn does not depend on the set. The share of cases left is the cases of those beginnings over all cases of the study.
10. **The reading at the end** is made by the full run only. It prints the score in points with the 26th and the 975th of the 1,000 draws, each draw being its sum of residuals over 12 × its own cases, and the score and p of A beside it. Beside it the program prints what the comparison found of the two silences in U and at the four ends.
11. **`--quick` and `--studies`** leave out check 2 and the reading, and do not hold the level of expectation 1 against a count of fewer studies.

**Found after the run, 30 December 2026.** No count and no verdict changed. The [page](../../tools/onset-lean.md) has each of these.

- **"Every beginning of that recording in the study" in G2.** A recording in a week that is drawn twice stands in the study twice, each copy with its own bouts. Both programs read the rule for each copy apart. Read over all copies of a recording, G2 keeps 43.4% of the cases in U in place of 58.5%, and is found with nothing there in 1,231 studies of 2,000 in place of 1,197 (the second program, `--g2-by-name`).
- **H2 where the minute before never changes.** If S<sub>BB</sub> = 0 then D = 0, and the plan sends H2 to the forecast of H, which is then no line at all, though a line on *Q* may exist. Two of the 794 recordings have S<sub>BB</sub> = 0 on the tables as they are, and in neither does *Q* change. Records with a response in them were not counted for this.
- **"Usable" turned on the seeds.** With the seeds of the plan H passes the level of expectation 1 with 137 and 134 against a limit of 140. With the seeds of the second program it has 146 in R and fails. The plan lets its own seeds decide, and the reading was made. The limit is not moved.
- **The word "forecast".** The line is fitted on the whole recording, the minute after each onset included. It forecasts nothing in the sense of a number fixed before the outcome.
- **Units of a sum within 10⁻⁹ of 0:** the sum of the residuals of a draw, before it is divided.
- **Two of the thirteen tests of note 1 never called the program.** The test of the 25 steps of G2 and the test that G3 has the second of the beginning read only a helper of the test file, and no test read the score of G2 or G3: G2 scored over the beginnings it leaves out would have passed. A review of the pull request found it. Both now set the score and the 200 sets of `lean.py` beside a count by hand, on a made-up recording that tells 25 steps from 24 and 26. The recording of these tests also shared its name with one of another test, and `onset_bench.py` keeps the beginnings of a name, so in a run of all tests it had the other's beginnings. It has its own name now. `lean.py` as it was run passes.
- **The reading by length of recording** (`extra.py length`) was added with the same review. The page had the four numbers and no command for them.
- **`lean.py` was changed after its run, in what it says and not in what it counts.** A run with fewer studies said "came out" of a level that note 11 leaves unjudged, and called a comparison usable or not on it: it now says "not judged". Check 2 was read after all 32 cells and did not name the cell that failed: it is now read at each cell before its table is printed, and the program stops there with the world, the response and both counts. The rule for the seconds of G2 stood in `lean.py` once and in `extra.py` twice: it is one function now. Two tests were added, so there are fifteen. The full run was made again with the changed program and gives `output.txt` to the byte, and `extra.py` gives `extra.txt`. The program of the first run is in `a3e3e99446`.

