# Matching vertical motion after slow marks

[Plan](plan.md) and [result](../../theories/failed/slow-level.md#matching-the-other-whales-pace).
Use Python 3.11+, NumPy and SciPy with the external
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
experiment_clean.RData v1, OSF g698z, CC BY 4.0. Credit Alec Burslem,
Patrick Miller, Saana Isojunno and the 3S field and acoustic audit teams.
The [parent reader](../slow-level/model.py) checks the [file hash](../slow-level/)
and extracts fixed primitive vectors. No manual selection.

~~~sh
python -I experiments/slow-match/match.py FILE
python -I experiments/slow-match/check.py FILE
~~~

Compare the first command with [output](output.txt). First and last
annotation starts must span the lookback through issue on each tag.
Take the last six consecutive minute depths on both tags, ending at
issue on B and strictly earlier by at most 60.1 seconds on A. Require
finite B depth one minute later. Allow 0.1 s sampling tolerance. See
[#3668](../slow-level/) for clocks and neighbor features. The forecast
uses only preceding movement and marks. Archive coverage checks, clock
alignment and the retrospective controls need the complete file.

Flow reports ordered pair minutes by group with losses for annotation
span, missing history and follow-up. The next rows list all repeat
cases with B elapsed seconds, slow mark count, signed changes (positive
down) and absolute errors in metres. Counts give group, repeats, singles,
repeats with earlier comparisons and singleton rotations. Gain means
persistence error minus adjusted error. Common and earlier compare
identical cases. Omit rows give gains against persistence and neighbors.
The oracle checks endpoints and every zero residual, since between
them mean absolute error is linear.

The second command shares the clock and depth reader. It reconstructs
eligibility, checks every repeat against the saved table and calculates
the optimal common weight from the weighted median of the ratios
(observed minus B) / (A minus B), weighted by absolute pace difference
divided by group size. Expect 52, 41, 8 and 13 repeats, errors 15.72214
and 25.47191 m and weight 0.00042246. The parent independently checks
the neighbor comparator. No new encounters enter either check.
