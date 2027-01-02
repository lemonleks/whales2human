# T-1339 · Matched dive-leg coda duration

[Result](../../theories/current/matched-dive-tempo.md) · [Frozen plan](plan.md)
· [#1461](https://github.com/DenisSergeevitch/whales2human/pull/1461)

Use Python with NumPy and SciPy. The replay used NumPy 1.26.4 and SciPy
1.16.2. Obtain the same [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S06](../../SOURCES.md#s06-depth-and-posture) v2 releases as in
the [T-1339 instructions](../pressure-tempo/README.md). Keep the
original sensor basenames. The panel is fixed in the plan and all
13 input files are verified against [dive-depth.sha256](../dive-depth.sha256).
Use a private output directory outside the checkout.

~~~sh
python3 -IB experiments/matched-dive-tempo/score.py "$D/retagged/codas.csv" "$D/S06" "$D/matched-dive-tempo"
python3 -IB experiments/matched-dive-tempo/check.py "$D/retagged/codas.csv" "$D/S06" "$D/matched-dive-tempo"
~~~

The scorer uses a single numerical thread. It records aggregate results
in `summary.json` and all candidate row decisions, including each
selected pair, in `audit.json`. Expect 610 candidates, 67 descent and
32 ascent calls, maximum disjoint pair capacities of 18 within dive,
7 within depth and 7 within depth and speed. All final pairs share one
dive on one date. The 610 candidates occur on 10 dates; `sw103a` and
`sw115b` have no eligible marks. The same-date mean log ratio is
+0.042588. Two pairs at 44–48 m contribute +0.153 and +0.133; the five
pairs at 77–89 m average +0.003. The ascent members are each about
9–11 minutes later than their descent members. This confounds leg with
elapsed time, and seven pairs in one dive are not independent
replicates. The prespecified verdict is a support gap.

The checker uses the original marks and sensors with the same checksum
and disputed-credit loader, then independently rebuilds the depth runs,
checks each mark, and counts disjoint pair capacity without the weighted
assignment. For the selected pairs it sums the four click intervals
and reproduces the log ratio. The saved row audit is local to the replay.
