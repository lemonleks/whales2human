# T-2747 · When two killer whales call at once, do they use the same kind of call?

**No excess found. Of 406 pairs of calls that overlap in time, 126 were of the same type. The calls around them foretell 127** (ratio 0.99, 95%
range 0.79 to 1.16). By the rule fixed beforehand the answer is "no": the upper end lies under 1.2.

**Read this as "no sign of much copying at the same moment", and no more.**

- If one call in five were copied, the ratio would usually be about 1.2 to 1.75. We would have missed that in at most 10% of made-up tables.
- If one call in ten were copied, we could easily miss it: in up to 78% of made-up tables.
- 0.99 is not "exactly chance" either. Made-up whales that ignore each other give 0.70 to 0.99, depending on how much each repeats itself.
- **The "no" does not survive a milder reading of the listeners' notes.** In 23 boxes marked as one call they wrote that two or more calls overlap. With only these counted as pairs of one type the ratio is
  1.06 (0.89 to 1.23), which the same rule calls "undecided" ([below](#what-weakens-it-found-after-the-score)).
- A whale that waits until the other has finished was not tested.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2747](https://github.com/DenisSergeevitch/whales2human/pull/2747) · 24 December 2026 ·
[plan, public before the score](../../experiments/orca-overlap/plan.md) · [score](../../experiments/orca-overlap/score.txt) ·
checks chosen after it: [ours](../../experiments/orca-overlap/after.txt), [a second agent's](../../experiments/orca-overlap/check.txt),
[for the review](../../experiments/orca-overlap/units.txt), [calls merged in one box](../../experiments/orca-overlap/boxes.txt) · [replay](../../experiments/README.md#overlapping-killer-whale-calls) · [what changed after review](#changed-after-review)

## Why overlapping calls

Fish-eating ("resident") killer whales have a fixed list of call types. [Miller and others (2004)](https://doi.org/10.1016/j.anbehav.2003.06.017) followed one family of three
with a towed line of hydrophones that told the callers apart. Neighbouring calls of two whales, up to 19.6 s apart, were of the same type 50 times, 41.6 by chance (p = .018).
The paper does not say how many of these overlapped. [Grebner and others (2008)](https://acoustics.org/pressroom/httpdocs/156th/grebner.html) placed callers with three
hydrophones on the sea floor and also report matched calls, between mothers and their young, in all five pods they recorded.

In nearly all other tables nobody knows who called. A row of equal calls may then be two whales answering, or one whale repeating itself. We assume that one
whale does not begin a call while its last one still sounds. Then two calls that overlap come from two whales. If whales copy each other at once, such
pairs should be of one type more often than the calls 10 to 120 seconds away foretell.

## Result

| | Pairs | Same type | Expected | Ratio (95% range) |
| --- | ---: | ---: | ---: | --- |
| **Overlapping calls, both tables (planned)** | 406 | 126 | 127.3 | **0.99 (0.79 to 1.16)** |
| Iceland, 14 tag blocks | 261 | 89 | 83.3 | 1.07 (0.87 to 1.28) |
| Southern Residents, 18 dates | 145 | 37 | 44.1 | 0.84 (0.48 to 1.16) |
| Against calls only 1.5 to 10 s away | 377 | 111 | 126.6 | 0.88 (0.65 to 1.05) |
| *Next call within 5 s, Iceland (one whale or two)* | 3,258 | 913 | 1,111 | 0.82 (0.69 to 0.98) |
| *Next call within 5 s, Residents (one whale or two)* | 2,032 | 1,099 | 817 | 1.34 (1.21 to 1.50) |

About 7% of all listed calls are in such a pair. 15 more pairs had too few calls around them and were left out. Three Iceland blocks and
three Resident dates hold 292 of the 406 pairs. The planned stricter cuts agree: pairs that cannot be one call marked twice give 1.05 (0.84 to 1.25), pairs of unlike
length 0.96 (0.76 to 1.13).

A second agent wrote [its own program](../../experiments/orca-overlap/check.py) from the plan and got 127 of 411, ratio 0.99 (0.78 to 1.15). The five extra pairs, all from Iceland, sit exactly on
the limit of .2 s or .1 s, and our program lost them to rounding. Long calls overlap more often. With the calls around weighted by their length the ratio is 0.93 (0.74 to 1.08).

## What is the ratio without any link?

Not always 1. A whale that repeats itself makes the calls around a pair more alike, but not the pair itself, which comes from two whales. So the ratio falls below 1. We gave made-up types to the
real call times, 200 tables a row.

| Made-up whales | Ratio (middle 95% of tables) | Tables at 0.99 or more | Planned rule says "no" |
| --- | --- | ---: | ---: |
| No link, no habit of repeating | 0.99 (0.83 to 1.17) | 50% | 62% |
| No link, some habit (as planned) | 0.89 (0.73 to 1.04) | 11% | 95% |
| No link, habit only among the Residents | 0.90 (0.72 to 1.05) | 13% | 91% |
| No link, strong habit | 0.77 (0.64 to 0.91) | 0% | 100% |
| No link, each whale its own half of the list | 0.70 (0.54 to 0.87) | 0% | 100% |
| **Real calls** | **0.99** | | **"no"** |
| One call in ten copied, strong habit | 1.16 (0.99 to 1.33) | 97% | 16% |
| One call in ten copied, some habit | 1.27 (1.10 to 1.45) | 100% | 1% |
| One call in ten copied, no habit | 1.39 (1.21 to 1.58) | 100% | 0% |

"Copied" means that a call starting within 3 s of another whale's call takes over its type.

**The real 0.99 lies between the two groups.** It fits whales that ignore each other and seldom repeat themselves. It also leaves room for a weak link among whales that do. Which row fits real whales
we do not know: none of them has the fixed sequences of different types that were found in Iceland.

In all these rows a whale may copy any type. The second agent let whales copy only types on their own list, which hides copying better:

| Really copied, own list only | Ratio, middle | Planned rule says "no" |
| --- | ---: | ---: |
| One call in ten, no / some / strong habit | 1.09 / 1.04 / 0.96 | 21 / 44 / 78% |
| One call in five, some / strong habit | 1.34 / 1.20 | 0 / 10% |

## What weakens it (found after the score)

1. **One five-minute recording carries the "no", and it is also the one with the most merged calls.** On 29 September 2015 at Roberts Bank 1 of 46 pairs is of one type, 9 expected. Without it the ratio is 1.06 and the
   upper end is 1.20, right at the limit: the answer then sits on the edge between "no" and "undecided". No other single unit does this.
   The listeners sometimes put several calls into one box, with notes such as "two consecutive S36 calls". 11 of the 77 boxes of the next point are in this one file. With these 11 counted as
   same-type pairs the total is 1.05 (0.91 to 1.18).
2. **Merged calls take the "no" away.** In 77 Resident boxes with one usable type the note speaks of several calls. A few match by their wording only, such as "two variable calls overlapping with S17". 65 have enough calls around them to be used. If each is counted as one
   overlapping pair of the same type ([program with the rules](../../experiments/orca-overlap/boxes.py), [output](../../experiments/orca-overlap/boxes.txt)):

   | Boxes added | Noted (used) | Both tables | By the planned rule | Residents alone |
   | --- | ---: | --- | --- | --- |
   | None, as planned | 0 | 0.99 (0.79 to 1.16) | no | 0.84 (0.48 to 1.16) |
   | **Note says that two, three or four calls overlap** | 23 (19) | **1.06 (0.89 to 1.23)** | undecided | 1.05 (0.76 to 1.36) |
   | These and the 46 we had first found | 64 (52) | 1.18 (1.06 to 1.35) | at least "shared" | 1.32 (1.12 to 1.62) |
   | Every note of several calls | 77 (65) | 1.20 (1.07 to 1.37) | at least "shared" | 1.34 (1.14 to 1.63) |
   | The same, and boxes labelled with two types | 148 (134) | 1.15 (1.04 to 1.29) | at least "shared" | |

   The second row is the mild reading, though the type of the second call is often not stated and a few notes are in doubt ("possibly", "or an echo"). The last three are extreme, since many notes say "consecutive", so these calls may not
   overlap at all. **So the planned "no" stands as scored, but we do not rely on it.** 152 more notes only say "multiple calls overlapped" or the like. They do not say of which type, so we count none of them. Merged calls without a note we cannot see.
   Our first search found only 46 boxes, because it asked for "S" and two digits, "same" or "consecutive", and the listeners often write `S1` or only "2 overlapping calls". @DenisSergeevitch saw this.
3. **Most overlapping Resident calls could not be used.** Of 550 overlapping pairs of killer whale boxes only 147 have a usable type for both calls. 207 have one and 196 none. These include whistles and mammal-eating
   killer whales. If same-type overlaps are harder to name, or are named as one call, the ratio is too low.
4. **The Iceland table alone is undecided** (upper end 1.28). It keeps only clear calls "with little or no overlap", so many pairs are missing.
5. **Late starts are open.** In Iceland, calls that begin a second or more after the first match more often (34 of 80, 26.4 expected, ratio 1.29, 0.83 to 1.50). A
   whale that needs a second to choose would do this. The range includes 1, the Residents show 3 of 33 (6.2 expected), and we looked at six such cuts.
6. **A rule missing from the plan.** Against calls 1.5 to 10 s away, one near call was enough. With at least five, as for the main score, it is 39 of 164, 0.77 (0.44 to 1.05). Neither reading shows an excess.

## Are the units independent?

- **No date occurs in two units.** The Iceland table has no tag names. Its 19 blocks fit the 22 tags of the paper's Table 1 in order, and each of those tags went on on its own day. Three blocks must hold two tags: 17 February
  2014 with 24 June 2021, 2 with 3 July 2021, and 7 with 8 July 2021. This is inferred from the sizes, not stated by the authors.
- **Four more groups of Iceland tags went on on neighbouring days**: 19 and 20 July 2009, 12 and 13 March 2013, 1 to 3 July 2021, 19 and 20 June 2022. The paper does not say whether they met the same whales.
- **We found no call listed by two tags.** We looked for one shift in time that lines up calls of the same type and length. Between tags on the same or neighbouring days at most 2 calls line up. Between tags far apart, which cannot share calls, up to
  5 do by chance. So a few shared calls would go unseen, but a shared tenth of a file with over 60 calls would stand out. Among the Residents it is 6 calls against 6. Inside the block that holds the tags of 2 and 3 July 2021 it is 6, where the shorter file has 157.
- **Joining days changes little.** The pairs stay the same, so the ratio stays 0.99.

| Drawn again as one group | Groups, Iceland + Residents | 95% range |
| --- | ---: | --- |
| Tag block or date, as planned | 14 + 18 | 0.78 to 1.16 |
| Days up to 1 apart | 12 + 16 | 0.78 to 1.16 |
| Days up to 7 apart | 6 + 11 | 0.73 to 1.16 |
| Whole years | 5 + 5 | 0.72 to 1.17 |

With so few groups the last ranges are rough.

## What it means for tables without callers

Among the Residents the next call is of the same type a third more often than expected. This looks like answering. The pairs that we take to come from two whales
do not show it: 0.84 (0.48 to 1.16). Part of such rows may therefore be one whale repeating itself. We cannot be sure: with every note of merged calls counted as a match it is 1.34 (1.14 to 1.63), the same as
for the next calls. In Iceland the next call repeats *less* than expected. [Selbmann and others](https://doi.org/10.1038/s41598-023-48349-1), who made the table, found
fixed sequences of different types there.

The same doubt holds for sperm whale codas wherever a caller is only a number or is inferred. For codas that overlap, [T-1297](join-opening-match.md) already asked a similar question: a whale that joined after it could have heard
the other's opening copied it no more often than one that joined before.

## What it cannot show

- **Answers after the other whale has finished.** These may be the usual ones. [Suchak and Noonan (2006)](https://michaelnoonan.org/wp-content/uploads/2016/06/Suchak-Noonan-The-Timing-of-Killer-Whale-Calls-Is-Not-Random-in-a-Social-Context.pdf)
  found that captive killer whales overlapped only 39% as long as chance predicts, in 716 calls with known callers. So whales that answer probably wait, and this test looks at the exception.
  The findings of Miller, Grebner and their colleagues cover later answers too and stand as they were.
- **That overlapping calls really come from two whales.** This is our assumption. Off Norway killer whales make compound calls, separate types joined almost without a gap. If a listener marked one as two overlapping calls, one whale would pass for two.
- Who copies whom. A pair looks the same with time reversed.
- What a "yes" would have meant: in our trials a mood of 15 s shared by the group passes for copying.
- Anything about whales too far away or calls too faint to be typed. We listened to no sound.

## Next test

A table with the caller known: four or more dates of an array with call types, at least as many exchanges as pairs here, and answers after the first call has ended. The table of Miller's team from 2004 and the array
recordings of Grebner, Ford and colleagues from Johnstone Strait (2006 and 2007) would fit best. We found no open copy of either. The Norwegian
[WhaleSonic](../../SOURCES.md#s09-whalesonic) recordings (78 hours, four buoys that give directions) could supply a new one, but we found no call types published for them. The annotations of
OrcaLab's Orchive sat on a server that did not answer on 24 December 2026.

## Changed after review

24 December 2026. The planned score and its files are unchanged.

- @DenisSergeevitch, [second review](https://github.com/DenisSergeevitch/whales2human/pull/2747#pullrequestreview-6501949950), who recounted the planned score from the call tables and got the same: our search for notes of merged calls missed
  most of those that say "overlapped". Right, 18 of 23. The search is wider now, its rules are written out, and the page says that the "no" does not survive the milder reading. The highest figure is 1.20, not 1.14.
- @DenisSergeevitch, [review of the draft](https://github.com/DenisSergeevitch/whales2human/pull/2747#pullrequestreview-6501458402): "no more than chance" was too firm, because whales without a link give less than 1. The title, the opening and
  a new section now say so. He also asked which blocks share an encounter and whether two tags list the same calls. The section on units is the answer.
- A second agent of the same model: our first text said that copying of one call in five would give "about 1.45 or more" and would never be missed, and called 1.10 "the most" that merged boxes can hide. Both were wrong. It also
  found that weaknesses 1 and 2 meet in one file, the unusable pairs, the unwritten rule, the rounding, and the work of Suchak, Noonan and Grebner.
- We dropped a comparison with T-131. That page is inconclusive, and the numbers we quoted rest on one date.

## Sources

Full credits, links to each file and terms: [S2747K](../../SOURCES.md#s2747k-killer-whale-calls-with-types).

- Anna Selbmann, Patrick J. O. Miller, Paul J. Wensveen, Jörundur Svavarsson and Filipa I. P. Samarra (2023), [Call combination patterns in Icelandic killer whales](https://doi.org/10.1038/s41598-023-48349-1), *Scientific Reports* 13, 21771,
  supplement 1, CC BY 4.0.
- [DCLDE 2027 killer whale annotations](https://doi.org/10.25921/15ey-mh50), tables of SMRU Consulting, JASCO for the Vancouver Fraser Port Authority, and SIMRES, described by [Palmer and others 2025](https://doi.org/10.1038/s41597-025-05281-5).
  The terms are unclear: the licence file is named CC BY 4.0, its text is CC BY-SA 4.0, and the US catalogue says CC0. No rows are published here.
