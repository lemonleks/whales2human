# T-5153 · A small agent learned four table traps from its own mistakes

**A small language model that studied its own wrong SQL queries answered 52, 51 and 53 of 84 new questions about our coda tables. Without study it answered 29.** With a stricter margin for rounding the scores are 49, 48, 50 and 29. Three runs started from nothing, and each wrote down its rules in plain English. The rules did not carry over to other kinds of question. No result about whales.

@AnvarBakiyev · [#5153](https://github.com/DenisSergeevitch/whales2human/pull/5153) · 30 December 2026 · [Plan](plan.md) · [All 188 questions and answers](results.csv) · [The ten rules](rules.csv) · [Check](check.py)

## Before you query these tables

| Table | Trap | What to do | Runs that learned it |
| --- | --- | --- | ---: |
| [S03](../../SOURCES.md#s03-galapagos-codas) | An unused gap is an empty cell: 14,265 of 17,175. SQLite and `float(x or 0)` turn it into 0. The mean fifth gap is 236.6 ms. With empty cells as zeros it is 71.3 ms. | Leave empty cells out of means and minimums. | 3 of 3 |
| [S02](../../SOURCES.md#s02-pacific-codas) | `#N/A` stands for "unknown" in 682 clan and 808 type cells. `COUNT(DISTINCT coda_type)` counts it as one more type. | Leave it out. | 2 of 3 |
| [S03](../../SOURCES.md#s03-galapagos-codas) | `date` is written as 20230215. Subtracting the first date from the last gives 289, not 78 days. | Turn it into a date first. | 1 of 3 |
| [S02](../../SOURCES.md#s02-pacific-codas), [S05](../../SOURCES.md#s05-birth-encounter) | Here an unused gap is 0, not empty: 616,161 and 197,876 cells. A rule written for S03 does not catch it. | Leave zeros out too. | 1 of 3, with little effect |

None of this is hidden, and [corpus hygiene](../corpus-hygiene.md) had already counted the `#N/A` rows. What is new is that an agent found the traps itself, from its wrong answers and a look at the rows. It had a description of the columns and general advice on how to study a mistake, and neither named a trap. We added the first, second and fourth to [known faults](../known-faults.md).

## One of our own questions was wrong

One of the eight new kinds asked how many different whales called in several S05 recordings. We counted each `SegmentWhale` number once per recording. **That number does not name a whale.** [T-88](../../theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test) showed this in this repository, and we read it only after the exam. Run 2 learned our mistaken reading and got 12 of 12 for it.

The numbers at the top leave those 12 questions out. With them, as planned, the scores are 53, 63 and 54 against 30 of 96. All three runs pass the planned conditions either way. Among the 92 other questions, four kinds (`runs`, `longest`, `whale`, `answer`) take the number for a whale as well. Read them as questions about a column, not about animals.

**The lesson is wider than this column: an agent that learns from an answer key also learns the errors of the key.**

## Scores

Correct answers. Every column is the same model on the same questions.

| Questions | No rules | Run 1 | Run 2 | Run 3 | General advice only | Note by hand |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **New kinds, without the wrong one, 84** | **29** | **52** | **51** | **53** | 29 | 53 |
| New kinds as planned, 96 | 30 | 53 | 63 | 54 | 30 | 54 |
| Kinds the runs never studied, 60 | 20 | 20 | 24 | 23 | 20 | 42 |
| Other questions, 32 | 23 | 24 | 25 | 25 | 25 | 24 |

| New kind, 12 questions each | No rules | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: | ---: |
| `gavg`, mean gap in S03 | 0 | 12 | 12 | 12 |
| `grtypes`, coda types of a group | 4 | 4 | 12 | 12 |
| `days`, days between two codas | 2 | 12 | 2 | 2 |
| `least`, codas with at least n clicks | 0 | 0 | 0 | 3 |
| `hclicks`, mean clicks per coda | 0 | 0 | 2 | 0 |
| `gmax`, longest gap in S03 | 11 | 12 | 11 | 12 |
| `group`, codas per group | 12 | 12 | 12 | 12 |
| `whales`, the wrong one | 1 | 1 | 12 | 1 |

On the new kinds, no answer that was right without rules became wrong with them.

### How much the margin for rounding matters

The exam let an answer in whole milliseconds be 1 ms off and an answer with one decimal .11 off. The questions do not say so. The margins were fixed in the program before the exam, but we had left them out of the plan. They are [there now](plan.md#scoring). @DenisSergeevitch found this in review.

| 84 questions | No rules | Run 1 | Run 2 | Run 3 | General advice only | Note by hand |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Margins of the exam | 29 | 52 | 51 | 53 | 29 | 53 |
| Half a unit | 29 | 49 | 48 | 50 | 29 | 50 |

Each run loses the same three answers, all in `gavg`: its query cut the fraction off, for example 250 for 250.709 ms. With half a unit the runs repair 20, 19 and 21 answers and break none, and all three still meet the four conditions. We also left out three S05 rows with a zero between gaps. Putting them back changes no mark.

## What the agent did, step by step

1. It answered 12 questions of one kind and was told the right numbers.
2. If at least three were wrong, it studied up to four of them. It could look at rows of the tables or try a corrected query, one command at a time.
3. It wrote one rule. The program tested the rule on new questions, with and without it, and kept it only if the rule clearly helped and did not spoil other kinds.

The three runs wrote 27 rules and kept ten, 3, 4 and 3. [rules.csv](rules.csv) has all ten, word for word except for stray quote marks at the end. "Repaired" and "broken" count answers on new questions of the same kind, with the rule against without it. "Other kinds" is the check on 33 questions, three of each other kind.

| Run | Kind | Trap | Attempt | New questions | Repaired | Broken | Other kinds, repaired / broken |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | `gavg` | empty cells | 1 | 8 | 8 | 0 | 2 / 0 |
| 1 | `days` | date | 2 | 16 | 13 | 0 | 0 / 0 |
| 1 | `gmax` | empty cells | 1 | 40 | 9 | 0 | 1 / 0 |
| 2 | `grtypes` | `#N/A` | 1 | 16 | 9 | 0 | 1 / 0 |
| 2 | `hclicks` | zeros | 1 | 16 | 7 | 0 | 0 / 0 |
| 2 | `whales` | none, our wrong reading | 1 | 8 | 8 | 0 | 0 / 0 |
| 2 | `gavg` | empty cells | 1 | 8 | 8 | 0 | 0 / 0 |
| 3 | `least` | empty cells | 3 | 40 | 10 | 0 | 0 / 0 |
| 3 | `grtypes` | `#N/A` | 1 | 24 | 12 | 0 | 0 / 0 |
| 3 | `gavg` | empty cells | 1 | 8 | 8 | 0 | 1 / 0 |

Without the `whales` rule run 2 still has three. The counts come from our logs. `check.py` tests that they meet the [conditions for keeping a rule](plan.md#the-learning-loop), but nobody can recount them without the runs.

## How it was made

- **Where:** inside [Extella](https://extella.ai), an agent platform. We are the Extella team, so read this as a report by the makers.
- **Agents:** one agent on DeepSeek-V4-Flash answered the questions, studied its mistakes and wrote the rules. The steps, the tests of rules and the scoring are a program in CSPL, Extella's language for describing such work.
- **Not made on Extella:** Claude Code (Claude Opus 5.6) wrote the questions, the plan, the program and this page.
- **Cost:** 5,067 model calls, $1.52 at the prices we assumed ($0.28 and $1.12 per million input and output tokens), 6 hours 50 minutes for three runs and the exam.
- **What the agent approach added here:** the same model with general advice and no study stayed at 29 of 84. With study it reached 51 to 53, as good as our note by hand, and left rules that a person can read, check or delete.

## What this does not show

- **It did not beat a person.** Our note, written before these kinds of question existed, scored about the same on new kinds and far better on the 60 questions the runs never studied.
- **It needs an answer key.** The agent learns not to repeat a mistake that somebody can already mark. It discovers nothing about whales.
- **A kept rule can be weak.** Run 3 kept a rule for `least` and run 2 one for `hclicks`. In the exam they gave 3 and 2 of 12.
- **The runs learned different things.** Only the mean gap was learned by all three.
- **This was the fourth attempt.** The first two found no convincing learning. After the third, which passed on seven other kinds, we kept the learning program as it was and set this test with new kinds and three fresh runs.
- We chose the kinds knowing the traps. Questions of one kind resemble each other, so we give no p-value here.

## Check it

`check.py` needs only the Python standard library. Without data it recounts the tables above from [results.csv](results.csv). With the three source tables it also works out the right answers to the 96 new questions from the CSV files, without our database or our scoring program.

```sh
python3 -I tools/table-traps/check.py
python3 -I tools/table-traps/check.py --data "$D"    # $D/S02, $D/S03 and $D/S05 hold the files named in SOURCES.md
```

With data it also prints the scores with half a unit of tolerance. Expected last line: `96 right answers recomputed, 0 differ; 672 marks recomputed, 0 differ`.

The learning runs themselves need an Extella account and were not repeated by anybody else. `results.csv` holds totals and averages, no source rows.
