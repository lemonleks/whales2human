# T-2796 · Do the numbers of a question guide stand on the pages linked beside them?

**[A read-only lookup](check_guide_numbers.py) finds 377 of 394 numbers of the five question guides on a file linked on the same line. The other seventeen are not errors.** It also measures itself: with its last digit raised by one, a number would still be "found" in 68% of cases with one or two digits and in 30% of longer ones. So it is a first pass that finds lost links, and it cannot replace a second reader.

@lari4 · [#2796](https://github.com/DenisSergeevitch/whales2human/pull/2796) · by Claude Code (Fable 5.2) · asked for in [#2704](https://github.com/DenisSergeevitch/whales2human/issues/2704) by @AndreyBobrov, whose [count.py](../experiments/listener-summary/count.py) of [#2703](https://github.com/DenisSergeevitch/whales2human/pull/2703) first did this lookup for one guide

A tool. No recording was read, no result was rescored and no guide was changed. Exploratory: the rules below were settled while looking at these five guides, at `1c077dd60`. Two of the guides were then rewritten on `main` by [#2737](https://github.com/DenisSergeevitch/whales2human/pull/2737). The counts here are for `6b00e8d6d`. No rule changed with that merge. Rules did change [after a review](#changed-after-review-25-december), which left these counts as they were.

**Two earlier checks look numbers up too.** [T-2244](../experiments/discovery-numbers/README.md) by @makifag ([#2244](https://github.com/DenisSergeevitch/whales2human/pull/2244)) looked up the numbers of 21 discovery pages in what their commands print, and it already measured how often an altered number is still found. Its open track asks for the same check on pages of `theories/current`. This tool does another lookup there: it sets a guide beside the pages it links, not beside the output of a program, so that track stays open. [T-2625](../experiments/stale-quotes/README.md), also by @makifag ([#2625](https://github.com/DenisSergeevitch/whales2human/pull/2625)), searches quoting pages for numbers that the quoted page no longer prints. The rules below are this tool's own, so its shares cannot be set beside theirs.

## Use it

Python 3.11 or later, from the repository root. No packages, no network, no datasets. It takes under a second.

```sh
python3 -I tools/check_guide_numbers.py                  # the pages linked under "Start with a question"
python3 -I tools/check_guide_numbers.py PAGE.md          # your draft
python3 -I tools/check_guide_numbers.py --all            # also rounded numbers, numbers without a linked file and links not read
python3 -I tools/check_guide_numbers.py --chance         # what a found number is worth, see below
python3 -I tools/check_guide_numbers.py --strict         # exit 1 if a number is not found or a link does not lead where it says
python3 -I tools/test_check_guide_numbers.py             # tests on a made-up guide
```

Each line of the output names a number, its line in the guide and the files where it was looked for. If files linked elsewhere in the guide hold exactly this number, up to three of them are named, and "and 4 more" says how many are left out. A file that holds more of the numbers missing on that line is named first. A file that holds the number only as a longer one that rounds to it is not named.

The tool exits with 2 when it cannot start: a page that is not a file of this repository, or an index whose table under "Start with a question" links no page.

## The five guides

The pages linked in the table of [Start with a question](../theories/current/README.md#start-with-a-question). [Output](../experiments/guide-numbers/output.txt) of the fourth command above, at `6b00e8d6d`.

| Guide | Numbers looked up | Found | Found rounded | Not found | Links to files here |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Pause](../theories/current/pause-summary.md) | 109 | 98 | 3 | 8 | 63 |
| [Joint starts](../theories/current/joining-summary.md) | 144 | 118 | 20 | 6 | 74 |
| [Coda choice](../theories/current/coda-choice-summary.md) | 33 | 33 | 0 | 0 | 30 |
| [Movement and hunting](../theories/current/listener-summary.md) | 103 | 98 | 2 | 3 | 70 |
| [Listener map](../theories/current/listener-map.md) | 5 | 5 | 0 | 0 | 9 |
| **All** | **394** | **352** | **25** | **17** | **246** |

- **All 246 links lead to a file and, where they name one, to a heading on it.** None leads to a folder, a picture or a file over 5 MB.
- **Not looked up:** 92 years and days of a date, and 165 numbers on lines without a linked file. 86 of those are on the listener map, which gives its numbers in tables without links.
- **28 links were set aside.** They lead to `SOURCES.md` or `experiments/README.md`, which hold so many numbers that nearly any number is found there.

## The seventeen, read by hand

| Guide, line | Numbers | What they are |
| --- | --- | --- |
| Pause, 45 | 7, 36%, 58, 92%, 76% | Results of a simulation run on GitHub, linked on the same line. The tool does not open addresses outside the repository. The page linked beside them, T-901, does not hold them. |
| Pause, 16 | 0.68, 0.43, 1.06 | The cell for the tags of 2018 has no link. The only link of the row belongs to the cell for 2014 to 2016. The three numbers stand on [T-738](../theories/current/own-cycle-2018.md), linked on line 27. |
| Joint starts, 15 | 2.10, 1.51, 2.89 | The same: a cell for 2018 without a link. They stand together on [the May 2018 holdout of T-737](../theories/current/may-wearer-join.md), linked on line 32. |
| Joint starts, 18 | 1.40, 1.65, 0.76 | The same. They stand on [T-493](../theories/current/may-join.md), linked on line 62. |
| Movement and hunting, 69 | 318, 208, 110 | Sums. The [failure map](../theories/failure-map.md) has 162 pages on movement and 46 on hunting, together 208. The 110 are the guide's own count, and 318 is both. `count.py` leaves this line out by hand. |

On the sixth number of the pause line, 4%, the tool is wrong the other way. It calls it found, because T-901 has a 4 somewhere.

**Before #2737,** at `1c077dd60`, the same rules gave 284 numbers and eleven not found: the five of the pause line, the three of line 15 and the three sums. The two rows with a new link, lines 16 and 18, brought the other six.

## What a found number is worth

Two measures, printed by `--chance`. The first asks how often a number is found on a file that the guide links on another line, where it has no business. The second raises the last written digit by one (9 becomes 0) and looks the number up on its own line again.

| | Found on a file of another line | Still found with the last digit raised by one |
| --- | ---: | ---: |
| Numbers of one or two digits, such as 7, 36% or 0.05 | 4,144 of 8,571 (48%) | 167 of 247 (68%) |
| Numbers of three digits or more, such as 254 or 2.54 | 770 of 4,788 (16%) | 44 of 147 (30%) |

So with its last digit raised by one, more than half of the numbers would still pass, 211 of 394. A found number of one or two digits says next to nothing. A longer one is some evidence that the link is right. Before #2737 the last column was 64% and 21%.

**This is one slip for each number, not every slip of one digit.** A recount with the same lookup, which the tool does not print, gave less for other slips: 196 of 394 with the last digit lowered by one, and 1,723 of 3,546 (49%) over all nine wrong last digits. A digit changed in another place was not counted here.

## The rules

- **A line** is one line of the file: a paragraph, a table row or a list item. Fenced code is left out, and so is text between backticks. A fenced block ends as Markdown ends it: on a fence of the same character, at least as long as the opening one, with nothing after it. A second ` ```sh ` inside an open block is code.
- **A linked file** is a link on that line to a file inside the repository, with any ending. The whole file counts, not only the part under the heading named. Links to addresses with a scheme and to the guide itself are passed over and not counted.
- **A link that does not lead where it says** goes to a missing file, to a file outside the repository or to a heading that the page does not have. It is listed and counts for `--strict`. A missing file and a file outside are not read. A page with a wrong heading is read.
- **A link that is not read** goes to a folder, to a file that is not text, such as a picture, to a picture in `.svg`, or to a file over 5 MB. It leads where it says, so it is counted apart, listed only with `--all` and does not count for `--strict`.
- **A ledger is not used:** a file with more than 1,000 different numbers. Among the 135 files these guides link, two are over it at `6b00e8d6d` (`experiments/README.md` with 11,764 and `SOURCES.md` with 1,420). The next has 446.
- **A number** is written with digits, with or without sign, thousands commas, decimals and %. A dash or hyphen between two numbers makes a range of two numbers. The words of a link count, its address does not.
- **Not a number:** digits inside a word or an ID (`T-1402`, `sw14_119a`, `#2704`, `091a`, `2nd`), a longer dotted number (`3.11.1`), digits joined by a colon, which is a time of day (`14:36:04`) or a ratio (`3:1`), a date written `2026-12-24` and the mark of a numbered list.
- **The mark of a numbered list** is digits, a dot or a bracket and a space at the start of a line, where Markdown would begin a list item: at the start of the file, after an empty line, a heading or a fenced block, when the number is 1, or when it is the next number of a numbered list that is open at the same indentation. A list stays open until a heading, or until a line that starts at the margin after an empty line and is no item. Anywhere else such digits are a number: a sentence that wraps before `1390) are joined` keeps its 1390.
- **On a linked file** the same three rules hold, with three differences. Code counts, fenced or between backticks: on a study page it is often the evidence itself. The mark of a numbered list is left out only on a Markdown page and only outside fenced code. In a `.csv` file a comma separates cells, so `87,254` is 87 and 254, and a quoted cell `"1,944"` is one number. In every other file a comma between digits groups thousands.
- **Not looked up:** a whole number from 1900 to 2099 without comma, sign or %, taken for a year, and a whole number from 1 to 31 next to the name of a month.
- **Found** means the same value is on a linked file of the line. Sign and % are ignored and 8.0 equals 8, so +8.0% is found where the page says 8.
- **Found rounded** means the file has a longer number that rounds to it, half up or half to even. Only a number written with decimals can be a rounded one: 0.03 for 0.0312, never 7 for 6.58.
- **A heading** is checked as GitHub names it: lower case, signs dropped, spaces to hyphens, `-1` for a second heading of the same name. An `id` or `name` in HTML counts too. A heading inside fenced code does not.

## What it cannot tell

- Whether the number means the same thing on the linked page. Direction, unit, denominator and scope need a reader, as [the maintainer wrote](https://github.com/DenisSergeevitch/whales2human/issues/2704#issuecomment-8040406333).
- Whether "undecided" on a study page became "failed" in the guide. We did not try to read that from the words.
- Anything about a number spelled as a word, a number the guide computed, or a source outside the repository.
- A table cell without a link borrows the links of its row. That finds some numbers by luck and flags others that are right.
- A ratio written with a colon, such as 3:1, is not looked up and is in no count.
- In a program, or in a data file other than `.csv`, `200,500` between two values is read as the one number 200500.

## Checks

- [The tests](test_check_guide_numbers.py) build a made-up guide with cases for the rules above and a file outside the folder, which must not be read. They hold a count by hand of what `--chance` must find there, and they compare every file of the made-up folders before and after the runs.
- `count.py` reports no missing number on the movement guide after leaving out two lines by hand. This tool agrees: its three are on one of those lines.
- The 25 rounded numbers were printed beside the longer numbers they match, for example 40.4 beside 40.42 and 0.00002 beside 0.000018. We did not check that each pair is the same quantity.
- No second program checked the tool, and its only reviewers so far were agents. The seventeen numbers were read by the agent that wrote it. The reviewing agents found the faults below.

## Changed after review, 25 December

Four reviewing agents read the first version (three on Claude Opus 5.6, one on GPT-6.2, run with revmux). They found two wrong results on pages outside the five guides and smaller faults. Two agents then read the corrections and found one fault more, the pictures in `.svg` below. All are corrected here. The counts of the five guides are the same before and after, except 4,146 of 8,571 in the table above, which is now 4,144.

| What was wrong | Now |
| --- | --- |
| A working link to a folder, a picture or a file over 5 MB was listed as not leading where it says, and `--strict` failed on it. Example: the picture on line 7 of [shared depth](../discoveries/shared-depth.md). | Such a link is counted apart as not read. |
| In a linked `.csv` file two cells side by side were read as one number with a thousands comma. So 28,329 and 21,433 on line 71 of [drifting posture](../discoveries/drifting-posture.md) were called not found, though both stand in the linked `nose.csv`. | A comma separates cells there. |
| A second ` ```sh ` inside an open block was taken for its end. After such a block in `experiments/README.md` the headings were lost, and links to four of them were called wrong, for example on line 12 of [companion-done.md](../theories/current/companion-done.md). | A block ends as Markdown ends it. |
| The marks of a numbered list on a linked page counted as its numbers. In the guide every number at the start of a line was dropped as a mark, also where a sentence only wraps there. | A mark is left out where a list item begins, in the guide and on a linked page, and nowhere else. This is the change from 4,146 to 4,144. |
| A picture in `.svg` is text, so it was read like a page. The three numbers in the words of the picture on line 9 of [air-gun-beat.md](../theories/current/air-gun-beat.md) were looked up among its coordinates and called not found. | An `.svg` file is a picture and is not read. |
| Only the first three other files with a missing number were named, without a word that more exist. For 1.40 and 0.76 of joint starts, line 18, the page that holds them, `may-join.md`, was not among the three. Eleven of the seventeen lists were cut. | The cut is said, and a file with more of the line's missing numbers comes first. |
| If the index table had lost its form, the tool reported "0 pages" and ended as if all were well. | It stops with exit 2. |
| This page said that more than half of all slips of one digit would pass. Only one slip for each number was tried. | The sentence says what was tried, with the recount for two other slips. |
| A ratio such as 3:1 was passed over, and the rules named only a time of day. The tests did not cover a folder, a large file, a link to the guide itself, a `name` in HTML or what `--chance` finds. | The rule names the ratio. The tests cover these. |
