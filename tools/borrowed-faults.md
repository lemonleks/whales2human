# T-5323 · Which known faults come along with borrowed code?

**Optional. `tools/borrowed_faults.py` names the program that yours resembles, the lines they share, the tables behind them and the [known faults](known-faults.md) of these tables, sorted by the columns that your code reads.** A shorter list was the aim. It failed its test: cut to these columns, the list missed 13 of 247 faults that matter to 40 published programs, 5.3% where 5% was allowed. So the tool sorts the faults and leaves none out.

@vectorvp with Claude Code (Claude Opus 5.6) · [#5323](https://github.com/DenisSergeevitch/whales2human/pull/5323) · 31 December 2026 · for the first two points of [#5193](https://github.com/DenisSergeevitch/whales2human/issues/5193) by @storozhukkk · [Plan, public before any score](https://github.com/vectorvp/whales2human/blob/c524e59f81/tools/borrowed-faults/plan.md). It is a tool and says nothing about whales.

## Use it

```sh
python3 -I tools/borrowed_faults.py experiments/mine/score.py                                        # looks for programs that yours resembles
python3 -I tools/borrowed_faults.py experiments/mine/score.py --parent experiments/x.py              # better: name the one you started from
python3 -I tools/borrowed_faults.py experiments/mine/score.py --parent 1a2b3c4d:experiments/x.py     # in the version you took
python3 -I tools/borrowed_faults.py experiments/mine/score.py --source S19A                          # if the code does not name its table
python3 -I tools/borrowed_faults.py ../draft/score.py --folder ../draft                              # modules outside the repository, only where you allow it
```

It reads programs as text, runs none, needs no network and writes nothing. Python 3.9 or later, about 5 seconds.

**What your code names is opened only inside this repository,** or inside a folder that you allow with `--folder`. Links are followed before this is decided. The search for a parent opens no link that leads out of `experiments/` either. The tool names the paths to programs that it did not open for this reason.

| It shows | How to read it |
| --- | --- |
| **Parent** | Without `--parent` up to three programs with equal runs of five lines, by the [search of @crimeacs](prior-work-scan.md). A lead and no proof that anything was copied |
| **Lines** | Yours that also stand there. With `COMMIT:FILE` also which of them the parent has changed since. That can be a correction that you lack |
| **Tables** | Files on [inputs.sha256](../experiments/inputs.sha256) that your code, a module it imports, only a comment or only the parent names. A name that fits several sources is marked. If there is none, the table is called unknown |
| **Faults** | First those in columns that the code reads, with the line and whether it was borrowed. Then those of whole rows. Last those whose columns the code does not name |
| **Answers** | Lines `# fault ID: …` of your program. If the parent has the same line word for word, it is called copied |

To see what a fault does to your numbers, try invented rows, for example one date in two spellings and one call twice. For S19A the open [#5294](https://github.com/DenisSergeevitch/whales2human/pull/5294) by @sergey-nechaev does this with the whole table.

## The test

#5294 put 14 faults of S19A right, one at a time, and recorded for 60 published programs whether the output changes. I built the tool with programs 1 to 20, [froze it](https://github.com/vectorvp/whales2human/commit/6227adaba2) and then scored programs 21 to 60 once. [All numbers](borrowed-faults/score.txt).

| Asking only about columns that the code reads, and about whole rows | Programs 1 to 20, building | Programs 21 to 60, these count | Had to be |
| --- | ---: | ---: | ---: |
| Faults that matter and are not asked | 1 of 127, 0.8% | **13 of 247, 5.3%** | at most 5% |
| Questions that do not matter, instead of all | 58 of 126, 54% fewer | 117 of 232, 50% fewer | at least 25% fewer |

**It does not hold.** The plan said what follows then: print every fault and only sort them.

*Looked at after the score, decides nothing.* A `+` in the records of #5294 means that another table of the program has the same fault. Then it counts as one that matters, whatever happens to the output when S19A alone is put right.

| Putting the fault right in S19A alone | Pairs that matter | Missed |
| --- | ---: | ---: |
| changes the output | 175 | 3 |
| changes nothing, but there is a `+` | 52 | 9 |
| stops the program, so nobody knows, but there is a `+` | 20 | 1 |

- **The plan had not said which goes first where a program stops and has a `+`.** The count above takes the `+`. Without any program that stops 12 of 227 are missed, 5.3% again, so the answer does not hang on it. The one missed is `coda-loudness-label` in [early-arrival/primary.py](../experiments/early-arrival/primary.py). Found in review.
- The three misses where the output changes are all `coda-shared-click`, for which the list names the intervals between clicks. Two of these programs read `Duration`, which follows from the intervals, and one copies whole rows into a new table.

**Sorting saves little reading.** For the program in the middle the first two groups have 984 of 1,120 words. The faults of whole rows are asked every time.

**The search for a parent found a lead for 3 of the 40 programs,** and a table for 37. Nobody recorded what these programs were started from, so this does not say how many parents it overlooked. Name the parent if you know it.

The five fixtures of the plan came out as written there, together with others in [23 tests](test_borrowed_faults.py). On the faulty variants of [T-4989](answer-faults.md#the-trial) both planted faults are asked, the two spellings of a day at a borrowed line.

## What it cannot see

- **A fault that nobody has listed,** and tables that are not on inputs.sha256.
- **A module outside the repository** that you did not allow. The search for a parent looks through `experiments/`, or where `--against` points, and says how many programs a partial checkout lacks there.
- **A column reached by its number,** or under a name that is put together or comes from a file.
- **Whether an answer is true.** It never says that a program is right.
- **Whether it helps.** No agent has worked with it. The trial of T-4989 compared the full list with none.
- The answers on record come from one table and from a request that is still under review. If they change, the test is repeated and both results stand here.

## Check it

```sh
python3 -I tools/test_borrowed_faults.py
git fetch origin pull/5294/head
git show 404eadde37:experiments/try-faults/results.csv > ../results.csv
python3 -I tools/borrowed-faults/score.py ../results.csv --each            # a second. Expect 13 of 247 and DOES NOT HOLD
python3 -I tools/borrowed-faults/score.py ../results.csv --cost            # a minute
```
