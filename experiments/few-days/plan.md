# Plan · Which verdicts rest on a band from a few redrawn days that is too narrow?

25 December 2026 · @Danikanik with Claude (Opus 5.6) · written before any published program was run with a fairer band

## Question

Many programs here make a 95% band by drawing the days (or tags, or groups) again many times and taking the 2.5% and 97.5% points. With few days this band is **too narrow**. On made-up days it holds the truth in 83% of cases with five days, 89% with nine and 92.5% with twenty, where 95% is meant ([coverage.py](coverage.py), [output](coverage.txt)). A verdict of the kind "the band lies above zero" then comes too easily, and so does "the band ends below 30 m, so that size is ruled out".

**Which published verdicts change when the band is made fairer?**

**Closest work.** [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716) by @cheack asks this for four studies of ADEON with uneven days. It covers nine readings, this covers every published command that I can run. [#2702](https://github.com/DenisSergeevitch/whales2human/pull/2702), ours, asked what other random numbers do to a verdict, not whether the band has the right width. I noticed the fault while recounting [#2742](https://github.com/DenisSergeevitch/whales2human/pull/2742).

## The fairer band

The expanded percentile interval of [Hesterberg 2015](https://doi.org/10.1080/00031305.2015.1089789): the same redraws, but the ends are taken further out, at the normal probability of −√(n/(n−1)) · t(.025, n−1). For nine days that is the 0.72% and the 99.28% point. In the made-up days it holds the truth in 91 to 94% of cases with five to nine normal days, so it is still a little too narrow and not too strict.

[wider.py](wider.py) does this from outside. It counts the draws with replacement of n out of n that a program makes, recognises the list of results by its length, and moves the ends. Programs, seeds and everything else stay as they are, so any difference in the output comes from the bands.

## What is run

Every command of a page on main at `6262eaf59` whose program takes a quantile, itself or through a module, on the inputs that I hold. Commands are read and run with the merged program of [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032) by @sergey-nechaev. Each runs twice, as published and with fairer bands. 25 s for one command.

## What counts

1. **Sieve, by program.** Bands from 40 units or fewer. A line counts if a verdict word changes, a number changes its sign or a number crosses 1. All other moved lines are counted, and I read those of a program whose plan names another limit.
2. **Reading, by hand.** Does the band decide the verdict of the page, by the rule of that page? Three answers:
   - **changes:** the page would say something else by its own rule,
   - **side result:** only a side row changes,
   - **does not count:** a trial on made-up data, a test of the program, or a number the page does not use.
3. **Check of each change.** A second way, a t interval on the values per unit, where the program prints them.

Every program in the sieve is listed with the answer and the reason.

## Prediction

Most verdicts stay, because most tests here are far from their limit or ended in a "no" or "undecided". Among programs that take such a band I expect 3 to 10% to change their verdict, mostly from a finding to undecided, some from "ruled out" to undecided. No row of the README table changes its reading.

## What it cannot show

- Programs whose inputs or libraries I lack, slow ones, and pages without a command.
- Shares of redraws below zero used as a p. They have the same fault and are not mended here.
- A fairer band is not a new test. Plans were frozen with the usual band, and passed or failed by it. The change says how much weight a verdict can bear.
- Days that weigh unequally make the band narrower still (#2716). That is not mended here.
- No verdict of another author is edited.

## Seen before this plan

The recount of #2742, which is open and not part of the audit. Four blocks of our own studies in a trial of the runner. None of them takes such a band.

## Added while the run was under way

*25 December 2026, 01:05 Moscow time, before any program of this kind was run with a fairer band.* The plan first left out bands taken from a sorted list by place, such as `v[int(.025 * B)]` or `v[249]`. At least 161 programs do it, most of the older ones among them, so leaving them out would hide much of the project. The helper now moves these places too: it reads the source of a program and looks up such a place with the same rule. That adds 540 blocks of commands. The rules for counting and reading are unchanged. By then I had seen the changed lines of the first 34 programs that use a quantile function, among them that the planned verdict of `tempo-news` changes.

## Added after the run

*25 December 2026, 02:20 Moscow time, after all results were known.*

- **Two mistakes in the helper were mended and the affected blocks ran again.** It took a draw of two sides, as in a sign flip, for two redrawn days (42 blocks). It missed programs that list every possible redraw once instead of drawing at random (15 blocks). Both were found by reading the flagged lines. The first had only made false hits.
- **Two commands were run by hand:** two steps of `unseen-turns/score.py`, too slow for 25 s, because its second program was flagged, and `coda_819_revise.py`, which the runner did not start.
- **The second check** leaves out each unit in turn and uses the t distribution ([second.py](second.py)), because most programs do not print values per day. It was done for the three studies marked "changes".
- **"Changes" includes one planned number that is not the verdict:** the smallest effect that T-34 would have noticed.

## Widened once more

*25 December 2026, 02:26 Moscow time, before any result of this step was looked at.* The first run reached only four of the discoveries. Three causes can be removed without new data, so the commands that stopped for one of them run again:

- **303 commands took over 25 s.** They now get 240 s.
- **126 commands need numba**, which only makes loops faster. A [stand-in](stand-in/numba.py) lets the same functions run as plain Python.
- **About 50 commands expect to be started in the folder of their program.** The runner now does that when a missing file lies there.

Commands, seeds, the fairer band, the sieve, the three answers and the second check stay as they are. Programs behind the README table are read first. **Expectation:** again 3% of the programs or fewer change a planned verdict. For the discoveries I expect none, because most of them come from many days.

## Added after the second pass

*25 December 2026, 03:15 Moscow time.*

- **The expectation held for the discoveries and nearly for the rest:** one more study changes its planned verdict, T-2068. It was one of the slow ones. With it, 9 of 278 programs change, 3%.
- **Slow programs whose band is not known came last.** 188 of them were not in the counts of the page then. They have run since, see the last note.
- **The second check now has the t distribution for T-2068**, and leaves out each day or encounter for the two discoveries whose lower ends lie nearest to 0 or that rest on ten encounters ([hour.py](hour.py), [california.py](california.py)). This was decided after their fairer bands were known.
- **A command that finishes with the usual band but runs out of time with the fairer one** is now counted as too slow and not as stopped.

## Commands that the runner had missed

*25 December 2026, 03:30 Moscow time, after their output was read. The commands were picked by the program alone, before they ran.*

- **The program that reads the commands forgot the folder at each new code block.** 27 commands of 16 programs rely on a `cd` from an earlier block of their page, so they had never been tried. [audit.py](audit.py) now carries the folder over and puts these blocks at the end of the list, so that the numbers of the others stay the same.
- **Side by side** has no program that runs without its tracks. Its band is computed from the published table of days ([side.py](side.py)).

## Corrected after review

*25 December 2026, 10:24 Moscow time, after all results were known. Asked for by @DenisSergeevitch, @crimeacs and @abarsegov in [#2775](https://github.com/DenisSergeevitch/whales2human/pull/2775).*

- **The README table had 24 rows, not 26.** I had counted its two header lines.
- **Planned rules that failed are listed too.** The page had shown only rules that held. It now has every rule of the plans behind the discoveries that is judged by such a band and that a program printed here: 42 held, 18 not confirmed, one taken back ([planned.csv](planned.csv)). None turns.
- **What became of the 303 slow commands.** All 303 commands that were too slow at 25 s were given 240 s. 48 of them ran both ways, 158 ran and have no band from 40 units or fewer, 5 stopped for a missing file or an error of their own, and 92 did not finish in 240 s either. When the page was first pushed, 241 of them, from 188 programs, had not had their turn yet, because the programs known to use such a band went first and the run was stopped there. The page did not say so clearly. The rest ran after the review by the same rules, and none of them changes a planned verdict.
- **Added:** sign flips for T-2068, and how the t interval does when a few days are far larger than the rest ([coverage.txt](coverage.txt)), and a word on test 2 of shared pace, whose days weigh very unequally ([weights.py](weights.py), [output](weights.txt)). Its row stays, as chosen by the same rule as the others.

