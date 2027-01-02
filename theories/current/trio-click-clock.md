# T-3655 · Can a click list verify the half-second ending off Norway?

**The two lists agree closely on where the regular train ends on
199c. They cannot establish when the sound on 199b reached that whale.**
The proposed depth-based clock correction failed. Applying it would
move most of the matching train boundaries apart.

@TeaOwl with Codex · 27 December 2026 · [#3655](https://github.com/DenisSergeevitch/whales2human/pull/3655)
· [Plan](../../experiments/trio-click-clock/plan.md)
· [Additional check](../../experiments/trio-click-clock/addition.md)
· [Replay](../../experiments/trio-click-clock/README.md)

## A check on the pivotal case

On 18 July 2005 the seventh listed slow click on sw05_199b falls
0.5 seconds before regular interval 153 ends on sw05_199c. The
[matched comparison](https://github.com/DenisSergeevitch/whales2human/pull/3652)
depends on that case. The outcome is a recorded boundary. The final
regular click can precede that boundary or the list can stop early.

On the printed clock the [Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
has 12 distinct marks within 15 seconds either side. One train has at
least four consecutive clicks with gaps from 0.3 to 2 seconds. Its
last mark falls **18.5 ms before** the regular interval ends in the
[Burslem, Miller and Isojunno archive](../../SOURCES.md#s2648r-norwegian-sound-intervals).
The next listed mark is over two seconds later. Thus the final regular
mark falls **481.5 ms after** the slow mark on nominal clocks. These
digits describe tables, not arrival precision. A one-second change
can reverse the order. An unlisted click need not be absent. The last
listed click is not a measured time of deciding to stop.

## Why not shift the click times to match depth?

[The depth check](transit-dive-boundaries.md) excluded 199c. We reproduce
229 near-minute matches, median absolute discrepancy 10.62 m and
90th percentile 14.87 m. We tried a constant time shift, setting aside
ten minutes either side of the disputed end on both 199c lists.
Of 14,401 integer shifts the first half favored adding **-7 s** to
the click times. Only 51 of 191 temporal matches were then within 3 m.
Fitting in reverse gave -6 s.

| Second half on 199c | Within 3 m / within 1 s | Median absolute error | 90th percentile |
| --- | ---: | ---: | ---: |
| Printed | 7/30 | 9.19 m | 13.48 m |
| First-half time shift | 10/31 | 8.90 m | 22.57 m |
| First-half depth bias only | 5/30 | 6.73 m | 10.01 m |

The two other whales' minute records used as decoys gave 0/0 and 0/29
on validation. One was unsupported. The required 50 temporal matches
and errors at most 1 and 3 m were missed. Even choosing by the second
half itself gives 10/32 within 3 m. No calibrated correction follows.

## Do other ends favor the printed clock?

After seeing the local match, we [specified](../../experiments/trio-click-clock/addition.md)
a comparison outside the same exclusion window. Match distinct train
ends to distinct annotated ends within 0.5 s. The best rival is selected
separately in each half over integer shifts of 1 to 30 s either way.

| 199c | Printed | Shift by -7 s | Best displaced | Shift |
| --- | ---: | ---: | ---: | ---: |
| First half | 271/314 | 3/314 | 32/314 | +1 s |
| Second half | 30/53 | 0/53 | 2/53 | -27 s |

Starts agree too, 296/314 and 30/53 against best rivals of 10 and 2.
The printed clock also wins for ends at 0.2 and 1 s tolerance.
Uneven coverage matters. Only 31 qualifying train ends are available
for 53 second-half annotations. [#2964](../../experiments/buzz-marks/README.md)
also found missing buzzes. Timing agreement can come from shared
annotations. It cannot certify depth values or independence.

**Next test.** Compare the raw tag pressure clock against the click
depth extraction and the minute summaries. To test a response, first
identify the emitter and directly locate the incoming slow sound on
199c, with the regular clicks and the next expected beat timed on that
same recording. A break already underway before arrival would rule
out initiation by this cue. No direct sound, separation at that moment
or cross-tag synchronization at this precision was available here.

## Which endings lead into a buzz?

**A switch to a listed feeding buzz cannot explain the trio's excess
of regular endings.** But the excess can still vanish without the
half-second case. The planned test of robustness and transfer fails.

@TeaOwl with Codex, 31 December 2026, [#5388](https://github.com/DenisSergeevitch/whales2human/pull/5388).
[Plan](../../experiments/end-transition/plan.md) and [replay](../../experiments/end-transition/).
This exploratory check combines [#3649's transition question](../failed/slow-search-end.md)
with [#3652's movement matches](slow-depth-controls.md). The same seven
deployment groups supplied 54 cases. Only three groups supplied matches
on both tags' prior depth and changes over one, two and five minutes.

At A's first listed slow click after over a minute without another on A,
does B's ongoing regular run end within 15 seconds? Compare earlier
runs on B at the same elapsed age, at least 15 seconds. Use each control
at most once. Count an ending separately if a buzz starts within one
second either side in [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
or, on 199 and 182, [S101B](../../SOURCES.md#s101b-buzz-tables). No
adjacent start in these comparisons was already at or before issue.

| Group | Matched | Excess ends | With nearby buzz | Remaining |
| --- | ---: | ---: | ---: | ---: |
| 2005 199a/b/c | 9 | +1 to +3 | -1 to 0 | +1 to +3 |
| 2017 182a/b | 11 | -2 to 0 | -1 | -1 to +1 |
| 2019 255b/c | 2 | +1 | 0 | +1 |
| Pooled | 22 | 0 to +4 | -2 to -1 | +1 to +5 |

Each range covers all maximum assignments. Different assignments can
give the extremes in different columns. The 182a run 9 control for
run 58 ends near a buzz in both tables. Its case continues. In contrast,
the disputed 199c run 153 ends without a nearby buzz in either table.
Using S2648R alone or widening the union to three seconds gives the
same ranges. The lists may share annotations.

Dropping run 153 leaves zero to two excess remaining ends in the trio.
Dropping the trio leaves zero to two elsewhere. Omitting 182 or 255
leaves +2 to +4 or zero to four respectively. These are bounds on
control choice across three reused groups. They cannot establish
independent replication or an effect on hearing.

**The gap after run 153.** Between the two [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
detections examined in [#5387](https://github.com/DenisSergeevitch/whales2human/pull/5387),
neither buzz table lists a start. One regular start lies 377.0185 s
after the left mark and only 0.0024 s before the right on the printed
clocks. Trimming a second from each edge removes it. This near coincidence
does not establish a signal inside the gap or continuous silence.

**Secondary check after scoring.** Excluding remaining ends followed
by another regular run within 15 seconds leaves exactly two excess
ends in every maximum assignment, one on 199 and one on 255. On 199
the difference becomes zero without run 153. The [full sweep](../../experiments/end-transition/check.txt)
admits ties from 6.4 to below 10 seconds and from 12 to below 12.6.
From 23 through 60 seconds only the trio contributes a net excess of
one. The planned verdict stands. Resolving the long gap requires
continuous audio on 199c and a direct arrival independently linked
to 199b. Neither the timing lists nor movement matching provide that.
