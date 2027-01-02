# Replay the comparison of preceding rhythms

[Plan](plan.md), [absolute balance challenge](balance.md) and
[report](../../theories/current/pace-controls.md). @TeaOwl with Codex.
Python 3.11+, NumPy and SciPy from the repository root. Use external
paths for both arguments. No manual selections.

~~~
python -I experiments/pace-controls/pace.py clall.txt experiment_clean.RData
python -I experiments/pace-controls/balance.py clall.txt experiment_clean.RData
~~~

[Marques supplement f35af43 and the original Norwegian teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supply clall.txt. Separate terms unclear, local analysis only.
[Burslem, Miller and Isojunno with 3S field and audit teams, S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
supply OSF g698z v1, CC BY 4.0. The [table reader](../transit-dive-boundaries/score.py)
and [movement audit](../slow-depth-controls/audit.py) check SHA-256.
Use elapsed seconds from each recording with median origins in ms.
Use distinct finite time and depth rows, deduplicating times at one
microsecond. Keep all views of each deployment together, no training.
The three supported groups are 2005 day 199, 2017 day 182 and 2019
day 255. The other four lack movement matches. These are spent data.

Follow [#3652](../slow-depth-controls/README.md) for issue and earlier
B controls. A has no listed slow start in the preceding 60 s and B
has been in a regular run for at least 15 s. Require control follow-up
before issue, no listed slow start on either tag from 60 s before
control to 15 s after it. The retrospective control screen uses
later annotations. Check the last six prior B detections in each
run, five gaps 0.3 to 2 s, elapsed no greater than the median gap.
The gap list and elapsed use only times strictly before cutoff on
the printed clock. Run boundaries and movement summaries come from
the archive. These labels cannot certify a live decision.

[Output](output.txt) counts possible pairings lost, case first.
Each edge gives A, B, A mark rank, B case and control run numbers,
total mismatch in microseconds and two ending indicators. Witness
indices start at one per group. Each curve gives the least cost per
excess among maximum assignments. Extra is the increase needed for a
nonpositive excess, None if unattainable. Expect 15 pairs, best +4
at 19042826 microseconds. The earlier history check moves only the
prefix cutoff. Early and late shift issue by half a second, moving
control age too. These are timing scenarios on fixed movement edges.

[Independent calculations](balance.txt) use array masks instead of
binary search, rederive issues and outcomes and consume one control
at a time in a dynamic program instead of enumerating products.
The source parser and original candidate graph are shared. The joint
calculation checks pooling and deletions. Synthetic tests cover a tie,
different controls and suffix changes at and beyond cutoff on valid
histories. Cuts are exact fractions with rounded displays. Sizes are
in 199, 182, 255 order. At one period expect 14 pairs and 0 to +3.
The unit low rows give a tie as B-case/control run numbers. Positive
rows show signed differences from oldest gap to most recent, then
elapsed, divided by the case median gap.
