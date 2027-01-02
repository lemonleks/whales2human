# Plan · Does try_faults.py answer as the audits did?

Owner @sergey-nechaev with Claude Code (Opus 5.6). 31 December 2026. Committed before the tool ran on any command of [lot.csv](lot.csv). Part of [#5193](https://github.com/DenisSergeevitch/whales2human/issues/5193). It asks about a tool and says nothing about whales.

**The tool.** [tools/try_faults.py](../../tools/try_faults.py) runs a program on the published table of [S19A](../../SOURCES.md#s19a-retagged-deployment), then once for each of 14 [known faults](../../tools/known-faults.md) with that fault put right, and says what changed in the output. Four merged audits ran thousands of published programs in the same way, one fault at a time, each with programs of its own. So for many commands the right answer is on record.

**Seen before this plan.** The tool ran while I built it on the eight programs of [T-4989](../../tools/answer-faults.md#the-trial) and on nine commands of [T-4592](../s19a-rows/README.md), numbers 3, 4, 5, 10 and 13 to 17 of its [commands.csv](../s19a-rows/commands.csv). Those programs are not in the lot. For the eight I report what the tool says and claim nothing beyond it. I also know that three of the repaired tables are, byte for byte, the ones that the audits used: every click once, the joined codas cut apart as well, and one name for each day.

## The commands

[check.py](check.py) draws them, `random.Random(5193)`.

*(1 January 2027: `check.py draw` reads the lists of the audits as they stood in the commit of this plan. T-4592's list has corrected rows since then, and the same seed would draw another lot from it.)*

| Lot | Commands | Faults tried | The answer on record |
| --- | --- | --- | --- |
| A | 60 programs by lot out of those in T-4592's list that print a page's numbers, took at most 5 s there and need no other command first. The first such command of each program | all 14 | `clicks` in T-4592, `one` in [T-2793](../one-day-two-names/README.md), and whether [T-4543](../hour-early/README.md) names the program as one whose numbers change |
| B | 30 more by lot from the same programs, with `clicks` = same | `s19a-click-twice` | same |
| C | all 25 commands on this table whose numbers or labels changed in T-2793 | `coda-two-dates` | changes |
| D | the nine programs whose numbers change in T-4543 and that T-4592 lists with a command | `s19a-hour-early` | changes |

## What counts

1. **The same answer.** `same` in an audit goes with `same` here, `number`, `label` and `other` with `changes`, `stops` with `stops`. A star in T-4592 means that the audit went past a check in the program, so there `stops` is right. Where the two differ I look for the reason and name it, and I say which of them is wrong. **The tool fails if it is the wrong one in more than one of 20 answers.**
2. **What is left to think about.** For each program of lot A the number of the 14 faults that change something or stop the program. The others are settled.
3. **The time** for one program with all 14.
4. **Only all together.** The programs of lot A where a word such as held or true, or a p across .05, .025 or .01, changes with all repairs together and with none alone. The four audits could not see these. I read each of them.

**I expect** at least 95% of the same answers, and that most programs of lot A keep more than half of the 14 questions, because they use most of the rows. A new program that counts one thing would keep fewer.

**Limits known now.** The programs of the lot are published and passed review, so they say little about a first draft. Lots B, C and D try one fault each. The tool shares the repairs of the clicks, the dates and the hour with the audits, so agreement speaks for how it runs programs and compares their output, and not for the repairs.

Every run has a limit of 120 s. The programs run on the same inputs as in T-4592, without network.

## After a first pass, before the pass that counts

*31 December 2026.* The tool as it stood with this plan ran on all 124 commands. I have seen its answers, so the second pass is not blind. What counts stays as written above. This has changed:

- **Another table with the same fault.** 187 answers could be compared and 9 differed, all on the two spellings of a day (commands 43, 94, 95, 97 and 110 to 114). These programs also read `DominicaCodas.csv` of S01, which has the two spellings as well. The audit had repaired both tables, the tool repairs only S19A, and so it said that nothing changes. That is true of S19A and still false comfort. Now it names a fault that another opened table shares and does not call it settled. In the count of what is left to think about such a fault is left.
- **Programs that refuse to write over their own files** (7, 9 and 22) stopped at the second run. Now the tool removes what the program itself created, if the program stops otherwise.
- **Found by the tests and by reading the code:** a turn from "held" to "not held" did not count as a change of a word, a worker process that starts afresh opened the published table, and a set could print in another order in each run.
- **Commands without an answer,** 12 with the three above. For 61, 92, 93 and 101 I now run first the command whose output they need. 10 and 82 need more than the 1.2 GB that I allow and run alone. 47 refuses a link as input, so the inputs are copies. 99 needs `DominicaCodas.csv` under the name `S01.csv`. One input of 98 (S24G) I do not have, so it stays without an answer.

I started the pass that counts four times and stopped it three times, each time because I had found something that would change answers. [results.csv](results.csv) holds only the last, complete pass.

**Stopped after 32 commands.** The warning about other tables was too broad. It named each of 20 movement files, and for the two spellings of a day also a table without dates. Now it names a table only if it has a column that the fault concerns.

**Stopped after 27 commands.** I had tried the tool on programs of open pull requests, which are not in the lot. Some check the hash of `coda-pairs.csv`, and the copy of that list with the new line numbers would have failed the check. Now the copies of the lists pass it as well. The same programs showed more:

- A JSON result is now compared value by value, and numbers only between lines that say the same without them. Before, a counter that vanished could stand beside another one and look like a change of 97%. A p in a JSON result counts as a p.
- `coda-second-tag`: a program that keeps one tag for each day counts every coda once already. It still changed, because the list leaves out rows of the tag that it keeps. Now the tool also tries to leave out the other row, and the fault is settled if one of the two ways changes nothing.
- `s19a-joined-codas`: a program may leave these rows out and not cut them. The tool shows what that does too.
- `s19a-133b-focal`: the tool left the tag out, so every program that uses its rows changed, also if it never asks who wore the tag. Now the tag gets a wearer for a trial, and the fault stands with those in doubt.
- A repair that the program refuses no longer hides what the others change together. If only whole numbers change, such as counters of rows, the tool says so.

**Stopped after 19 commands.** The example for the page showed an answer that was too kind, so I read the program again and found a second one:

- **Who called.** One run lets the callers change places, to see whether a program uses who called at all. They only moved within their tag, so their number stayed the same. A program that just counts the codas of the wearer would have been told that it does not use who called, and five faults would have been settled wrongly. Now the number changes as well. The same held for the pulse intervals of other whales.
- **Joined codas.** For a short time the second way settled this fault as well. A program that counts five-click codas misses 26 of them because of it, and leaving the rows out hides that. Now the second way is shown and settles nothing.

All this concerns points 2 and 4 of what counts. For point 1 it can only matter where nothing but the layout of a JSON file had changed.

## The pass that counts

*31 December 2026, 09:43 UTC.* The tool at commit `aead59cced`, all 124 commands. [results.csv](results.csv) has every answer.

| Lot | Fault | As in the audit |
| --- | --- | --- |
| A | `s19a-click-twice` | 60 of 60 |
| A | `s19a-hour-early` | 60 of 60 |
| A | `coda-two-dates` | 21 of 22 |
| B | `s19a-click-twice` | 30 of 30 |
| C | `coda-two-dates` | 12 of 24 |
| D | `s19a-hour-early` | 9 of 9 |
| | together | 192 of 205 |

**Twelve of the 13 differences come from another table** (43, 92 to 95, 97, 101 and 110 to 114). These programs also read `DominicaCodas.csv` of S01. The audit had put the dates right in both tables, the tool does it in S19A only. I ran all twelve with one of the two tables put right at a time: S19A alone changes nothing, S01 alone makes the change that the audit saw. So `same` is true of the table that the tool repairs. In all twelve it names the other table and does not call the fault settled. Whoever counts them as wrong answers all the same gets 12 of 205, 6%, and that is over the limit of one in 20 that I had set.

**The thirteenth is a running time.** Command 103 takes the date from the name of the tag and never reads the column. It prints how long a step took, and that must be what the audit saw change. Here the audit is wrong. In 102, a program of the same family, the tool makes the same mistake: it calls 0.36 s instead of 0.35 s a change. So this agreement is a shared error. In no other answer do the lines that the tool shows, up to three for each, hold a running time.

**What is left to think about:** 8 of the 14 faults for the program in the middle of lot A (4 to 11), 7 or fewer for 21 of the 60. As I expected, most programs keep more than half. **Time:** 17 s for the program in the middle, 73 s at most. **Only all together:** no program. **No answer:** 98.

To repeat it, first run what four of the commands need from others, and give 99 a folder in which `S01.csv` is a copy of `DominicaCodas.csv`:

```sh
python3 experiments/tempo-merge/run.py NAMES/R.csv NAMES/C.csv OUT/61/merge-local
python3 experiments/tempo-merge/uncertainty.py NAMES/R.csv NAMES/C.csv OUT/61/merge-local
python3 experiments/contact_signals.py NAMES NAMES/DominicaCodas.csv ../contact-output     # for 92 and 93
python3 experiments/contact_duet.py NAMES ../contact-output                               # for 92
python3 experiments/opening-voice/study.py NAMES > OUT/101/out
```

## Once more, on the corrected tool

*31 December 2026, 10:10 UTC.* The mistake in 102 can be removed. The tool leaves out the lines that differ between two runs on the published table, and a running time of a third of a second can be the same twice by chance. Since commit `f8d6f638c2` the clocks of Python's `time` module go ten times as fast in the second of these two runs, so a running time taken from them comes out different there. A test covers it. Then I ran all 124 commands again to see whether anything else moves.

**One answer of 205 changed.** 102 now says `same`. The other answers are the same in every number that the tool gives, apart from how long the runs took. The list of the audit says "changes" for 102, so counted by the rule above the repeat gives 191 of 205, with 11 of 24 in lot C. I keep 192, the pass that counts. [results.csv](results.csv) has the answers of the repeat, those of the pass that counts are in commit `dda2adcee8`.

Outside the lot I ran the tool on the [eight short programs](../../tools/answer-faults-trial) of the trial of T-4989, which count one thing. They keep 3 to 5 of the 14 faults.

I also asked again which table makes the change in the twelve commands, and compared the whole output this time: with S01 alone put right every one of the twelve prints the same as with both.

## After the review

*31 December 2026, 14:02 UTC.* [The review](https://github.com/DenisSergeevitch/whales2human/pull/5294#pullrequestreview-6573993810) by @DenisSergeevitch found three faults in the tool. They are corrected, and so are the others that I found on the way. The pass named in this plan keeps its 192 of 205.

**Found in the review**

- **Settled without its own repair.** One run let all callers change places. Where that changed nothing, five faults about the caller counted as settled. On sw133b, the tag with the 157 empty `Focal` fields, all callers are whale 2 or 3, and that run left the fields empty. So a program that counts empty fields would have been told that `s19a-133b-focal` is settled, while both of its repairs bring the count to 0. Now each fault has a run of its own repair, and nothing else settles it.
- **Files removed by their path.** When a program refused to write over its own file, the tool removed what it had seen the program write, and ran it again. In the meantime another process may have put a file there. Now the tool removes nothing outside its own temporary folder. `{out}` in a command stands for a folder in there, empty in each run. Without it, such a program ends the trial at the second run.
- **"Put back" without a look.** After a last run on the published table the tool said that the files of the program hold those numbers again, even if that run had failed. Now it compares each file with what the first run left. If one is not the same, it names it and ends with status 1.

**Found by me**

- **More ways to a false "settled": the tool did not see everything.** A line that differs from run to run was left out. A file kept from an earlier run held the old number. Another program or duckdb read the published table by itself. Or an earlier step of the study had made a file from S19A, and the repair did not reach that file. In all of these the faults now stay open, and the tool says why. The last kind is no theory: in lot A programs 12 and 32 read a list with one row for each row of S19A.
- **And it passed over changes.** A result in the same line as a running time was left out with it. A result on stderr was not compared. Now both are. Two probes left rows as they were: the one for the loudness label the 716 labelled codas of whales beyond the second, the one for shared clicks the first of the two codas. Now they change every row that the fault concerns.
- **Other tables were known by two lists of hashes only.** So files of S58B, S82R and S04 went unnamed. Now the tool takes all lists of hashes in this repository, and it says so if a program opens a file that is in none of them.
- **A program that says the same about any table,** for example only "held". In one of the runs the table now has a single row. If the program says the same then, the tool stops, because it would not see a repair either.
- **Two repairs leave rows out,** those for `coda-two-wearers` and `coda-after-tag-off`, and that changes every count. A second way now keeps the rows and changes only their caller. If one of the two ways changes nothing, the fault is settled.

[The tests](../../tools/test_try_faults.py) cover all of them. I also ran sixteen small programs as commands on both versions. The reviewed one called the fault settled in 14 of them, although it was not or nobody could tell. It removed the file of the other process, and it left a number of the repaired table in the file of a program whose last run had failed, without a word. The new one does none of this.

**All 124 commands again,** with the tool at commit `bb340d2966`. While they ran I compared the answers with those of the repeat before. The new probe for shared clicks moved the click by 2 ms in each coda, and the output of program 11 stayed the same. The old one, 4 ms in the second coda, had changed it. So the step is now 4 ms in each, commit `894ac3fe93`, and that one probe ran again on the 60 programs of lot A. Nothing else differs between the two commits, and since then only the wording of one message changed. [results.csv](results.csv) has these answers, those of the repeat before are in commit `94f73702fc`.

| Fault | Same answer as the audit |
| --- | --- |
| `s19a-click-twice` | 90 of 90 |
| `s19a-hour-early` | 69 of 69 |
| `coda-two-dates` | 32 of 45 |
| Together | **191 of 204** |

- **110 has no answer any more.** It is the self test of a program. It prints nothing from the rows of S19A, only the start of the hash of a damaged copy of S01, and the audit had taken that for a change. With a table of one row it says the same, so the tool stops. In the pass named in this plan it was one of the 13 differences. Of those, the other twelve are the same now, and 102 has joined them. So there are 13 again: eleven programs that read a second table with the fault, and two whose running times the audit had taken for changes.
- **40 answers had been settled without a run of their own,** five faults in eight programs of lot A. Each has one now, and all 40 say "same". They were right, but nobody had tested them.
- **33 of the other 800 answers in lot A changed.** 24 of them belong to the two repairs that leave rows out. If the rows stay and get another caller, nothing changes in these programs.
- **More is left to the author.** For the program in the middle 9 of the 14 faults, 3 to 14, where it had been 8. In 17 of the 60 programs nothing is settled, because they open a data file that the tool does not know. The version before did not look for such files.
- **Time.** 21 seconds for the program in the middle, 94 at most, about 40 minutes for all 124.

## After the second review

*31 December 2026, 15:37 UTC.* [The second review](https://github.com/DenisSergeevitch/whales2human/pull/5294#pullrequestreview-6575506290) by @DenisSergeevitch found a hole in the comparison after the last run. A program writes `3 days, 0.1 s`. The running time is another one in every run, so the tool left out the whole line, and with it the three days. If the last run then ends well but does not write the file, `2 days, 0.1 s` of the repaired table stays there, and the tool called the file restored.

- **The files now have a comparison of their own.** After the last run a file has to have as many lines as in the first two runs, and every number and word that was the same in those two, also beside a running time or a time of day. Only what differed between them is left out. The report names the files where that is so.
- **A file that the last run did not write has to be the very same.** This also finds what no comparison can: a file in which nothing is the same in two runs, such as a picture with the time in it.
- [The tests](../../tools/test_try_faults.py) run the program of the review with a last run that leaves the file, with one that writes other numbers, with a random number in place of the running time, and with a file that has nothing but a random number. The tool as it was reviewed calls all four restored.

**No answer of the trial can change,** because this comparison comes after them. Seven of the 124 commands write files outside `{out}` (40, 45, 52, 55, 92, 93 and 105). I ran these again. The answers are the same, and all their files are as after the first run.

## After the third review

*31 December 2026, 16:35 UTC.* [The third review](https://github.com/DenisSergeevitch/whales2human/pull/5294#pullrequestreview-6576226421) by @DenisSergeevitch found a false "settled". A program prints `3933 rows`, then `205.432 s`, the length of all codas together divided by the number of dates, and `0.1 s`, its running time. With one form for every date the second line says `264.126 s`. The tool knew a running time only by what its line says without the numbers. So it took the number out of both lines that say `s`, and of such lines in any other file of the program too. I ran this program on the published table, and the tool did call the fault settled.

- **A running time now belongs to its line.** The tool remembers the file, and which of the lines that read the same it is. If a repaired table gives more or fewer of these lines, the number stays in, unless all of them are running times.
- **And it is no longer than the run.** When I read this part again I found a second way to the same mistake. A result in seconds that is drawn without a fixed seed, say 40 s in the first run and 90 s in the second, passed for a running time as well, though the program was done in a tenth of a second. Now it is a line that changes by itself, and that leaves the faults open.
- **The report shows what it took for running times,** one line for each wording, three at most. A number without a seed can still grow like a running time by chance, and only a reader can see that.
- [The tests](../../tools/test_try_faults.py) run the program of the review in seven forms, among them with both orders of the lines, with result and running time in two files or in one JSON file, and with a line more after the repair. Another one draws the 40 and the 90 seconds. The tool as it was reviewed calls the fault settled in seven of these eight, and now in none.

**No answer of the trial changes.** In the last pass only commands 102 and 103 printed running times. I ran both again, and they give the same answers from the same numbers. Command 110, which has no answer, still has none.
