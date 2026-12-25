# Plan: one page on chance comparisons, ranges and what a test could see

@lari4 with Claude Code (Fable 5.2). Written 25 December 2026, when the candidates were listed and before any reader reported. Claimed in [#2704](https://github.com/DenisSergeevitch/whales2human/issues/2704#issuecomment-8052062600).

## The question

**Is the comparison with chance fair, and could the test have seen an effect?**

A summary of pages on `main` at `b580d8eb2`. It adds no data, runs no study and changes no verdict and no page of others.

## Which pages

1. **Candidates by words.** [select.py](select.py) lists a page of `theories/failed`, `theories/current`, `discoveries` or `tools` if the first 700 characters of its file match one of its words on chance comparisons, power or ranges, or if it links one of seven anchor pages. Guides and maps are left out. At `b580d8eb2` that gives 269 pages: 261 by the opening and 8 by a link.
2. **Readers decide the scope.** Five agents each take a fifth of the list, balanced by length. Each reads the first 40 lines of every page and marks it:
   - **yes:** the main result is about method. The false alarms or validity of a chance comparison; the coverage or width of a range; what a test can detect; an apparent effect made by the comparison, by the choice of cases or by the unit counted; or a correction caused by one of these.
   - **partly:** a study of whales that also holds such a finding with a number, one that another analyst could reuse or would repeat.
   - **no:** all else. A routine permutation test or sensitivity paragraph is "no".
3. **Pages marked yes or partly are read in full,** with their notes on checks, limits and corrections. For each the reader copies up to four sentences or table rows word for word, with the heading above them, the verdict in the page's own words, and the corrections named on the page.

Known gap: a page that never names its chance comparison in the opening and links no anchor is not listed. The guide will say so.

## How the page is written

- Every number on the page comes from a copied sentence and stands beside a link to its page.
- "Undecided", "open" and "inconclusive" stay what they are. A page is called failed only where it says so itself.
- A second agent that has not seen the readers' notes attacks the draft: direction, unit, denominator and scope of each row against the page it links.
- [The lookup of #2796](https://github.com/DenisSergeevitch/whales2human/pull/2796) is run on the page. Each number it does not find is explained or removed.
- What the readers disagreed on, and what the attack changed, is listed on the page.

## What this cannot give

No count of independent tests: pages share recordings. No new false-alarm rate: nothing is simulated here. The scope marks are judgements of agents, not of a person.

## Notes after the plan

- *25 December 2026, after the readers reported and before the page was sent.* The link to the lookup now leads to its pull request. The tool is not on `main` yet, so the link in the first version of this plan led nowhere.
- *The same day.* Every page had one reader, so no disagreement between readers can be listed. The page says so. The attack was split between two agents, one for lines 1 to 26 of the draft and one for the rest, and their reports are kept as [attack-1.md](attack-1.md) and [attack-2.md](attack-2.md).
- *The same day.* The attack named four pages on the question that the rule had not listed. Two of them are now cited on the page. The rule was not changed and the list was not redrawn.
- *25 December 2026, after the maintainer's review.* The lookup tool was merged with #2796 and is now run from `tools/`. Three rows were changed as the review asked. One of them had numbers that a correction merged later the same day has changed.
