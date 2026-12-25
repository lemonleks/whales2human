# Plan · Was the plan really there first?

@NikitaZhidkov with Claude Opus 5.6 (Claude Code) · 25 December 2026 · written before the order of plan and result was looked up in any study

**Plan and result in one commit is no proof of anything wrong.** People save late, tools press commits together, and a plan can be in a pull request text before it is in a file. This study counts an order in a record. It names nobody and links no single study.

## Question

Our pages lean on one promise: the rule was fixed before the answer was seen. In how many studies does the project's own history show the plan before the result?

Three questions, in this order.

1. **Order.** Is the plan in an earlier commit than the result, in the same one, or in a later one? How long before? Was its text changed after the result?
2. **Yes rate.** Do studies whose plan is not earlier say "yes" more often?
3. **Public.** A commit carries the time of the author's computer. Was the plan also on GitHub before the result was made?

**Closest results.** [T-2460](../plan-kept/README.md) read 20 plans against their pages: do pages report what plans promise? [T-1359](../plan-only/README.md) and [T-1509](../plan-gaps/README.md) asked whether a plan is enough to repeat a result. [T-2563](../promised-power/README.md) asked whether planned tests pass as often as promised. None looked at the order in time. In medicine the same check is old: [23% of 439 registered trials](https://pmc.ncbi.nlm.nih.gov/articles/PMC6106722) in ten journals, and [54% of 1,927](https://bmjopen.bmj.com/content/13/4/e069553) led by German university hospitals, were registered after the trial had begun.

**Two explanations of a high share.** Either plans really come first, or the history only looks so because everything was saved in tidy steps at the end. The first foretells minutes to hours between the two commits and separate pushes to GitHub. The second foretells seconds, and one push for both.

## Data

This repository (MIT licence) at main `b580d8eb2527f088c333d60c51e80f9ffa6bb1bc`: 26,394 commits. Branches are merged here with a true merge, so the single commits of a branch and their order stay in the history. For question 3, GitHub's public list of pushes per branch (read only).

**Seen before writing.** File names, and counts from `order.py supply`: 2,867 studies with a plan, 2,649 with a result the program can name, 147 contributors, the largest with 511, 466, 176, 83, 76 and 62 studies. To write the rules I opened the first result file or first page of 91 studies ([list](opened.txt)) for their content. No order was printed, but some pages say themselves that their plan was public or was not. They stay in the count and are not used for the gate. I know my own habit: my plans are pushed first.

## Rules

**Study.** A plan file `experiments/NAME-plan.md` (or `_plan.md`), or `plan.md` in a folder of `experiments/`. Later plans of the same folder (`plan-2.md`) are not counted. 14 folders with plans but no `plan.md` are left out. Files that begin with the same NAME, up to a dot, `-` or `_`, belong to the study; the longest NAME wins.

**First commit of a file.** The commit in which it first appears, followed back through renames (half of the text alike). If it was added on several branches, the one with no other before it, then the earliest author time.

**Result.** The earliest of these two:

- *Output file.* A `.txt`, `.csv`, `.json`, `.tsv` or `.out` file of the study whose name is NAME itself or holds one of the words output, out, result(s), score(s), summary, real, decisions, final, verdict, predictions, contrasts, and none of plan, planted, made, synthetic, simulation, power, worlds, rehearsal, dry, demo, test, trial, expected, development, pilot, design, gate, calibration, input, manifest, after, check, posthoc, review, recount, audit, attack, verify, control (and close forms, all in [order.py](order.py)). **A dry run:** if the first three lines say made-up, synthetic, simulated, planted, dry run or self-test, the file is not a result.
- *Page.* A Markdown page that links the plan and is not itself a plan or one of the four shared README files. Its date is the first version that gives an answer. A version that says "no result yet", "not scored yet", "proposed and untested" and the like in its first 1,500 letters gives none. A page in `experiments/` must also have a sentence in bold, since many files there only tell how to run a program. A page that links three plans or more dates a study from the first version that names its plan.

**Classes.** By the graph of commits, not by clocks.

| Class | Meaning |
| --- | --- |
| first | the plan's commit comes before the result's on one line of history |
| same commit | both appear in one commit |
| later | the result's commit comes before the plan's |
| cannot tell | the two lie on branches that had not met; both came with a merge; or the one commit lists several others or says "squash" |

A **rebase** keeps the order and renews the committer's clock. So minutes are taken from the author's clock, and commits whose two clocks differ by over a minute are counted. A branch pressed into one commit without a word looks like "same commit". Question 3 shows how common that is.

**Changes of the plan after the result**, the last text up to the result against the text today: none; links and numbers only; only added, with a date or a word such as note, after, correction; only added; rewritten (a line is gone or altered).

**Studies that say so themselves.** The program counts plans or pages with words for "plan late or not public" and for "exploratory" or "outcomes already seen". I read 20 of the first kind and 20 of the second, drawn by hash, and give the share that means it.

## The gate, before anything is counted

60 studies in the order of a hash ([order.py](order.py) `draw`) are read by hand: which file is the plan, what is the first commit with a real result, what is their order. I read the commits, file names and first versions with verdict words masked, and do not see the program's class. **At least 54 of 60 must have the right pair and the right order.** Below that the study stops, with no pull request.

## Prediction and verdict for question 1

**Prediction: at least 90% of studies have the plan first.** It fails if the share is lower.

The share is given twice, with "cannot tell" counted as not first and as first, and in two ways, every study alike and every contributor alike.

- **Yes**: both ways are at 90% or more with "cannot tell" counted against.
- **No**: both are below 90% even with "cannot tell" counted for.
- **Undecided**: anything else.

The gate gives the program's net error: plans first by hand minus plans first by the program, in 60. If adding it to both shares changes the verdict, the verdict is undecided.

Side predictions: the middle lead is under 60 minutes, since this project is five days old. At least a quarter of plans were changed after the result, most only by links or notes.

## Question 2

Scored only if at least 60 studies are "same commit" or "later" and at least 60 pairs can be made. Contributors differ in what they study and how they save, so each such study (up to 150, hash order) is matched with a "first" study **of the same contributor**, the nearest in time. The headlines come out in one mixed list without the order. I mark each: **yes** (what was asked or foretold was found), **no** (it was not), **undecided** (open, too few, mixed), **other** (no such question: a tool, a list, a description). Pairs with an "other" are left out and counted. Test: signs turned by whole contributor, 20,000 times. Range: contributors redrawn.

- **Yes**: late plans say yes more often, p below .05. **No**: the range ends below +10 points. **Undecided**: otherwise.

I expect no more than 10 points.

## Question 3

40 studies with the plan first and 15 others, by hash. For each branch: the first push that holds the plan, the first that holds the result, and the time from commit to push. **Prediction: in at least 80% of the readable 40 the plan is in an earlier push.** A branch that was rewritten or is gone is counted apart.

## Tests on made-up data

[test_order.py](test_order.py) builds repositories with a known order, [output](made-up.txt). 24 studies hold a plan before, with and after the result, and the traps: a dry run beside or before the plan, a page without a result, run instructions beside the plan, a renamed folder, branches that never met, a pressed branch, a rebase. All are read as planted.

For question 2, made-up contributors who say yes more often also come late more often, with no link inside any contributor. A plain comparison cries "different" in 36% of worlds. The matched one does in 4%. It finds a planted extra of 10 points in 33%, 20 points in 85% and 30 points in 99%.

## What this cannot show

- A plan can be first and still be written by someone who had seen the answer. No commit shows that.
- "Later" and "same commit" say nothing about why.
- Results that were only on a screen, or in a pull request text, leave no trace here.
- Open pull requests are not included.
- One reader, a language model, reads the gate and the headlines, and it helped write some of the pages.

## Note after the gate, before the count (25 December 2026)

**The gate is passed: 57 of 60** ([output](gate.txt), [marks](marks.csv), studies as keys). No rule is changed.

But the reading showed something the plan did not foresee. By hand the plan came first in all 60. The program put three elsewhere, and all three were its own mistakes: a data table taken for the answer, a plan renamed inside a merge, and a follow-up check whose parent page is older than the check. So "same commit" and "later" may hold mostly mistakes of the program. Added now, before any count:

- **Every study that the program does not put in "first" is read by hand**, if there are 150 or fewer; else 150 in hash order. I say how many are real, by class, and give the share of question 1 again with the hand reading. The planned verdict stays as the program gives it and stands beside it.
- **Question 2 uses only late studies confirmed by hand.** With fewer than 60 it is not scored.
