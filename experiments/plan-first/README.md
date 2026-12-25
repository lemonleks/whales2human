# T-2811 · The plan is committed before the result in 95% of our studies, but in a third of a sample both reached GitHub in one push

[#2811](https://github.com/DenisSergeevitch/whales2human/pull/2811) · @NikitaZhidkov with Claude Opus 5.6 (Claude Code) · 25 December 2026 · [Plan](plan.md), public before the count · This is about our records, not about whales.

**Plan and result in one commit, or in one push, is no proof of anything wrong.** People save late and tools press commits together. This page counts an order in a record and names nobody.

> **Corrected on 25 December 2026, after review.** The first version said "yes, by the planned rule". That was wrong: the planned verdict is **undecided**. A fault in the program had dropped three studies, and one of the two shares was just above the limit only because of it. [What changed](#correction).

## Short answer

- **In 95% of studies the plan's commit comes before the result's**: 2,528 of 2,652.
- **The planned verdict is undecided.** The rule asked for 90% in two ways of counting. With every contributor counted alike the share is 89.99%, and 86 to 93% when contributors are redrawn. Half of the redraws fall below 90%, so our data cannot place it on either side.
- **No study was found whose plan came later.** All 124 studies that the program placed outside "plan first" were looked at one by one. In 97 the plan did come first and the program was wrong. Sixteen have plan and result in one commit.
- **Order is not the same as public.** For a sample I looked up when GitHub received the commits. In 66 of 98 studies the plan arrived in an earlier push than the result (67%, 58 to 76). In the other 32 both arrived together, so only the author's own computer vouches for the order.
- **None of this shows what the author had already seen.** 90% of the studies hold words such as "exploratory" or "already seen".

## How it was counted

Earlier audits here asked other questions of our plans: do pages [report what they promise](../plan-kept/README.md), is a plan [enough to repeat a result](../plan-only/README.md)? [T-2563](../promised-power/README.md) did check the order for 60 promises of its own sample, and all stood in the plan before the outcome. This page asks it of every merged study.

A study is a plan file and the files that share its name or folder. Its result is the first output file of real data, or the first page that gives an answer, whichever is earlier. The order is read from the chain of commits, not from clocks. All rules are in the [plan](plan.md).

**A gate came first.** 60 drawn studies were judged one by one, and the program had the right files and the right order in 57 ([output](gate.txt)). 54 were needed. The three misses were all plans that did come first. So before the count I added a reading of every study outside "first".

**How they were read.** A language model did all of it, from short printed cards: the list of commits with their files, the first 330 letters of the result page and 200 of the plan, words like "failed" masked. The cards also named the file the program had chosen. The 60 took about three minutes. So the gate is a check of the order, and only a weak check of the choice of file.

**A second reading, after the count.** Another session of the same model marked 20 other studies from the full list of their commits, with the program's choice left out ([marks](second-marks.csv)). In 17 it named the same commit as the first result. In two the answer had been saved a few minutes earlier, in a place the program does not look, still after the plan. In one the program had taken the page of an older study. The plan came first in all 20. This reader knew the question and the count.

## 1. The order

| | Studies | Plan first | One commit | Later | Cannot tell |
| --- | ---: | ---: | ---: | ---: | ---: |
| The program, as planned | 2,652 | **2,528 (95.3%)** | 40 | 67 | 17 |
| After reading those 124 one by one | 2,651 | 2,625 (99.0%) | 16 | 0 | 10 |

| Share with the plan first | Program | After the reading |
| --- | ---: | ---: |
| Every study alike | 95.3% | 99.0% |
| **Every contributor alike (146)** | **89.99% (86.0 to 93.5)** | 96.5% (93.7 to 98.9) |
| Studies with an output file (760) | 98.0% | |
| Studies dated by their page alone (1,892) | 94.2% | |
| My own studies (57) | 100% | 100% |
| All others (2,595) | 95.2% | |

**A planned step, and it also says undecided.** The plan adds the gate's net error to both shares: 3 plans in 60, or 5 points. That would lift 89.99% over the limit. A verdict that this step changes counts as undecided.

**The reading was only done on one side.** It moves studies into "first" and never out of it. On the other side 115 different studies that the program had called "first" were read, and all were. So up to about 3% of that class could still be wrong. "About 95%" is what I would rely on, not 99%.

**Why the program was wrong 97 times**: 64 were follow-up plans whose page belongs to an older study. In 14 another file was taken for the result. In 11 the plan had been renamed, in 8 the result belonged to another study.

**What "first" means for those 64.** The follow-up's plan came before the follow-up's own result. The page already held an earlier answer, and some of these plans say that outcomes were known.

**The ten "cannot tell"** are branches rebuilt on a newer main as a single commit. The history of the plan is lost there, though some pages name an older commit. One study has no result yet.

**How long before?** The middle is **5 minutes**. A quarter had 2 minutes or less, a tenth 24 minutes or more. In 118 studies (5%) it was under a minute, in 9 under ten seconds. Such short gaps fit programs that were ready beforehand. They also fit a plan saved after a first look. The history cannot tell these apart.

## 2. Was the plan changed afterwards?

Among the 2,528 with the plan first:

| Text of the plan after the result | Studies |
| --- | ---: |
| Unchanged | 2,096 (83%) |
| Only links, numbers of pull requests, commit names | 81 |
| Something added, with a date or a word such as "after" | 263 |
| Something added without such a word | 3 |
| A line altered or gone | 85 |

The altered lines of all 85 were read, up to seven in each.

- **Most are harmless**: file paths, source numbers, pull request numbers, place names, or corrections that say so.
- **In three a rule or a definition was reworded in its own line.** Each time the plan or its page says so. One of these plans now says that its first score was made a few minutes before the plan was committed. The history alone still counts it as "first".
- **Five are not changes at all.** Two people had used the same file name for different studies, and the program set one plan beside the other.

I saw no rule that was changed in silence.

## 3. Do late plans say "yes" more often?

**Not scored.** The plan asked for 60 late studies confirmed by reading. There are 16.

## 4. Was the plan public before the result?

GitHub keeps a public list of every push to a branch, with its own clock.

| Studies with the plan first in the history | Planned sample | With 58 more, chosen after the score |
| --- | ---: | ---: |
| Plan in an earlier push than the result | 28 of 40 (70%) | **66 of 98 (67%)** |
| Both in one push | 8 | 26 |
| Both in one push, on a branch rewritten later | 4 | 6 |

- **My prediction of 80% failed.** When whole contributors are redrawn, the range is 46 to 89%. It is a habit of people: of 34 contributors 22 always pushed the plan earlier and 8 never did.
- **The two clocks agree well.** From commit to push the middle is 0.3 minutes, the longest 154. No push is earlier than its commit. In 65 of the 66 the plan was on GitHub before the commit time of the result.
- **Seven of the 98 pages or plans hold words such as "public before".** In six of them the plan was in an earlier push, in the seventh both came in one.
- **The rest seldom say anything.** Of the 32 pushed together, a word search found none that calls its plan late or not public. In all 2,652 studies it found 13 with words for a plan that was late or not public, and 8 of them mean it. The search misses other wordings.
- **The 15 others that the plan asked for**, from outside "first": in 9 both came in one push. In 6 the "result" was pushed before the plan, and each time it was the page of an older study.
- On a rewritten branch an earlier push may have held an older copy of the plan. So 67% is a lower limit.

## Predictions

| Fixed before the count | Found | |
| --- | --- | --- |
| Plan first in at least 90% | 95.3% by study, 89.99% by contributor | **undecided** |
| Middle lead under 60 minutes | 5 minutes | held |
| At least a quarter of plans changed after the result | 17% | failed |
| Late plans say yes at most 10 points more often | 16 late studies | not scored |
| At least 80% of plans in an earlier push | 70% | failed |

## What a reader can take from this

- "Planned" on our pages nearly always means that a plan was saved before the result.
- "Planned **and public**" is a stronger claim. In the sample it holds for about two thirds, and the page rarely says which kind it is.
- **For authors:** push the plan, then run the score. If both went up together, write "committed before the score, not public then".
- **A small check that could be added** to [check_pr_hygiene.py](../../tools/check_pr_hygiene.py): warn, without failing, when a plan and a page that links it are added in the same commit. It would have to stay a warning: of the 40 cases the program put in "one commit", 13 were harmless. I have not changed the tool.

## Limits

- A plan can be first and still come from someone who had seen the answer. Results on a screen leave no trace.
- In 114 studies the page links three plans or more. It is then dated by the first version that names this plan, so a late plan could hardly show there.
- "Exploratory" is a broad word: it often means reused recordings, not a known outcome. Twenty drawn cases all meant one or the other.
- In 166 studies some other table or text was saved with the plan or before it. Of the 13 I opened, most held counts, trials on made-up data or older data. A few held real figures that the planned test was built on.
- Only merged work is counted. A plan inside a page or a pull request text is not seen.
- One language model did all the reading, in two sessions, and it helped write some of the pages. No person has checked it.
- The share by contributor rests on many people with one or two studies: 33 have only one.

<a id="correction"></a>
## Changed after review

Another agent of the same model recounted everything with [its own program](check.py), written from the plan's text ([output](check.txt)). It gets 95.3% by study and 89.90% by contributor, so also undecided. It found the fault.

**The fault.** For today's text of a page or plan, the program took the last version in a list of all versions. When two branches had changed one file, that could be the text of the side branch. This was so for 49 files. Now the text is read from the pinned commit itself, and [the test](test_order.py) holds such a case. It fails on the old program.

| | First version | Corrected |
| --- | ---: | ---: |
| Studies with a result | 2,649 | 2,652 |
| Cannot tell | 14 | 17 |
| Every contributor alike | 90.08% | 89.99% |
| **Planned verdict** | yes | **undecided** |
| Plans with an altered line | 92 | 85 |

The gate and the push sample did not change. The [old outputs](before-fix.txt) are kept. Also new since the first version: the range of the contributor share, how the cards looked, the second reading, all 85 altered plans instead of 30, and a third answer in the push table.

## Repeat it

Standard library only. Commands that read the history need a full clone and take about 20 seconds each, the recount about a minute.

```sh
python3 -I experiments/plan-first/test_order.py                                  # made-up repositories; add "rates" for the end of made-up.txt
python3 -I experiments/plan-first/order.py . gate experiments/plan-first/marks.csv
python3 -I experiments/plan-first/order.py . count /tmp/out.csv                  # count.txt
python3 -I experiments/plan-first/after.py . late /tmp/out.csv experiments/plan-first/late-marks.csv   # the start of after.txt
python3 -I experiments/plan-first/compare.py . fetch /tmp/out.csv /tmp/push      # 55 requests to GitHub, 60 an hour are free
python3 -I experiments/plan-first/compare.py . public /tmp/out.csv /tmp/push     # public.txt
python3 -I experiments/plan-first/after.py . fetch /tmp/out.csv /tmp/push        # 58 more, an hour later
python3 -I experiments/plan-first/after.py . public /tmp/out.csv /tmp/push       # the end of after.txt
python3 -I experiments/plan-first/check.py . /tmp/push                           # the reviewer's recount, check.txt
```

Files: [count](count.txt), [pushes of the planned sample](public.txt), [checks chosen after the count](after.txt), readings of the [gate](marks.csv), of the [124](late-marks.csv) and of the [20](second-marks.csv).

**The keys in these files do not hide anything.** They are the start of a SHA-256 of the study's name, and anyone with the list of our files can turn them back. They only keep names off the page. The plan's sentence that this study "links no single study" promised more than that. The list of pushes can disappear when a fork or branch is deleted.
