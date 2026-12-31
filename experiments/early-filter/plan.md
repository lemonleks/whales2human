# Did thinning hide better matches in file 27?

T-2648 · @ivanbaluta · 30 December 2026 · exploratory audit

[The closest result, #5081](https://github.com/ivanbaluta/whales2human/blob/58f3fc631b30beb8f561fb9e983774ae8b132869/experiments/timing-bands/README.md),
found 46 core and 24-25 early matches on 090c. We know the fits,
quarter counts and order of the labels. We also know there are 150
listed tag times in the fitted span padded by 5 s at each end and
109 boat rows before selection. We have not scored the discarded
partners. This is the same selected 31 March 2015 encounter as
[#4620](../boat-2015/README.md) and file 29. No dates held back.

If the 150 ms rule kept an early tag mark instead of a closer one,
the skipped tag times should contain that closer mark. If they do
not, this processing step cannot explain that case. Crowded click
lists could also put a mark near the line by chance. This offline
audit of the tag filter alone assigns no caller or recipient, tests
no behavior and cannot advance the progress bar.

## Hold the original comparison fixed

- Use [#4620 selection](../boat-2015/check.py) and [the matcher](../five-dives/match.py)
  with their SHA-256 checks (LF for CSV). S120, Mevorach et al.,
  Project CETI and DSWP, workbook 547f93d. Use 2015 first clicks
  (A=2015, B starts with 1), finite nonnegative E pooled by stripped
  D over sheets, first 180 s inclusive from first mark. Use file 27
  of 46 ordered by filename time then name. Require 31 March, no
  date, midnight or shared 19-gap flag and 101 kept times.
- S429C, Marques and field teams, clall.txt via f35af43. Use the
  full tag name sw15_090c. Select [14180,14780) seconds, starting
  1200 s into the 12980-16594 s dive. Verify this window with #4620
  using Jacobs et al. S06 dive bounds (depth at least 200 m) and
  @yesetsissenov S1821W wear limits. Keep original seconds.
  On each side sort unique times and use binary64 seconds times
  1000 rounded to nearest integer, ties to even, for thinning only.
  Keep the first, then each mark at least 150 rounded ms after the
  last kept. Assign each skipped unique time to that last kept mark.
- [Known faults](../../tools/known-faults.md). Ignore sheet identity
  and absolute boat clock. Use no posture or raw depth. The window
  lies inside wear. Coverage and rapid runs vary across click lists.
  A missing entry says nothing about an unlisted sound. Shared times
  cannot certify two sources.
- Use both [published optima](https://github.com/ivanbaluta/whales2human/blob/58f3fc631b30beb8f561fb9e983774ae8b132869/experiments/timing-bands/results.txt)
  without fitting anything to the rejects. Subtract 14180 s from
  tag times and the first retained time from boat times. Residual
  is relative tag time minus 0.99985 times relative boat time minus
  shift. All bands closed with 1e-10 s slack on each side. Recover
  each shift interval by intersecting the shifts keeping the same
  46 matches within 3 ms at its midpoint (211.983202315037 and
  211.983583057225 s). Require both endpoints within 1e-9 s of
  [211.983194208165, 211.983210421909] and
  [211.983411976916, 211.983754137534] respectively. The first
  interval midpoint is primary. Stop if parent counts disagree.

## Count the missed opportunities

For each boat mark with a retained tag partner 21-38 ms early,
check only times skipped after that partner. Count a boat mark
once per band if any such time falls in it. Use residual bands
[-13,-7], [-3,3] and [7,13] ms (L, C, R). All lie 8-51 ms after
the retained partner and entirely within its exclusion period.
Also count early marks with any skips, misses (N-C), excess
C-max(L,R), and each paired disagreement between C and L or R.
Report the primary counts by equal quarters of elapsed boat time,
left closed and final endpoint included. Count removals in the
whole tag window as a check on the filter.

Check both endpoints, every boundary of an early label or a
skipped-time band within each interval and a midpoint between
successive boundaries. Require 46 core, 24 or 25 early and two
late (21-38 ms) marks throughout. If 2C <= N at every fit, reject
the claim that thinning hid core partners for most early marks.
If 2C > N and C > max(L,R) throughout, support the possibility.
Otherwise call it unresolved. Include all distinct outcomes. A
positive count is an upper bound on possible replacements. There
is no assumption of independent trials or uniform arrival density.

Run `python3 -I experiments/early-filter/audit.py "$D"` with the
two inputs from #5081, Python 3.12 and NumPy 2.2.6. Check the
counts with a second implementation.

## 30 December 2026 - check the boat side separately

The planned tag audit at `e95783052` found 896 unique times and
zero removals. L, C and R were all zero. That settles the original
test. It leaves open whether a *boat* time was dropped. We already
know 109 unique boat times gave 101 after selection. We have not
checked discarded boat partners. This is a post hoc diagnostic on
the same encounter, with no change to the primary verdict.

Keep the 101 reference times, their origin, early labels and all
shifts above. Count the 109 before and after the 180 s cap. Recover
from the S120 first-click rows of D15_20150331_170946 only the unique
times inside the cap skipped by 150 ms thinning. For each original
early pair, hold the tag mark fixed. Could any skipped boat time
replace the original boat partner in L, C or R? Use the same residual,
with the skipped boat time in place of the kept one. Count once per
early pair per band, even if several candidates qualify. Test the
entire set of skipped boat times because a better boat partner would
precede the kept one. Include the new band boundaries in the shift
sweep. Report N, L, C and R for every distinct outcome, plus the
number of distinct skipped boat times reaching the core against
*any* kept tag mark. This last count includes possible additional
matches outside the early group. Never refit or promote a link.
