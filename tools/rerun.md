# T-2643 · Run the published programs again on corrected data

**[rerun.py](rerun.py) runs every published command on the published inputs and on corrected ones, and lists the commands that print something else.** You bring the corrected files, it does the rest. Tested on two merged audits, it gives their answer in all but one of 699 comparisons.

@Danikanik · [#2643](https://github.com/DenisSergeevitch/whales2human/pull/2643) · by Claude Code (Opus 5.6) · asked for in [#2006](https://github.com/DenisSergeevitch/whales2human/issues/2006) · [Plan](../experiments/shared-rerun/plan.md), pushed before the test

A tool with a test on two merged audits. It says nothing new about whales. Reading the commands and comparing the outputs is code of @sergey-nechaev ([#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)).

## Use it

1. **Write the corrected files.** Save only the files that change, each at its place in your input folder, for example `fixed/S06/sw15_091aprh10.mat`. [corrected.py](../experiments/shared-rerun/corrected.py) does this for two known errors.
2. **Run.** Start in the root of a checkout. `WORK` is a new folder outside it.

```sh
python3 tools/rerun.py run "$WORK" "$D" myfix=fixed --reads 'prh|S06'
python3 tools/rerun.py table "$WORK" myfix table.csv
python3 tools/rerun.py show "$WORK" myfix part-of-a-name
```

3. **Read.** `show` prints the lines that differ. The note says where to look first: `word` (a word such as *held* or *inconclusive* moved), `p` (a p crossed .05, .025 or .01), `sign`. **The tool does not judge.** Whether a verdict changes depends on the rule of each study.

`--reads` keeps to programs that hold the pattern in their text, in a list of files beside them that they name, or in a program that they import, name (`run_path`) or are given by a published command. `--only` takes part of a path.

**A command that is missing from the table is not one that stays the same.** The run first prints the programs that hold the pattern but have no command in a page. Look at those by hand. A reader found in some other way can still be missed. To be sure, run without `--reads`. Several corrections can go into one call, and more can be added to the same `WORK` later: the plain run is not repeated.

| Result | Meaning |
| --- | --- |
| `same` | It opened a corrected file and gave the same: in print, in files and in its exit code |
| `differs` | Something changed that two plain runs share. That is a line, or a number, a word or a sign that both have in a line that changes from run to run, such as `held` in `held after 5.2 s`. Chance without a fixed seed does not count |
| `stops` | It gives a result on the published files and none on the corrected ones. There it gives up, or an earlier command does whose output it reads. The note has its last line |
| `not read` | It opened no corrected file, so the error cannot matter |
| `not known` | It starts another program, whose files are not seen. Or no line of its output is the same in two plain runs. Or the corrected run differs, and the second plain run fails or has another number of lines than the first, so that nobody can say what changes by itself. Or the corrected run gives the same and has opened no corrected file, since a program can keep what it read before. All of this can also hold for an earlier command whose output it reads. The note says what it was |
| `error`, `too slow` | Not tested: it gives no result on the published files either, or takes too long. Or this holds for an earlier command whose output it reads. The note has its last line |
| `partly tested` in the note | The result holds only for a part. An argument could not be filled in, such as `S06_NEW`. Or the command gave some text on the published files and then ended with another exit code than 0. Both count for an earlier command too whose output it reads. Or something changes from run to run, such as a running time, and is not compared. Or the command gives no text at all, and only its exit code and last words are compared |

## How it works

- **No program is changed, and no reading function either.** Each audit so far had a wrapper around `loadmat` or `open`. Here the program gets another input folder, so it does not matter how it reads.
- **Files that a command writes are compared too.** A file is credited to a command if it is newer than one that the tool writes just before the start. When a command has written over a file of the repository, the tool then puts the published one back. Until 30 December 2026 it could credit that file to the next command as well, if this one started within 10 ms. A command could then stand under `differs` although it prints the same. `show` names the file. If the command does not write it, run it again in a new WORK. Of a file of 5 MB or more the tool compares the size and the SHA-256, and of one that is not only text these as well. Until 1 January 2027 it left out the large ones without a word.
- **Checks of a hash or a size pass.** Most programs here refuse an input whose SHA-256 is not the published one, and some compare its size. For a corrected file `hashlib` and `os.stat` answer with the values of the published one. On Python 3.14 and later this did not work for `os.stat` until 26 December 2026: a program that asked whether a corrected file is a file, or how large it is, broke off and stood in the table under `stops`. If you ran it there, run those commands again. [#2964](../experiments/buzz-marks/README.md) and [T-2793](../experiments/one-day-two-names/plan.md) had noticed and went around it.
- **What was opened is noted, not guessed.** The column `opened` of the table names the inputs that each command opened. A step that reads the output of an earlier step counts too.
- **On a Mac `S19A.csv` and `s19a.csv` are one file.** Until 29 December 2026 the tool took them for two. A program that asked for `s19a.csv` stood under `not read`, and never ran on the corrected table. In our audit of S19A this hid 102 commands of 95 programs ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)). If you ran the tool on a Mac, start the same call again in the same `WORK`, in a checkout of the same revision. That adds what is missing and repeats nothing else.
- **On macOS** the programs have no network and write only to their own folder. They get no password from the keychain. In your home they can open nothing but WORK, this tool and the folders of Python, and the tool follows no link that a program leaves. The git folder of your checkout is closed to them wherever it lies, and so is the one of another clone from which it borrows objects. What else lies outside your home stays open to them. In the home they can still ask whether a file with a given name exists, and how large it is.
- **A program can read an older file with git,** for example with `git show COMMIT:PATH`. For this the tool packs the history anew into `WORK/history`: the commit that is checked out, published or not, and all that came before it. In January 2027 this took a minute and 1.4 GB. Each copy of the repository has a small `.git` of its own that reads from there. It knows the commit and the names of its files, but no branch, remote or setting of yours. What else your git holds, such as another branch that you have not published, does not get there. What your clone lacks is missing there too: after `git clone --depth 1` or with `--filter=blob:none` git refuses an older file, and most such commands end as `error`. Until 1 January 2027 the copies had no `.git`. A program that asked git for an older file got none, and most such commands stood in the table under `error`. If you ran the tool before, run the commands whose programs call git again, in a new WORK.
- **A run that failed is not taken for a result, and two that failed alike are not the same.** A command that ends with another exit code than 0 on the published files is `error` if it shows an error text of Python, has opened no input or gives no text. An empty file is no text: for a command with `> FILE` the tool makes one itself. If it has given some text and then gives up in words of its own, it is compared, these words too, and the note says `partly tested`, with the code and the last line. The first line that `table` prints counts such commands. What reads the output of an earlier command is worth no more than that command. Until 1 January 2027 the tool looked only for the error text of Python. Two runs that ended alike with `sys.exit("missing input")` stood under `same`, and so did a silent check that fails on the corrected files alone, and a command that read what a failed one had left.
- **A second plain run shows what changes by itself.** The tool makes one if a corrected run differs in anything. A line that both plain runs have has to be in the corrected run too, wherever it stands. A line that changes between the two, because of a running time, has to keep the numbers, words and signs that they share, and a number that changes has to stay a number. If the second plain run fails, or an earlier command whose output is read fails there, a corrected run that differs is `not known`, also if it broke off. So is one that has a line of its own where the two plain runs do not have as many lines. A number that happens to be the same in both plain runs counts as fixed, and that can be a running time. Until 1 January 2027 the tool did not ask whether the second run had worked, and it left out every line that changed between the two: `held after 5.2 s` could become `failed after 5.1 s`, and the command still stood under `same`.
- **This guards against accidents, not against a program written to get out.** Run only commands that you trust, on a machine or in a container without credentials. Until 29 December 2026 this page said that the programs "cannot read keys". That promised too much: only six folders of the home were closed, and the keychain gave out passwords ([#4618](https://github.com/DenisSergeevitch/whales2human/pull/4618)).
- **Elsewhere nothing holds them.** The tool then stops unless you add `--unfenced`. Use a container for that.
- **WORK must be new, empty or made by this tool.** The tool writes over files in it and removes folders. It puts a file `made-by.txt` there and refuses, before it writes anything, a folder that holds other files and no such mark. A WORK from before 30 December 2026 has no mark. The tool takes it only if nothing in it is missing. It wants the lists `changed.json` and `inputs.json`, the same input files for each correction, and for each corrected file the published size and all four pairs of digests, which it works out again from the files. In each result it wants every field, the plain run, every run that a correction made necessary, and in each run an entry for every command. If something is missing or broken, or if you have moved the folder, it writes nothing: take a new one. It cannot see whether a program had printed, written or opened more than its result says. It also refuses an older WORK of the three studies that use this tool and leave out runs on purpose: [T-2793](../experiments/one-day-two-names/again.py), [the Mediterranean repeats](../experiments/mediterranean-repeats/again.py) and [the Pacific steps](../experiments/pacific-steps/again.py). A run that breaks off can be started again. The tool then makes anew what was half made: a copy of the repository, a folder of input files or a result. The [sensor](../experiments/fault-audit/audit.py) and [off-whale](../experiments/off-whale-audit/audit.py) audits go by a mark of their own alone, so they refuse their folders from before that day too.
- **One WORK is for one revision, one `--reads` and one `--only`, and a name stands for one set of files.** The tool checks only part of this. For each result in WORK it compares the page, the line where the block starts, the programs that it runs there, in their order, and which of them you asked for. If one of these differs, it refuses WORK and writes nothing. **It compares nothing else, so it does not notice a changed argument, nor a change inside a program or another file of the repository.** The table then shows the old result without a word. A correction that you add runs the new arguments on the old copy of the repository, and is compared with the old plain run. So take a new WORK whenever an argument or a program has changed. Other files under a name that was used before are refused: give them a new name. Until 30 December 2026 the tool refused neither, and the table showed the old results or none.

## Test

| | Same answer as the audit | On files saved again without a change |
| --- | ---: | ---: |
| Sensor faults ([#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)) | 464 of 464 commands | none of 644 commands changes |
| Compass ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)) | 234 of 235 | |

The one that is left is a slip in the table of that audit. The first run had shown six faults of this runner, and the review a seventh: it left out programs without saying so. All are mended, and each has a case in the test. [Details and what is not covered](../experiments/shared-rerun/README.md).

**Near to it:** `tools/recheck.py` in [#2622](https://github.com/DenisSergeevitch/whales2human/pull/2622) by @storozhukkk (open) answers the same issue for a few chosen commands and also checks the printed decision. This one runs all commands of the pages at once and leaves the reading to you.

## Limits

- INPUTS should hold only published files under published names. A few programs refuse a folder with a file they do not know.
- It finds commands in the Markdown pages. A program without a published command is not run, but listed at the start. An argument that names a file or folder of the author's own, such as `S06_NEW`, cannot be filled in: the command ends as `error`, or runs without it and is marked `partly tested`.
- Keep the number types of the published file (`loadmat(..., mat_dtype=True)`): a few programs read a file without scipy and check them.
- A program that takes the hash of an input with another program, such as `shasum`, stops on the corrected file. It is listed under `stops`. To tell such cases apart, add a correction that holds the same files saved again: whatever changes on it is not about the data.
- Two different errors can cancel in one output. `same` is about what is printed, not about every value on the way.
- A program that leaves out a part because an input is missing, and still ends with exit code 0, counts as tested. Read what it prints on the published files.
- Memory: a command that loads a large table needs it for each of the `--jobs`. The runner itself needs little. Until 31 December 2026 it kept the packed repository in memory for the whole run and took 2.6 GB at its peak.
- Standard library only, Python 3.11 or later, as for the rest of the repository. The programs need their own libraries.

## Check from the repository root

```sh
python3 tools/test_rerun.py              # a small made-up repository, less than a minute. Not on macOS: add --unfenced
```
