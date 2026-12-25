# Plan: do whales inside the Gulf of Maine share a click pace? The second try

Written on 2026-12-23, 20:30 UTC. The paces of the three new recorders ([again-plan.md](again-plan.md)) had been measured but not looked at. The common course of these whales had been scored: [not confirmed](again-test.txt). Owner @abarsegov, with a Claude Code agent.

**Why.** Inside the Gulf the likeness of pace was +0.24 (-0.08 to +0.46) and by the rule not confirmed ([output](inner.txt)). At the entrance it held in three years, +0.33 (0.24 to 0.43).

**Rule, unchanged from [the first try](inner-plan.md):** `python3 inner.py again-tracks.csv.gz again-pace.csv`, once, the line "2. shared pace, number of whales taken out" of all recorders together. Held if the 95% interval over weeks lies above 0 and whales of other days reach the score in at most 2.5% of draws. Fewer than ten weeks: no verdict.

**What it computes:** two whales of one recording, 12 degrees apart or more, together for 120 s or more. Logarithm of the middle interval between clicks, less the middle of the recorder (mean of the means of its days), less a straight line in the logarithm of the number of whales in the recording. Cut at [the limit of `pace.py`](../adeon/pace.py). Likeness: sum of products over the mean of the sums of squares. A day counts by its pairs up to five. Whole weeks are drawn.

**We expect** a positive number that may well fail again, as there are only about 200 pairs.

**Note of 2026-12-24, after the score.** @ponikarovskii found a rule that stands only in the program: the middle of the recorder and the straight line are taken from the whales that belong to a pair, not from all whales. With the other three readings of the text the likeness is +0.39 to +0.40, with lower ends of 0.22 to 0.25.
