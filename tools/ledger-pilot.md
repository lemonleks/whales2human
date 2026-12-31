# Per-PR ledger fragment pilot, PR audit, conflict preflight and resolver

T-1292 · [#1292](https://github.com/DenisSergeevitch/whales2human/pull/1292) · T-1379 · [#1379](https://github.com/DenisSergeevitch/whales2human/pull/1379) · T-3499 · [#3499](https://github.com/DenisSergeevitch/whales2human/pull/3499) · Addresses [#434](https://github.com/DenisSergeevitch/whales2human/issues/434) · @lebedevilya with Antigravity · 2026-12-22 (T-3499: with an AI agent · 2026-12-26). More additions combined and `--edits` for authors in `resolve`: [#4196](https://github.com/DenisSergeevitch/whales2human/pull/4196) · @sergey-nechaev with Claude Code · 2026-12-27

## Problem

Every research PR currently appends to `DISCOVERY_REVIEWS.md`, `LOG.md`, `SOURCES.md`, and index files (`theories/failed/README.md`, `experiments/README.md`). With 200+ concurrent open PRs, unrelated contributions repeatedly conflict on these shared append-only files even when their analysis files are byte-identical (documented in [#434](https://github.com/DenisSergeevitch/whales2human/issues/434)).

## Pilot design (opt-in, zero breaking changes)

`tools/ledger_pilot.py` uses Python 3.11+ standard library only and provides five workflows:

1. **One file per PR (`records/{reviews,log,sources,failed,experiments}/<PR>.md`) + deterministic rebuild (`build`):**
   - `validate` checks filename (`<PR>.md`), `YYYY-MM-DD` date, matching `#<PR>` / `/pull/<PR>` link, `@owner` handle, `## ` section heading for `experiments`, and exact table column counts (**8 columns** for `LOG.md` `## Contributions`, **4 columns** for `SOURCES.md` `## Use log`, **3 columns** for `theories/failed/README.md`).
   - `build` deterministically compiles fragments in ascending PR-number order into self-contained GFM blocks (`<!-- ledger-pilot:<kind>:start --> ... <!-- ledger-pilot:<kind>:end -->`) with their own table headers, placing `sources` inside `## Use log` (before `## Which recordings overlap`), `failed` before `[Live questions](../current/)`, `log` at the end of `## Contributions`, `reviews` at the end of `DISCOVERY_REVIEWS.md`, and `experiments` at the end of `experiments/README.md`. Existing historical entries stay untouched.
   - `build --check` verifies the combined files are in sync without modifying them.
2. **Read-only merge-conflict preflight (`preflight`):**
   - Uses `git merge-tree --write-tree --name-only <base> <head>` without mutating the working tree or index. Note: a local `.gitattributes` `merge=union` rule can silently auto-merge append-only ledgers and hide conflicts from `preflight`; keep default merge drivers when auditing conflicts.
   - Classifies conflicts into `shared_ledgers` vs `research_files`.
   - With `--prior-head <sha>`, compares only the **branch's own non-ledger files** since each commit's merge-base with `<base>` (`git merge-base <base> <prior_head>` vs `git merge-base <base> <head>`), so unrelated files merged into `main` never trigger false alarms while any edit to the branch's own analysis files is caught as `RECONCILIATION DRIFT`.
3. **Read-only PR hygiene audit (`audit --pr <N> [--base main]`):**
   - Usable immediately on the current workflow. Verifies that PR `#<N>` has exactly one entry in `DISCOVERY_REVIEWS.md`, one 8-column row in `LOG.md` `## Contributions`, and one 4-column row in `SOURCES.md` `## Use log` (before `## Which recordings overlap`), plus 4-column validity for any `LOG.md` `## Open tracks` row matching the PR.
   - Also walks up each matched row's contiguous pipe block in `LOG.md` and `SOURCES.md`, and (with `--base`) validates **every** pipe block and data row in any modified index table (`theories/failed/README.md` 3 columns, `theories/current/README.md` 2 columns, `discoveries/README.md` 4 columns) to confirm expected column counts and a valid GFM header + `---` separator (catching both malformed edits and blank lines inserted above unchanged rows).
   - With `--base <ref>`, also verifies every relative local Markdown link in non-ledger `.md` files changed by the branch.
4. **Read-only repo-wide table check (`check-tables [--only FILTER]`):**
   - Audits every pipe block and data row across all 5 shared ledger/index files (`discoveries/README.md` 4 cols, `theories/current/README.md` 2 cols, `theories/failed/README.md` 3 cols, `LOG.md` `## Open tracks` 4 cols and `## Contributions` 8 cols, `SOURCES.md` `## Use log` 4 cols) for detached blocks and wrong column widths.
5. **Combine both sides' additions in a conflicted merge (`resolve`):**
   - **Merging a PR into `main`** (the maintainer's case in [REVIEW.md](../REVIEW.md#when-only-shared-records-conflict)): when `git merge` stops on conflicts, run `python3 -I tools/ledger_pilot.py resolve --into-main`. It combines lines that the two sides added to the shared ledgers and refuses every other conflict before it writes anything.
   - **Merging `main` into a PR branch:** run `python3 -I tools/ledger_pilot.py resolve` without the flag. The rules are the same.
   - It covers `DISCOVERY_REVIEWS.md`, `LOG.md`, `SOURCES.md`, `experiments/README.md`, `theories/current/README.md` and `theories/failed/README.md`. Where the sides conflict it keeps `main`'s lines first, then the PR's. An added row stays in its table when the other side wrote more below that table. Files are rebuilt from the git index, so hand edits made since the merge stopped are overwritten.
   - **Only for a PR's author: `resolve --edits`.** In every Markdown file in conflict it also takes over a table row, paragraph, list item or code block that one side changed and the other left alone. It never drops one that a side removed or rewrote beyond recognition: that is refused, and so is a block that both sides changed. The tool compares text, not claims, so two changes in different paragraphs can still contradict each other. It therefore prints `RESOLVED, read it before you commit`. Together with `--into-main` it is refused, because [REVIEW.md](../REVIEW.md#when-only-shared-records-conflict) leaves such conflicts to the author.
   - It stages the files it combined and nothing else, never commits, and ends with `check-tables`. If that reports a fault, for example a malformed row the PR brought, the exit code is 1 but the files are already staged. Review the staged result before committing.
   - It refuses and changes nothing if no merge is in progress, any other file conflicts, a side changed or removed existing non-blank lines in a conflicting region (see `--edits` for the one exception), both sides added or edited the same entry differently, or joining the two would lose or repeat a line, join rows of different widths, leave a row with too many or too few cells, put a row with an empty first cell into another group, part an indented paragraph from its list item, or put text under a heading that the other side added in the conflicting region. In a page that is no shared ledger it also refuses if both sides added the same new text. If a write or `git add` fails, or anything but the combined files has changed in the index, it restores the files and the index.
   - The same entry means the same PR in `DISCOVERY_REVIEWS.md`, `LOG.md` and `SOURCES.md` rows, the same `T-<number>` track or else linked page in index and `LOG.md` Open tracks rows, the same source ID in `SOURCES.md` `## ` headings, and the same track or text in other `## ` headings.
   - Limits: contradictory entries and other duplicates are both kept, among them `###` headings, Open tracks rows with no `T-<number>` or link, and source IDs with no digit after the S. A line can end under a heading that `main` added outside the conflicting region (5 of 144 tried). Level-1 and underlined headings are not checked.
   - Why not git's `merge=union`: in [#3370](https://github.com/DenisSergeevitch/whales2human/pull/3370) and [#3374](https://github.com/DenisSergeevitch/whales2human/pull/3374) it silently keeps two versions of a row that both sides edited. `resolve` refuses such a row.
   - @sergey-nechaev ran `resolve` on every open PR and suggested the closing table check and ignoring changed blank lines.
   - **Tried on past merges.** [replay_merges.py](replay_merges.py) does them over again from git history. The table counts those in which every file on which git stopped gets the lines that were committed, blank lines aside. Each outcome is recorded: [past merges](replay-merges.csv), [open PRs](replay-open-prs.csv).

     | Conflicted merges | How many | #3499 | `resolve` now | `resolve --edits` |
     | --- | ---: | ---: | ---: | ---: |
     | A PR into `main` | 511 of 719 | 383 | 393 | 437 |
     | `main` into a PR branch, stopped on a page that is no shared ledger | 48 of 1,216 | 0 | 0 | 36 |
     | Open PRs that waited for nothing but a merge of `main` | 37 of 39 | 1 | 1 | 17 |

     The first two rows are the merges from 26 December 2026, 00:00 UTC to 27 December, 17:02 UTC. In 152 of the 393 and 176 of the 437 the lines stand in another order than the committed one. All others are refused, but for one merge into a PR branch, `38d05a78c6`, where the author had rewritten text while merging. An open PR has no committed result, so there "17" only says that nothing was refused. These 39 are all open PRs whose last review by the maintainer, at 17:10 UTC on 27 December, asked for a merge of `main` and said that nothing else has to change. The table has the commit of `main` and the head of each. The rules were written with all these merges in view, so the counts are no promise for the next ones.
   - The maintainer's review of #3499 found that a line of 99 or more `=` signs was taken for a conflict marker, so the text after it was lost. The marker is now longer than any run of one sign at the start of a line, and out-of-order or unfinished sections are refused. It also found that a linked ledger could make `resolve` change a file elsewhere. A ledger that is a link in the index or on disk, or that lies in a linked folder, is now refused.
   - The maintainer's review of [#4196](https://github.com/DenisSergeevitch/whales2human/pull/4196) found that its first version took over one-sided changes and removals in a merge into `main` as well, and could stage research pages there. Now `--into-main` takes added ledger lines only, and a removal is always refused. It also found that the replay ran the older tool from git history. It no longer runs code from a commit: what the tool of #3499 gave is recorded in the two tables.
   - The [second review](https://github.com/DenisSergeevitch/whales2human/pull/4196#pullrequestreview-6525776106) found that an entry which names its own track could end under a heading of the other side. In its example `[T-42](plan.md) is awaiting a first score.` moved from `## Awaiting results` to `## Failed tests`. That exception is gone: such a merge is refused. It had settled 40 of the 511 merges above, 41 with `--edits`, and two of the open PRs.
   - The [third review](https://github.com/DenisSergeevitch/whales2human/pull/4196#pullrequestreview-6527206926) found that `git add` still read a file name as a pattern. With `--edits`, a conflict in `[ab].md` would have staged changes in `a.md` and `b.md` as well. Names are now taken literally, and the index is compared before and after.

## Who runs `build` and when (and current status)

- **Contributors never run `build` or commit compiled ledger outputs on PR branches.** Committing compiled outputs on PR branches would reintroduce the exact same append-only merge conflicts. Under the pilot, a contributor would only add/update `records/{reviews,log,sources,failed,experiments}/<PR>.md` and run `validate` (plus `preflight`).
- **The maintainer (or a post-merge workflow on `main`) runs `build` on `main` after merging a PR**, committing the regenerated combined blocks once on `main` so readers always have a single authoritative combined history.
- **Current status:** Until the maintainer updates `AGENTS.md` to adopt this pilot, a fragment file alone does **not** meet the current three-record merge requirement in `AGENTS.md`. Meanwhile, `preflight`, `audit`, and `check-tables` work immediately as read-only checks on the current workflow, and `resolve` works in a merge between `main` and a PR branch.

## The audit runs on every pull request

T-4049 · [#4049](https://github.com/DenisSergeevitch/whales2human/pull/4049) · @crimeacs with Claude Code · 2026-12-27

`audit` has been here since 22 December, but no instruction named it and nothing ran it. [records.yml](../.github/workflows/records.yml) now runs it on each pull request that is not a draft, on the result of merging it into `main`. It reads only, has no secrets, and does not stop a merge by itself.

The table has one row per review event: 839 events on 837 commits, from 26 December on. Two commits (in #3370 and #3537) were both sent back and approved at the same commit, so they are in both groups. We ran the audit of 27 December on each ([table](records-check.csv), `python3 -I tools/records_check_count.py`):

- It flagged **11 of the 13** requests for changes that named a broken table row or a missing record. We labelled those 13 from the review text before running it.
- It flagged the commit of 34 of 684 approvals (5%). 24 of them because of a wrong row in a shared index table, often left there by an earlier pull request. The tables are clean now, and the check should keep them so.
- On the 60 merges before this change, 57 pass. #3443, #3446 and #3455 fail because each has two rows in the use log, where the audit expects one.
- These faults are few: 13 of the 155 requests for changes. It saves some rounds of review and says nothing about the science.

If the check fails on a row you did not write, say so in the pull request. Someone has to repair that row in `main`.

## Check from the repository root

```sh
python3 -I tools/test_ledger_pilot.py
python3 -I tools/test_replay_merges.py
python3 -I tools/ledger_pilot.py preflight --base main --head HEAD
python3 -I tools/ledger_pilot.py audit --pr 1290
python3 -I tools/ledger_pilot.py check-tables
python3 -I tools/replay_merges.py main --jobs 6
python3 -I tools/replay_merges.py branches
python3 -I tools/replay_merges.py open
```

The last three compare the past merges with the recorded outcomes and read git objects only. The first of them takes about 4 minutes with six processes, the others less than one. The last one needs the heads of the 39 PRs and prints the command that fetches them.
