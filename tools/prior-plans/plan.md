# Plan: does a search over plans and open pull requests find the study a new one builds on?

@vectorvp with Claude Code (Claude Opus 5.6) · 31 December 2026 · public before any search result was scored · answers [#5194](https://github.com/DenisSergeevitch/whales2human/issues/5194) by @storozhukkk

**A test of a search tool. It says nothing about whales.**

## Why

[prior_work_scan.py](../prior_work_scan.py) (T-1874, @crimeacs) reads the pages in `discoveries/`, `theories/current/` and `theories/failed/`. It reads no plan and no open pull request. We counted `main` at `7114388b01`:

| | Files |
| --- | ---: |
| Pages that the search reads | 4,024 |
| Plans under `experiments/`, not read | 6,503 |
| of these named `plan.md` | 2,768 |
| of these with no page that links to them or has their name | 1,586 |

[#5194](https://github.com/DenisSergeevitch/whales2human/issues/5194) counted the 2,669 files `plan.md` of an earlier revision. Most others are called `order-plan.md` or the like, so the names matter.

We know the gap from our own work. We had scoped a repeat of [T-2789](https://github.com/DenisSergeevitch/whales2human/pull/2789) while it was an open pull request, because we had searched only the merged pages.

## What will be added

- `--plans` also reads files under `experiments/` named `plan.md`, `plan-2.md` or `something-plan.md`, in any case of letters.
- `--prs FILE` also reads a local snapshot of open pull requests: number, title, link, head commit, time, and the text of their plans. A separate program makes the snapshot. It fetches titles and plans, no code, and runs nothing from a pull request. The search stays offline.
- One study is shown once with all its files. A plan belongs to the page with its name. If there is none, it belongs to the page that links to it, if exactly one does. A pull request belongs to the study whose plan or page it changes. IDs that differ inside a study are shown.
- The output says what was searched, how old the snapshot is, and whether it is missing.
- Without the new options the output stays as it is, byte for byte.

## Cases

[measure.py](measure.py) draws them, nobody picks them. For each plan the first link that leads to a page or plan of **another** study names the parent. The other study may have a page (**with page**) or only plans (**plan only**). From each kind 150 pairs are drawn with seed 5194, no parent twice and no folder of a child twice. If there are fewer, all are taken.

The query is what an author has before the first result:

- **Long:** the text of the child's plan.
- **Short:** its first heading, if at least four words are left.

All links are taken out with their words, and so are web addresses, IDs like `T-123` or `#123`, account names and file paths. The child's own study is left out of the results. A parent counts as **found** if its study is among the first eight.

## What must hold

1. **Plan only, long query:** at least 50% found. The present search finds none of them by construction.
2. **With page, long query:** the share found with `--plans` is at most 5 points below the present search on the same pairs. If it is lower, plans get a list of their own and the old list stays as it was. We measure that version too and say which one we kept and why.
3. **Grouping:** of 40 plans joined to a page, drawn with the same seed, at least 36 belong there when read.
4. **Fixture:** invented files show a study that has only a plan, a plan from an open pull request, a page, plan and pull request shown once, two IDs shown side by side, a missing snapshot told apart from no hit, and an old snapshot marked as old.

Short queries, the open pull requests of the day and the running time are reported without a mark to reach.

## Limits known now

- The first link is a stand-in for the closest earlier study. Some first links lead to a data page or a tool.
- Authors who link a parent tend to use its words. Someone who does not know the parent may use others. So the shares found are likely too high for the case that matters most.
- The plans are on `main` today. The search is not rerun as of the day when each child was written.
- Similar words are a lead. They do not say that two studies ask the same.

## Seen before this plan

The counts above, the file names and how plans link to pages. No rank and no search result of the new or the old search on these cases.

## Added on 31 December 2026, after the score

The exact rule for the names of plans is `(?:.+[-_])?plan(?:[-_]?\d+)?\.md`, in any case of letters. It gives the 6,503 files above, the three patterns in the text give 6,463. The maintainer asked for it. [Counts by name](README.md#which-files-count-as-plans).
