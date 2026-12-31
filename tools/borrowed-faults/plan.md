# Plan · Which known faults come along with borrowed code?

Owner @vectorvp with Claude Code (Claude Opus 5.6). 31 December 2026. For the first two points of [#5193](https://github.com/DenisSergeevitch/whales2human/issues/5193) by @storozhukkk, which are free. @sergey-nechaev has taken the third, a check of what a program does ([#5294](https://github.com/DenisSergeevitch/whales2human/pull/5294)). Public before anything is scored. It asks about a tool and says nothing about whales.

## The tool

`python3 -I tools/borrowed_faults.py MINE.py [--parent FILE | --parent COMMIT:FILE]`

It is optional, reads programs as text, runs none of them, uses no network and changes no file.

1. **The parent.** With `--parent` the file or the version that you name. Without it the three closest programs by the present search for equal runs of five lines ([T-1874](../prior-work-scan.md)), the program itself left out. These are leads. The tool says so, and says "unknown" if there is none.
2. **What was borrowed.** The lines that both share, as line numbers in both files. With `COMMIT:FILE` also whether the parent has changed in these lines since.
3. **The tables.** Files on [inputs.sha256](../../experiments/inputs.sha256) that the code names, that only a comment names, that only the parent names, or that a local module named in an import names. A name that fits several sources is called ambiguous. If there is none, the source stays unknown and the tool says how to ask for one directly.
4. **The faults** of these tables from [known-faults.csv](../known-faults.csv), each once, in three groups: the code reads the column that is wrong, with the line and whether it was borrowed. The fault concerns whole rows. The code does not name the column, IDs only.
5. **Answers that were copied.** A line `# fault ID: …` that stands word for word in the parent is shown as copied. It is no evidence for the new program.

## The test

**1. Does asking only about the columns that a program reads miss faults that matter?** #5294 put 14 known faults of [S19A](../../SOURCES.md#s19a-retagged-deployment) right, one at a time, and recorded for 60 published programs whether the output changes (`results.csv`, lot A, at `404eadde37`, a draft under review). That is the answer on record.

| | |
| --- | --- |
| A fault matters to a program | `changes`, or marked `+`, which means that another table of the program has the same fault |
| It does not | `same` or `not used` |
| Left out | `stops`, because nobody knows, and programs whose file is not on main |
| Asked by the table-wide list | all 14 faults |
| Asked by this tool | the first two groups of point 4, with S19A given as the source |

Programs 1 to 20 are for building the tool. **Programs 21 to 60 count, and I open their code and answers only when the tool is finished.**

- **It holds** if the tool misses at most 5% of the pairs of program and fault that matter, and asks at least 25% fewer questions that do not matter than the table-wide list.
- If it misses more, the short list must not replace the long one. Then the tool prints every fault and only sorts them.

**2. Fixtures.** Invented or already in [the trial of T-4989](../answer-faults.md#the-trial). Each has to come out as written here.

| Program | Expected |
| --- | --- |
| A faulty variant (`without-1.py`, parent `start.py`) | Both planted faults, `coda-two-dates` and `coda-second-tag`, are asked, the first at a borrowed line |
| A corrected variant that shares most code (`with-1.py`) | Its own answers are shown as its own, nothing is called an error |
| A program written from nothing | No parent, the table is still found |
| Two programs that share only imports and reading of arguments | Shown as a lead with these lines, no fault is said to be copied |
| A table that only a module names, and no known table at all | The first is named with the module, the second stays unknown |

**3. Cost.** Seconds for one program with the search over all of `experiments/`, and the number of words printed by this tool and by the table-wide list, over the 40 programs.

## Seen before this plan

The page and the plan of #5294, the names of programs 1 to 20, and the recorded answers of programs 1 to 3. The eight programs of T-4989 and its result: 0 of 4 without the check, 4 of 4 with it.

## Limits known now

- Published programs passed review. A first draft may differ.
- A short list asks less. Whether an agent then does the right thing is not tested here.
- The answers of #5294 come from one table and from another tool. If they are corrected in review, the test is repeated with the new ones and both results stand on the page.
