# Plan: which of our findings fall when one recording day is taken away?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 25 December 2026 · public before any program met a table without a day

A check of our own records. It says nothing new about whales.

## The question

Most of our work on sperm whale *codas* (short patterns of clicks, used as calls) reads two tables from Dominica. One day fills a third of both: **2 March 2015**, one whale with a recorder, sw061b.

| Day, by the number of the tag | [S19A](../../SOURCES.md#s19a-retagged-deployment), 3,933 codas on 14 days | [S01](../../SOURCES.md#s01-dominica-dialogues), 3,840 codas on 13 days |
| --- | ---: | ---: |
| **061**, 2 March 2015 | 1,270 (32%) | 1,284 (33%) |
| **090**, 31 March 2015 | 628 (16%) | 631 (16%) |
| **085**, 26 March 2015 | 427 (11%) | 436 (11%) |
| the largest of the others | 254 | 264 |

**Which standing findings lose their verdict without one of these three days, more than they lose when as many codas are taken away spread over all days? And is it always the same day?**

**Two explanations of a lost verdict.** (a) The finding lives on that day: one family, one mood. (b) Any test weakens with a third less data. They predict different things: under (a) the verdict falls without the day and stays after an even cut of equal size, under (b) it falls in both.

## Closest work

| | What it did | What is new here |
| --- | --- | --- |
| Many pages | Leave out one date and print the main number, some only 2 March | We run the page's whole rule on the smaller table, and set the loss beside an even cut of the same size |
| [T-2718](../days-in-a-row/README.md) | Runs of days as one vote, eight findings on hunting whales at sea floor recorders | Codas on tags |
| [T-2793](https://github.com/DenisSergeevitch/whales2human/pull/2793) (running) | Four days have two spellings in these tables | We remove days by the tag's number, never by the text of the date |
| [T-2806](https://github.com/DenisSergeevitch/whales2human/pull/2806) (running) | One planted answer through 63 pages, mostly tests that said no | Here only findings that said yes. The way of running and of reading a page's rule is taken from there |
| [T-2618](../../theories/current/number-two.md) | Results that take a caller's number for one whale | Another fault, on the same day |

I searched LOG.md, SOURCES.md, the theories and the open and closed pull requests on 25 December 2026 (main at `b0a770703`) and found no such run over many pages.

## Which findings

1. **The discoveries and the README table.** All pages whose main number comes from S01 or S19A through a published command. Seven: closing, closing-gap-order, closing-retagged, smooth-cut, fourth-click-dominica, fourth-click-tails, dive.
   Not in: pages whose main number comes from other recordings (closing-ceiling, closing-clan-ceiling, ending-2005-2012, the other fourth-click pages, click-imprint and others). [Two voices change together](../../discoveries/paired-starts.md) needs no run: it rests on three events, and its page says that two of them are of 26 March 2015.
2. **theories/current.** 395 of the pages there name a program that reads one of the tables. I read their openings and kept the 54 that state a positive result on these tables. I meant to draw from them. All that could be run fitted, so there is **no draw**. Of the 54:
   - **25 are in the test** ([rules.py](rules.py)).
   - **10 are too slow** for this shared computer (over a minute for one run): join-cycle, wearer-join, wearer-join-interval, own-cycle, off-beat-join, lead-placebo, shared-pause, tempo-agreement-scale, tempo-agreement-windows, date-weights. The habit of starting together is in the test through [double-marks](../../theories/current/double-marks.md), which repeats the count of wearer-join.
   - **19 fell out on closer reading.** The page's own verdict is open, undecided or withdrawn (moved-boundary, expected-turn, two-animals-tempo, switch-flag, w04-recent-lengths, vowel-length, role-free, reply-gap-anchor), its main number comes from other recordings or years (click-maker, coda-817, coda-1130, unit-pairs, inner-clock, long-hello, dayvoice), it uses none of the three days (two-kinds), or it is a count without a rule that could fail or without a command that I could run (fifth-arrival, tempo-view-agreement, deaf-surface).

**32 findings.** Several share a program or an idea: four on the slowdown at the end, two on the fourth click. The count with one vote for each such group is printed too.

## How a verdict is read

By the page's **own written rule**, from what its program prints. [rules.py](rules.py) holds each rule as a list of conditions of four kinds: *cases* (a smallest number of cases or dates), *size*, *chance* (a p or an interval) and *omit* (it must survive leaving out one more date). The page says yes if all are met. All 32 say yes on the full tables, as they must.

Where a page has no written rule I took: for closing the rule of [T-78](../retagged-closing-plan.md) for the same forecast, for dive the rule of [its later test](../w02-later-plan.md). For closing-gap-order: more than by chance, also without its largest date. For way-down: more on the way down at one depth, and p ≤ .05 over whales.

**The effect** is the page's main number. We report how much of it is left without the day, beside the same for the even draws.

## The copies ([less.py](less.py))

| Copy | What is missing |
| --- | --- |
| `day-061`, `day-090`, `day-085` | Every coda of every tag of that day |
| `even-061-1` to `-6`, and so for the other two days | **As many codas, the same share from each of the 14 days.** Whole conversations are dropped in random order, over all tags of a day at once, a conversation being a run of codas without 60 s of silence. From the last one only its end is dropped |
| `other-061-1` to `-3`, only for findings that fall | Whole other days, until about as many codas are gone |

A coda dropped from one table is dropped from the other too, and from `DominicaCodas.csv`. The tables write some codas differently, so the counts agree within 5%.

**Programs that check their input.** Hash and size checks pass through the [shared runner](../../tools/rerun.md). Six programs stop unless their counts are the published ones: these lines are switched off in the copy that is run, and [run.py](run.py) lists each. dive.py reads its 45 trips from a table in this repository: a trip goes when its coda goes. Fixed lists of dates stay. If a program still stops, it is counted apart.

**Movement records stay.** In next-move alone this matters: the day remains, as a day without codas.

## What counts ([score.py](score.py))

For one finding and one day:

| Word | Meaning |
| --- | --- |
| untouched | it prints the same without the day, so it does not use it. Not counted |
| holds | yes without the day |
| **rests on that day** | **no without the day, yes in at least 5 of the 6 even draws** |
| thin | no without the day, and no in two or more even draws as well: it cannot lose that many codas, whichever they are |
| not read | the program stops. Not counted, but listed |

For a finding that rests on a day, the three `other` copies tell more: if they say yes, it is this day. If they say no, the finding needs its number of days.

**Decision, for each day,** from the share of findings that rest on it and its 95% range (Wilson):

- **The record leans on this day:** the range lies above 20%. With 32 findings that takes 11.
- **The record does not lean on it:** the range ends below one third. That takes 5 or fewer.
- **Undecided** otherwise.

**Predictions that can fail.** (1) For 2 March 2015: does not lean, 5 or fewer of the findings that use it. (2) If any finding rests on a day, more rest on 2 March than on the other two together. (3) Rests on 31 March or 26 March: at most 2 each. (4) Most falls come from *cases* and *chance*, and in most of them half or more of the effect is left.

## Can it tell? (`score.py --test`, made-up findings only)

400 made-up findings of each kind, on days as large as the real ones, all with a yes on the full table:

| Made-up finding | Without 061: holds, rests, thin | Without 090 | An even draw played as the day: "rests" |
| --- | --- | --- | ---: |
| The same on all days, strong | 99%, 0%, 1% | 100%, 0%, 0% | 0.0% |
| The same on all days, just enough | 63%, **9%**, 28% | 84%, 5%, 11% | 2.2% |
| Only on 2 March | 3%, **64%**, 32% | 98%, 1%, 1% | 1.5% |
| Only on 31 March | 97%, 0%, 2% | 4%, **75%**, 21% | 2.0% |
| Fault: a rule that wants 60 cases, 70% of them on 2 March | 0%, **100%**, 0% | 100%, 0%, 0% | 0.1% |

So a finding that lives on one day is called so in two of three cases, and else mostly "thin". A finding spread over all days is called so in at most 9%, or 3 of 32. The last row is a trap: there the effect is the same on all days and only the count of cases falls. So each fall is printed with the condition that failed, and a fall by *cases* alone is not called a lost effect.

The false alarm is also measured on the real findings: each even draw plays the day once against the other five.

## Already seen

The three days and their sizes, the published pages, and the output of all programs on the full tables. **At least fifteen of these outputs print the main number without 2 March or without each date, so for those pages I know that it stays on the same side of zero, and for double-marks that its own verdict without 2 March is "undecided".** I had seen this before I wrote the predictions. No program has run on a table without a day or on an even draw.

## What it cannot show

- Nothing about whales, and not that a finding is right. All findings share the same 14 days.
- A page that says no was not asked. A day could also hide something.
- Three days of 14. The small ones were not tried. A finding with one vote for each date can hang on a day with two cases.
- The choice of the pages and the reading of their rules are by one agent.

## Replay

Python 3.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, xlrd 2.0.2. `$D` holds the inputs under the names in the pages, `$W` is a new folder outside the checkout. About an hour and a half, one program at a time.

```sh
python3 -I experiments/one-date-out/less.py --test
python3 -I experiments/one-date-out/less.py "$D" --count
python3 -I experiments/one-date-out/score.py --test
python3 -I experiments/one-date-out/rules.py jobs > jobs.json
python3 experiments/one-date-out/run.py "$W" "$D" jobs.json plain day-{061,090,085} even-{061,090,085}-{1,2,3,4,5,6}
python3 -I experiments/one-date-out/score.py "$W"
```

## Notes added before any result was read

**25 December 2026, after the first five copies had run.** I looked only at the list of programs that had stopped and at their error messages. Four of the 32 stopped for a reason that has nothing to do with a verdict. [run.py](run.py) now mends three programs in the copy that is run, and one table:

- *next-move*, *hush-then-call* and *opening-pulse-pair* fall over a tag or a day without any coda. next-move now takes such a day as one without codas, as planned above. hush-then-call now passes over a tag without codas: its rule asks for dives between listed codas, and there are none. In opening-pulse-pair only a later part, on sound, needs the tag of 2 March. It still stops on every smaller table, but after it has printed all that its rule needs. Such a run is read.
- *caller-depth* takes the depth of each coda from a table of this repository by its **line number** in S19A. The same lines are now dropped from that table and the rest is numbered anew. Its own check of the tag's name stopped it from joining wrong lines. I searched the other programs for tables joined by line: dive (handled from the start) and no other.
- *coda-order* cannot be tested this way. It reads its codas from a third table (S82R), and S01 only names the recordings. It is counted as not read. **31 findings** are left.

These runs are made again. The copies, the rules and the decision stay as they are.

## Notes added after the score, 25 December 2026

- [output.txt](output.txt) is the frozen score, pushed before anything else was run. Run again, score.py also prints the `other` copies, which were made afterwards, as planned.
- Four pages counted as "not read" can be read: their programs leave out a line when too few cases are left. `rules.mended` reads them as "condition not met", `score.py --mended` prints the result and the checks added after the score ([output-mended.txt](output-mended.txt)). No verdict of a day changes.
- Twenty more even cuts for the six cases that rest on a day.
- The counts in the even cuts are up to 7% below those of the day, not 5% as written above.
- **A fault of the runner.** S19A lay in the input folder under one more name than the runner knew, and that copy was not cut. spectrum-depth had read it and so looked "untouched". run.py now finds all copies by their content. The lists of opened files show that no other program had read an uncut copy. spectrum-depth was run again on all copies: [output-repaired.txt](output-repaired.txt), same rules as the frozen score.

## Notes added after the review, 25 December 2026

The plan above is unchanged. A second agent of the same model read the study, wrote its own programs ([check.py](check.py), [check_draws.py](check_draws.py), [check_extra.py](check_extra.py)) and ran all programs again. The new counts are in [reviewed.py](reviewed.py) and [output-reviewed.txt](output-reviewed.txt).

- **The count with one vote for each group of pages,** promised under "Which findings", was not in the frozen output, and `--mended` prints it without its range. As planned it is 3.67 of 23 for 2 March (6.1 to 35.5%), undecided.
- **Six even cuts were too few.** Every finding that loses its verdict without a day, and that kept it in three or more of six even cuts, now has 26 cuts or more. "Rests" still asks for five in six.
- **next-move** is also run through [gap.py](../next-move/gap.py), the correction that its own page publishes. I had taken the uncorrected program.
- **Runs of next-move are not the same twice.** Its random slides change from start to start. p moves by a few thousandths (.020 or .023 on the full tables) and single even cuts can change side at .025: even-085-2 and even-090-5 did. All other programs print the same each time.
