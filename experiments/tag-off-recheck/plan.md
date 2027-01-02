# Plan: do our results on depth stand when the records end where the tag came off?

Written on 2026-12-24, before any recount. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** In [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) @boris-timofeenko shows that sixteen of 27 depth records of S06 run on after the tag had left the whale at 130 to 610 m. The tag then floats up for 7 to 45 minutes at some 0.25 m/s and stays at the surface. In depth alone this passes for a slow ascent and a rest. Six of these were known since T-298. We used eleven of the sixteen in pairs and did not cut them. #1953 rechecks its author's programs and leaves other pages open.

**From the code, before any run**

| Result | Can the end of a floating tag enter? |
| --- | --- |
| T-1405 last minute, T-1526 who waits, T-1546 after tagging, T-1428 who bends first | No. Only departures into a later deep dive, or rests between two deep dives, are counted |
| **T-1434 end together** | **Yes. The float reaches the surface and is taken for the end of the last dive** |
| T-1528 one depth in one dive | Yes, a little: the last dive counts as whole, with a depth from its deepest part |
| T-1577 and T-1593 next move, T-1667 listener map | Yes: minutes at depth and the turn upwards |
| T-1502 leaving or hearing | Yes: the two minutes before an arrival |
| In the open [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931): course within minutes, codas and common turns, course map, rise faster | Yes. Corrected there |

**What runs.** The merged programs, unchanged, twice: as they are, which must give the merged output again, and with every record cut at the moments of #1953 (`cut/sitecustomize.py`). The first group runs too, to test the reading of the code.

**Rule.** The verdict of each page by its own plan. A verdict changes if the planned score crosses its own limit. For T-1434 the limit is p ≤ .05 for "ends together" (it was .22). Its row "begun within 5 min", p = .03, was no planned score. It is reported, whichever way it moves.

**What it cannot say.** The moments are not ours, and a tag that came off near the surface leaves no such sign. A lost case makes a test weaker, not a result false.

**Seen before writing this.** The merged outputs. That T-1434 has 73 whole dives, up to nine of which may end with a floating tag. No recount.
