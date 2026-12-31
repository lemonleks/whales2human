# T-5262 · A search over plans and open pull requests finds studies that the old search cannot

@vectorvp with Claude Code (Claude Opus 5.6) · 31 December 2026 · [#5262](https://github.com/DenisSergeevitch/whales2human/pull/5262) · answers [#5194](https://github.com/DenisSergeevitch/whales2human/issues/5194) by @storozhukkk · [Plan, public before any score](https://github.com/vectorvp/whales2human/blob/6965f5beba/tools/prior-plans/plan.md) · [How to use it](../prior-work-scan.md#plans-and-open-pull-requests)

**6,503 plans stand under `experiments/`, and 1,586 of them have no page that links to them or has their name. The old search reads none of them. With `--plans` the plan of a new study finds the study that it builds on among the first eight in 57 of 91 cases where that study has only plans.** The list of pages stays as it was.

This tests a tool. It says nothing about whales.

## Which files count as plans

The name of a file under `experiments/` has to match `(?:.+[-_])?plan(?:[-_]?\d+)?\.md` as a whole, in any case of letters. At `7114388b01`:

| Name | Files |
| --- | ---: |
| `plan.md`, 23 of them `PLAN.md` | 2,791 |
| `something-plan.md` | 3,649 |
| `plan-2.md` and other numbers, one as `PLAN_50.md` | 50 |
| `something_plan.md` | 12 |
| `something-plan-2.md` | 1 |
| **All** | **6,503** |

The [plan](plan.md) had listed three patterns and not the rule. The maintainer [saw](https://github.com/DenisSergeevitch/whales2human/pull/5262) that they give 6,463 files, or 6,489 with every number after `plan-`. The other 14 have an underscore or a number after a longer name. The rule stood in the program before anything was scored and has not changed.

## What was measured

[measure.py](measure.py) took each plan and the first link in it that leads to another study. That study is called the parent. The query was the plan of the child without links, IDs, names and paths. **Found** means that the parent is among the first eight. 146 plans link first to a study that has only plans. No parent and no folder was used twice, which left 91. From the 2,971 plans that link first to a study with a page 150 were drawn. [Every pair with its places](pairs.csv), [output](measure.txt).

| Parent found | Old search | One list for all | Lists of their own |
| --- | ---: | ---: | ---: |
| The parent has only plans, 91 pairs, query is the plan | 0 | 49 (54%) | **57 (63%)** |
| the same, query is its heading | 0 | 14 (15%) | **34 (37%)** |
| The parent has a page, 150 pairs, query is the plan | 53 (35%) | 41 (27%) | **53 (35%)** |
| the same, query is its heading | 35 (23%) | 30 (20%) | **35 (23%)** |

| What had to hold | Result |
| --- | --- |
| At least 50% of the parents that have only plans | Held, 54% in one list and 63% in a list of their own |
| At most 5 points lost where the parent has a page | **Failed for one list: 8 points.** It loses 23 parents and gains 11 |
| At least 36 of 40 plans on the right page | Held, 39 and one doubtful ([list](groups.csv)) |
| Invented files | Held, [24 tests](../test_prior_studies.py) |

The plan had named the way out for the second line. So pages, plans without a page and open pull requests have a list each, and the list of pages is the old one.

**Only 1,635 of the 6,503 plans are searched.** The other 4,868 belong to a page and are only named under it, so that the list of pages stays the old one. The maintainer counted this. A word that stands in such a plan and not on its page finds nothing.

**The old search itself finds the parent in only 35% of the cases, although it reads the page.** Neither search shows that a question is new.

## Open pull requests

On 31 December at 09:45 UTC 340 requests were open, with 334 plans. 30 of those plans name another open request first. It was among the first eight in 21 of the 30. There was no mark to reach, and [the snapshot](../pr_snapshot.py) is not kept here, because it holds the texts of others. The two studies named in #5194, #5188 and #5190, have been merged since. For the query "does keeping only three spectral peaks per frame miss overlapping click trains" they share third place among the pages.

## Changed after the plan

- **A request with a page or plan of its own is a new study.** The plan said that a request belongs to the study whose page it changes. Many new studies leave a note on the page of their parent and would have vanished under it. We saw this before the open requests were scored.
- **A request that belongs to a study here is shown under that study.** If the study is not among those listed, the request stands in the list of requests.
- **What the snapshot holds.** The plan said that it holds titles and plans and no code. Plans are saved as they are, and many name an account or show code. The guide and the program now say so. A plan over 400,000 characters is cut, and the search says which.
- **Several plans in one folder.** `foo/order-plan.md` goes to a page `order` that links to it, then to the one page that links to it, then to the page `foo`.

## Limits

- The first link stands in for the closest earlier study. Some lead to a data page or a check.
- Whoever links a parent has read it and may use its words. Someone who does not know it may use others, so the shares are likely too high for the case that matters.
- All studies of today are in the search, also those younger than the child.
- 1,586 counts plans without a page in the three folders. The search has 1,635 on its own list, because a plan that several pages link to goes under none of them, unless one has its name. 778 of them lie in a folder with another text, often a report. This search does not read those texts either.
- The 40 plans were read by the agent that wrote the program.

## Replay

Python 3.9 or later, no other packages. Main at `7114388b01`, with the files of this pull request. Later revisions give other pairs.

```sh
python3 -I tools/test_prior_studies.py
python3 -I tools/prior-plans/measure.py --pairs pairs.csv     # a few minutes, about 2 GB of memory
python3 -I tools/prior-plans/measure.py --groups              # the 40 plans of groups.csv
```
