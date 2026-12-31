# Resolving disputed callers could supply ten pairs, but 19 March would still block a positive result

[T01](../../theories/current/dive-intention.md) · [#14](../../theories/current/paired-descent.md)
· [Original timing audit](links.md) · [Plan and dated follow-up](role-plan.md)
· [Counts and witnesses](role-results.txt) · [Independent check](role-check.txt)

**Four comparisons is the limit for the original 97 directed openings.**
What if we could resolve all the disputed labels? On the same recordings,
a deliberately favorable assignment permits up to **18 comparisons on
three dates** before checking movement. This changes which sample sizes
are possible. It leaves the original zero movement matches unchanged.

The limiting date is **19 March 2015**. Every possible comparison there
uses the same fast opening. The published test recorded no new descent
after it. Even a perfect set of slower controls could at best tie on
that date. The rule required a positive difference on every matched date.
This is a constraint on the test. Whether one whale responded to another
remains unknown.

## What changes when the labels are uncertain?

One link joins two tag views of an opening. A comparison needs two
distinct links, one fast and one slower, with the same caller and
potential listener. The [original study](../../theories/current/paired-descent.md#what-counted)
matched 273 links. The label indicated both wearers on 45 links and
neither on 114. [Reannotation](https://github.com/DenisSergeevitch/whales2human/pull/66)
did not resolve the 45. A third animal, an echo or an erroneous match
could still explain apparent agreement between tags.

For a ceiling, let either tag be the caller on each disputed link.
The solver can use a link once at most. Retain the original direction
on single credits. Apply the same veto on nearby competing marks to
all links. This excludes 17 single credits, 3 double credits and 10
links with neither credit. No further link failed the tempo or time
coverage screens. That leaves **97 + 42 + 104 = 243** links in the main
calculation. No disputed link is treated as an identified source.

| Labels allowed beyond the 97 | Available links | 29 Apr 2014 | 19 Mar 2015 | 31 Mar 2015 | Maximum pairs | Dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 97 | 0 | 0 | 4 | 4 | 1 |
| Double credits only | 139 | 3 | 0 | 6 | 9 | 2 |
| Neither credit only | 201 | 0 | 1 | 12 | 13 | 2 |
| Both classes | 243 | 4 | 1 | 13 | **18** | **3** |

The two disputed classes solve different problems. All 17 distinct fast
links that enter a possible comparison on 29 April have two credits.
On 19 March each possible slower partner has neither. Neither class
alone supplies all three dates.

The four remaining development dates contribute zero. Excluding 31 March
leaves five pairs. Dropping 29 April or 19 March leaves 14 or 17.
Every deletion leaves fewer than three dates. The [full results](role-results.txt)
give all seven dates in the order of the [plan](role-plan.md#inputs-and-split).

## How many labels would need to change?

**At least six disputed links are needed in any ten-pair example.** At most four comparisons can use only the original single
credits. Each of the remaining six needs at least one disputed link.
No link can serve two comparisons. This proves the lower bound. The
ten-pair witness in the output attains it on the following assumptions.

| Date | Disputed S01 row pairs in one minimum example, proposed caller row first |
| --- | --- |
| 29 Apr 2014 | 3483/3577, 3495/3589, 3578/3484 |
| 19 Mar 2015 | 1368/1503 |
| 31 Mar 2015 | 2258/2546, 2296/2593 |

These are hypothetical assignments. Removing any one of these six
links still permits 18 comparisons using substitutes. The six are neither
a unique solution nor a prediction that checking six arbitrary calls
would suffice. The example uses provisional labels on other calls,
including one [suspected mismatch](links.md#does-a-disputed-caller-change-the-maximum).
The [previous audit](links.md) already showed that the four-pair
baseline can survive removal of both flagged calls.

## Why the third date matters

**Post hoc deduction.** We saw the timing maximum before checking this
implication against the [published outcome](../../theories/current/paired-descent.md#what-counted).
The only eligible fast link on 19 March is 1350/1501 with 078a as
provisional caller and 078c as listener. The two possible comparisons
share that fast link. Times below are measured on 078c.

| Fast S01 rows | Slower S01 rows | Difference at the listener's fifth click | What would have to be verified |
| --- | --- | ---: | --- |
| 1350/1501 | 1368/1503 | 51.43 s later | 078a called, 078c could receive it |
| 1350/1501 | 1396/1509 | 82.40 s later | 078a called, 078c could receive it |

Neither slower link has a wearer credit. If both are unusable, or the
fast link is removed, only two dates remain. If one comparison survives
all movement checks, the fast start indicator is zero under the original
clock, role and published outcome. The slower indicator can be zero or
one. The difference is therefore **0 or −1**. Neither is positive.
There is no fourth matched date to substitute. The [decision rule](../paired-descent-plan.md#challenge-the-explanation)
cannot pass under these assumptions, even if every other date favors
the fast call. A lack of matches still gives an inconclusive test.

This conclusion does **not** extend to a different fast-call attribution,
a revised 078c outcome, a different linkage catalogue or new dates.
[The two annotation exports](../../theories/current/paired-descent-sources.md)
overlap. They do not establish which animal called. We use the movement
result reported by #14 without re-estimating it.
No sensor file, audio or additional encounter was examined.

## Attempts to break the bound

| Change to the primary calculation | Pairs by contributing date, in table order | Total |
| --- | --- | ---: |
| Use five marks on line 3514 | 4, 1, 13 | 18 |
| Permit reversing single credits | 4, 1, 18 | 23 |
| Keep single credits fixed but include competing marks | 4, 1, 14 | 19 |
| Permit both reversals and competing marks | 4, 1, 18 | 23 |

Allowing competing marks alone gives seven possible slower partners on
19 March, still with that single fast endpoint. Reversing the single
credit allows 1501/1350 too. That would change the listener. One cannot
move the published miss from one animal to the other. The limits assume
the existing within-tag clocks and annotation coverage. They are exact
for these tables and rules, with no sampling inference.

## Reproduce the calculation

Use the [pinned S01 CSV and split](role-plan.md#inputs-and-split) from
Sharma et al. (2024), the Dominica Sperm Whale Project and Project CETI,
and [published S06 limits](../../SOURCES.md#s06-depth-and-posture) from
Jacobs et al. The reader supplies the external file. Use Python 3.10+,
NumPy and SciPy with MILP support (1.9+). From the repository root set
S01 to the CSV path and use a fresh output file.

```sh
D=experiments/descent-dates
python3 -IB "$D/role_bound.py" "$S01" > role-replay.txt
python3 -IB "$D/role_check.py" "$S01" role-replay.txt
python3 -IB "$D/role_check.py" "$S01"
```

[The optimizer](role_bound.py) uses one binary variable per possible
comparison. The [second implementation](role_check.py) reconstructs the
links with decimal arithmetic and uses a graph search. A vertex is one
comparison. Mutually compatible comparisons need different colors, so
a coloring bounds the size of any compatible set. Both methods agree
on the row and candidate hashes and every date maximum. The checker
verifies the chosen comparisons directly, including reuse across
directions, order, spacing and the minimum-label example. The last
command checks the saved witness using the standard library alone.
Different solver versions can return different optimal witnesses.
Both implementations were written by the same agent on the same data.

**What to check next.** To assess timing feasibility, localize the fast
opening and the two candidate controls on 19 March independently. To
change the decision argument, first check the role and clock of 1350/1501
or obtain a new matched date. Resolving only the two slow labels cannot
make that day's contrast positive. No discovery or progress level changes.
