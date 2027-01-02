# Which regular endings lead into a feeding buzz?

[T-3652 and T-3655 result](../../theories/current/trio-click-clock.md#which-endings-lead-into-a-buzz).
[Plan](plan.md), [restart check](addition.md) and [threshold sweep](sensitivity.md).
Run from the root with Python 3.11+, NumPy and SciPy. No manual alignment.
Keep all source files outside the public tree.

~~~sh
python -I experiments/end-transition/run.py experiment_clean.RData Data_Sheet_1.ZIP clall.txt
python -I experiments/end-transition/verify.py experiment_clean.RData Data_Sheet_1.ZIP clall.txt
~~~

Use three hash-checked inputs on overlapping Norwegian tag deployments.

* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem,
  Miller and Isojunno with 3S field and acoustic audit teams. OSF g698z
  v1, CC BY 4.0. Use regular, slow and buzz starts, regular durations,
  GMT offsets and minute depths. The [parent](../slow-depth-controls/audit.py)
  reads fixed primitive columns and constructs the motion comparisons.
* [S101B](../../SOURCES.md#s101b-buzz-tables), Isojunno and Miller with
  Johnson, Madsen and 3S teams. Data Sheet 1 ZIP, btab CSV only, all
  sfromtot starts on 199 and 182. Separate supplement license unclear.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Marques supplement f35af43 with the original Norwegian tag teams.
  Use finite time and depth on 199c only via the
  [reader](../transit-dive-boundaries/score.py). Separate terms unclear.
  Report derived comparisons only.

In [output](output.txt), gap counts use strict interior starts before
and after trimming one second at each end. Nearest is relative to the
left mark among all starts of that kind. Flow gives eligible cue runs,
those with any depth match and the number of possible pairings. End
lines give A, slow rank, B, cue run, scored run, milliseconds until end,
sources with a nearby buzz and whether any such start was already at
or before the decision. A scored run equal to the cue run is the case.
All other listed runs are possible controls. Non-ending runs score zero.
Source times are rounded to milliseconds, click marks to microseconds.

Each triple gives maximum pairs and the smallest and largest excess
counts over all assignments of that size, first for all ends, then
adjacent to buzzes, then remaining. Reassign separately for each bound.
The [check](check.txt) shares extraction and the depth graph, joins
starts by binary search and uses [the subset solver](../slow-depth-controls/check.py)
instead of linear assignment. Expect 22 pairs with +1 to +5 remaining.
Its fourth column of triples adds the regular restart exclusion.
In the sweep block each row starts with milliseconds followed by pairs
of lower and upper bounds. Each row holds until the next threshold.
