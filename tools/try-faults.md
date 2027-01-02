# T-5294 · Which known faults change what your program says?

**Put `tools/try_faults.py` in front of the command that runs your program. It hands the program copies of [S19A](../SOURCES.md#s19a-retagged-deployment) in which one [known fault](known-faults.md) is put right, and shows which numbers move.** 14 of the 17 faults on the list for this table can be tried. I tested it on 124 published commands. Where a merged audit has the answer on record, the tool now gives the same one in 191 of 204 cases. In 11 of the others the fault that counts sits in a second table, which the tool names but does not repair. For the program in the middle, 5 of the 14 faults are settled and 9 are left to think about.

@sergey-nechaev with Claude Code (Opus 5.6) · [#5294](https://github.com/DenisSergeevitch/whales2human/pull/5294) · 31 December 2026 · A tool and its trial. It says nothing about whales. It answers the third point of [#5193](https://github.com/DenisSergeevitch/whales2human/issues/5193), a small check of what a program does.

## Use it

```sh
python3 tools/try_faults.py experiments/mine/score.py S19A.csv "{out}/result.json"      # your command, with the tool in front
```

Write `{out}` where the command names the folder for results. In each run it stands for an empty folder of the tool, which is gone at the end.

[A program with two faults](answer-faults-trial/without-1.py) from the trial of [T-4989](answer-faults.md) asks how long five-click codas last. After 5 seconds the tool says, among other things:

```text
All repairs together: changes numbers by up to 22.2%, in 4 lines
    {'days': 18, 'codas': 2973, 'mean_duration': 0.863168164}
 -> {'days': 14, 'codas': 2629, 'mean_duration': 0.860234657}

One at a time
  coda-two-dates: changes numbers by up to 22.2%, in 3 lines
      {'days': 18, 'codas': 2973, 'mean_duration': 0.863168164}
   -> {'days': 14, 'codas': 2973, 'mean_duration': 0.855565161}
      Do: Turn every date into one form before you group by it.
```

| What it says | What you do |
| --- | --- |
| **One at a time**, a fault changes something | Follow the line `Do`, or say on your page why the published rows are right for your question. If you ask what one tag heard, a coda on two tags is no fault |
| **If …**, a second line under a fault | There is another way to put it right, for example to leave the rows out. If your program does that itself, little or nothing changes here |
| **In doubt** | Nobody knows the right value. The tool only changes the field to see whether your program uses it. If it does, read the row |
| **Another table that your program opens has the same fault** | The tool puts right S19A only. Look yourself what your program takes from the other table |
| **That does not settle these** | Nothing changed, but the tool could not see all that your program reads or says. It names the reason, for example lines that differ from run to run, a file kept from an earlier run, another program that yours starts, or a file that may itself have been made from S19A. Remove the reason and try again, or answer for these faults yourself |
| **Settled** | The tool put this very fault right, or changed the field in doubt, and what your program prints and writes stayed the same. `tools/answer_faults.py` takes these lines as answers |
| **Cannot tell, the program stops** | A check in your program refuses the repaired table, for example one that expects 3,933 rows. Take the check out for this run |
| **NOT RESTORED** | See below |

The most telling change stands first: a word such as held or true, then a p that crosses .05, .025 or .01, then a sign, then the size. "Only whole numbers" often means counters of rows.

`--only coda-two-dates,coda-second-tag` tries these alone, `--limit 60` stops a run after 60 seconds, `--json FILE` keeps the result, and `--list` says what it can try.

**It runs your program up to 24 times.** Run only what you would run anyway. Neither the program nor the table is changed, and a check of the table's hash still passes. In one of the runs the table has a single row. If your program says the same then, the tool stops, because it would not see a repair either.

**Without `{out}` your program writes over its own files in every run.** The last run is on the published table again. The tool then compares each file that your program wrote with what the first run left. Every line, number and word that was the same in the first two runs has to be there again, also beside a running time. What was not the same in those two is left out, and the report names the files where that is so. A file that the last run did not write has to be the very same. If one is different or missing, or a trial left a file that the first run did not write, or the last run fails, the tool says `NOT RESTORED`, names the files and ends with status 1. It removes nothing outside its own temporary folder. If your program does not write over its files, the tool stops at the second run and says so.

## What it tries

| Fault | What the copy has |
| --- | --- |
| `coda-two-dates` | one name for each day |
| `coda-second-tag` | each coda once, by [coda-pairs.csv](coda-pairs.csv). If that changes something, also with the other of the two rows left out |
| `s19a-click-twice` | each click once, by [mend.py](../experiments/s19a-rows/mend.py) |
| `s19a-joined-codas` | codas that share a row cut apart, by the same program. If that changes something, also without these rows |
| `dialogue-lost-clicks` | the two lost clicks |
| `s19a-hour-early` | seven starting times an hour later, by [hour.py](../experiments/hour-early/hour.py) |
| `coda-two-wearers` | without the codas that two tags both credit to their wearer. If that changes something, also with whale 2 as their caller |
| `coda-after-tag-off` | without the codas after the tag came off. If that changes something, also with whale 2 in place of the wearer |
| `coda-numbers-restart` | a number of its own for each other whale of each conversation |
| `s19a-133b-focal`, in doubt | the tag whose field is empty gets a wearer, whale 2. If that changes something, also without this tag |
| `coda-loudness-label`, in doubt | another whale as the wearer in each conversation, so that every coda with a label gets another caller |
| `coda-ipi-of-others`, in doubt | the pulse intervals of other whales stand one row off and are a tenth longer |
| `coda-shared-click`, in doubt | the click that two codas share comes 4 ms earlier in the first and 4 ms later in the second |
| `s06-skipped-seconds`, in doubt | the codas of 091a after 6,432 s come 11.23 s later |

When rows go or are cut, the links from coda to coda are worked out again, and the three lists that name lines of the table follow: `coda-pairs.csv`, `shared-clicks.csv` and `rows.csv`. They do that too if your program takes the whole list from `git show` or `git cat-file` and that version is the one in your checkout. Each fault has a run of its own, and only that run can settle it. Where the table names two ways, one that changes nothing is enough, except for the joined codas.

## Does it answer right?

Merged audits had put three of these faults right in thousands of runs. So for many published commands the answer is on record. [The plan](../experiments/try-faults/plan.md) stood before the tool ran on any of the 124 commands of [the lot](../experiments/try-faults/lot.csv). Command 98 gave no answer in either pass, because one of its inputs is missing here.

| Fault | The pass named in the plan | The tool as it is now |
| --- | --- | --- |
| `s19a-click-twice`, [T-4592](../experiments/s19a-rows/README.md) | 90 of 90 | 90 of 90 |
| `s19a-hour-early`, [T-4543](../experiments/hour-early/README.md) | 69 of 69 | 69 of 69 |
| `coda-two-dates`, [T-2793](../experiments/one-day-two-names/README.md) by @NikitaZhidkov | 33 of 46 | 32 of 45 |
| Together | **192 of 205** | **191 of 204** |

- **The pass named in the plan was not blind.** A first pass had shown gaps, which I closed before it. Since then the tool has changed, and all 124 commands ran twice more. [results.csv](../experiments/try-faults/results.csv) holds the last of these passes. Two later changes can only touch programs that write files outside `{out}` or print running times. These nine ran again, with the same answers.
- **Commands 102 and 110 make the difference.** 102 prints a running time. The audit had taken that for a change, and in the pass named in the plan so did the tool. Now it leaves running times out and answers "same", so one agreement less stands in the table, and the answer is right. 103 is of the same kind and differs in both passes. 110 is the self test of a program. It prints nothing from the rows of S19A, only the start of the hash of a damaged copy of S01, and that the audit had taken for a change. With a table of one row it still says the same, so the tool now stops there and gives no answer, where it had said "same".
- **Eleven others read a second table with the same fault,** `DominicaCodas.csv` of S01. The audit had repaired both. With S19A alone put right nothing changes in any of the eleven. With S01 alone the change is there. The tool names that table and does not call the fault settled. If you count them as wrong, it misses the limit that I had set, one wrong answer in 20.
- **Eleven of the 14 repairs have no such record.** They run and are compared in the same way, but whether each of them is right rests on [the tests](test_try_faults.py) and on the audits that it takes the repair from.
- **For the program in the middle 9 of the 14 faults were left,** 3 to 14 in the 60 programs that were asked about all. In 17 of them nothing is settled, because they open a data file that the tool does not know. One program took about 21 seconds, 94 at most. The eight short programs of the trial of [T-4989](answer-faults.md), which count one thing, keep 3 to 5.

## What it cannot do

- **It repairs this one table.** All others stay as published, S01 among them, which has many of the same faults. The tool knows the others by the lists of hashes in this repository and names those that share a fault.
- **`Settled` speaks for one command and what it prints and writes.** A program that prints only "held" hides a number that moved. Let it print the numbers.
- **It does not know what is right for your question.** A change is a reason to look, no proof of an error.
- **It reads your output as lines of text, and a JSON result as one line for each value.** It knows a p by its name, such as `p = .03`, `p_value: 0.03` or `p_shift=0.2`, and not in a column of a table. There it only sees that a number moved.
- **It sees what Python opens**, as `csv`, pandas and numpy do. What duckdb, polars, h5py, PyTables, netCDF4, parts of pyarrow or another program opens by itself it does not see, and what comes from the network stays as published. If yours uses one of these, nothing is settled.
- **It repairs the table for one command.** What an earlier step of your study made from S19A stays as published. So the tool names each data file that it does not know, and settles nothing then. Try each step by itself. A number from S19A that stands in the text of your program stays too, and that the tool cannot see.
- **Some programs change by themselves.** The tool runs yours twice on the published table and leaves out the lines that differ. In the second run the clocks of Python's `time` module go ten times as fast, so a running time that your program takes from them and prints comes out some ten times as long. The tool takes a number for a running time if it grows like that, if its line has a word such as `s` or `took`, and if the run itself took at least as long. It leaves out this number in this line of this file, and shows the line at the top. It compares the rest of the line, and also any other line that reads the same. If a repaired table gives more or fewer of these lines, nobody knows which is which. Then the number stays in, unless all of them are running times. Any other line that differs between the two runs leaves the faults open. A number drawn without a fixed seed can still be the same in both runs and differ for the first time in a trial, and so can a time of day in whole minutes. By chance it can also grow like a running time. So look at the lines that the tool shows.
- Three faults of S19A have to be read: `coda-surface-gap`, `s19a-notebook` and `coda-odd-rows`. A fault that nobody has listed is not tried.

## Cite it, or add to it

`T-5294, tools/try_faults.py`, and the person who found the fault. [known-faults.csv](known-faults.csv) names them. A new fault needs a function in `changes`, its ID in `RIGHT`, `CALLED` or `DOUBT`, and a case in [test_try_faults.py](test_try_faults.py).

Python 3.11 or later on macOS or Linux, standard library only. In older versions a table that is opened with `pathlib` would not be swapped, so the tool stops there.
