# T-3652 Was the regular-ending excess present before sonar was marked?

**No comparison in the 2005 trio preceded the first group sonar flag.**
Six of nine forecast windows overlap a single 228-minute block flagged
on 199c. Excluding local flags leaves three comparisons and one ending
on each side. The planned pre-flag test lacks enough observations.

31 December 2026, @TeaOwl with Codex,
[#5408](https://github.com/DenisSergeevitch/whales2human/pull/5408).
[Plan](../../experiments/sonar-runs/plan.md) and
[replay](../../experiments/sonar-runs/README.md). Exploratory reuse of
[the Norwegian slow click encounters](slow-click-summary.md).

## A session label hides the difference

At a listed slow click on A, [#3652](slow-depth-controls.md) asked
whether B's ongoing regular run would end within 15 seconds. Compare
earlier runs at equal age on B with similar prior movements on both
tags. Keep the most pairs possible without reusing a control. The range
below varies control choice at that size. In 2005, four runs ended
against one to three controls. Every candidate comparison there falls
in sessions labelled Baseline.

But [#3847](norway-heading.md) found sonar marks in 715 of 18,951
Baseline minutes across the [archive](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Use the first flag on any tag in a group. Require continuous minute
records on A and B from six minutes before each decision through the
15-second horizon. This is a retrospective exposure check. An unmarked
minute cannot guarantee absence of sound.

| Eligible windows on both sides | 2005 trio pairs, extra ends | All groups pairs, extra ends |
| --- | --- | --- |
| Original | 9, +1 to +3 | 22, 0 to +4 |
| With minute coverage | 9, +1 to +3 | 21, +1 to +5 |
| Baseline throughout | 9, +1 to +3 | 16, 0 to +3 |
| Before first group flag | 0, unresolved | 6, -1 to 0 |
| Both decisions at or after first flag | 9, +1 to +3 | 13, +2 to +4 |
| Same local flag status | 9, +1 to +3 | 21, +1 to +5 |
| No local group flag | 3, 0 | 13, -1 to +1 |

Of seven groups with 54 cases having age controls, four lack movement
matches. The other three have 23 cases with candidates for 22 pairs.
Only 2017 group 182 contributes before first flag. Nine pairs there
pass on age and coverage alone. Six survive motion matching, with
zero ends against zero or one. Neither 199 nor 2019 group 255 has
a pre-flag pair even before matching motion. Moving the first flag
60 seconds either way or using only the two relevant tags gives
the same six. The planned floors were nine trio pairs and twelve
across three groups. Dropping 182 leaves no pre-flag evidence.

Coverage alone loses three possible links to 182a control run 9.
For run 163 that control lacks 51.559 s on 182a and 32.759 s on
182b. Run 45 remains available in the movement graph. The
[prior rhythm comparison](https://github.com/DenisSergeevitch/whales2human/pull/5406)
needed run 9 for that case. Its comparison cannot certify matched
exposure either. Each analysis has its own eligibility rule.

## One long block covers the crucial mark and its control

The [shorter window check](../../experiments/sonar-runs/windows.txt)
finds the 199c UPAS flag even in minutes overlapping just the 15 s
forecast for six cases from five marks. These include 199b mark 7
against both recipients. Run 153 on 199c ends within the horizon.
Control 104 continues and also overlaps flagged minutes on 199b and
199c. Among six pairs with flags on both sides, three end against
zero to two. Matching on presence alone therefore keeps the excess.

Excluding flagged forecast windows still gives one against one on
three, even expanding by 13 seconds either way. Ignoring the third
tag and excluding local pair flags gives one against one on five.
The other groups with no local group flag give one against zero to
two on nine pairs in 182 and one against one on a single pair in 255.

The 199c block begins at its very first available minute. Slide a
block of equal length over all 545 continuously covered minute starts
where it fits. [All 68 other placements leaving three pairs](../../experiments/sonar-runs/decoy.txt)
also force a tie. Every one overlaps the original block. There is
no disjoint comparison at that size. These overlapping placements
measure sensitivity to timing and cannot support a probability test.

The data cannot separate sonar, dive stage and time clustering.
Minute flags give neither ping times nor received levels. A listed
regular run may include another source, and the annotation boundary
does not establish interruption. Seek new simultaneous recordings
with independently timed arrivals and pre-exposure coverage for
both tags before testing the same 15-second rule again.
