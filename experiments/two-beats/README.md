# Two deadlines on the Norwegian click list

[T-3652 follow-up](../../theories/current/slow-depth-controls.md#one-beat-on-time-then-a-late-second)
with [plan](plan.md) and [post-score diagnostic](coverage.md).
Python 3.11+, NumPy and SciPy. Run from the repository root.

~~~sh
python -I experiments/two-beats/beats.py clall.txt experiment_clean.RData
python -I experiments/two-beats/check.py clall.txt experiment_clean.RData
~~~

Keep external files outside the tree. No manual selections.
[Marques supplement f35af43 and original Norwegian tag teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supply clall.txt. Separate terms unclear, for local analysis only.
[Burslem, Miller and Isojunno with 3S field and audit teams, S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
supply OSF g698z v1, CC BY 4.0. The [reader](../transit-dive-boundaries/score.py)
checks both hashes and reads primitive columns. Use distinct tag times
with finite time and depth rounded to microseconds as in [#3655](../trio-click-clock/).
Transfer the [#3652](../slow-depth-controls/) decision to B by subtracting
B's median clock origin, both rounded to milliseconds.

[Output](output.txt) starts with the number of runs with any age control,
with at least one motion control and matched without replacement. Each
pair row gives shift in ms, A, slow mark rank, B, case and control run
numbers. The two triples give success, first on time, second late.
Reasons replace triples for exclusions. Short means fewer than six
preceding in-run marks, irregular a gap outside 0.3 to 2 seconds,
overdue more than one median period since the last mark, outside a
shifted issue outside the run. Panel losses count possible pairings,
case exclusion first. Bounds show maximum pairs then minimum and maximum
case minus control successes at that size. Earlier and clock checks
keep the motion graph fixed and recompute deadlines and assignments.

[Check](check.txt) shares extraction and that graph. It independently
masks time arrays, counts marks by each deadline, checks every decision
and builds all attainable totals by adding an unused control or skipping
a case. It recovers 1 vs 0, 0 vs 1 and 0 vs 0 on the nominal groups.
Coverage rows show whether issue is inside the complete list span,
the number of preceding marks inside the run and in the prior 15 s,
and whether any were listed in the next 15 s. Lateness gives the two
signed distances past deadline in local periods, rounded to hundredths.
No source rows or raw detections are distributed.
